import requests
from lxml import etree
from urllib.parse import urlparse

def get_sitemap_urls(sitemap_url):
    """
    Fetches and parses a sitemap XML to extract category URLs.
    """
    try:
        response = requests.get(sitemap_url)
        response.raise_for_status()

        root = etree.fromstring(response.content)
        # Handle namespaces
        namespaces = {'ns': 'http://www.sitemaps.org/schemas/sitemap/0.9'}

        urls = root.xpath('//ns:loc/text()', namespaces=namespaces)
        return urls
    except Exception as e:
        print(f"Error parsing sitemap {sitemap_url}: {e}")
        return []

def is_category_path(url, patterns, product_patterns):
    path = urlparse(url).path
    is_match = any(p in path for p in patterns)
    is_product = any(p in path for p in product_patterns)
    return is_match and not is_product

def calculate_level(url):
    path = urlparse(url).path
    segments = [s for s in path.split('/') if s and s != 'shop']
    return len(segments)
