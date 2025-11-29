"""LangGraph-based agent for solving quiz chains."""
import logging
import os
import re
import asyncio
from typing import Dict, Any, Optional
from datetime import datetime, timedelta
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import StateGraph, END
from dotenv import load_dotenv

from app.agent.state import AgentState, AgentStatus
from app.tools.scraper import scrape_url
from app.tools.file_downloader import download_file
from app.tools.post_requester import submit_answer
from app.tools.code_executor import generate_and_execute_code
from app.tools.dependency_installer import install_package

load_dotenv()

logger = logging.getLogger(__name__)


class QuizAgent:
    """Autonomous agent that solves quiz chains using LangGraph."""
    
    def __init__(self, model_name: str = "gemini-pro", timeout_minutes: int = 3):
        """
        Initialize the quiz agent.
        
        Args:
            model_name: Google Gemini model to use
            timeout_minutes: Maximum time to solve a quiz (default 3 minutes)
        """
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("GOOGLE_API_KEY environment variable not set")
        
        self.llm = ChatGoogleGenerativeAI(
            model=model_name,
            google_api_key=api_key,
            temperature=0.2
        )
        self.timeout_minutes = timeout_minutes
        self.start_time: Optional[datetime] = None
        
        # Build the state graph
        self.graph = self._build_graph()
    
    def _build_graph(self) -> StateGraph:
        """Build the LangGraph state machine."""
        workflow = StateGraph(AgentState)
        
        # Add nodes
        workflow.add_node("initialize", self._initialize_node)
        workflow.add_node("scrape", self._scrape_node)
        workflow.add_node("analyze", self._analyze_node)
        workflow.add_node("execute", self._execute_node)
        workflow.add_node("submit", self._submit_node)
        workflow.add_node("evaluate", self._evaluate_node)
        workflow.add_node("handle_error", self._handle_error_node)
        
        # Set entry point
        workflow.set_entry_point("initialize")
        
        # Add edges
        workflow.add_edge("initialize", "scrape")
        workflow.add_conditional_edges(
            "scrape",
            self._after_scrape,
            {
                "analyze": "analyze",
                "error": "handle_error"
            }
        )
        workflow.add_conditional_edges(
            "analyze",
            self._after_analyze,
            {
                "execute": "execute",
                "submit": "submit",
                "error": "handle_error"
            }
        )
        workflow.add_edge("execute", "analyze")  # Loop back to analyze after execution
        workflow.add_edge("submit", "evaluate")
        workflow.add_conditional_edges(
            "evaluate",
            self._after_evaluate,
            {
                "complete": END,
                "next_quiz": "scrape",
                "retry": "analyze",
                "error": "handle_error"
            }
        )
        workflow.add_conditional_edges(
            "handle_error",
            self._after_error,
            {
                "retry": "scrape",
                "complete": END
            }
        )
        
        return workflow.compile()
    
    async def _initialize_node(self, state: AgentState) -> AgentState:
        """Initialize the agent state."""
        logger.info(f"Initializing agent for URL: {state['current_url']}")
        self.start_time = datetime.now()
        
        state["html_content"] = None
        state["downloaded_files"] = {}
        state["code_results"] = []
        state["current_answer"] = None
        state["submission_url"] = None
        state["submission_response"] = None
        state["next_url"] = None
        state["errors"] = []
        state["current_action"] = AgentStatus.INITIALIZE.value
        state["task_description"] = None
        state["is_complete"] = False
        state["retry_count"] = 0
        
        return state
    
    async def _scrape_node(self, state: AgentState) -> AgentState:
        """Scrape the current quiz URL."""
        logger.info(f"Scraping URL: {state['current_url']}")
        state["current_action"] = AgentStatus.SCRAPING.value
        
        try:
            html_content = await scrape_url(state["current_url"])
            state["html_content"] = html_content
            
            # Extract submission URL from HTML
            submission_url = self._extract_submission_url(html_content)
            if submission_url:
                state["submission_url"] = submission_url
                logger.info(f"Found submission URL: {submission_url}")
            
            # Look for downloadable files
            file_urls = self._extract_file_urls(html_content)
            for file_url in file_urls:
                try:
                    # Download file to temp location
                    file_path = f"/tmp/downloaded_{len(state['downloaded_files'])}"
                    await download_file(file_url, file_path)
                    state["downloaded_files"][file_url] = file_path
                    logger.info(f"Downloaded file: {file_url} -> {file_path}")
                except Exception as e:
                    logger.warning(f"Failed to download {file_url}: {e}")
            
        except Exception as e:
            error_msg = f"Error scraping {state['current_url']}: {str(e)}"
            logger.error(error_msg)
            state["errors"].append(error_msg)
        
        return state
    
    async def _analyze_node(self, state: AgentState) -> AgentState:
        """Analyze the scraped content and decide next action."""
        logger.info("Analyzing scraped content")
        state["current_action"] = AgentStatus.ANALYZING.value
        
        if not state.get("html_content"):
            state["errors"].append("No HTML content to analyze")
            return state
        
        try:
            # Use LLM to analyze the quiz and determine what to do
            prompt = f"""You are analyzing a quiz page. Here is the HTML content:

{state['html_content'][:5000]}  # Limit to avoid token limits

Analyze this quiz and determine:
1. What is the quiz asking for?
2. What data or files are needed?
3. What is the expected answer format?

If data files are mentioned or linked, note their locations.
If the quiz requires calculations or data analysis, describe what needs to be done.

Respond in a clear, structured format."""
            
            response = await self.llm.ainvoke(prompt)
            analysis = response.content
            
            logger.info(f"Analysis: {analysis[:200]}...")
            state["task_description"] = analysis
            
        except Exception as e:
            error_msg = f"Error in analysis: {str(e)}"
            logger.error(error_msg)
            state["errors"].append(error_msg)
        
        return state
    
    async def _execute_node(self, state: AgentState) -> AgentState:
        """Execute code to solve the quiz."""
        logger.info("Executing code to solve quiz")
        state["current_action"] = AgentStatus.EXECUTING.value
        
        if not state.get("task_description"):
            state["errors"].append("No task description available")
            return state
        
        try:
            # Build context for code generation
            context = {
                "html_content": state.get("html_content", "")[:2000],  # Limit size
                "downloaded_files": list(state.get("downloaded_files", {}).values()),
                "quiz_url": state["current_url"]
            }
            
            # Generate and execute code
            result = await generate_and_execute_code(
                task_description=state["task_description"],
                context=context,
                timeout=30
            )
            
            state["code_results"].append(result)
            
            if result["success"]:
                # Extract answer from output
                output = result["output"]
                answer = self._extract_answer(output)
                if answer:
                    state["current_answer"] = answer
                    logger.info(f"Extracted answer: {answer}")
            else:
                logger.warning(f"Code execution failed: {result.get('error')}")
                state["errors"].append(f"Code execution error: {result.get('error')}")
            
        except Exception as e:
            error_msg = f"Error in execution: {str(e)}"
            logger.error(error_msg)
            state["errors"].append(error_msg)
        
        return state
    
    async def _submit_node(self, state: AgentState) -> AgentState:
        """Submit the answer."""
        logger.info("Submitting answer")
        state["current_action"] = AgentStatus.SUBMITTING.value
        
        if not state.get("submission_url"):
            state["errors"].append("No submission URL found")
            return state
        
        if state.get("current_answer") is None:
            state["errors"].append("No answer to submit")
            return state
        
        try:
            response = await submit_answer(
                state["submission_url"],
                state["current_answer"]
            )
            
            state["submission_response"] = response
            logger.info(f"Submission response: {response}")
            
        except Exception as e:
            error_msg = f"Error submitting answer: {str(e)}"
            logger.error(error_msg)
            state["errors"].append(error_msg)
        
        return state
    
    async def _evaluate_node(self, state: AgentState) -> AgentState:
        """Evaluate the submission response."""
        logger.info("Evaluating submission response")
        state["current_action"] = AgentStatus.EVALUATING.value
        
        response = state.get("submission_response")
        if not response:
            state["errors"].append("No submission response to evaluate")
            return state
        
        # Check for timeout
        if self.start_time:
            elapsed = (datetime.now() - self.start_time).total_seconds()
            if elapsed > self.timeout_minutes * 60:
                state["errors"].append(f"Timeout: exceeded {self.timeout_minutes} minutes")
                state["is_complete"] = True
                return state
        
        # Check response fields
        is_correct = response.get("correct", False)
        next_url = response.get("url")
        reason = response.get("reason", "")
        
        if is_correct and not next_url:
            # Quiz chain complete
            logger.info("Quiz chain completed successfully!")
            state["is_complete"] = True
        elif next_url:
            # Continue to next quiz
            logger.info(f"Moving to next quiz: {next_url}")
            state["current_url"] = next_url
            state["next_url"] = next_url
            # Reset state for next quiz
            state["html_content"] = None
            state["current_answer"] = None
            state["submission_url"] = None
            state["submission_response"] = None
            state["errors"] = []
        elif not is_correct:
            # Wrong answer, may retry
            logger.warning(f"Answer incorrect: {reason}")
            state["retry_count"] = state.get("retry_count", 0) + 1
            if state["retry_count"] < 2:  # Allow up to 2 retries
                # Reset answer and try again
                state["current_answer"] = None
        
        return state
    
    async def _handle_error_node(self, state: AgentState) -> AgentState:
        """Handle errors and decide on recovery."""
        logger.warning(f"Handling errors: {state.get('errors', [])}")
        state["current_action"] = AgentStatus.ERROR.value
        
        # Check retry count
        retry_count = state.get("retry_count", 0)
        if retry_count < 3:
            state["retry_count"] = retry_count + 1
            logger.info(f"Retrying (attempt {state['retry_count']})")
        else:
            logger.error("Max retries exceeded, giving up")
            state["is_complete"] = True
        
        return state
    
    def _after_scrape(self, state: AgentState) -> str:
        """Determine next step after scraping."""
        if state.get("html_content"):
            return "analyze"
        else:
            return "error"
    
    def _after_analyze(self, state: AgentState) -> str:
        """Determine next step after analysis."""
        if state.get("errors") and len(state["errors"]) > 2:
            return "error"
        
        if state.get("current_answer"):
            return "submit"
        elif state.get("task_description"):
            return "execute"
        else:
            return "error"
    
    def _after_evaluate(self, state: AgentState) -> str:
        """Determine next step after evaluation."""
        if state.get("is_complete"):
            return "complete"
        elif state.get("next_url"):
            return "next_quiz"
        elif state.get("retry_count", 0) < 2:
            return "retry"
        else:
            return "error"
    
    def _after_error(self, state: AgentState) -> str:
        """Determine next step after error handling."""
        if state.get("is_complete"):
            return "complete"
        else:
            return "retry"
    
    def _extract_submission_url(self, html: str) -> Optional[str]:
        """Extract submission URL from HTML."""
        # Look for common patterns
        patterns = [
            r'action=["\']([^"\']+)["\']',
            r'href=["\']([^"\']*submit[^"\']*)["\']',
            r'url["\']?\s*[:=]\s*["\']([^"\']+)["\']',
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, html, re.IGNORECASE)
            for match in matches:
                if match.startswith("http"):
                    return match
                elif match.startswith("/"):
                    # Relative URL, try to construct absolute
                    base_url = self._get_base_url(html)
                    if base_url:
                        return base_url.rstrip("/") + match
        
        return None
    
    def _extract_file_urls(self, html: str) -> list:
        """Extract downloadable file URLs from HTML."""
        urls = []
        patterns = [
            r'href=["\']([^"\']*\.(csv|pdf|json|txt|xlsx|xls)[^"\']*)["\']',
            r'src=["\']([^"\']*\.(csv|pdf|json|txt|xlsx|xls)[^"\']*)["\']',
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, html, re.IGNORECASE)
            for match in matches:
                url = match[0] if isinstance(match, tuple) else match
                if url.startswith("http"):
                    urls.append(url)
                elif url.startswith("/"):
                    base_url = self._get_base_url(html)
                    if base_url:
                        urls.append(base_url.rstrip("/") + url)
        
        return list(set(urls))  # Remove duplicates
    
    def _get_base_url(self, html: str) -> Optional[str]:
        """Extract base URL from HTML."""
        match = re.search(r'<base\s+href=["\']([^"\']+)["\']', html, re.IGNORECASE)
        if match:
            return match.group(1)
        return None
    
    def _extract_answer(self, output: str) -> Optional[Any]:
        """Extract answer from code execution output."""
        # Try to find common answer patterns
        lines = output.strip().split("\n")
        
        # Look for the last line that looks like an answer
        for line in reversed(lines):
            line = line.strip()
            if line and not line.startswith("#"):
                # Try to parse as number
                try:
                    if "." in line:
                        return float(line)
                    else:
                        return int(line)
                except ValueError:
                    pass
                
                # Return as string
                return line
        
        # If no clear answer, return the whole output
        return output.strip() if output.strip() else None
    
    async def solve(self, initial_url: str) -> Dict[str, Any]:
        """
        Solve a quiz chain starting from the initial URL.
        
        Args:
            initial_url: The starting quiz URL
            
        Returns:
            Final state dictionary
        """
        logger.info(f"Starting quiz solving for URL: {initial_url}")
        
        initial_state: AgentState = {
            "current_url": initial_url,
            "html_content": None,
            "downloaded_files": {},
            "code_results": [],
            "current_answer": None,
            "submission_url": None,
            "submission_response": None,
            "next_url": None,
            "errors": [],
            "current_action": None,
            "task_description": None,
            "is_complete": False,
            "retry_count": 0
        }
        
        try:
            # Run the graph
            final_state = await self.graph.ainvoke(initial_state)
            logger.info(f"Quiz solving completed. Final state: {final_state.get('is_complete')}")
            return final_state
        except Exception as e:
            logger.error(f"Error in quiz solving: {str(e)}")
            initial_state["errors"].append(str(e))
            initial_state["is_complete"] = True
            return initial_state


