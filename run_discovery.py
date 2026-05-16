import asyncio
import json
import os
import csv
from sitemap_parser import get_sitemap_urls, is_category_path, calculate_level
from crawler import Crawler

async def main():
    # Load config
    if not os.path.exists('config.json'):
        config = {
            "target_domain": "www.ulta.com",
            "patterns": ["/shop/"],
            "productPatterns": ["/p/"],
            "selectors": {"categories": "a[href*='/shop/']"}
        }
        with open('config.json', 'w') as f:
            json.dump(config, f, indent=2)
    else:
        with open('config.json', 'r') as f:
            config = json.load(f)

    # 1. Get URLs from Sitemap
    print("Fetching URLs from sitemap...")
    sitemap_url = "https://www.ulta.com/sitemap/shop.xml"
    sitemap_urls = get_sitemap_urls(sitemap_url)

    category_urls = []
    for url in sitemap_urls:
        if is_category_path(url, config['patterns'], config['productPatterns']):
            category_urls.append(url)

    print(f"Found {len(category_urls)} category URLs from sitemap.")

    # 2. Integrate with Crawler
    print("Starting integrated crawl for discovery...")
    crawler = Crawler(config)

    # Run the crawler with all sitemap URLs
    # The crawler will handle de-duplication and discovery of new URLs
    await crawler.crawl(category_urls)

    print("Integrated process completed.")

if __name__ == "__main__":
    asyncio.run(main())
