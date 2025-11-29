"""Agent state definitions for LangGraph."""
from typing import TypedDict, Optional, List, Dict, Any
from enum import Enum


class AgentState(TypedDict):
    """Main state dictionary for the agent."""
    # Current quiz URL
    current_url: str
    
    # Scraped HTML content
    html_content: Optional[str]
    
    # Downloaded files and their paths
    downloaded_files: Dict[str, str]
    
    # Generated code and execution results
    code_results: List[Dict[str, Any]]
    
    # Current answer to submit
    current_answer: Optional[Any]
    
    # Submission URL
    submission_url: Optional[str]
    
    # Submission response
    submission_response: Optional[Dict[str, Any]]
    
    # Next URL in chain (if any)
    next_url: Optional[str]
    
    # Error messages
    errors: List[str]
    
    # Current step/action
    current_action: Optional[str]
    
    # Task description/context
    task_description: Optional[str]
    
    # Whether the quiz chain is complete
    is_complete: bool
    
    # Number of retries
    retry_count: int


class AgentStatus(str, Enum):
    """Agent execution status."""
    INITIALIZE = "INITIALIZE"
    SCRAPING = "SCRAPING"
    ANALYZING = "ANALYZING"
    EXECUTING = "EXECUTING"
    SUBMITTING = "SUBMITTING"
    EVALUATING = "EVALUATING"
    COMPLETE = "COMPLETE"
    ERROR = "ERROR"
    RETRY = "RETRY"


