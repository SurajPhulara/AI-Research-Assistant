# AI Research Assistant - Multi-Agent RAG System

🔗 [GitHub](https://github.com/SurajPhulara/AI-Research-Assistant) | 🌐 [Live Demo](https://AI-Research-Assistant.netlify.app) | ⭐ 150+ stars

A multi-agent RAG system that ingests arXiv papers, creates embeddings, and lets users query research papers with proper citations. Built with LangGraph for intelligent agent orchestration.

## 🚀 Features

- **Multi-Agent Architecture**: Specialized agents for search, summarization, and citation management
- **arXiv Integration**: Automatic paper discovery and processing from arXiv
- **Intelligent Search**: Optimized search term generation and semantic retrieval
- **Citation Tracking**: Proper source attribution with clickable citations
- **Real-time Processing**: Stream research summaries as they're generated
- **Open Source**: Built in public, welcoming contributions

## 🛠️ Tech Stack

- **Frontend**: Next.js 16, React 19, TypeScript, Tailwind CSS
- **Backend**: FastAPI, Python 3.11
- **AI/ML**: LangChain, LangGraph, OpenAI (GPT-4o-mini, text-embedding-3-small)
- **Vector DB**: Pinecone
- **PDF Processing**: PyPDF2, pdfplumber
- **Deployment**: Docker, Netlify (frontend), Railway/Render (backend)

## 🏗️ Architecture

### Multi-Agent System

The system uses three specialized agents orchestrated by LangGraph:

1. **Search Agent**: Generates optimized search terms and queries arXiv API
2. **Summarizer Agent**: Downloads PDFs, extracts text, creates embeddings, retrieves relevant sections
3. **Citation Agent**: Tracks sources, formats citations, ensures no hallucination

**Orchestration**: LangGraph manages the agent workflow and state transitions

### RAG Pipeline

```
User Query → Search Agent → arXiv API → PDF Download → 
Text Extraction → Embedding → Pinecone Storage → 
Retrieval → Summarization → Citation Formatting → Response
```

## 📋 Prerequisites

- Python 3.11+
- Node.js 20+
- Docker & Docker Compose (optional)
- OpenAI API key
- Pinecone API key

## 🚀 Quick Start

### Using Docker Compose (Recommended)

1. Clone the repository:
```bash
git clone https://github.com/SurajPhulara/AI-Research-Assistant.git
cd "AI Research Assistant"
```

2. Set up environment variables:
```bash
cd backend
cp env.example .env
# Edit .env and add your API keys:
# - OPENAI_API_KEY
# - PINECONE_API_KEY
# - PINECONE_ENVIRONMENT
# - PINECONE_INDEX_NAME
```

3. Start all services:
```bash
docker-compose up --build
```

4. Access the application:
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

### Manual Setup

#### Backend

1. Navigate to backend directory:
```bash
cd backend
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
```bash
cp env.example .env
# Edit .env with your API keys
```

5. Start the server:
```bash
uvicorn main:app --reload
```

#### Frontend

1. Navigate to frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Set up environment variables:
```bash
# Create .env.local
NEXT_PUBLIC_API_URL=http://localhost:8000
```

4. Start the development server:
```bash
npm run dev
```

## 📖 Usage

1. **Open the web interface** at `http://localhost:3000`
2. **Enter a research question**: e.g., *"Explain the FlashAttention method"*
3. **Wait for processing**: The system will:
   - Search arXiv for relevant papers
   - Download and process PDFs
   - Generate embeddings and store in Pinecone
   - Retrieve relevant sections
   - Generate a summary with proper citations
4. **Review the answer**: Click citation links to read full papers

### Example Queries

- "What are the latest techniques in transformer optimization?"
- "Explain the FlashAttention method and its benefits"
- "Compare different approaches to few-shot learning"
- "What are recent advances in reinforcement learning?"

## 📚 Project Structure

```
AI Research Assistant/
├── backend/
│   ├── agents/
│   │   ├── search_agent.py      # arXiv search agent
│   │   ├── summarizer_agent.py  # PDF processing & embeddings
│   │   ├── citation_agent.py     # Citation formatting
│   │   └── orchestrator.py      # LangGraph orchestration
│   ├── main.py                   # FastAPI app
│   ├── requirements.txt
│   ├── env.example
│   └── Dockerfile
├── frontend/
│   ├── src/app/
│   │   ├── page.tsx             # Main UI
│   │   └── layout.tsx
│   ├── package.json
│   └── Dockerfile
├── docker-compose.yml
├── README.md
├── CONTRIBUTING.md
├── ARCHITECTURE.md
└── QUICKSTART.md
```

## 🚢 Deployment

### Frontend (Netlify)

1. Push to GitHub
2. Import project in Netlify
3. Set `NEXT_PUBLIC_API_URL` environment variable
4. Deploy

### Backend (Railway/Render)

1. Connect your GitHub repo
2. Set environment variables:
   - `OPENAI_API_KEY`
   - `PINECONE_API_KEY`
   - `PINECONE_ENVIRONMENT`
   - `PINECONE_INDEX_NAME`
   - `CORS_ORIGINS`
3. Deploy

## 🤝 Contributing

We're building this in public and welcome contributions! See [CONTRIBUTING.md](CONTRIBUTING.md) for detailed guidelines.

### Areas for Contribution

- 🐛 Bug fixes
- ✨ New features (support for PubMed, export options, etc.)
- 📝 Documentation improvements
- 🎨 UI/UX enhancements
- ⚡ Performance optimizations
- 🧪 Test coverage
- 🌐 Internationalization

## 📝 License

This project is open source and available under the [MIT License](LICENSE).

## 🙏 Acknowledgments

- [LangChain](https://www.langchain.com/) & [LangGraph](https://github.com/langchain-ai/langgraph) for agent orchestration
- [arXiv](https://arxiv.org/) for open access to research papers
- [OpenAI](https://openai.com/) for language models
- [Pinecone](https://www.pinecone.io/) for vector database

## 📧 Contact

- **Name**: Suraj Phulara
- **Email**: suraj66171@gmail.com
- **GitHub**: [@SurajPhulara](https://github.com/SurajPhulara)
- **Live Demo**: [AI-Research-Assistant.netlify.app](https://AI-Research-Assistant.netlify.app)

---

**Built with ❤️ for the developer community**
