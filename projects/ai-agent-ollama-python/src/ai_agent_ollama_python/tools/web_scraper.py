import logging
import re
from urllib.parse import urlparse

from bs4 import BeautifulSoup
import httpx
from markdownify import markdownify as md
from playwright.sync_api import sync_playwright

logger = logging.getLogger(__name__)

MAX_MARKDOWN_CHARS = 12_000
HTTP_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)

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

JS_GATE_MARKERS = (
    "enable javascript",
    "checking your browser",
    "just a moment...",
    "cf-browser-verification",
    "__cf_chl_",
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

    cleaned = re.sub(r"\n{3,}", "\n\n", raw_md).strip()

    if len(cleaned) > max_chars:
        cleaned = cleaned[:max_chars].rsplit("\n", 1)[0] + "\n\n[Truncated]"
    return cleaned


def _detect_block_hint(status: int | None, headers: dict[str, str], body: str) -> str | None:
    lower_headers = {k.lower(): v for k, v in headers.items()}
    cf_mitigated = lower_headers.get("cf-mitigated")
    server = lower_headers.get("server", "")
    lower_body = body[:2_000].lower()

    if status == 429:
        return "rate-limited (429)"
    if cf_mitigated:
        return f"cloudflare-mitigated ({cf_mitigated})"
    if any(marker in lower_body for marker in JS_GATE_MARKERS):
        return f"js-challenge ({server or 'unknown'})"
    if status in (401, 403, 405, 429, 503):
        return f"http-{status} ({server or 'unknown'})"
    return None


def _fetch_httpx(safe_url: str) -> tuple[int, dict[str, str], str]:
    headers = {
        "User-Agent": HTTP_USER_AGENT,
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
        "Upgrade-Insecure-Requests": "1",
    }
    with httpx.Client(
        timeout=15.0,
        follow_redirects=True,
        headers=headers,
    ) as client:
        response = client.get(safe_url)
        return response.status_code, dict(response.headers), response.text


def _fetch_playwright(
    safe_url: str,
    *,
    wait_until: str = "domcontentloaded",
    block_media: bool = False,
) -> tuple[int | None, dict[str, str], str]:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        try:
            context = browser.new_context(
                locale="en-US",
                ignore_https_errors=False,
            )
            page = context.new_page()
            page.set_default_timeout(15_000)

            if block_media:
                def _route_handler(route):
                    if route.request.resource_type in ("image", "media", "font"):
                        route.abort()
                    else:
                        route.continue_()

                page.route("**/*", _route_handler)

            response = page.goto(safe_url, wait_until=wait_until)
            try:
                page.wait_for_load_state("networkidle", timeout=3_000)
            except Exception:
                pass

            status = response.status if response is not None else None
            headers = dict(response.headers) if response is not None else {}

            content_type = headers.get("content-type", "")
            if content_type and "html" not in content_type.lower():
                body_text = (
                    page.inner_text("body")
                    if page.locator("body").count()
                    else page.content()
                )
                return status, headers, body_text[:MAX_MARKDOWN_CHARS]

            return status, headers, page.content()
        finally:
            browser.close()


def scrape_url(
    url: str,
    *,
    wait_until: str = "domcontentloaded",
    block_media: bool = False,
) -> str:
    """Fetch via httpx first; escalate to Playwright on JS gates or block responses."""
    safe_url = _validate_url(url)

    try:
        status, headers, body = _fetch_httpx(safe_url)
        hint = _detect_block_hint(status, headers, body)
        content_type = headers.get("content-type", "").lower()

        if status < 400 and not hint:
            if "html" not in content_type:
                return body[:MAX_MARKDOWN_CHARS]
            return html_to_markdown(body)

        logger.info("httpx escalated for %s: %s", safe_url, hint or f"status={status}")
        if status == 429:
            return ""
    except httpx.HTTPError as exc:
        logger.info("httpx failed for %s (%s), escalating to Playwright", safe_url, exc)

    pw_status, pw_headers, pw_body = _fetch_playwright(
        safe_url,
        wait_until=wait_until,
        block_media=block_media,
    )
    pw_hint = _detect_block_hint(pw_status, pw_headers, pw_body)
    if pw_hint:
        logger.warning("playwright blocked on %s: %s", safe_url, pw_hint)

    content_type = pw_headers.get("content-type", "").lower()
    if content_type and "html" not in content_type:
        return pw_body[:MAX_MARKDOWN_CHARS]
    return html_to_markdown(pw_body)
