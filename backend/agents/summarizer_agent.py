"""
Agent 2: Reader/Summarizer Agent
Downloads papers, extracts text, creates embeddings, retrieves relevant sections
"""

import httpx
import pypdf
from io import BytesIO
from typing import List, Dict, Optional
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.prompts import ChatPromptTemplate
from pinecone import Pinecone, ServerlessSpec
import os


class SummarizerAgent:
    def __init__(self):
        self.llm = ChatOpenAI(
            model="gpt-4o-mini",
            temperature=0.2,
            api_key=os.getenv("OPENAI_API_KEY")
        )
        self.embeddings = OpenAIEmbeddings(
            model="text-embedding-3-small",
            api_key=os.getenv("OPENAI_API_KEY")
        )
        
        # Initialize Pinecone
        pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
        index_name = os.getenv("PINECONE_INDEX_NAME", "arxiv-research-assistant")
        
        # Create index if it doesn't exist
        existing_indexes = [idx.name for idx in pc.list_indexes()]
        if index_name not in existing_indexes:
            pc.create_index(
                name=index_name,
                dimension=1536,  # text-embedding-3-small dimension
                metric="cosine",
                spec=ServerlessSpec(
                    cloud="aws",
                    region=os.getenv("PINECONE_ENVIRONMENT", "us-east-1")
                )
            )
        
        self.vector_store = pc.Index(index_name)
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200
        )
        
        self.summarize_prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a research paper summarizer. Given chunks of text from academic papers,
            extract the most relevant information related to the user's query. Be precise and factual."""),
            ("human", "Query: {query}\n\nPaper chunks:\n{chunks}")
        ])
    
    async def download_pdf(self, pdf_url: str) -> Optional[BytesIO]:
        """Download PDF from URL"""
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(pdf_url)
                response.raise_for_status()
                return BytesIO(response.content)
        except Exception as e:
            print(f"Error downloading PDF from {pdf_url}: {e}")
            return None
    
    def extract_text_from_pdf(self, pdf_bytes: BytesIO) -> str:
        """Extract text from PDF"""
        try:
            pdf_reader = pypdf.PdfReader(pdf_bytes)
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
            return text
        except Exception as e:
            print(f"Error extracting text from PDF: {e}")
            return ""
    
    async def process_paper(self, paper: Dict) -> Dict:
        """
        Process a paper: download, extract, chunk, embed, store
        Returns paper with processed chunks
        """
        pdf_url = paper.get("pdf_url")
        if not pdf_url:
            return {"paper": paper, "chunks": [], "text": ""}
        
        # Download PDF
        pdf_bytes = await self.download_pdf(pdf_url)
        if not pdf_bytes:
            return {"paper": paper, "chunks": [], "text": ""}
        
        # Extract text
        text = self.extract_text_from_pdf(pdf_bytes)
        if not text:
            return {"paper": paper, "chunks": [], "text": ""}
        
        # Split into chunks
        chunks = self.text_splitter.split_text(text)
        
        # Create embeddings and store in Pinecone
        paper_id = paper["id"]
        vectors_to_upsert = []
        
        for i, chunk in enumerate(chunks):
            embedding = await self.embeddings.aembed_query(chunk)
            chunk_id = f"{paper_id}_{i}"
            
            vectors_to_upsert.append({
                "id": chunk_id,
                "values": embedding,
                "metadata": {
                    "paper_id": paper_id,
                    "paper_title": paper["title"],
                    "chunk_index": i,
                    "text": chunk[:500]  # Store first 500 chars for retrieval
                }
            })
        
        # Batch upsert to Pinecone
        if vectors_to_upsert:
            # Pinecone upsert in batches of 100
            for i in range(0, len(vectors_to_upsert), 100):
                batch = vectors_to_upsert[i:i+100]
                self.vector_store.upsert(vectors=batch)
        
        return {
            "paper": paper,
            "chunks": chunks,
            "text": text
        }
    
    async def retrieve_relevant_chunks(self, query: str, paper_ids: List[str], top_k: int = 5) -> List[Dict]:
        """Retrieve relevant chunks from vector store"""
        # Generate query embedding
        query_embedding = await self.embeddings.aembed_query(query)
        
        # Query Pinecone
        results = self.vector_store.query(
            vector=query_embedding,
            top_k=top_k * len(paper_ids),  # Get more results to filter
            include_metadata=True
        )
        
        # Filter by paper_ids and get top_k
        relevant_chunks = []
        seen_papers = set()
        
        for match in results.matches:
            paper_id = match.metadata.get("paper_id")
            if paper_id in paper_ids:
                relevant_chunks.append({
                    "text": match.metadata.get("text", ""),
                    "paper_id": paper_id,
                    "paper_title": match.metadata.get("paper_title", ""),
                    "score": match.score
                })
                seen_papers.add(paper_id)
                if len(relevant_chunks) >= top_k:
                    break
        
        return relevant_chunks
    
    async def summarize_chunks(self, query: str, chunks: List[Dict]) -> str:
        """Summarize relevant chunks in context of query"""
        if not chunks:
            return "No relevant information found in the papers."
        
        chunks_text = "\n\n---\n\n".join([
            f"[From: {chunk['paper_title']}]\n{chunk['text']}"
            for chunk in chunks
        ])
        
        chain = self.summarize_prompt | self.llm
        response = await chain.ainvoke({
            "query": query,
            "chunks": chunks_text
        })
        
        return response.content
    
    async def execute(self, papers: List[Dict], query: str) -> Dict:
        """Main execution: process papers and retrieve relevant information"""
        # Process papers (download, extract, embed)
        processed_papers = []
        for paper in papers:
            processed = await self.process_paper(paper)
            processed_papers.append(processed)
        
        # Retrieve relevant chunks
        paper_ids = [p["paper"]["id"] for p in processed_papers]
        relevant_chunks = await self.retrieve_relevant_chunks(query, paper_ids, top_k=5)
        
        # Summarize
        summary = await self.summarize_chunks(query, relevant_chunks)
        
        return {
            "summary": summary,
            "relevant_chunks": relevant_chunks,
            "processed_papers": processed_papers
        }

