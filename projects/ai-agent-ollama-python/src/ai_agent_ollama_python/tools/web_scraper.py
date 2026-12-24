import re
from urllib.parse import urlparse

import httpx
from bs4 import BeautifulSoup
from markdownify import markdownify as md

MAX_MARKDOWN_CHARS = 12_000
USER_AGENT = "Mozilla/5.0 (compatible; OllamaAgentScraper/1.0)"

NOISE_TAGS = (
    "script",
    "style",
    "noscript",
    "svg",
    "canvas",
    "iframe",
    "nav",
    "footer",
    "aside",
)


def _validate_url(url: str) -> str:
    parsed = urlparse(url.strip())
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise ValueError(f"Unsupported or invalid URL: {url}")
    return parsed.geturl()


def html_to_markdown(html: str, max_chars: int = MAX_MARKDOWN_CHARS) -> str:
    soup = BeautifulSoup(html, "html.parser")

    for tag in soup.find_all(NOISE_TAGS):
        tag.decompose()

    root = soup.find("main") or soup.find("article") or soup.body or soup
    raw_md = md(str(root), heading_style="ATX", bullets="-")

    # Collapse excessive blank lines
    cleaned = re.sub(r"\n{3,}", "\n\n", raw_md).strip()

    if len(cleaned) > max_chars:
        cleaned = cleaned[:max_chars].rsplit("\n", 1)[0] + "\n\n[Truncated]"
    return cleaned


def scrape_url(url: str) -> str:
    """Fetch a web page and return its main content converted to Markdown."""
    safe_url = _validate_url(url)
    with httpx.Client(
        timeout=15.0,
        follow_redirects=True,
        headers={"User-Agent": USER_AGENT},
    ) as client:
        response = client.get(safe_url)
        response.raise_for_status()

    content_type = response.headers.get("content-type", "")
    if "html" not in content_type.lower():
        return response.text[:MAX_MARKDOWN_CHARS]

    return html_to_markdown(response.text)
