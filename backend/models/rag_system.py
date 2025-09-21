import chromadb
from langchain_community.vectorstores import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
import os
from typing import List, Dict, Any, Optional
from .data_dictionary import DataDictionaryService

class RAGSystem:
    def __init__(self, chroma_path, collection_name, db_uri: Optional[str] = None):
        """
        Initializes the RAG system by loading the vector store and optionally integrating with data dictionary.
        
        Args:
            chroma_path: Path to ChromaDB storage
            collection_name: Name of the collection to use
            db_uri: Optional database URI for data dictionary integration
        """
        print("Initializing RAG System...")
        if not os.path.exists(chroma_path):
            raise FileNotFoundError(f"ChromaDB path does not exist: {chroma_path}. Please run the training script first.")
        
        # Initialize the embedding function, must be the same as used for training
        self.embedding_function = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        
        # Initialize the Chroma client
        client = chromadb.PersistentClient(path=chroma_path)
        
        # Load the existing vector store
        self.vector_store = Chroma(
            client=client,
            collection_name=collection_name,
            embedding_function=self.embedding_function,
        )
        
        # Initialize data dictionary service if db_uri is provided
        self.data_dictionary = None
        if db_uri:
            try:
                self.data_dictionary = DataDictionaryService(db_uri)
                print("Data Dictionary Service initialized successfully.")
            except Exception as e:
                print(f"Warning: Could not initialize Data Dictionary Service: {e}")
                self.data_dictionary = None
        
        print("RAG System initialized successfully.")

    def retrieve_context(self, user_query: str, n_results: int = 3) -> list[str]:
        """
        Retrieves the most relevant context for a user query from the vector store and data dictionary.
        
        Args:
            user_query (str): The natural language query from the user.
            n_results (int): The number of relevant documents to retrieve.

        Returns:
            list[str]: A list of the most relevant text chunks including schema context.
        """
        print(f"Retrieving context for query: '{user_query}'")
        
        context_chunks = []
        
        try:
            # 1. Retrieve from vector store (business context)
            if self.vector_store is not None:
                results = self.vector_store.similarity_search(user_query, k=n_results)
                retrieved_chunks = [doc.page_content for doc in results]
                context_chunks.extend(retrieved_chunks)
                print(f"Found {len(retrieved_chunks)} business context chunks.")
            
            # 2. Retrieve from data dictionary (schema context)
            if self.data_dictionary is not None:
                try:
                    schema_context = self.data_dictionary.get_context_for_query(user_query)
                    if schema_context and schema_context.strip():
                        context_chunks.append(f"--- DATABASE SCHEMA CONTEXT ---\n{schema_context}")
                        print("Added schema context from data dictionary.")
                except Exception as e:
                    print(f"Warning: Could not retrieve schema context: {e}")
            
            if not context_chunks:
                print("No relevant context found.")
                return []
                
            print(f"Total context chunks: {len(context_chunks)}")
            return context_chunks
            
        except Exception as e:
            print(f"Error retrieving context: {e}")
            return []

# Example of how to use this class in your app.py
if __name__ == '__main__':
    CHROMA_DB_PATH = os.path.join('..', 'chroma_db')
    COLLECTION_NAME = "samsung_business_logic"
    
    # 1. Initialize the system
    rag_model = RAGSystem(chroma_path=CHROMA_DB_PATH, collection_name=COLLECTION_NAME)
    
    # 2. Define a user query
    test_query = "how many devices from competitors were converted to the new S24 series in India"
    
    # 3. Retrieve context
    context = rag_model.retrieve_context(test_query)
    
    # 4. Display the retrieved context
    print("\n--- Retrieved Context for LLM ---")
    for i, chunk in enumerate(context):
        print(f"Chunk {i+1}:\n{chunk}\n")

