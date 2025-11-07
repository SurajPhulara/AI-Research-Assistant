"""
Agent 3: Citation Agent
Tracks sources, formats citations, ensures grounded answers
"""

from typing import List, Dict
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
import os


class CitationAgent:
    def __init__(self):
        self.llm = ChatOpenAI(
            model="gpt-4o-mini",
            temperature=0.1,
            api_key=os.getenv("OPENAI_API_KEY")
        )
        self.citation_prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a citation formatter. Given a summary and the source papers,
            ensure every claim in the summary is properly attributed to its source paper.
            Format citations as [Paper Title et al., Year] style.
            Return the answer with inline citations."""),
            ("human", "Summary: {summary}\n\nPapers: {papers}")
        ])
    
    def format_citation(self, paper: Dict) -> str:
        """Format a single paper citation"""
        authors = paper.get("authors", [])
        year = paper.get("published", "").split("-")[0] if paper.get("published") else "N/A"
        title = paper.get("title", "Unknown")
        
        if authors:
            if len(authors) == 1:
                author_str = authors[0]
            elif len(authors) == 2:
                author_str = f"{authors[0]} and {authors[1]}"
            else:
                author_str = f"{authors[0]} et al."
        else:
            author_str = "Unknown"
        
        return f"{author_str} ({year})"
    
    async def add_citations(self, summary: str, relevant_chunks: List[Dict], papers: List[Dict]) -> str:
        """
        Add proper citations to the summary based on source chunks
        """
        # Create paper lookup
        paper_lookup = {p["id"]: p for p in papers}
        
        # Map chunks to papers
        chunk_sources = {}
        for chunk in relevant_chunks:
            paper_id = chunk.get("paper_id")
            if paper_id in paper_lookup:
                paper = paper_lookup[paper_id]
                citation = self.format_citation(paper)
                chunk_sources[chunk.get("text", "")] = citation
        
        # Use LLM to intelligently add citations
        papers_info = "\n".join([
            f"- {p['title']} by {', '.join(p.get('authors', []))} ({p.get('published', 'N/A')})"
            for p in papers
        ])
        
        chain = self.citation_prompt | self.llm
        response = await chain.ainvoke({
            "summary": summary,
            "papers": papers_info
        })
        
        return response.content
    
    def create_citation_list(self, papers: List[Dict]) -> List[Dict]:
        """Create formatted citation list for frontend"""
        citations = []
        for paper in papers:
            citations.append({
                "paper_id": paper["id"],
                "title": paper["title"],
                "authors": paper.get("authors", []),
                "url": paper.get("url", ""),
                "excerpt": paper.get("summary", "")[:200] + "..."
            })
        return citations
    
    async def execute(self, summary: str, relevant_chunks: List[Dict], papers: List[Dict]) -> Dict:
        """Main execution: add citations and create citation list"""
        cited_answer = await self.add_citations(summary, relevant_chunks, papers)
        citations = self.create_citation_list(papers)
        
        return {
            "answer": cited_answer,
            "citations": citations
        }

