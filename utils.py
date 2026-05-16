from bs4 import BeautifulSoup

def simplify_html(html_content):
    """
    Simplifies HTML to include only navigation elements and links.
    """
    soup = BeautifulSoup(html_content, 'lxml')

    # Remove non-essential tags
    for tag in soup(["script", "style", "iframe", "footer", "noscript", "svg", "path", "head", "header"]):
        tag.decompose()

    # Remove common non-nav elements or empty elements
    for tag in soup.find_all(['p', 'span', 'div']):
        if not tag.get_text(strip=True) and not tag.find('a'):
            tag.decompose()

    # Keep only relevant attributes
    allowed_attrs = ['href', 'class', 'id']
    for tag in soup.find_all(True):
        tag.attrs = {k: v for k, v in tag.attrs.items() if k in allowed_attrs}

    return str(soup)
