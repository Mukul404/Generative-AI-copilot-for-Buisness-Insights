# In main.py

import os
import shutil
import streamlit as st
import logging

# Correctly import the master agent and remove the old rag_chain import
from src.utils.logging_config import setup_logging
from src.data_processing.loader import load_pdf, load_word, load_csv, load_web
from src.data_processing.preprocessing import preprocess_documents
from src.rag_pipeline.vector_store import create_vector_store
from src.rag_pipeline.chain import create_master_agent

# --- 1. SETUP LOGGING (DO THIS FIRST) ---
setup_logging()
logger = logging.getLogger(__name__)

# --- CONSTANTS ---
UPLOAD_DIR = "uploaded_files"
DB_PATH = "faiss_index"

# --- 2. DEFINE THE STREAMLIT APP ---

st.set_page_config(page_title="Dexteron Prime - AI Copilot", layout="wide")
st.title("🤖 Generative AI Copilot for Business Insights")
st.write("Upload documents for document search or ask questions about your connected SQL database.")

# --- 3. SIDEBAR FOR UNSTRUCTURED DATA INGESTION ---

with st.sidebar:
    st.header("Build Document Knowledge Base")
    st.info("Process documents here to enable the 'DocumentSearch' tool for the agent.")

    # Option for file uploads
    uploaded_files = st.file_uploader(
        "Upload your documents (PDF, DOCX, CSV)",
        type=["pdf", "docx", "csv"],
        accept_multiple_files=True
    )

    # Option for web URLs
    urls_input = st.text_area("Or add web page URLs (one per line)")

    if st.button("Process Documents"):
        if not uploaded_files and not urls_input:
            st.warning("Please upload files or provide URLs to process.")
        else:
            with st.spinner("Processing documents... This may take a moment."):
                all_docs = []
                
                # Load from uploaded files
                if uploaded_files:
                    if not os.path.exists(UPLOAD_DIR):
                        os.makedirs(UPLOAD_DIR)

                    for file in uploaded_files:
                        file_path = os.path.join(UPLOAD_DIR, file.name)
                        with open(file_path, "wb") as f:
                            f.write(file.getbuffer())
                        
                        if file.name.endswith(".pdf"):
                            docs = load_pdf(file_path)
                        elif file.name.endswith(".docx"):
                            docs = load_word(file_path)
                        elif file.name.endswith(".csv"):
                            docs = load_csv(file_path)
                        else:
                            continue
                        all_docs.extend(docs)
                    shutil.rmtree(UPLOAD_DIR)

                # Load from URLs
                if urls_input:
                    urls = [url.strip() for url in urls_input.split('\n') if url.strip()]
                    url_docs = load_web(urls)
                    all_docs.extend(url_docs)

                # Preprocess and create vector store
                if all_docs:
                    processed_chunks = preprocess_documents(all_docs)
                    create_vector_store(processed_chunks, DB_PATH)
                    st.success("Document knowledge base built successfully!")
                    st.session_state.is_ready = True
                else:
                    st.error("No valid documents found to process.")

# --- 4. CACHE AND LOAD THE MASTER AGENT ---

@st.cache_resource
def load_agent():
    """Load the master agent once and cache it for reuse."""
    logger.info("Loading master agent.")
    return create_master_agent()

# Load the agent that can use both SQL and Vector Store tools
agent = load_agent()

# --- 5. MAIN CHAT INTERFACE ---

st.header("Ask a Question")

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# React to user input
if prompt := st.chat_input("e.g., 'What were the Q2 sales?' or 'Summarize the annual report.'"):
    # Add user message to history
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Check if the agent is ready
    if agent:
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                # Agents expect a dictionary input with the key "input"
                response = agent.invoke({"input": prompt})
                
                # The agent's final answer is in the "output" key
                answer = response.get('output', 'Sorry, I encountered an issue.')
                
                st.markdown(answer)
                st.session_state.messages.append({"role": "assistant", "content": answer})
    else:
        st.warning("The agent is not available. Please check the application setup.")