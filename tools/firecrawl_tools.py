"""Custom LangChain tools wrapping the Firecrawl API."""

import os
from typing import Optional, Type, List

from firecrawl import FirecrawlApp
from langchain_core.tools import BaseTool
from pydantic import BaseModel, Field


class FirecrawlScrapeInput(BaseModel):
    """Input schema for scraping a URL."""
    
    url: str = Field(description="The URL to scrape content from")
    formats: Optional[str] = Field(
        default="markdown",
        description="Output format: 'markdown', 'html', or 'rawHtml'"
    )


class FirecrawlSearchInput(BaseModel):
    """Input schema for searching the web."""
    
    query: str = Field(description="The search query to find relevant content")
    limit: Optional[int] = Field(
        default=5,
        description="Maximum number of results to return (default: 5)"
    )


class FirecrawlScrapeTool(BaseTool):
    """Tool for scraping web pages using Firecrawl API.
    
    This tool is optimized for extracting clean, structured content from web pages,
    particularly useful for analyzing user profiles and content.
    """
    
    name: str = "firecrawl_scrape"
    description: str = (
        "Scrapes a web page and returns clean, structured content. "
        "Use this to get full article content from URLs found in search results. "
        "Input should be a valid URL. "
        "Note: Some websites may block scraping or require special handling."
    )
    args_schema: Type[BaseModel] = FirecrawlScrapeInput
    
    def _run(self, url: str, formats: str = "markdown") -> str:
        """Execute the scraping operation."""
        try:
            api_key = os.getenv("FIRECRAWL_API_KEY")
            if not api_key:
                return "Error: FIRECRAWL_API_KEY not found in environment variables"
            
            app = FirecrawlApp(api_key=api_key)
            
            print(f"  🔄 Scraping: {url[:80]}...")
            
            # Use v4 API - scrape returns ScrapeData object
            result = app.scrape(url, formats=[formats])
            
            if not result:
                return f"Error: No result returned from scraping {url}"
            
            # Check if scrape was successful
            if hasattr(result, 'success') and not result.success:
                error_msg = "Unknown error"
                if hasattr(result, 'error'):
                    error_msg = result.error
                return f"Error: Scrape unsuccessful for {url} - {error_msg}"
            
            # Extract the content based on format
            content = ""
            if hasattr(result, 'markdown') and result.markdown:
                content = result.markdown
            elif hasattr(result, 'html') and result.html:
                content = result.html
            elif hasattr(result, 'content') and result.content:
                content = result.content
            else:
                # Try to extract any text data
                if hasattr(result, 'text') and result.text:
                    content = result.text
                else:
                    return f"Error: No content available from {url}. The page might be empty or block scraping."
            
            # Validate we got actual content
            if not content or len(content.strip()) < 50:
                return f"Error: Very little content extracted from {url}. The page might be protected or require authentication."
            
            # Add metadata for context
            metadata = f"# Scraped from: {url}\n\n"
            if hasattr(result, 'metadata') and result.metadata:
                if hasattr(result.metadata, 'title') and result.metadata.title:
                    metadata += f"## Title: {result.metadata.title}\n\n"
                if hasattr(result.metadata, 'description') and result.metadata.description:
                    metadata += f"**Description:** {result.metadata.description}\n\n"
            
            # Limit content length to avoid token issues
            max_length = 8000
            if len(content) > max_length:
                content = content[:max_length] + "\n\n[Content truncated for length...]"
            
            print(f"  ✅ Scraped successfully: {len(content)} chars")
            
            return metadata + content
            
        except Exception as e:
            error_msg = str(e)
            print(f"  ❌ Scraping failed: {error_msg}")
            return f"Error scraping {url}: {error_msg}. This URL might be inaccessible, behind a paywall, or blocking automated access."


class FirecrawlSearchTool(BaseTool):
    """Tool for searching the web using Firecrawl API.
    
    This tool searches across the web and returns URLs of relevant, recent content
    for market research and trend analysis.
    """
    
    name: str = "firecrawl_search"
    description: str = (
        "Searches the web for relevant content and trending discussions. "
        "Returns a list of URLs that you should then scrape for full content. "
        "Use this to find current conversations, trending topics, and "
        "high-signal content from sources like Hacker News, Reddit, and tech blogs. "
        "Input should be a search query with keywords."
    )
    args_schema: Type[BaseModel] = FirecrawlSearchInput
    
    def _run(self, query: str, limit: int = 5) -> str:
        """Execute the search operation."""
        try:
            api_key = os.getenv("FIRECRAWL_API_KEY")
            if not api_key:
                return "Error: FIRECRAWL_API_KEY not found in environment variables"
            
            app = FirecrawlApp(api_key=api_key)
            
            # Use v4 API - search returns SearchData object with web, news, images
            result = app.search(query, limit=limit)
            
            if not result:
                return f"No results found for query: {query}"
            
            # Collect all results from web, news
            all_results = []
            
            if hasattr(result, 'web') and result.web:
                all_results.extend(result.web)
            
            if hasattr(result, 'news') and result.news:
                all_results.extend(result.news)
            
            if not all_results:
                return f"No results found for query: {query}"
            
            # Format the results with URLs to scrape
            formatted_results = [f"# Search Results for: {query}\n"]
            formatted_results.append(f"Found {len(all_results)} results. Use firecrawl_scrape to get full content from these URLs:\n")
            
            for idx, item in enumerate(all_results[:limit], 1):
                formatted_results.append(f"\n## Result {idx}")
                
                # Extract fields based on type
                title = None
                url = None
                description = None
                
                if hasattr(item, 'title'):
                    title = item.title
                if hasattr(item, 'url'):
                    url = item.url
                if hasattr(item, 'description'):
                    description = item.description
                    
                if title:
                    formatted_results.append(f"**Title:** {title}")
                
                if url:
                    formatted_results.append(f"**URL:** {url}")
                
                if description:
                    formatted_results.append(f"**Description:** {description}")
                
                formatted_results.append("---")
            
            return "\n".join(formatted_results)
            
        except Exception as e:
            return f"Error searching for '{query}': {str(e)}"
