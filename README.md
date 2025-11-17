# Twitter API v2 Semantic Search System

A command-line semantic search tool for Twitter API v2 documentation endpoints. Powered by ChromaDB and SentenceTransformers, this system enables natural language queries to find relevant API endpoints.

## Features

- **Semantic Search**: Query API documentation using natural language
- **Vector Database**: ChromaDB for fast, persistent storage of embeddings
- **Lightweight Model**: Uses `sentence-transformers/all-MiniLM-L6-v2` (~80MB)
- **JSON Output**: Structured results with similarity scores for downstream processing
- **Metadata Tracking**: Endpoint organization by Postman API collection folders

## Quick Start

### Prerequisites
- Python 3.8+
- Virtual environment activated

### Installation

```bash
pip install -r requirements.txt
```

### Build the Vector Database

```bash
python create_database.py
```

This parses `Twitter API v2.postman_collection.json` and creates embeddings indexed in ChromaDB.

### Query the Index

```bash
python semantic_search.py --query "How do I fetch tweets with expansions?"
```

Output is saved to `output.json` with top 5 results.

## Project Structure

```
.
├── create_database.py          # Builds ChromaDB index from Postman collection
├── semantic_search.py          # CLI tool for searching
├── Twitter API v2.postman_collection.json  # Source API documentation
├── api_db/                     # ChromaDB persistent storage
├── output.json                 # Last query results
├── .gitignore                  # Excludes venv and cache files
└── .github/copilot-instructions.md  # AI agent guidance
```

## How It Works

### Data Pipeline
1. **Parse**: `create_database.py` recursively flattens Postman collection hierarchy
2. **Extract**: Endpoint metadata (name, method, path, description)
3. **Embed**: SentenceTransformer encodes text chunks to vectors
4. **Store**: ChromaDB persists embeddings with metadata (source folder, char count)

### Query Pipeline
1. **Embed**: Query is encoded with the same model
2. **Search**: ChromaDB returns top 5 results by cosine distance
3. **Format**: Results include rank, source, similarity score, and full endpoint text
4. **Output**: JSON saved to `output.json`

## Configuration

- **Embedding Model**: `all-MiniLM-L6-v2` (configurable in both scripts)
- **Top Results**: 5 (hardcoded in `semantic_search.py` as `n_results=5`)
- **Database**: ChromaDB collection named `twitter_api_docs`

## Development Workflow

| Task | Command |
|------|---------|
| Rebuild DB | `python create_database.py` |
| Run query | `python semantic_search.py --query "your question"` |
| View results | `cat output.json` |

## Common Issues

**Q: ChromaDB not found?**  
A: Ensure ChromaDB is installed: `pip install chromadb`

**Q: Model download is slow?**  
A: First run downloads `all-MiniLM-L6-v2` (~500MB total after extraction). Subsequent runs use cached model.

**Q: Collection doesn't exist?**  
A: Run `create_database.py` first to initialize the database.

## Extending the System

### Filter by API Endpoint Category
```python
results = collection.query(
    query_embeddings=[query_embedding],
    n_results=5,
    where={"source": "Tweet Lookup"},  # Filter by folder
    include=["documents", "distances", "metadatas"]
)
```

### Swap Embedding Model
Replace model name in both scripts:
```python
model = SentenceTransformer('all-mpnet-base-v2')  # Larger, more accurate
```

### Batch Queries
Modify `semantic_search.py` to accept multiple queries:
```bash
python semantic_search.py --queries "query1" "query2" "query3"
```

## AI Agent Instructions

See [.github/copilot-instructions.md](.github/copilot-instructions.md) for comprehensive guidance on working with this codebase using AI coding agents.

## License

This project is provided as-is for educational and development purposes.
