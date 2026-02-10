"""
Web scraping module using browser-use agent
"""

import asyncio
import json
from typing import Dict, Any, List, Optional
from pathlib import Path
from datetime import datetime

try:
    from browser_use import Agent
except ImportError:
    Agent = None

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    sync_playwright = None

from rich.console import Console

console = Console()

class WebScraper:
    """Web scraper using browser-use agent and playwright"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.browser_config = config.get('browser', {})
        self.screenshots_dir = Path(config.get('app', {}).get('data_dir', './data')) / 'screenshots'
        self.screenshots_dir.mkdir(parents=True, exist_ok=True)
    
    def extract_content(self, site_config: Dict[str, Any], interests: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract content from a website"""
        url = site_config['url']
        name = site_config['name']
        
        console.print(f"[yellow]Scraping {name} ({url})...[/yellow]")
        
        try:
            if Agent is not None:
                return asyncio.run(self._extract_with_browser_use(site_config, interests))
            elif sync_playwright is not None:
                return self._extract_with_playwright(site_config, interests)
            else:
                raise ImportError("Neither browser-use nor playwright is available")
                
        except Exception as e:
            console.print(f"[red]Error scraping {url}: {e}[/red]")
            return []
    
    async def _extract_with_browser_use(self, site_config: Dict[str, Any], interests: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract content using browser-use agent"""
        url = site_config['url']
        name = site_config['name']
        user_interests = interests.get('user_interests', {})
        
        # Build natural language instruction
        instruction = self._build_instruction(user_interests)
        
        # Create agent
        agent = Agent()
        
        # Extract content
        result = await agent.extract_data(
            url=url,
            instruction=instruction,
            screenshot_path=self._get_screenshot_path(name)
        )
        
        # Process results
        return self._process_results(result, site_config)
    
    def _extract_with_playwright(self, site_config: Dict[str, Any], interests: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract content using playwright directly"""
        url = site_config['url']
        name = site_config['name']
        
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=self.browser_config.get('headless', True))
            page = browser.new_page()
            
            try:
                page.goto(url, timeout=self.browser_config.get('timeout', 30000))
                page.wait_for_load_state('networkidle')
                
                # Take screenshot
                screenshot_path = self._get_screenshot_path(name)
                page.screenshot(path=screenshot_path, full_page=True)
                
                # Extract page content
                content = page.content()
                title = page.title()
                
                # Simple content extraction (can be enhanced with site-specific selectors)
                extracted_data = {
                    'timestamp': datetime.now().isoformat(),
                    'site': name,
                    'url': url,
                    'title': title,
                    'content': content[:5000],  # Limit content length
                    'screenshot': str(screenshot_path),
                    'method': 'playwright'
                }
                
                return [extracted_data]
                
            finally:
                browser.close()
    
    def _build_instruction(self, user_interests: Dict[str, Any]) -> str:
        """Build natural language instruction for browser-use agent"""
        description = user_interests.get('description', '')
        keywords = user_interests.get('keywords', [])
        
        instruction = f"""
        Find content about: {description}
        
        Extract:
        - Post titles and content
        - Comments and discussions  
        - Author information
        - Engagement metrics (likes, shares, views)
        - Publication timestamps
        - Links and URLs
        
        Focus on content matching these keywords: {', '.join(keywords)}
        
        Return structured data with content, relevance indicators, and metadata.
        """
        
        return instruction
    
    def _process_results(self, result: Any, site_config: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Process browser-use results into standardized format"""
        # This would depend on browser-use's output format
        # For now, return a basic structure
        
        processed = {
            'timestamp': datetime.now().isoformat(),
            'site': site_config['name'],
            'url': site_config['url'],
            'content': str(result),
            'method': 'browser-use'
        }
        
        return [processed]
    
    def _get_screenshot_path(self, site_name: str) -> Path:
        """Get screenshot file path"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{site_name}_{timestamp}.png"
        return self.screenshots_dir / filename
    
    def test_connection(self) -> bool:
        """Test if browser automation works"""
        try:
            if sync_playwright is not None:
                with sync_playwright() as p:
                    browser = p.chromium.launch(headless=True)
                    page = browser.new_page()
                    page.goto('https://example.com')
                    title = page.title()
                    browser.close()
                    return title == "Example Domain"
            return False
        except Exception as e:
            console.print(f"[red]Browser test failed: {e}[/red]")
            return False