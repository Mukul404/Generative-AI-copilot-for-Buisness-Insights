import logging
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
from langchain_ollama import ChatOllama

from .retriever import get_retriever
from config import settings

logger = logging.getLogger(__name__)

# --- RAG PROMPT TEMPLATE ---
RAG_PROMPT_TEMPLATE = """
CONTEXT:
{context}

QUESTION:
{question}

Please act as a helpful business insights assistant. Use the context provided above to answer the question. If you don't know the answer based on the context, just say that YOU DON'T KNOW. Do not make up an answer.
"""

def create_rag_chain():
    """
    Creates and returns the main RAG chain for the application.
    """
    logger.info("Creating the RAG chain...")
    
    # 1. Initialize the LLM with correct parameters for Ollama
    llm = ChatOllama(
        model="llama3",  # Changed from model_name to model
        temperature=0.2,
        base_url="http://localhost:11434"  # Lower temperature for more factual answers
        # Remove api_key - Ollama doesn't need it
    )
    
    # 2. Get the retriever
    retriever = get_retriever()
    if not retriever:
        raise ValueError("Retriever could not be initialized. Check previous logs.")
    
    # 3. Create the prompt template
    prompt = ChatPromptTemplate.from_template(RAG_PROMPT_TEMPLATE)
    
    # 4. Create the RAG chain using LCEL
    rag_chain = (
        {"context": retriever, "question": RunnablePassthrough()}
        | prompt
        | llm
        | StrOutputParser()
    )
    
    logger.info("RAG chain created successfully.")
    return rag_chain