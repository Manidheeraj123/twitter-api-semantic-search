# AI Coding Agent Instructions

## Project Overview
This is a **semantic search system** for Twitter API v2 documentation. The system embeds Postman API collection endpoints into a vector database and enables natural language queries to find relevant endpoints.

### Architecture
- **Data Source**: `Twitter API v2.postman_collection.json` (Postman collection format)
- **Embedding Model**: `sentence-transformers/all-MiniLM-L6-v2` (lightweight, fast embeddings)
- **Vector Database**: ChromaDB (persistent storage in `api_db/` directory)
- **Query Interface**: Command-line tool with JSON output

### Data Flow
1. **create_database.py**: Recursively parses Postman collection JSON → extracts endpoint metadata (name, method, path, description) → encodes chunks with SentenceTransformer → stores in ChromaDB with source folder tracking
2. **semantic_search.py**: Takes query argument → embeds query → searches ChromaDB (returns top 5 results) → outputs JSON with rank, source, similarity score, and text

## Key Technical Patterns

### Postman Collection Parsing
- Collections are hierarchical: folders contain `item` arrays, endpoints have `request` objects
- The recursive `process_item()` function in `create_database.py` flattens this hierarchy
- **Critical**: Source folder names (e.g., "Tweet Lookup") are tracked as metadata for ranking/filtering

### Vector Database Integration
- ChromaDB handles embedding persistence; collection name is `"twitter_api_docs"`
- Always use `include=["documents", "distances", "metadatas"]` in queries to access all result fields
- Metadata keys: `source` (folder name), `char_count` (for filtering relevance)
- IDs are sequential strings (`"0"`, `"1"`, etc.) assigned during ingestion

### Endpoint Data Model
Each indexed chunk contains:
```
Name: [endpoint_name]
Method: GET|POST|PUT|DELETE
Path: [URL with placeholder parameters]
Description: [full endpoint description]
```

## Development Workflow

### Prerequisites
- Python 3.8+ with `venv` activated
- Key dependencies: `chromadb`, `sentence-transformers`, `torch` (see `import` statements in both scripts)

### Common Tasks
| Task | Command |
|------|---------|
| **Rebuild vector DB** | `python create_database.py` |
| **Query the index** | `python semantic_search.py --query "your question"` |
| **Check result format** | Run query → inspect `output.json` |

### Database State
- First run: Creates `api_db/` directory and initializes ChromaDB
- Subsequent runs: `create_database.py` overwrites existing collection (no incremental updates)
- Collection exists if `api_db/` contains `chroma.sqlite3`

## Design Decisions & Constraints

### Why SentenceTransformer + ChromaDB?
- Lightweight (all-MiniLM-L6-v2 is 80MB) vs. larger models, suitable for local deployment
- ChromaDB provides SQL persistence without external dependencies
- No API keys required for embedding generation

### Output Strategy
- JSON output mirrors query results structure for programmatic consumption
- Distance scores are cosine distances (lower = more relevant), not similarity percentages
- Top 5 results hardcoded (`n_results=5`) to balance coverage vs. latency

### Metadata Tracking
- Source folder tracking enables grouping related endpoints (e.g., all "Tweet Lookup" endpoints together)
- Character counts stored for potential filtering (not currently used in queries)

## Common Pitfalls & Conventions

1. **Collection Overwrite**: `create_database.py` clears the collection on each run—no versioning or incremental updates
2. **Query Embedding Format**: `model.encode()` returns numpy array; convert to list with `.tolist()` for JSON serialization
3. **Metadata Safety**: Always check for `None` metadata (as done in `semantic_search.py` line with `metadata.get()`)
4. **Path Expectations**: Postman JSON and `api_db/` are relative to script execution directory

## Extending the System

### New Features to Consider
- **Filtering by source**: Pass `where={"source": "Tweet Lookup"}` to Chroma `query()`
- **Batch queries**: Modify `semantic_search.py` to accept multiple queries and return all results
- **Custom embeddings**: Swap `SentenceTransformer` for another model (preserve `.encode()` interface)
- **Chunking strategies**: Current system uses full endpoints; could split descriptions for finer granularity

### Before Making Changes
- Verify ChromaDB collection state: Use `collection.count()` to check item count
- Test embedding model compatibility: Ensure output shape matches collection embeddings
- Preserve JSON output schema in `semantic_search.py` for downstream consumers
