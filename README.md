# FinCEN Transactions Map — ETL + GraphRAG Scaffold

This repository contains a lightweight scaffold to parse FinCEN "transactions map" CSVs, normalize entities, build a graph, detect communities, and emit summaries ready for GraphRAG indexing.

Quick start

1. Create and activate your Python environment (optional):

2. Install dependencies:

```bash
/usr/local/bin/python3 -m pip install -r requirements.txt
```

3. Run the ETL on your CSV:

```bash
/usr/local/bin/python3 src/etl/etl.py --input_csv input/k2.csv --output_dir data/processed
```

4. Export for Neo4j bulk import (optional):

```bash
/usr/local/bin/python3 src/etl/export_to_neo4j.py
```

Outputs

- `data/processed/community_summaries.jsonl` — community summaries
- `data/processed/graph.gpickle` — pickled NetworkX graph
- `data/processed/neo4j_nodes.csv`, `data/processed/neo4j_edges.csv` — CSVs for Neo4j

Notes

- This repo intentionally ignores raw data files. If you want to include redacted or synthetic example data for demonstration, add it under `data/example/` and update `.gitignore` accordingly.
