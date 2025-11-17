import argparse
import json
import chromadb
from sentence_transformers import SentenceTransformer

# --- 1. SETUP & PRINT STATUS ---
print("Loading model: all-MiniLM-L6-v2")
model = SentenceTransformer('all-MiniLM-L6-v2')
print("Model loaded.")

client = chromadb.PersistentClient(path="api_db")
collection = client.get_collection(name="twitter_api_docs")
total_items = collection.count()
print(f"Index loaded. Total items: {total_items}")

# --- 2. PARSE ARGUMENTS ---
parser = argparse.ArgumentParser(description="Search the Twitter API docs.")
parser.add_argument('--query', type=str, required=True, help='Your search query')
args = parser.parse_args()

# --- 3. EMBED THE QUERY ---
query_embedding = model.encode([args.query])[0].tolist() 

# --- 4. SEARCH THE INDEX ---
# We ask Chroma to 'include' the metadata and distances
results = collection.query(
    query_embeddings=[query_embedding],
    n_results=5, 
    include=["documents", "distances", "metadatas"] # "ids" is not needed here
)

# --- 5. FORMAT AND PRINT OUTPUT ---
results_list_formatted = []

# Get the lists of data from the Chroma 'results' object
result_documents = results['documents'][0]
result_distances = results['distances'][0]
result_metadatas = results['metadatas'][0]
result_ids = results['ids'][0] # Chroma returns IDs even if not in 'include'

for i in range(len(result_documents)):
    
    # Safety check for 'None' metadata
    metadata = result_metadatas[i] if result_metadatas[i] is not None else {}

    results_list_formatted.append({
        "rank": i + 1,
        "source": metadata.get('source', 'unknown'),
        "chunk_id": result_ids[i],
        "similarity_score": result_distances[i],
        "char_count": metadata.get('char_count', 0),
        "text": result_documents[i]
    })

# This is our final, top-level JSON object
output_json = {
    "status": "success",
    "query": args.query,
    "results_count": len(results_list_formatted),
    "results": results_list_formatted
}

# Convert the Python dictionary to a JSON string and print it
output_json_string = json.dumps(output_json, indent=2)
print(output_json_string)

# (Optional) Save to a file
with open("output.json", "w", encoding="utf-8") as f:
    f.write(output_json_string)