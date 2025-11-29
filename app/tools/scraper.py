"""Web scraper tool using Playwright for JavaScript-heavy pages."""
import asyncio
import logging
import sys
import httpx
from typing import Optional
from playwright.async_api import async_playwright, Browser, Page

logger = logging.getLogger(__name__)


class WebScraper:
    """Scrapes web pages using Playwright to handle dynamic content."""
    
    def __init__(self):
        self.browser: Optional[Browser] = None
        self.playwright = None
    
    async def initialize(self):
        """Initialize Playwright and browser."""
        if self.browser is None and self.playwright is None:
            try:
                # Try to initialize Playwright
                self.playwright = await async_playwright().start()
                self.browser = await self.playwright.chromium.launch(headless=True)
                logger.info("Playwright browser initialized")
            except (NotImplementedError, RuntimeError, Exception) as e:
                # On Windows, Playwright async subprocess may not work
                # Mark as failed so we use httpx fallback
                logger.warning(f"Playwright initialization failed: {e}. Will use httpx fallback.")
                self.browser = None
                if self.playwright:
                    try:
                        await self.playwright.stop()
                    except:
                        pass
                self.playwright = None
    
    async def scrape(self, url: str, timeout: int = 30000) -> str:
        """
        Scrape a web page and return its HTML content.
        
        Args:
            url: The URL to scrape
            timeout: Maximum time to wait for page load (ms)
            
        Returns:
            HTML content of the page
        """
        # Try Playwright first if available
        await self.initialize()
        
        if self.browser is not None:
            try:
                page: Page = await self.browser.new_page()
                logger.info(f"Scraping URL with Playwright: {url}")
                
                # Navigate to the page
                await page.goto(url, wait_until="networkidle", timeout=timeout)
                
                # Wait a bit for any remaining JavaScript to execute
                await asyncio.sleep(2)
                
                # Get the HTML content
                content = await page.content()
                
                await page.close()
                logger.info(f"Successfully scraped {url} with Playwright, content length: {len(content)}")
                
                return content
            except (NotImplementedError, RuntimeError, Exception) as e:
                logger.warning(f"Playwright scraping failed: {e}. Falling back to httpx.")
                # Mark as failed so we don't try again
                self.browser = None
                if self.playwright:
                    try:
                        await self.playwright.stop()
                    except:
                        pass
                self.playwright = None
                # Fall through to httpx fallback
        
        # Fallback to httpx for basic HTML scraping
        logger.info(f"Scraping URL with httpx: {url}")
        try:
            async with httpx.AsyncClient(timeout=timeout/1000, follow_redirects=True) as client:
                response = await client.get(url)
                response.raise_for_status()
                content = response.text
                logger.info(f"Successfully scraped {url} with httpx, content length: {len(content)}")
                return content
        except Exception as e:
            logger.error(f"Error scraping {url} with httpx: {str(e)}")
            raise
    
    async def close(self):
        """Close the browser and cleanup."""
        if self.browser:
            await self.browser.close()
            self.browser = None
        if self.playwright:
            await self.playwright.stop()
            self.playwright = None
        logger.info("Playwright browser closed")
    
    async def __aenter__(self):
        await self.initialize()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.close()


# Global scraper instance
_scraper: Optional[WebScraper] = None


async def get_scraper() -> WebScraper:
    """Get or create the global scraper instance."""
    global _scraper
    if _scraper is None:
        _scraper = WebScraper()
    return _scraper


async def scrape_url(url: str) -> str:
    """Convenience function to scrape a URL."""
    scraper = await get_scraper()
    return await scraper.scrape(url)

