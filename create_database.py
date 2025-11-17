import json
import chromadb
from sentence_transformers import SentenceTransformer

print("Loading the 'brain' (this may take a moment)...")
model = SentenceTransformer('all-MiniLM-L6-v2')

print("Setting up the vector database...")
client = chromadb.PersistentClient(path="api_db")
collection = client.get_or_create_collection(name="twitter_api_docs")

# These lists will hold our data
all_chunks_text = []
all_metadata = []
all_chunk_ids = []
chunk_id_counter = 0

def process_item(item, source_name=""):
    """
    Recursive function to process items.
    'source_name' is the name of the parent folder.
    """
    global chunk_id_counter

    # Check if this item is a "folder" (it has more items inside)
    if 'item' in item and item['item']:
        # This is a folder. Its name becomes the 'source_name' for its children.
        current_source_name = item.get('name', 'unknown')
        for sub_item in item['item']:
            process_item(sub_item, source_name=current_source_name)

    # Check if this item is an "endpoint" (it has a 'request' key)
    elif 'request' in item:
        request = item['request']

        name = item.get('name', '')
        description = request.get('description', '')

        path = ""
        if 'url' in request and request['url'] and 'raw' in request['url']:
            path = request['url']['raw']

        method = request.get('method', '')

        # Build the text chunk
        chunk_text = f"Name: {name}\nMethod: {method}\nPath: {path}\nDescription: {description}"
        char_count = len(chunk_text)

        # Add the text to our list
        all_chunks_text.append(chunk_text)

        # Add the metadata to our list
        all_metadata.append({
            "source": source_name,  # e.g., "Tweet Lookup"
            "char_count": char_count
        })

        # Add the ID
        all_chunk_ids.append(str(chunk_id_counter))
        chunk_id_counter += 1

# --- Main Script Starts Here ---

print("Loading and parsing the Twitter API JSON file...")
with open('Twitter API v2.postman_collection.json', 'r', encoding='utf-8') as f:
    api_data = json.load(f)

# Start the recursive parsing
process_item(api_data, source_name="Twitter API")

print(f"Found and processed {len(all_chunks_text)} API endpoints.")

print("Converting text chunks into vector embeddings...")
chunk_embeddings = model.encode(all_chunks_text)

print("Adding all data (chunks, metadata, IDs) to the vector database...")
collection.add(
    embeddings=chunk_embeddings.tolist(),
    documents=all_chunks_text,
    metadatas=all_metadata, # <-- Here we add the new metadata
    ids=all_chunk_ids
)

print("\nAll done! Your new, smarter database is ready.")