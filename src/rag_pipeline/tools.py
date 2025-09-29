# In src/rag_pipeline/tools.py

from langchain.tools import Tool
from langchain.chains.retrieval_qa.base import RetrievalQA
from langchain_community.chat_models import ChatOllama
# Corrected imports:
from langchain_community.agent_toolkits import create_sql_agent
from langchain.agents import AgentType

from .retriever import get_retriever
from ..structured_data.sql_connector import get_db_connection

def get_tools():
    """Creates and returns a list of tools for the agent, using Llama 3."""
    
    llm = ChatOllama(model="llama3", temperature=0)
    
    # 1. Create the Vector Store Tool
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
    sql_agent_executor = create_sql_agent(
        llm=llm, 
        db=db, 
        agent_type=AgentType.ZERO_SHOT_REACT_DESCRIPTION, 
        verbose=True
    )
    sql_tool = Tool(
        name="SQLDatabaseSearch",
        func=sql_agent_executor.invoke,
        description="Use this tool to answer questions about structured data like sales figures, user metrics, inventory, and anything in the SQL database."
    )
    
    return [vector_tool, sql_tool]