"""
Test script to verify Firecrawl tools work correctly with v4 API.
Run this to debug tool issues before running the full agent.
"""

import os
from dotenv import load_dotenv
from tools import FirecrawlScrapeTool, FirecrawlSearchTool

load_dotenv()

def test_search():
    """Test the search tool."""
    print("=" * 80)
    print("Testing FirecrawlSearchTool")
    print("=" * 80)
    
    tool = FirecrawlSearchTool()
    
    # Test with a simple query
    query = "AI agents"
    print(f"\nSearching for: {query}")
    print("-" * 80)
    
    result = tool._run(query, limit=3)
    print(result)
    
    return result

def test_scrape():
    """Test the scrape tool."""
    print("\n" + "=" * 80)
    print("Testing FirecrawlScrapeTool")
    print("=" * 80)
    
    tool = FirecrawlScrapeTool()
    
    # Test with a simple URL
    url = "https://news.ycombinator.com"
    print(f"\nScraping: {url}")
    print("-" * 80)
    
    result = tool._run(url)
    print(result[:500] + "..." if len(result) > 500 else result)
    
    return result

def main():
    """Run all tests."""
    # Check API key
    api_key = os.getenv("FIRECRAWL_API_KEY")
    if not api_key:
        print("❌ FIRECRAWL_API_KEY not found in environment")
        print("Please set it in your .env file")
        return
    
    print(f"✅ API Key found: {api_key[:10]}...")
    print()
    
    # Test search
    try:
        search_result = test_search()
        print("\n✅ Search test completed")
    except Exception as e:
        print(f"\n❌ Search test failed: {e}")
        import traceback
        traceback.print_exc()
    
    # Test scrape
    try:
        scrape_result = test_scrape()
        print("\n✅ Scrape test completed")
    except Exception as e:
        print(f"\n❌ Scrape test failed: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n" + "=" * 80)
    print("Testing complete!")
    print("=" * 80)

if __name__ == "__main__":
    main()
