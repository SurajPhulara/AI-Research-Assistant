"""
Agent 1: Search Agent
Generates search terms and queries arXiv API
"""

import arxiv
from typing import List, Dict
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
import os


class SearchAgent:
    def __init__(self):
        self.llm = ChatOpenAI(
            model="gpt-4o-mini",
            temperature=0.3,
            api_key=os.getenv("OPENAI_API_KEY")
        )
        self.search_prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a research assistant that generates effective arXiv search queries.
            Given a user's research question, generate 2-3 specific search terms or phrases that would
            find relevant academic papers on arXiv. Return only the search terms, one per line."""),
            ("human", "{query}")
        ])
    
    async def generate_search_terms(self, user_query: str) -> List[str]:
        """Generate optimized search terms from user query"""
        chain = self.search_prompt | self.llm
        response = await chain.ainvoke({"query": user_query})
        terms = [term.strip() for term in response.content.split("\n") if term.strip()]
        return terms[:3]  # Limit to 3 search terms
    
    async def search_arxiv(self, search_terms: List[str], max_results: int = 10) -> List[Dict]:
        """
        Search arXiv for papers matching the search terms
        Returns list of paper metadata
        """
        all_papers = []
        seen_ids = set()
        
        for term in search_terms:
            try:
                search = arxiv.Search(
                    query=term,
                    max_results=max_results,
                    sort_by=arxiv.SortCriterion.Relevance
                )
                
                for result in search.results():
                    if result.entry_id not in seen_ids:
                        seen_ids.add(result.entry_id)
                        all_papers.append({
                            "id": result.entry_id.split("/")[-1],
                            "title": result.title,
                            "authors": [author.name for author in result.authors],
                            "summary": result.summary,
                            "published": result.published.isoformat(),
                            "pdf_url": result.pdf_url,
                            "url": result.entry_id
                        })
            except Exception as e:
                print(f"Error searching arXiv with term '{term}': {e}")
                continue
        
        # Sort by relevance (simplified: by number of matching terms)
        # In production, you might want more sophisticated ranking
        return all_papers[:max_results]
    
    async def execute(self, user_query: str, max_papers: int = 5) -> List[Dict]:
        """Main execution method: generate terms and search"""
        search_terms = await self.generate_search_terms(user_query)
        papers = await self.search_arxiv(search_terms, max_results=max_papers * 2)
        return papers[:max_papers]

