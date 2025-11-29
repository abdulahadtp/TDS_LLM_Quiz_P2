"""FastAPI server for the LLM Quiz Agent."""
import os
import logging
import uuid
from typing import Dict, Any, Optional
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel, Field, field_validator
from dotenv import load_dotenv
import json

from app.agent.agent import QuizAgent

# Load environment variables
# Try multiple strategies to find and load .env file

# Strategy 1: Try project root (where app/main.py is, go up one level)
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
env_paths = [
    os.path.join(project_root, '.env'),  # Project root
    os.path.join(os.getcwd(), '.env'),   # Current working directory
    '.env',                               # Relative to CWD
    os.path.join(os.path.dirname(__file__), '..', '.env'),  # Relative to this file
]

# Try loading from each path
env_loaded = False
for env_path in env_paths:
    abs_path = os.path.abspath(env_path)
    if os.path.exists(abs_path):
        # Try loading
        result = load_dotenv(abs_path, override=True)
        # Verify it worked
        if os.getenv("GOOGLE_API_KEY"):
            env_loaded = True
            break

# Final fallback: let dotenv search automatically (searches current dir and parents)
if not env_loaded:
    load_dotenv(override=True)

# If still not loaded, try manual parsing as last resort
if not os.getenv("GOOGLE_API_KEY"):
    for env_path in env_paths:
        abs_path = os.path.abspath(env_path)
        if os.path.exists(abs_path):
            try:
                with open(abs_path, 'r') as f:
                    for line in f:
                        line = line.strip()
                        if line and not line.startswith('#') and '=' in line:
                            key, value = line.split('=', 1)
                            os.environ[key.strip()] = value.strip()
                if os.getenv("GOOGLE_API_KEY"):
                    break
            except Exception:
                pass

# Configure structured logging with custom formatter to handle missing request_id
class RequestIDFormatter(logging.Formatter):
    """Custom formatter that handles missing request_id gracefully."""
    def format(self, record):
        # Add request_id if it doesn't exist
        if not hasattr(record, 'request_id'):
            record.request_id = getattr(record, 'request_id', 'N/A')
        return super().format(record)

# Configure logging
handler = logging.StreamHandler()
formatter = RequestIDFormatter('%(asctime)s - %(name)s - %(levelname)s - [%(request_id)s] - %(message)s')
handler.setFormatter(formatter)

# Set default request_id for logs outside of requests
old_factory = logging.getLogRecordFactory()

def record_factory(*args, **kwargs):
    record = old_factory(*args, **kwargs)
    if not hasattr(record, 'request_id'):
        record.request_id = 'startup'
    return record

logging.setLogRecordFactory(record_factory)

logging.basicConfig(
    level=logging.INFO,
    handlers=[handler]
)

logger = logging.getLogger(__name__)


# Request/Response models
class QuizRequest(BaseModel):
    """Request model for quiz task."""
    email: str = Field(..., description="Email identifier")
    secret: str = Field(..., description="Secret for authentication")
    url: str = Field(..., description="Quiz URL to solve")
    
    class Config:
        extra = "allow"  # Allow additional fields without crashing


class QuizResponse(BaseModel):
    """Response model."""
    status: str = Field(default="accepted", description="Request status")
    message: str = Field(default="Task queued for processing", description="Response message")


# Global agent instance
_agent: Optional[QuizAgent] = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup/shutdown."""
    global _agent
    logger.info("Starting up application...")
    
    # Debug: Check environment variable loading
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        # Try reloading .env one more time from current directory
        load_dotenv('.env', override=True)
        api_key = os.getenv("GOOGLE_API_KEY")
    
    if not api_key:
        error_msg = (
            "GOOGLE_API_KEY not found in environment.\n"
            f"Current working directory: {os.getcwd()}\n"
            f"Project root: {os.path.dirname(os.path.dirname(os.path.abspath(__file__)))}\n"
            "Make sure .env file exists in the project root with GOOGLE_API_KEY=your-key"
        )
        logger.error(error_msg)
        raise ValueError("GOOGLE_API_KEY not found in environment. Make sure .env file exists in the project root.")
    
    # Initialize agent
    try:
        _agent = QuizAgent()
        logger.info("Agent initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize agent: {e}")
        raise
    
    yield
    
    # Cleanup on shutdown
    logger.info("Shutting down application...")
    _agent = None


# Create FastAPI app
app = FastAPI(
    title="LLM Quiz Agent API",
    description="Autonomous agent for solving quiz chains",
    version="1.0.0",
    lifespan=lifespan
)


# Middleware for request ID tracking
@app.middleware("http")
async def add_request_id(request: Request, call_next):
    """Add request ID to each request for logging."""
    request_id = str(uuid.uuid4())[:8]
    
    # Add request ID to request state
    request.state.request_id = request_id
    
    # Update logger to include request ID for this request
    old_factory = logging.getLogRecordFactory()
    
    def record_factory(*args, **kwargs):
        record = old_factory(*args, **kwargs)
        record.request_id = request_id
        return record
    
    logging.setLogRecordFactory(record_factory)
    
    try:
        response = await call_next(request)
    finally:
        # Restore original factory
        logging.setLogRecordFactory(old_factory)
    
    return response


def get_secret() -> str:
    """Get the secret from environment variables."""
    secret = os.getenv("SECRET")
    if not secret:
        raise ValueError("SECRET environment variable not set")
    return secret


def get_email() -> str:
    """Get the email from environment variables."""
    email = os.getenv("EMAIL")
    if not email:
        raise ValueError("EMAIL environment variable not set")
    return email


async def solve_quiz_background(request_data: QuizRequest):
    """
    Background task to solve the quiz.
    
    Args:
        request_data: The quiz request data
    """
    request_id = str(uuid.uuid4())[:8]
    logger.info(f"[{request_id}] Starting background quiz solving for URL: {request_data.url}")
    
    try:
        if _agent is None:
            logger.error(f"[{request_id}] Agent not initialized")
            return
        
        # Solve the quiz
        result = await _agent.solve(request_data.url)
        
        if result.get("is_complete"):
            if result.get("errors"):
                logger.warning(f"[{request_id}] Quiz solving completed with errors: {result['errors']}")
            else:
                logger.info(f"[{request_id}] Quiz solving completed successfully")
        else:
            logger.warning(f"[{request_id}] Quiz solving did not complete")
            
    except Exception as e:
        logger.error(f"[{request_id}] Error in background quiz solving: {str(e)}", exc_info=True)


@app.get("/")
async def root():
    """Root endpoint."""
    return {"message": "LLM Quiz Agent API", "status": "running"}


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "agent_initialized": _agent is not None
    }


@app.get("/env-check")
async def env_check():
    """Debug endpoint to check environment variables (remove in production)."""
    return {
        "google_api_key_set": bool(os.getenv("GOOGLE_API_KEY")),
        "google_api_key_length": len(os.getenv("GOOGLE_API_KEY", "")),
        "email_set": bool(os.getenv("EMAIL")),
        "secret_set": bool(os.getenv("SECRET")),
        "current_dir": os.getcwd(),
        "project_root": os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "env_file_exists": os.path.exists(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '.env'))
    }


@app.post("/", response_model=QuizResponse)
async def receive_quiz_task(
    request: Request,
    background_tasks: BackgroundTasks,
    quiz_request: QuizRequest
):
    """
    Receive a quiz task and process it in the background.
    
    Args:
        request: FastAPI request object
        background_tasks: FastAPI background tasks
        quiz_request: The quiz request data
        
    Returns:
        JSON response with status
    """
    request_id = getattr(request.state, "request_id", "unknown")
    logger.info(f"[{request_id}] Received quiz request: email={quiz_request.email}, url={quiz_request.url}")
    
    # Validate secret
    expected_secret = get_secret()
    if quiz_request.secret != expected_secret:
        logger.warning(f"[{request_id}] Invalid secret provided")
        raise HTTPException(
            status_code=403,
            detail="Invalid secret"
        )
    
    # Validate email (optional, but good practice)
    expected_email = get_email()
    if quiz_request.email != expected_email:
        logger.warning(f"[{request_id}] Email mismatch: expected={expected_email}, got={quiz_request.email}")
        # Note: The spec doesn't require email validation, but we log it
    
    # Add background task
    background_tasks.add_task(solve_quiz_background, quiz_request)
    
    logger.info(f"[{request_id}] Task queued for background processing")
    
    # Return immediately
    return QuizResponse(
        status="accepted",
        message="Task queued for processing"
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle validation errors - check if it's a JSON decode error."""
    request_id = getattr(request.state, "request_id", "unknown")
    
    # Check if it's a JSON decode error (malformed JSON)
    errors = exc.errors()
    if errors and any(error.get("type") == "json_invalid" for error in errors):
        logger.warning(f"[{request_id}] Malformed JSON received")
        return JSONResponse(
            status_code=400,
            content={"detail": "Malformed JSON payload"}
        )
    
    # Otherwise return standard 422 validation error
    return JSONResponse(
        status_code=422,
        content={"detail": exc.errors()}
    )


@app.exception_handler(json.JSONDecodeError)
async def json_decode_exception_handler(request: Request, exc: json.JSONDecodeError):
    """Handle JSON decode errors specifically."""
    request_id = getattr(request.state, "request_id", "unknown")
    logger.warning(f"[{request_id}] JSON decode error: {str(exc)}")
    
    return JSONResponse(
        status_code=400,
        content={"detail": "Malformed JSON payload"}
    )


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler."""
    request_id = getattr(request.state, "request_id", "unknown")
    logger.error(f"[{request_id}] Unhandled exception: {str(exc)}", exc_info=True)
    
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

