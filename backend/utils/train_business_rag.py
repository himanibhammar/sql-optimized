import os
import pandas as pd
from docx import Document
import re
import chromadb
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import SentenceTransformerEmbeddings

# --- 1. FILE PARSERS ---

def parse_requirements_doc(file_path):
    """Parses a .docx file to extract business problem descriptions."""
    doc = Document(file_path)
    chunks = []
    # This logic can be refined to better match the structure of your documents
    full_text = "\n".join([para.text for para in doc.paragraphs])
    # Simple split by "Problem" or "Request Number"
    problems = re.split(r'Problem \d|Request Number \d|Problem Definition:', full_text)
    for i, problem_text in enumerate(problems):
        if problem_text.strip():
            chunk = f"Business Requirement Context {i}: {problem_text.strip()}"
            chunks.append(chunk)
    return chunks

def parse_excel_data(file_path):
    """Parses an .xlsx file to describe its sheets and columns."""
    xls = pd.ExcelFile(file_path)
    chunks = []
    for sheet_name in xls.sheet_names:
        df = pd.read_excel(xls, sheet_name=sheet_name)
        columns = ", ".join(df.columns)
        chunk = (f"The table or data mapping named '{sheet_name}' contains the following columns: {columns}. "
                 f"This table is used to map business terms to data fields. For example, it might map a device name to a model ID.")
        chunks.append(chunk)
    return chunks

def parse_sql_query(file_path):
    """Parses a .sql file to extract the query and its commented purpose."""
    with open(file_path, 'r') as f:
        content = f.read()
    # Extract comments as the business logic description
    comments = "".join(re.findall(r"/\*(.*?)\*/", content, re.DOTALL))
    query = content.replace(comments, "").strip()
    
    chunk = (f"An example SQL query shows how to solve a business problem. "
             f"The business purpose is: '{comments.strip()}'. "
             f"The SQL pattern to achieve this is: {query}")
    return [chunk]


# --- 2. MAIN PROCESSING SCRIPT ---

def create_knowledge_base(data_directory, chroma_path, collection_name):
    """
    Scans a directory, processes all relevant files, and builds a ChromaDB vector store.
    """
    all_chunks = []
    print(f"Scanning directory: {data_directory}")

    for root, _, files in os.walk(data_directory):
        for file in files:
            file_path = os.path.join(root, file)
            try:
                if file.endswith('.docx'):
                    print(f"Processing Word doc: {file}")
                    all_chunks.extend(parse_requirements_doc(file_path))
                elif file.endswith('.xlsx'):
                    print(f"Processing Excel file: {file}")
                    all_chunks.extend(parse_excel_data(file_path))
                elif file.endswith('.sql'):
                    print(f"Processing SQL file: {file}")
                    all_chunks.extend(parse_sql_query(file_path))
            except Exception as e:
                print(f"Error processing {file_path}: {e}")

    if not all_chunks:
        print("No documents were processed. Exiting.")
        return

    print(f"\nGenerated a total of {len(all_chunks)} knowledge chunks.")
    
    # Initialize embedding model
    print("Loading sentence transformer model for embeddings...")
    embedding_function = SentenceTransformerEmbeddings(model_name="all-MiniLM-L6-v2")
    
    # Initialize ChromaDB and create the collection
    print(f"Initializing ChromaDB at: {chroma_path}")
    # The new recommended way to create a client
    client = chromadb.PersistentClient(path=chroma_path)
    
    # Delete collection if it already exists to ensure a fresh start
    if collection_name in [c.name for c in client.list_collections()]:
        print(f"Collection '{collection_name}' already exists. Deleting it.")
        client.delete_collection(name=collection_name)

    print(f"Creating new collection: '{collection_name}'")
    vector_store = Chroma.from_texts(
        texts=all_chunks,
        embedding=embedding_function,
        persist_directory=chroma_path,
        collection_name=collection_name
    )
    
    print("\nKnowledge base created and stored in ChromaDB successfully!")
    print(f"Total vectors in '{collection_name}': {vector_store._collection.count()}")


if __name__ == '__main__':
    # Configure your paths here
    # This assumes `prism_data` is at the root of your project
    PRISM_DATA_DIR = os.path.join('..', '..', 'prism_data') 
    CHROMA_DB_PATH = os.path.join('..', 'chroma_db')
    COLLECTION_NAME = "samsung_business_logic"

    create_knowledge_base(PRISM_DATA_DIR, CHROMA_DB_PATH, COLLECTION_NAME)

