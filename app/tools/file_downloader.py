"""File downloader tool using httpx."""
import logging
import httpx
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)


class FileDownloader:
    """Downloads files from URLs using httpx."""
    
    def __init__(self, timeout: int = 60):
        self.timeout = timeout
        self.client = httpx.AsyncClient(timeout=timeout, follow_redirects=True)
    
    async def download(self, url: str, save_path: Optional[str] = None) -> bytes:
        """
        Download a file from a URL.
        
        Args:
            url: The URL to download from
            save_path: Optional path to save the file. If None, only returns bytes.
            
        Returns:
            File content as bytes
        """
        try:
            logger.info(f"Downloading file from: {url}")
            response = await self.client.get(url)
            response.raise_for_status()
            
            content = response.content
            logger.info(f"Downloaded {len(content)} bytes from {url}")
            
            if save_path:
                Path(save_path).parent.mkdir(parents=True, exist_ok=True)
                with open(save_path, 'wb') as f:
                    f.write(content)
                logger.info(f"Saved file to: {save_path}")
            
            return content
            
        except Exception as e:
            logger.error(f"Error downloading {url}: {str(e)}")
            raise
    
    async def download_text(self, url: str) -> str:
        """
        Download text content from a URL.
        
        Args:
            url: The URL to download from
            
        Returns:
            File content as text
        """
        content = await self.download(url)
        return content.decode('utf-8', errors='ignore')
    
    async def close(self):
        """Close the HTTP client."""
        await self.client.aclose()
    
    async def __aenter__(self):
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.close()


# Global downloader instance
_downloader: Optional[FileDownloader] = None


async def get_downloader() -> FileDownloader:
    """Get or create the global downloader instance."""
    global _downloader
    if _downloader is None:
        _downloader = FileDownloader()
    return _downloader


async def download_file(url: str, save_path: Optional[str] = None) -> bytes:
    """Convenience function to download a file."""
    downloader = await get_downloader()
    return await downloader.download(url, save_path)


