import asyncio
from typing import List, Dict, Any
from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig, CacheMode

async def scrape_competitors(urls: List[str]) -> List[Dict[str, Any]]:
    """
    Concurrently crawls a list of competitor URLs and extracts clean text/markdown.
    """
    # 1. Global browser configuration (Headless, lightweight)
    browser_config = BrowserConfig(
        headless=True,
        verbose=False
    )
    
    # 2. Per-crawl execution configuration 
    # Bypassing the local cache ensures we grab fresh data each time
    run_config = CrawlerRunConfig(
        cache_mode=CacheMode.BYPASS,
        word_count_threshold=10  # Prune out tiny fragments (menus, sidebars)
    )
    
    results = []
    
    # 3. Using the recommended async context manager to auto-manage browser lifecycle
    async with AsyncWebCrawler(config=browser_config) as crawler:
        # We use arun_many to execute fetches concurrently across the URL list
        crawl_results = await crawler.arun_many(urls=urls, config=run_config)
        
        for result in crawl_results:
            if result.success:
                results.append({
                    "url": result.url,
                    "title": result.metadata.get("title", "No Title"),
                    "markdown": result.markdown  # Cleaned, LLM-ready markdown structure
                })
            else:
                print(f"❌ Failed to crawl {result.url}: {result.error_message}")
                
    return results

# Test execution block to verify the crawler setup independently
if __name__ == "__main__":
    test_urls = [
        "https://example.com",
    ]
    
    print("⏳ Running a test crawl...")
    scraped_data = asyncio.run(scrape_competitors(test_urls))
    print(f"✅ Successfully scraped {len(scraped_data)} pages.")
    if scraped_data:
        print(f"Sample Title Extracted: {scraped_data[0]['title']}")