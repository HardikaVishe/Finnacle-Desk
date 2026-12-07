# FinnacleDesk

An AI-powered employee service desk built with FastAPI, Google Gemini, and LangGraph. FinnacleDesk automates employee queries, expense claims, receipt processing, and approval workflows using agentic AI.

## Overview

FinnacleDesk is a comprehensive employee service desk system that provides:

- **AI Chat Interface**: Natural language processing for employee queries using Google Gemini
- **Expense Claims Management**: Automated expense claim submission and processing
- **Receipt Processing**: OCR-powered receipt extraction and validation
- **Approval Workflows**: Multi-step approval system with configurable rules
- **Policy Handbook Search**: RAG-based semantic search through company policies
- **MCP Integration**: Model Context Protocol support for extensible tool use

## Features

### Core Functionality
- 🤖 **Agentic AI Agent**: LangGraph-powered agent with tool calling capabilities
- 📄 **Receipt Reader**: Extracts data from receipt images using Gemini Vision
- 📋 **Claims Processing**: Validates expenses against business rules
- ✅ **Approval System**: Configurable approval workflows with manager oversight
- 🔍 **Semantic Search**: ChromaDB-powered handbook search with embeddings
- 📊 **Analytics & Tracking**: LangSmith integration for observability

### Technical Features
- FastAPI web framework with async support
- Google Gemini 2.0 Flash for AI capabilities
- ChromaDB vector database for semantic search
- LangGraph for agent orchestration
- MCP server integration
- Pydantic for data validation
- Comprehensive test coverage

## Prerequisites

- **Python**: 3.12 or higher
- **uv**: Python package manager (recommended)
- **API Keys**:
  - Google Gemini API key ([Get one here](https://aistudio.google.com/app/apikey))
  - LangSmith API key (optional, for tracing) ([Get one here](https://smith.langchain.com/settings))

## Installation

### 1. Clone the Repository
```bash
git clone <your-repo-url>
cd FinnacleDesk
```

### 2. Set Up Environment Variables
Copy the example environment file and add your API keys:
```bash
cp .env.example .env
```

Edit `.env` and fill in your keys:
```env
GEMINI_API_KEY=your_gemini_key_here
LANGSMITH_API_KEY=your_langsmith_key_here
LANGSMITH_TRACING=true
LANGSMITH_PROJECT=finnacledesk
APP_NOW=2026-12-09T14:45:00+05:30
```

**Note**: `APP_NOW` is used for business logic testing and should be set to a fixed date for consistency.

### 3. Install Dependencies
Using uv (recommended):
```bash
uv sync
```

Or using pip:
```bash
pip install -e .
```

### 4. Build Search Index
Build the handbook search index before first run:
```bash
uv run build_index.py
```

## Usage

### Start the Server
```bash
uv run main.py
```

The server will start at `http://127.0.0.1:8080`

### Access the Application
Open your browser and navigate to:
- **Chat Interface**: http://127.0.0.1:8080
- **Approval Dashboard**: http://127.0.0.1:8080/approvals

### API Endpoints

#### Chat
```bash
POST /api/chat
Content-Type: application/json

{
  "message": "What is the travel expense policy?",
  "thread_id": "optional-thread-id"
}
```

#### Submit Expense Claim
```bash
POST /api/submit-expense
Content-Type: multipart/form-data

employee_name=John Doe
amount=150.50
category=travel
date=2026-12-05
description=Taxi to client meeting
receipt=<image file>
```

#### Get Approvals
```bash
GET /api/approvals?status=pending
```

#### Approve/Reject Claim
```bash
POST /api/approvals/{claim_id}/decide
Content-Type: application/json

{
  "action": "approve",
  "note": "Approved for travel expenses"
}
```

## Testing

Run all tests:
```bash
uv run pytest
```

Run with coverage:
```bash
uv run pytest --cov
```

Run validation checks:
```bash
uv run check.py
```

## Project Structure

```
FinnacleDesk/
├── main.py                 # FastAPI application entry point
├── handler.py              # Main chat handler with agent logic
├── agent.py                # LangGraph agent definition
├── gemini_client.py        # Google Gemini API client
├── receipt_reader.py       # Receipt OCR processing
├── claims_store.py         # Expense claims data store
├── claim_decision.py       # Approval decision logic
├── claim_rules.py          # Business rules for claims
├── handbook_search.py      # Semantic search implementation
├── approvals.py            # Approval workflow logic
├── approval_pages.py       # Approval UI endpoints
├── model_tools.py          # Agent tool definitions
├── mcp_runtime.py          # MCP server integration
├── build_index.py          # Handbook index builder
├── check.py                # Validation script
├── ask.py                  # CLI chat interface
├── tests/                  # Test suite
├── handbook/               # Policy documents
├── data/                   # Data storage
├── receipts/               # Uploaded receipts
├── ui/                     # Frontend HTML/CSS/JS
└── guide-docs/             # Development documentation
```

## Configuration

### Business Rules
Edit `claim_rules.py` to modify expense validation rules:
- Amount limits per category
- Required receipt thresholds
- Date validation windows
- Category restrictions

### Approval Workflows
Configure approval chains in `claim_decision.py`:
- Approval amounts and authorities
- Escalation rules
- Multi-level approvals

### Handbook Search
Add policy documents to `handbook/` folder and rebuild the index:
```bash
uv run build_index.py
```

## Development

### Adding New Tools
1. Define the tool in `model_tools.py`
2. Implement the handler in the appropriate module
3. Register with the agent in `agent.py`
4. Add tests in `tests/`

### MCP Integration
The system supports Model Context Protocol (MCP) servers. Configure in `finnacle_mcp_server/` directory.

### Code Quality
Run validation before committing:
```bash
uv run check.py
```

## Deployment

### Production Considerations
1. **Environment Variables**: Use secrets management, never commit `.env`
2. **Database**: Consider PostgreSQL for production claims storage
3. **File Storage**: Use cloud storage (S3, GCS) for receipt images
4. **Rate Limiting**: Add rate limiting for API endpoints
5. **Authentication**: Implement proper user authentication
6. **HTTPS**: Always use HTTPS in production
7. **Monitoring**: Enable LangSmith or similar observability tools

### Docker Deployment (Optional)
Create a `Dockerfile`:
```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY . .
RUN pip install uv && uv sync
RUN uv run build_index.py
CMD ["uv", "run", "main.py"]
```

Build and run:
```bash
docker build -t finnacledesk .
docker run -p 8080:8080 --env-file .env finnacledesk
```

## Troubleshooting

### Common Issues

**Server won't start**
- Check that `APP_NOW` is set in `.env`
- Verify API keys are valid
- Ensure port 8080 is available

**Search not working**
- Run `uv run build_index.py` to build the index
- Check that `handbook/` contains policy documents

**Receipt upload fails**
- Verify file is a valid image format (PNG, JPG, JPEG)
- Check file size is under upload limits
- Ensure `receipts/` directory exists and is writable

**Tests failing**
- Run `uv sync` to ensure dependencies are current
- Check that `.env` has `APP_NOW` set
- Verify no other process is using port 8080

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is part of the G.U.I.D.E. AI-Software Development Practice curriculum.

## Acknowledgments

- Built with [FastAPI](https://fastapi.tiangolo.com/)
- Powered by [Google Gemini](https://ai.google.dev/)
- Agent orchestration by [LangGraph](https://langchain-ai.github.io/langgraph/)
- Vector search by [ChromaDB](https://www.trychroma.com/)
- Observability by [LangSmith](https://smith.langchain.com/)

## Support

For issues and questions:
- Check the `guide-docs/` folder for detailed documentation
- Review `SETUP.md` for setup instructions
- Check test files in `tests/` for usage examples


