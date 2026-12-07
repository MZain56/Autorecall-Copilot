import os
import duckdb
import chromadb

DB_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'data', 'processed', 'autorecall.duckdb'))
CHROMA_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'data', 'processed', 'chroma_index'))
COLLECTION_NAME = "nhtsa_complaints"


def get_chroma_client():
    os.makedirs(CHROMA_PATH, exist_ok=True)
    return chromadb.PersistentClient(path=CHROMA_PATH)


def index_complaints(max_motorcycles=6000, max_cars=6000, force_rebuild=False):
    """
    Indexes clean complaint narratives into persistent ChromaDB.
    Indexes ALL motorcycle complaints (5,591 records) to prevent signal dilution
    and a stratified subset of high-impact passenger car complaints.
    """
    client = get_chroma_client()
    existing_collections = [c.name for c in client.list_collections()]
    if COLLECTION_NAME in existing_collections and not force_rebuild:
        coll = client.get_collection(name=COLLECTION_NAME)
        if coll.count() >= 10000:
            print(f"Collection '{COLLECTION_NAME}' already indexed with {coll.count()} documents.")
            return coll

    if force_rebuild and COLLECTION_NAME in existing_collections:
        client.delete_collection(name=COLLECTION_NAME)

    print(f"Connecting to DuckDB at {DB_PATH}...")
    con = duckdb.connect(DB_PATH, read_only=True)

    query_moto = f"""
    SELECT CMPLID, MAKETXT, MODELTXT, YEARTXT, COMPDESC, vehicle_category, CRASH, FIRE, CDESCR
    FROM complaints_clean
    WHERE vehicle_category = 'motorcycle' AND CDESCR IS NOT NULL AND length(CDESCR) > 20
    ORDER BY CMPLID
    LIMIT {max_motorcycles}
    """
    moto_rows = con.execute(query_moto).fetchall()

    # Stratified sample across target OEMs/models for passenger cars
    query_cars = f"""
    SELECT CMPLID, MAKETXT, MODELTXT, YEARTXT, COMPDESC, vehicle_category, CRASH, FIRE, CDESCR
    FROM (
        SELECT *, row_number() OVER (PARTITION BY MAKETXT ORDER BY try_cast(CMPLID AS BIGINT) DESC) as rn
        FROM complaints_clean
        WHERE vehicle_category = 'passenger_car'
          AND CDESCR IS NOT NULL AND length(CDESCR) > 25
          AND (
              (MAKETXT = 'TESLA' AND MODELTXT LIKE '%MODEL 3%')
              OR (MAKETXT = 'FORD' AND MODELTXT LIKE '%F-150%')
              OR (MAKETXT = 'CHEVROLET' AND MODELTXT LIKE '%BOLT%')
              OR (MAKETXT = 'HYUNDAI' AND MODELTXT LIKE '%SONATA%')
              OR (MAKETXT = 'TOYOTA' AND MODELTXT LIKE '%RAV4%')
              OR (MAKETXT = 'JEEP' AND MODELTXT LIKE '%WRANGLER%')
              OR (MAKETXT = 'HONDA' AND MODELTXT LIKE '%CR-V%')
              OR (MAKETXT = 'SUBARU' AND MODELTXT LIKE '%OUTBACK%')
              OR (MAKETXT = 'VOLKSWAGEN' AND MODELTXT LIKE '%ATLAS%')
          )
    ) t
    WHERE rn <= {max(500, max_cars // 9)}
    LIMIT {max_cars}
    """
    car_rows = con.execute(query_cars).fetchall()
    con.close()

    all_rows = moto_rows + car_rows
    print(f"Loaded {len(moto_rows)} motorcycle records and {len(car_rows)} passenger_car records (Total: {len(all_rows)}).")

    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"}
    )

    batch_size = 500
    ids, docs, metadatas = [], [], []

    for i, row in enumerate(all_rows):
        cmplid, make, model, year, comp, vcat, crash, fire, text = row
        year_int = 0
        try:
            if year and str(year).isdigit():
                year_int = int(year)
        except Exception:
            year_int = 0

        ids.append(str(cmplid))
        docs.append(f"Make: {make} | Model: {model} ({year}) | Component: {comp} | Description: {text[:1200]}")
        metadatas.append({
            "cmplid": str(cmplid),
            "make": str(make or ""),
            "model": str(model or ""),
            "year": year_int,
            "component": str(comp or ""),
            "vehicle_category": str(vcat or ""),
            "crash": str(crash or "N"),
            "fire": str(fire or "N")
        })

        if len(ids) >= batch_size or i == len(all_rows) - 1:
            collection.upsert(ids=ids, documents=docs, metadatas=metadatas)
            ids, docs, metadatas = [], [], []
            if (i + 1) % 2000 == 0 or i == len(all_rows) - 1:
                print(f"Indexed {i + 1} / {len(all_rows)} complaint narratives...")

    print(f"Vector indexing complete! Total documents in collection: {collection.count()}")
    return collection


def search_complaints(query, top_k=5, vehicle_category=None, make=None):
    """
    Retrieves top_k nearest complaint narratives for a query, with optional
    vehicle_category ('motorcycle' or 'passenger_car') and make metadata filtering.
    """
    client = get_chroma_client()
    collection = client.get_collection(name=COLLECTION_NAME)

    conditions = []
    if vehicle_category in ("motorcycle", "passenger_car"):
        conditions.append({"vehicle_category": vehicle_category})
    if make:
        conditions.append({"make": make.upper()})

    where_filter = None
    if len(conditions) == 1:
        where_filter = conditions[0]
    elif len(conditions) > 1:
        where_filter = {"$and": conditions}

    results = collection.query(
        query_texts=[query],
        n_results=top_k,
        where=where_filter
    )
    return results


if __name__ == "__main__":
    coll = index_complaints(max_motorcycles=6000, max_cars=5400, force_rebuild=True)
    print("\nTesting query retrieval on BMW R1200GS rear brake (motorcycle gated):")
    res = search_complaints("BMW R1200GS rear brake pedal soft pressure loss", top_k=3, vehicle_category="motorcycle")
    for doc, meta in zip(res["documents"][0], res["metadatas"][0]):
        print(f"[{meta['cmplid']}] {meta['make']} {meta['model']} ({meta['year']}): {doc[:120]}...")
