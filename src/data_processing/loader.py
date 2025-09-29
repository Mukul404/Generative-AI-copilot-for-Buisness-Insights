from langchain_community.document_loaders import PyPDFLoader, UnstructuredWordDocumentLoader, CSVLoader, DirectoryLoader, WebBaseLoader

def load_pdf(file_path):
    loader = PyPDFLoader(file_path)
    documents = loader.load()
    return documents    

def load_word(file_path):
    loader = UnstructuredWordDocumentLoader(file_path)
    documents = loader.load()
    return documents

def load_csv(file_path):
    loader = CSVLoader(file_path)
    documents = loader
    return documents

def load_directory(directory_path):
    loader = DirectoryLoader(directory_path)
    documents = loader.load

def load_web(url):
    loader = WebBaseLoader(url)
    documents = loader.load()
    return documents
