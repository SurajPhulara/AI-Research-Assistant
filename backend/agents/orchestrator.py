"""
Orchestrator: Routes queries through multi-agent system using LangGraph
"""

from typing import Dict, List, TypedDict
from langgraph.graph import StateGraph, END

from agents.search_agent import SearchAgent
from agents.summarizer_agent import SummarizerAgent
from agents.citation_agent import CitationAgent


class ResearchState(TypedDict):
    """State passed between agents"""
    query: str
    max_papers: int
    search_terms: List[str]
    papers: List[Dict]
    processed_papers: List[Dict]
    relevant_chunks: List[Dict]
    summary: str
    answer: str
    citations: List[Dict]
    papers_analyzed: List[str]


class ResearchOrchestrator:
    def __init__(self):
        self.search_agent = SearchAgent()
        self.summarizer_agent = SummarizerAgent()
        self.citation_agent = CitationAgent()
        self.graph = self._build_graph()
    
    def _build_graph(self) -> StateGraph:
        """Build LangGraph workflow"""
        workflow = StateGraph(ResearchState)
        
        # Add nodes
        workflow.add_node("search", self._search_node)
        workflow.add_node("summarize", self._summarize_node)
        workflow.add_node("cite", self._cite_node)
        
        # Define edges
        workflow.set_entry_point("search")
        workflow.add_edge("search", "summarize")
        workflow.add_edge("summarize", "cite")
        workflow.add_edge("cite", END)
        
        return workflow.compile()
    
    async def _search_node(self, state: ResearchState) -> ResearchState:
        """Search agent node"""
        papers = await self.search_agent.execute(
            state["query"],
            state["max_papers"]
        )
        return {
            **state,
            "papers": papers,
            "papers_analyzed": [p["id"] for p in papers]
        }
    
    async def _summarize_node(self, state: ResearchState) -> ResearchState:
        """Summarizer agent node"""
        result = await self.summarizer_agent.execute(
            state["papers"],
            state["query"]
        )
        return {
            **state,
            "summary": result["summary"],
            "relevant_chunks": result["relevant_chunks"],
            "processed_papers": result["processed_papers"]
        }
    
    async def _cite_node(self, state: ResearchState) -> ResearchState:
        """Citation agent node"""
        result = await self.citation_agent.execute(
            state["summary"],
            state["relevant_chunks"],
            state["papers"]
        )
        return {
            **state,
            "answer": result["answer"],
            "citations": result["citations"]
        }
    
    async def process_query(self, query: str, max_papers: int = 5) -> Dict:
        """
        Main entry point: process a research query through the agent pipeline
        """
        initial_state: ResearchState = {
            "query": query,
            "max_papers": max_papers,
            "search_terms": [],
            "papers": [],
            "processed_papers": [],
            "relevant_chunks": [],
            "summary": "",
            "answer": "",
            "citations": [],
            "papers_analyzed": []
        }
        
        # Run the graph
        final_state = await self.graph.ainvoke(initial_state)
        
        return {
            "answer": final_state["answer"],
            "citations": final_state["citations"],
            "papers_analyzed": final_state["papers_analyzed"]
        }

