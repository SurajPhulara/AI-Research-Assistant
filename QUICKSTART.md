# Quick Start Guide

Get AI Research Assistant running in 5 minutes!

## Prerequisites

- Python 3.11+ and Node.js 20+
- OpenAI API key ([get one here](https://platform.openai.com/api-keys))
- Pinecone API key ([get one here](https://www.pinecone.io/))

## Setup Steps

### 1. Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

Copy `env.example` to `.env` and fill in your API keys:

```bash
cp env.example .env
# Edit .env with your keys
```

### 2. Frontend

```bash
cd frontend
npm install
```

Create `.env.local`:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### 3. Run

**Terminal 1:**
```bash
cd backend
uvicorn main:app --reload
```

**Terminal 2:**
```bash
cd frontend
npm run dev
```

Visit `http://localhost:3000` and ask a research question!

## Docker (Alternative)

```bash
docker-compose up --build
```

## First Query

Try: *"What are the latest techniques in transformer optimization?"*

The system will:
1. Search arXiv
2. Process papers
3. Return a summary with citations

## Troubleshooting

**Backend won't start?**
- Check your `.env` file has all required keys
- Ensure Python 3.11+ is installed

**Frontend can't connect?**
- Verify backend is running on port 8000
- Check `NEXT_PUBLIC_API_URL` in `.env.local`

**Pinecone errors?**
- Verify your API key is correct
- Check the index name matches in `.env`

## Next Steps

- Read the [full README](README.md) for detailed documentation
- Check [ARCHITECTURE.md](ARCHITECTURE.md) for system design
- See [CONTRIBUTING.md](CONTRIBUTING.md) to contribute

## Need Help?

- Open an issue on [GitHub](https://github.com/SurajPhulara/AI-Research-Assistant)
- Check existing issues
- Review the documentation

Happy researching! 🚀

