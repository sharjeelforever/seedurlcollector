import json
import os
import csv
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
from browser import init_browser, human_delay
from utils import simplify_html

CHECKPOINT_FILE = 'checkpoint.json'
OUTPUT_FILE = 'categories.csv'

class Crawler:
    def __init__(self, config):
        self.config = config
        self.visited = set()
        self.checkpoint = self.load_checkpoint()
        self.queue = self.checkpoint.get('queue', [])

    def load_checkpoint(self):
        if os.path.exists(CHECKPOINT_FILE):
            with open(CHECKPOINT_FILE, 'r') as f:
                data = json.load(f)
                self.visited = set(data.get('visited', []))
                return data
        return {'queue': [], 'visited': []}

    def save_checkpoint(self, queue):
        data = {
            'queue': queue,
            'visited': list(self.visited)
        }
        with open(CHECKPOINT_FILE, 'w') as f:
            json.dump(data, f, indent=2)

    def append_to_csv(self, url, level):
        if not hasattr(self, '_written_urls'):
            self._written_urls = set()
            if os.path.isfile(OUTPUT_FILE):
                with open(OUTPUT_FILE, 'r') as f:
                    reader = csv.reader(f)
                    next(reader, None)
                    for row in reader:
                        if row: self._written_urls.add(row[0])

        if url in self._written_urls:
            return

        file_exists = os.path.isfile(OUTPUT_FILE)
        with open(OUTPUT_FILE, 'a', newline='') as f:
            writer = csv.writer(f)
            if not file_exists:
                writer.writerow(['URL', 'Level'])
            writer.writerow([url, f"Level {level}"])
            self._written_urls.add(url)

    def is_category_url(self, url):
        if not url: return False
        try:
            parsed = urlparse(url)
            target_domain = self.config.get('target_domain', 'www.ulta.com')
            if parsed.netloc and parsed.netloc != target_domain: return False

            path = parsed.path
            is_match = any(p in path for p in self.config['patterns'])
            is_product = any(p in path for p in self.config['productPatterns'])
            return is_match and not is_product
        except Exception:
            return False

    def calculate_level(self, url):
        try:
            path = urlparse(url).path
            segments = [s for s in path.split('/') if s and s != 'shop']
            return len(segments)
        except Exception:
            return 0

    async def crawl(self, start_urls):
        playwright, browser, context = await init_browser()
        page = await context.new_page()

        if not self.queue:
            if isinstance(start_urls, str):
                start_urls = [start_urls]
            self.queue = [{'url': u, 'level': self.calculate_level(u)} for u in start_urls]

        count = 0
        while self.queue:
            current = self.queue.pop(0)
            url = current['url']

            if url in self.visited: continue
            self.visited.add(url)

            # Assign level and append to CSV immediately if it's a category
            level = self.calculate_level(url)
            self.append_to_csv(url, level)

            # Only actively crawl a subset to demonstrate discovery
            if count < 20:
                print(f"Crawling: {url} (Level {level})")
                try:
                    await page.goto(url, wait_until='domcontentloaded', timeout=60000)
                    await human_delay(500, 1500)

                    content = await page.content()
                    simplified = simplify_html(content)
                    soup = BeautifulSoup(simplified, 'lxml')

                    for a in soup.find_all('a', href=True):
                        href = a['href']
                        absolute_url = urljoin(url, href).split('?')[0].split('#')[0]
                        if self.is_category_url(absolute_url) and absolute_url not in self.visited:
                            if not any(q['url'] == absolute_url for q in self.queue):
                                self.queue.append({'url': absolute_url, 'level': self.calculate_level(absolute_url)})
                    count += 1
                except Exception as e:
                    print(f"Error crawling {url}: {e}")

            self.save_checkpoint(self.queue)

        await browser.close()
        await playwright.stop()
