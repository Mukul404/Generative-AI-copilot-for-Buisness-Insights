# In main.py

import os
import shutil
import streamlit as st
import logging

from src.utils.logging_config import setup_logging
from src.data_processing.loader import load_pdf, load_word, load_csv, load_directory, load_web
from src.data_processing.preprocessing import preprocess_documents
from src.rag_pipeline.vector_store import create_vector_store
from src.rag_pipeline.chain import create_rag_chain

# --- 1. SETUP LOGGING (DO THIS FIRST) ---
setup_logging()
logger = logging.getLogger(__name__)

# --- CONSTANTS ---
UPLOAD_DIR = "uploaded_files"
DB_PATH = "faiss_index"

# --- 2. DEFINE THE STREAMLIT APP ---

st.set_page_config(page_title="Dexteron Prime - AI Copilot", layout="wide")
st.title("🤖 Generative AI Copilot for Business Insights")
st.write("Upload documents, add web links, and ask questions about your knowledge base.")

# --- 3. SIDEBAR FOR DATA INGESTION ---

with st.sidebar:
    st.header("Build Knowledge Base")

    # Option for file uploads
    uploaded_files = st.file_uploader(
        "Upload your documents (PDF, DOCX, CSV)",
        type=["pdf", "docx", "csv"],
        accept_multiple_files=True
    )

    # Option for web URLs
    urls_input = st.text_area("Or add web page URLs (one per line)")

# In main.py (inside the 'with st.sidebar:' block)

# ... (previous sidebar code) ...

if st.button("Process Data"):
    if not uploaded_files and not urls_input:
        st.warning("Please upload files or provide URLs to process.")
    else:
        with st.spinner("Processing data... This may take a moment."):
            # Import the new specific loader functions
            from src.data_processing.loader import load_pdf, load_word, load_csv, load_web
            
            all_docs = []
            
            # --- Load from uploaded files ---
            if uploaded_files:
                # Create a temporary directory to store files
                if not os.path.exists(UPLOAD_DIR):
                    os.makedirs(UPLOAD_DIR)

                for file in uploaded_files:
                    file_path = os.path.join(UPLOAD_DIR, file.name)
                    with open(file_path, "wb") as f:
                        f.write(file.getbuffer())
                    
                    # Call the appropriate loader based on file extension
                    if file.name.endswith(".pdf"):
                        docs = load_pdf(file_path)
                    elif file.name.endswith(".docx"):
                        docs = load_word(file_path)
                    elif file.name.endswith(".csv"):
                        docs = load_csv(file_path)
                    else:
                        continue # Skip unsupported file types
                    
                    all_docs.extend(docs)

                logger.info(f"Loaded {len(all_docs)} documents from files.")
                # Clean up the temporary directory after processing
                shutil.rmtree(UPLOAD_DIR)

            # --- Load from URLs ---
            if urls_input:
                urls = [url.strip() for url in urls_input.split('\n') if url.strip()]
                url_docs = load_web(urls) # Use the renamed function
                all_docs.extend(url_docs)
                logger.info(f"Loaded {len(url_docs)} documents from URLs.")

            # --- Preprocess and create vector store (this part remains the same) ---
            if all_docs:
                processed_chunks = preprocess_documents(all_docs)
                create_vector_store(processed_chunks, DB_PATH)
                st.success("Knowledge base built successfully!")
                st.session_state.is_ready = True
            else:
                st.error("No valid data found to process.")
# --- 4. CACHE THE RAG CHAIN ---

@st.cache_resource
def load_rag_chain():
    """Load the RAG chain once and cache it for reuse."""
    if os.path.exists(DB_PATH):
        logger.info("Loading cached RAG chain.")
        return create_rag_chain()
    return None

rag_chain = load_rag_chain()

# --- 5. MAIN CHAT INTERFACE ---

st.header("Ask a Question")

# Initialize chat history in session state
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat messages from history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# React to user input
if prompt := st.chat_input("What is your question?"):
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": prompt})
    # Display user message in chat message container
    with st.chat_message("user"):
        st.markdown(prompt)

    # Check if the RAG chain is ready
    if rag_chain:
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                response = rag_chain.invoke(prompt)
                st.markdown(response)
                st.session_state.messages.append({"role": "assistant", "content": response})
    else:
        st.warning("Please build the knowledge base in the sidebar before asking questions.")