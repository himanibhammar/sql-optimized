#!/usr/bin/env python3
"""
RAG System Initialization Script

This script initializes the RAG (Retrieval Augmented Generation) system by:
1. Creating a ChromaDB vector store
2. Populating it with business context documents
3. Setting up the collection for query generation

Run this script before starting the main application to ensure RAG is properly initialized.
"""

import os
import sys
import json
from pathlib import Path

# Add the backend directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from models.rag_system import RAGSystem
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import SentenceTransformerEmbeddings
from langchain.schema import Document
import chromadb

def initialize_business_context():
    """Initialize the RAG system with business context documents."""
    
    # Define the ChromaDB path
    chroma_db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'chroma_db')
    collection_name = "samsung_business_logic"
    
    print("🧠 Initializing RAG System...")
    print(f"📁 ChromaDB Path: {chroma_db_path}")
    print(f"📚 Collection: {collection_name}")
    
    # Create the directory if it doesn't exist
    os.makedirs(chroma_db_path, exist_ok=True)
    
    # Initialize the embedding function
    print("🔧 Loading embedding model...")
    embedding_function = SentenceTransformerEmbeddings(model_name="all-MiniLM-L6-v2")
    
    # Initialize ChromaDB client
    print("🗄️ Initializing ChromaDB...")
    client = chromadb.PersistentClient(path=chroma_db_path)
    
    # Create or get the collection
    try:
        collection = client.get_collection(collection_name)
        print(f"✅ Found existing collection: {collection_name}")
    except:
        collection = client.create_collection(collection_name)
        print(f"✅ Created new collection: {collection_name}")
    
    # Business context documents
    business_documents = [
        {
            "content": """
            Samsung Business Context - Device Analytics:
            
            Samsung operates in the mobile device market with various product lines including Galaxy S series, 
            Galaxy Note series, and Galaxy A series. The company tracks device performance, user behavior, 
            and conversion metrics across different markets.
            
            Key metrics include:
            - Device conversion rates from competitors
            - User engagement patterns
            - Market penetration in different regions
            - Product performance comparisons
            
            Common queries involve analyzing device data, user behavior logs, and market performance metrics.
            """,
            "metadata": {"type": "business_context", "domain": "device_analytics"}
        },
        {
            "content": """
            Intelligent SQL Approach Selection for Samsung Data:
            
            Common table structures include:
            - sa_log_behavior_399: User behavior logs
            - query_1_model: Device model data
            - dvc_modl_id: Device model identifiers
            
            Approach Selection Guidelines:
            
            SIMPLE SELECT: Use for basic data retrieval, single table queries, simple filtering
            - "Show me all users" → Simple SELECT
            - "List products with price > 100" → Simple SELECT with WHERE
            
            CTEs: Use for complex multi-step analysis, when you need intermediate results
            - "Show conversion rates by device model with market comparison" → CTE approach
            - "Calculate running totals and percentages" → CTE approach
            
            SUBQUERIES: Use for complex filtering, when you need to filter based on aggregated data
            - "Find users who made more purchases than average" → Subquery approach
            - "Show products that are top sellers in their category" → Subquery approach
            
            WINDOW FUNCTIONS: Use for analytical queries, ranking, running calculations
            - "Rank products by sales within each category" → Window function approach
            - "Calculate month-over-month growth" → Window function approach
            
            JOINS: Use for combining data from multiple tables
            - "Show user details with their order history" → JOIN approach
            - "Compare device performance across regions" → JOIN approach
            
            AGGREGATIONS: Use for summary statistics and grouped analysis
            - "Total sales by month" → Aggregation approach
            - "Average user engagement by device type" → Aggregation approach
            
            Performance Considerations:
            - Choose the approach that best fits the query complexity
            - Consider data volume and indexing
            - Balance readability with performance
            - Use appropriate data types and consider indexing for performance
            """,
            "metadata": {"type": "query_patterns", "domain": "sql_guidance"}
        },
        {
            "content": """
            Database Schema Guidelines:
            
            When generating SQL queries, consider:
            - Primary keys are typically 'id' or 'device_id'
            - Foreign keys follow pattern 'table_id'
            - Date columns are usually 'created_at', 'updated_at', or 'date'
            - Status columns use values like 'active', 'inactive', 'pending'
            
            Common column patterns:
            - user_id, customer_id, device_id for identifiers
            - name, title, description for text fields
            - amount, price, value for numeric fields
            - created_at, updated_at for timestamps
            
            Always use appropriate data types and consider indexing for performance.
            """,
            "metadata": {"type": "schema_guidance", "domain": "database_design"}
        }
    ]
    
    # Convert to Document objects
    documents = []
    for doc in business_documents:
        documents.append(Document(
            page_content=doc["content"],
            metadata=doc["metadata"]
        ))
    
    # Add documents to the collection
    print("📝 Adding business context documents...")
    try:
        # Clear existing documents
        try:
            collection.delete(where={"type": {"$exists": True}})
            print("🗑️ Cleared existing documents")
        except:
            pass
        
        # Add new documents
        for i, doc in enumerate(documents):
            collection.add(
                documents=[doc.page_content],
                metadatas=[doc.metadata],
                ids=[f"doc_{i}"]
            )
        
        print(f"✅ Added {len(documents)} business context documents")
        
    except Exception as e:
        print(f"❌ Error adding documents: {e}")
        return False
    
    # Test the RAG system
    print("🧪 Testing RAG system...")
    try:
        rag_system = RAGSystem(chroma_path=chroma_db_path, collection_name=collection_name)
        
        # Test query
        test_query = "how to analyze device conversion rates"
        context = rag_system.retrieve_context(test_query, n_results=2)
        
        if context:
            print(f"✅ RAG system working! Retrieved {len(context)} context chunks")
            print(f"📄 Sample context: {context[0][:100]}...")
        else:
            print("⚠️ RAG system initialized but no context retrieved")
            
    except Exception as e:
        print(f"❌ Error testing RAG system: {e}")
        return False
    
    print("🎉 RAG system initialization complete!")
    return True

if __name__ == "__main__":
    print("🚀 Starting RAG System Initialization...")
    success = initialize_business_context()
    
    if success:
        print("\n✅ RAG system is ready!")
        print("You can now start the main application with: python backend/app.py")
    else:
        print("\n❌ RAG system initialization failed!")
        print("Please check the error messages above and try again.")
        sys.exit(1)
