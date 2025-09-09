# GraphRAG configuration template

This folder contains a generic GraphRAG configuration (`settings.yaml`) you can adapt to your stack (e.g., Microsoft GraphRAG OSS, LlamaIndex Graph RAG patterns, or your own retrieval pipeline).

The template assumes:
- Community summaries are emitted as JSONL under `data/processed/summaries/communities/*.jsonl`, each line containing a summary for a detected community.
- The graph is stored as a NetworkX gpickle at `data/processed/graph.gpickle`.
- Retrieval is performed using embeddings and FAISS index.
- Summarization fields are customizable for global and community-level reports.
