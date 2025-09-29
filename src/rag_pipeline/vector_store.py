# In src/rag_pipeline/vector_store.py

import logging
from langchain.docstore.document import Document
from langchain_community.vectorstores import FAISS

# NEW: Import from the updated package
from langchain_huggingface import HuggingFaceEmbeddings

from config import settings

logger = logging.getLogger(__name__)

def get_embedding_model():
    """Initializes and returns the chosen embedding model."""
    
    # NEW: Use the updated HuggingFaceEmbeddings class
    # It's a general-purpose class that works for instructor models too.
    model_name = "hkunlp/instructor-large"
    model_kwargs = {"device": "cpu"} # Use CPU
    encode_kwargs = {"normalize_embeddings": True}

    embeddings = HuggingFaceEmbeddings(
        model_name=model_name,
        model_kwargs=model_kwargs,
        encode_kwargs=encode_kwargs
    )
    
    logger.info("HuggingFace embedding model loaded.")
    return embeddings

def create_vector_store(documents: list[Document], db_path: str = "faiss_index"):
    """
    Creates a FAISS vector store from a list of documents and saves it to disk.
    """
    if not documents:
        logger.warning("No documents provided to create the vector store.")
        return None
        
    logger.info(f"Starting to create vector store from {len(documents)} documents...")
    
    embedding_model = get_embedding_model()
    
    try:
        db = FAISS.from_documents(documents, embedding_model)
        db.save_local(db_path)
        logger.info(f"Vector store created and saved to {db_path}")
        return db
    except Exception as e:
        logger.error(f"Failed to create vector store: {e}", exc_info=True)
        return None