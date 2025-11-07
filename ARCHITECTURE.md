# Architecture Overview

## System Design

### High-Level Flow

```
User Query → Frontend → Backend API → Orchestrator → Agents → Response
```

## Multi-Agent Architecture

### Agent 1: Search Agent

**Responsibilities:**
- Generate optimized arXiv search terms from user query
- Query arXiv API with multiple search strategies
- Return top relevant papers

**Tech:** LangChain + OpenAI + arxiv library

### Agent 2: Summarizer Agent

**Responsibilities:**
- Download PDFs from arXiv
- Extract and chunk text
- Generate embeddings and store in Pinecone
- Retrieve relevant chunks for user query
- Summarize retrieved information

**Tech:** LangChain + OpenAI + Pinecone + pypdf

### Agent 3: Citation Agent

**Responsibilities:**
- Track source papers for each fact
- Format citations properly
- Ensure answers are grounded in sources
- Prevent hallucination

**Tech:** LangChain + OpenAI

## Orchestration

**LangGraph** manages the agent workflow:

```
Search → Summarize → Cite → Response
```

Each agent receives state, processes it, and passes updated state to the next agent.

## Data Flow

1. **Query Processing**: User query → Search Agent
2. **Paper Discovery**: Search Agent → arXiv API → Paper metadata
3. **Content Extraction**: Summarizer Agent → PDF download → Text extraction
4. **Embedding**: Text chunks → OpenAI embeddings → Pinecone storage
5. **Retrieval**: Query embedding → Pinecone similarity search → Relevant chunks
6. **Synthesis**: Chunks → LLM summarization → Answer
7. **Citation**: Answer + Papers → Citation Agent → Final response

## Technology Choices

### Why LangGraph?

- Built for multi-agent orchestration
- State management between agents
- Easy to visualize and debug
- Production-ready

### Why Pinecone?

- Managed vector database
- Fast similarity search
- Easy to scale
- Good free tier

### Why FastAPI?

- Modern Python async framework
- Auto-generated API docs
- Type safety with Pydantic
- High performance

## Scalability Considerations

- **Caching**: Add Redis for query caching
- **Rate Limiting**: Implement rate limits for API calls
- **Async Processing**: Use Celery for long-running tasks
- **Database**: Add PostgreSQL for query history
- **CDN**: Serve static assets via CDN

## Security

- API keys stored in environment variables
- CORS configured for frontend origin
- Input validation on all endpoints
- Rate limiting (to be implemented)

## Future Enhancements

- Multi-source paper aggregation
- User accounts and query history
- Collaborative research features
- Advanced citation styles
- Paper recommendation system

