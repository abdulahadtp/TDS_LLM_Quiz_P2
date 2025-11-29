"""Code executor tool that generates and executes Python scripts."""
import logging
import subprocess
import tempfile
import os
from pathlib import Path
from typing import Dict, Any, Optional
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)


class CodeExecutor:
    """Generates Python code using LLM and executes it safely."""
    
    def __init__(self, model_name: str = "gemini-pro"):
        """
        Initialize the code executor.
        
        Args:
            model_name: The Google Gemini model to use
        """
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("GOOGLE_API_KEY environment variable not set")
        
        self.llm = ChatGoogleGenerativeAI(
            model=model_name,
            google_api_key=api_key,
            temperature=0.1
        )
    
    async def generate_and_execute(
        self,
        task_description: str,
        context: Optional[Dict[str, Any]] = None,
        timeout: int = 60
    ) -> Dict[str, Any]:
        """
        Generate a Python script to solve a task and execute it.
        
        Args:
            task_description: Description of what the code should do
            context: Optional context (e.g., file paths, data locations)
            timeout: Maximum execution time in seconds
            
        Returns:
            Dictionary with 'success', 'output', 'error', and 'code' keys
        """
        try:
            # Generate the code
            prompt = self._build_prompt(task_description, context)
            logger.info(f"Generating code for task: {task_description[:100]}...")
            
            response = await self.llm.ainvoke(prompt)
            code = response.content.strip()
            
            # Extract code from markdown code blocks if present
            if "```python" in code:
                code = code.split("```python")[1].split("```")[0].strip()
            elif "```" in code:
                code = code.split("```")[1].split("```")[0].strip()
            
            logger.info(f"Generated code:\n{code}")
            
            # Execute the code
            return await self._execute_code(code, timeout)
            
        except Exception as e:
            logger.error(f"Error in generate_and_execute: {str(e)}")
            return {
                "success": False,
                "output": "",
                "error": str(e),
                "code": ""
            }
    
    def _build_prompt(self, task_description: str, context: Optional[Dict[str, Any]]) -> str:
        """Build the prompt for code generation."""
        prompt = f"""Generate a standalone Python script to solve the following task:

{task_description}

"""
        if context:
            prompt += "Context:\n"
            for key, value in context.items():
                prompt += f"- {key}: {value}\n"
            prompt += "\n"
        
        prompt += """Requirements:
- The script must be complete and executable
- Use standard libraries when possible
- If external libraries are needed, import them (they will be installed automatically)
- Print the final answer clearly
- Handle errors gracefully
- The script should output the answer in a clear format

Generate only the Python code, no explanations:"""
        
        return prompt
    
    async def _execute_code(self, code: str, timeout: int) -> Dict[str, Any]:
        """
        Execute Python code in a subprocess.
        
        Args:
            code: Python code to execute
            timeout: Maximum execution time in seconds
            
        Returns:
            Dictionary with execution results
        """
        # Create a temporary file for the script
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(code)
            script_path = f.name
        
        try:
            logger.info(f"Executing code in {script_path}")
            
            # Execute the script
            result = subprocess.run(
                [os.sys.executable, script_path],
                capture_output=True,
                text=True,
                timeout=timeout,
                cwd=os.path.dirname(script_path)
            )
            
            output = result.stdout
            error = result.stderr
            
            success = result.returncode == 0
            
            if success:
                logger.info(f"Code executed successfully. Output: {output[:200]}...")
            else:
                logger.warning(f"Code execution failed. Error: {error}")
            
            return {
                "success": success,
                "output": output,
                "error": error,
                "code": code
            }
            
        except subprocess.TimeoutExpired:
            logger.error(f"Code execution timed out after {timeout} seconds")
            return {
                "success": False,
                "output": "",
                "error": f"Execution timed out after {timeout} seconds",
                "code": code
            }
        except Exception as e:
            logger.error(f"Error executing code: {str(e)}")
            return {
                "success": False,
                "output": "",
                "error": str(e),
                "code": code
            }
        finally:
            # Clean up temporary file
            try:
                os.unlink(script_path)
            except Exception as e:
                logger.warning(f"Could not delete temporary file {script_path}: {e}")


# Global executor instance
_executor: Optional[CodeExecutor] = None


async def get_executor() -> CodeExecutor:
    """Get or create the global executor instance."""
    global _executor
    if _executor is None:
        _executor = CodeExecutor()
    return _executor


async def generate_and_execute_code(
    task_description: str,
    context: Optional[Dict[str, Any]] = None,
    timeout: int = 60
) -> Dict[str, Any]:
    """Convenience function to generate and execute code."""
    executor = await get_executor()
    return await executor.generate_and_execute(task_description, context, timeout)


