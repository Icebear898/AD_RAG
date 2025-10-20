import os
import weaviate
import weaviate.classes as wvc
import weaviate.classes.config as wc
from weaviate.classes.init import Auth
from weaviate.classes.config import Configure

from app.core.config import settings

weaviate_client = None

def init_weaviate():
    """Initialize Weaviate client and create collections"""
    global weaviate_client
    
    if not settings.weaviate_url or not settings.weaviate_api_key or settings.weaviate_url == "https://your-cluster-url.weaviate.network" or settings.weaviate_api_key == "your-weaviate-api-key-here":
        print("⚠️  Warning: WEAVIATE_URL and WEAVIATE_API_KEY not configured properly.")
        weaviate_client = None
        return
    
    try:
        # Prepare headers with Gemini API key for generative AI integration
        headers = {}
        if settings.gemini_api_key and settings.gemini_api_key != "your-gemini-api-key-here":
            headers["X-Google-Studio-Api-Key"] = settings.gemini_api_key
        
        # Use the correct connection method from your reference code
        weaviate_client = weaviate.connect_to_weaviate_cloud(
            cluster_url=settings.weaviate_url,
            auth_credentials=Auth.api_key(settings.weaviate_api_key),
            headers=headers if headers else None
        )
        
        print(f"Weaviate connected: {weaviate_client.is_ready()}")
        create_collections()
    except Exception as e:
        print(f"⚠️  Warning: Failed to connect to Weaviate: {e}")
        print("Running in mock mode without vector database.")
        weaviate_client = None

def create_collections():
    """Create Weaviate collections if they don't exist"""
    global weaviate_client
    
    collection_name = "MULTIMODAL_RAG_V2"
    
    # Check if collection already exists
    if weaviate_client.collections.exists(collection_name):
        print(f"Using existing collection '{collection_name}'")
        return weaviate_client.collections.get(collection_name)
    
    print(f"Creating new collection '{collection_name}'...")
    collection = weaviate_client.collections.create(
        name=collection_name,
        properties=[
            wc.Property(name="document_id", data_type=wc.DataType.TEXT),
            wc.Property(name="page_number", data_type=wc.DataType.INT),
            wc.Property(name="content_type", data_type=wc.DataType.TEXT),
            wc.Property(name="extracted_text", data_type=wc.DataType.TEXT),
            wc.Property(name="metadata", data_type=wc.DataType.TEXT),
            wc.Property(name="upload_timestamp", data_type=wc.DataType.DATE),
        ],
        vectorizer_config=wc.Configure.Vectorizer.text2vec_weaviate(),
        vector_index_config=wc.Configure.VectorIndex.hnsw()
    )
    print(f"Collection '{collection_name}' created successfully")
    return collection

def get_collection():
    """Get the main collection"""
    global weaviate_client
    if not weaviate_client:
        init_weaviate()
        if not weaviate_client:
            raise RuntimeError("Weaviate client not initialized - check your configuration")
    return weaviate_client.collections.get("MULTIMODAL_RAG_V2")
