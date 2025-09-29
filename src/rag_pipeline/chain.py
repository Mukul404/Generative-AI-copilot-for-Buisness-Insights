import logging
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
from langchain_ollama import ChatOllama
from langchain_community.agent_toolkits import create_sql_agent
from langchain.tools import Tool
from langchain.chains.retrieval_qa.base import RetrievalQA
# REMOVED: from langchain_core.agents import AgentType - This doesn't exist
from langchain import hub
from langchain.agents import AgentExecutor, create_react_agent

from .retriever import get_retriever
from config import settings
from ..structured_data.sql_connector import get_db_connection

logger = logging.getLogger(__name__)

# --- RAG PROMPT TEMPLATE ---
RAG_PROMPT_TEMPLATE = """
CONTEXT:
{context}

QUESTION:
{question}

Please act as a helpful business insights assistant. Use the context provided above to answer the question. If you don't know the answer based on the context, just say that YOU DON'T KNOW. Do not make up an answer.
"""

def get_tools():
    """Creates and returns a list of tools for the agent."""
    
    # 1. Create the Vector Store Tool
    llm = ChatOllama(model="llama3", temperature=0)  # Fixed: model_name -> model
    retriever = get_retriever()
    
    retrieval_qa_chain = RetrievalQA.from_chain_type(
        llm=llm,
        retriever=retriever,
        chain_type="stuff"
    )
    
    vector_tool = Tool(
        name="DocumentSearch",
        func=retrieval_qa_chain.invoke,
        description="Use this tool to search and answer questions about unstructured documents like business reports, financial summaries, and analysis PDFs."
    )
    
    # 2. Create the SQL Tool
    db = get_db_connection()
    
    # FIXED: Use string instead of AgentType enum
    sql_agent_executor = create_sql_agent(
        llm=llm, 
        db=db, 
        agent_type="zero-shot-react-description",  # Changed from AgentType.ZERO_SHOT_REACT_DESCRIPTION
        verbose=True,
        handle_parsing_errors=True  # Added for better error handling
    )
    
    sql_tool = Tool(
        name="SQLDatabaseSearch",
        func=sql_agent_executor.invoke,
        description="Use this tool to answer questions about structured data like sales figures, user metrics, inventory, and anything in the SQL database."
    )
    
    return [vector_tool, sql_tool]


def create_master_agent():
    """
    Creates and returns the main agent that can use multiple tools.
    """
    logger.info("Creating the master agent...")

    llm = ChatOllama(
        model="llama3",  # Fixed: model_name -> model
        temperature=0,
        base_url="http://localhost:11434"  # Added base_url for Ollama
    )
    
    tools = get_tools()
    
    prompt = hub.pull("hwchase17/react")
    agent = create_react_agent(llm=llm, tools=tools, prompt=prompt)
    agent_executor = AgentExecutor(
        agent=agent, 
        tools=tools, 
        verbose=True,
        handle_parsing_errors=True,  # Added for better error handling
        max_iterations=5,  # Added to prevent infinite loops
        max_execution_time=60  # Added timeout
    )
    
    logger.info("Master agent created successfully.")
    return agent_executor


def create_rag_chain():
    """
    Creates and returns the main RAG chain for the application.
    """
    logger.info("Creating the RAG chain...")
    
    # 1. Initialize the LLM with correct parameters for Ollama
    llm = ChatOllama(
        model="llama3",  # Fixed: model_name -> model
        temperature=0.2,  # Lower temperature for more factual answers
        base_url="http://localhost:11434"  # Ollama's default URL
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


# Alternative agent types you can use (for reference):
# "zero-shot-react-description" - Default ReAct agent
# "openai-functions" - For OpenAI function calling
# "openai-tools" - For OpenAI tools
# "structured-chat-zero-shot-react-description" - For structured outputs