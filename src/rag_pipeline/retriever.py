import logging
from langchain_community.vectorstores import FAISS
from .vector_store import get_embedding_model 

logger = logging.getLogger(__name__)

def get_retriever(db_path: str = "faiss_index"):
    """
    Creates and returns a retriever from a loaded FAISS vector store.

    Args:
        db_path (str): The path to the saved FAISS index.

    Returns:
        A configured LangChain retriever object.
    """
    logger.info(f"Loading vector store from {db_path} to create retriever...")
    
    try:
        # To load a FAISS index, you need the same embedding function it was created with
        embedding_model = get_embedding_model()
        
        db = FAISS.load_local(
            folder_path=db_path, 
            embeddings=embedding_model,
            allow_dangerous_deserialization=True # Add this for FAISS v2
        )
        
        # Convert the vector store into a retriever
        retriever = db.as_retriever(
            search_type="similarity", # "mmr" is another good option
            search_kwargs={'k': 4}     # Retrieve the top 4 most relevant chunks
        )
        
        logger.info("Retriever created successfully.")
        return retriever
        
    except Exception as e:
        logger.error(f"Failed to create retriever from {db_path}: {e}", exc_info=True)
        return None