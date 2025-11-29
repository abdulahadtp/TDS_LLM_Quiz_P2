"""POST requester tool for submitting answers."""
import logging
import httpx
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)


class PostRequester:
    """Makes POST requests to submit answers."""
    
    def __init__(self, timeout: int = 30):
        self.timeout = timeout
        self.client = httpx.AsyncClient(timeout=timeout, follow_redirects=True)
    
    async def post(self, url: str, data: Dict[str, Any], headers: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
        """
        Make a POST request with JSON data.
        
        Args:
            url: The URL to POST to
            data: Data to send as JSON
            headers: Optional headers to include
            
        Returns:
            Response JSON as dictionary
        """
        try:
            logger.info(f"POSTing to {url} with data: {data}")
            
            response = await self.client.post(
                url,
                json=data,
                headers=headers or {}
            )
            response.raise_for_status()
            
            result = response.json()
            logger.info(f"POST response from {url}: {result}")
            
            return result
            
        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error posting to {url}: {e.response.status_code} - {e.response.text}")
            raise
        except Exception as e:
            logger.error(f"Error posting to {url}: {str(e)}")
            raise
    
    async def submit_answer(self, submission_url: str, answer: Any) -> Dict[str, Any]:
        """
        Submit an answer to a quiz submission endpoint.
        
        Args:
            submission_url: The submission endpoint URL
            answer: The answer to submit (will be converted to appropriate format)
            
        Returns:
            Response containing 'correct', 'url', and 'reason' fields
        """
        data = {"answer": answer}
        return await self.post(submission_url, data)
    
    async def close(self):
        """Close the HTTP client."""
        await self.client.aclose()
    
    async def __aenter__(self):
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.close()


# Global requester instance
_requester: Optional[PostRequester] = None


async def get_requester() -> PostRequester:
    """Get or create the global requester instance."""
    global _requester
    if _requester is None:
        _requester = PostRequester()
    return _requester


async def submit_answer(submission_url: str, answer: Any) -> Dict[str, Any]:
    """Convenience function to submit an answer."""
    requester = await get_requester()
    return await requester.submit_answer(submission_url, answer)


