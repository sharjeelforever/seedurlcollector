import asyncio
import random
from playwright.async_api import async_playwright

async def init_browser():
    """
    Initializes a browser with anti-blocking measures.
    """
    playwright = await async_playwright().start()
    browser = await playwright.chromium.launch(headless=True)

    user_agents = [
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36',
        'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36'
    ]

    context = await browser.new_context(
        user_agent=random.choice(user_agents),
        viewport={'width': 1280, 'height': 720}
    )
    return playwright, browser, context

async def human_delay(min_ms=1000, max_ms=3000):
    """
    Mimics real user behavior with a random delay.
    """
    delay = random.uniform(min_ms / 1000, max_ms / 1000)
    await asyncio.sleep(delay)
