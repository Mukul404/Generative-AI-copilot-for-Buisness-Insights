import re
import logging
import string
from bs4 import BeautifulSoup
from langchain.docstore.document import Document
from langchain.text_splitter import RecursiveCharacterTextSplitter

def clean_text(text: str) -> str:
    text = BeautifulSoup(text, "html.parser").get_text()
    
    # 2. Remove punctuation
    translator = str.maketrans('', '', string.punctuation)
    text = text.translate(translator)

    text = re.sub(r'\s+', ' ', text).strip()
    
    text = text.lower()
    
    return text

def preprocess_documents(documents, chunk_size=1000, chunk_overlap=200, separator=["\n\n", "\n", " "]):
    cleaned_docs = []
    for doc in documents:
        cleaned_content = clean_text(doc.page_content)
        cleaned_docs.append(Document(page_content=cleaned_content, metadata=doc.metadata))
    
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", " "]
    )
    
    split_docs = text_splitter.split_documents(cleaned_docs)
    
    logging.info(f"Preprocessed {len(documents)} documents into {len(split_docs)} chunks.")
    
    return split_docs

