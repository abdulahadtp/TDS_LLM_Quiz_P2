# LLM Analysis Quiz Agent

An autonomous agent system that receives quiz tasks, reasons about them, uses tools to find solutions, and submits answers—all without human intervention.

## Features

- **FastAPI Server**: RESTful API endpoint for receiving quiz tasks
- **LangGraph Agent**: State machine-based agent architecture for robust quiz solving
- **Web Scraping**: Playwright-powered scraper for JavaScript-heavy pages
- **Code Generation**: LLM-powered Python code generation and execution
- **File Handling**: Automatic download and processing of data files
- **Quiz Chains**: Handles sequential quizzes with automatic progression
- **Background Processing**: Non-blocking task execution with immediate response

## Project Structure

```
.
├── app/
│   ├── main.py              # FastAPI server
│   ├── agent/               # Agent logic
│   │   ├── agent.py         # LangGraph state machine
│   │   └── state.py         # State definitions
│   ├── tools/               # Agent tools
│   │   ├── scraper.py       # Web scraper
│   │   ├── code_executor.py # Code generator/executor
│   │   ├── file_downloader.py
│   │   ├── post_requester.py
│   │   └── dependency_installer.py
│   └── prompts/             # Prompt engineering files
│       ├── system_prompt.txt
│       └── user_prompt.txt
├── Dockerfile
├── requirements.txt
├── render.yaml
└── README.md
```

## Prerequisites

- Python 3.11+
- Google Gemini API key
- Docker (for containerized deployment)
- Render.com account (or alternative deployment platform)

## Local Setup

### 1. Clone the Repository

```bash
git clone <your-repo-url>
cd llm-quiz-agent
```

### 2. Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
playwright install chromium
```

### 4. Configure Environment Variables

Create a `.env` file in the root directory:

```env
EMAIL=your-email@example.com
SECRET=your-secret-here
GOOGLE_API_KEY=your-google-api-key-here
```

### 5. Run the Application

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`

## API Endpoints

### POST `/`

Receive a quiz task and process it in the background.

**Request Body:**
```json
{
  "email": "your-email@example.com",
  "secret": "your-secret",
  "url": "https://quiz-url.com"
}
```

**Response:**
```json
{
  "status": "accepted",
  "message": "Task queued for processing"
}
```

**Status Codes:**
- `200`: Request accepted and queued
- `400`: Malformed request
- `403`: Invalid secret

### GET `/health`

Health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "agent_initialized": true
}
```

## Deployment to Render.com

### 1. Prepare Your Repository

Ensure your code is pushed to a public GitHub repository with:
- All source code
- `Dockerfile`
- `requirements.txt`
- `render.yaml`
- `LICENSE` file

### 2. Create Render Service

1. Go to [Render.com](https://render.com) and sign in
2. Click "New +" → "Web Service"
3. Connect your GitHub repository
4. Render will detect the `render.yaml` file automatically

### 3. Configure Environment Variables

In the Render dashboard, add these environment variables:
- `EMAIL`: Your email identifier
- `SECRET`: Your secret for authentication
- `GOOGLE_API_KEY`: Your Google Gemini API key

### 4. Deploy

Render will automatically build and deploy your service. The deployment process:
1. Builds the Docker image
2. Installs Playwright browsers
3. Starts the FastAPI server

### 5. Verify Deployment

Once deployed, test your endpoint:
```bash
curl https://your-service.onrender.com/health
```

## Testing

### Test with Demo URL

The evaluation server provides a demo URL for testing:
```bash
curl -X POST https://your-service.onrender.com/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "your-email@example.com",
    "secret": "your-secret",
    "url": "https://tds-llm-analysis.s-anand.net/demo"
  }'
```

### Local Testing

```bash
# Start the server
uvicorn app.main:app --reload

# In another terminal, test the endpoint
curl -X POST http://localhost:8000/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "secret": "test-secret",
    "url": "https://example.com/quiz"
  }'
```

## Submission Checklist

Before submitting to the Google Form, ensure:

- [ ] GitHub repository is public
- [ ] `LICENSE` file (MIT) is included
- [ ] Deployed endpoint is live and accessible
- [ ] Tested with demo URL: `https://tds-llm-analysis.s-anand.net/demo`
- [ ] System prompt and user prompt are ready (max 100 chars each)
- [ ] All environment variables are configured correctly

## How It Works

1. **Request Reception**: FastAPI receives POST request with quiz URL
2. **Validation**: Secret is validated against configured secret
3. **Background Processing**: Quiz solving runs in background task
4. **Web Scraping**: Agent scrapes the quiz page using Playwright
5. **Analysis**: LLM analyzes the quiz requirements
6. **Code Generation**: LLM generates Python code to solve the quiz
7. **Execution**: Code is executed in secure subprocess
8. **Submission**: Answer is submitted to quiz endpoint
9. **Chain Handling**: If quiz chain continues, process repeats
10. **Completion**: Agent completes when quiz chain ends

## Architecture

The agent uses a LangGraph state machine with the following states:

- **INITIALIZE**: Set up initial state
- **SCRAPING**: Scrape quiz page
- **ANALYZING**: Analyze quiz requirements
- **EXECUTING**: Generate and execute code
- **SUBMITTING**: Submit answer
- **EVALUATING**: Evaluate submission response
- **COMPLETE**: Quiz chain finished
- **ERROR**: Handle errors and retry

## Troubleshooting

### Playwright Browser Issues

If Playwright browsers aren't installed:
```bash
playwright install chromium
```

### API Key Issues

Ensure `GOOGLE_API_KEY` is set correctly in your environment variables.

### Timeout Issues

The agent has a 3-minute timeout per quiz. Check logs for timeout errors.

### Deployment Issues

- Check Render logs for build errors
- Ensure Dockerfile includes Playwright browser installation
- Verify all environment variables are set

## License

MIT License - see [LICENSE](LICENSE) file for details.

## Support

For issues or questions, please open an issue in the GitHub repository.


