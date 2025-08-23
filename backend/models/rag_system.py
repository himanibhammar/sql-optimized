import chromadb
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import SentenceTransformerEmbeddings
import os

class RAGSystem:
    def __init__(self, chroma_path, collection_name):
        """
        Initializes the RAG system by loading the vector store.
        """
        print("Initializing RAG System...")
        if not os.path.exists(chroma_path):
            raise FileNotFoundError(f"ChromaDB path does not exist: {chroma_path}. Please run the training script first.")
        
        # Initialize the embedding function, must be the same as used for training
        self.embedding_function = SentenceTransformerEmbeddings(model_name="all-MiniLM-L6-v2")
        
        # Initialize the Chroma client
        client = chromadb.PersistentClient(path=chroma_path)
        
        # Load the existing vector store
        self.vector_store = Chroma(
            client=client,
            collection_name=collection_name,
            embedding_function=self.embedding_function,
        )
        print("RAG System initialized successfully.")

    def retrieve_context(self, user_query: str, n_results: int = 3) -> list[str]:
        """
        Retrieves the most relevant context for a user query from the vector store.
        
        Args:
            user_query (str): The natural language query from the user.
            n_results (int): The number of relevant documents to retrieve.

        Returns:
            list[str]: A list of the most relevant text chunks.
        """
        print(f"Retrieving context for query: '{user_query}'")
        results = self.vector_store.similarity_search(user_query, k=n_results)
        
        # Return the page_content of each document
        retrieved_chunks = [doc.page_content for doc in results]
        
        if not retrieved_chunks:
            print("No relevant context found.")
            return []
            
        print(f"Found {len(retrieved_chunks)} relevant chunks.")
        return retrieved_chunks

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

