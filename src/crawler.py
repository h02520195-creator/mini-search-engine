import requests
from urllib.robotparser import RobotFileParser
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
import logging

class WebCrawler:
    def __init__(self, user_agent: str = "MySearchEngine"):
        self.user_agent = user_agent
        self.robot_cache = {}
        self.logger = logging.getLogger(__name__)

    def can_fetch(self, url: str) -> bool:
        """
        Checks robots.txt to see if the URL can be fetched.
        """
        try:
            parsed = urlparse(url)
            if not parsed.scheme or not parsed.netloc:
                return False
            
            base_url = f"{parsed.scheme}://{parsed.netloc}"
            robots_url = urljoin(base_url, "/robots.txt")

            if base_url not in self.robot_cache:
                rp = RobotFileParser()
                rp.set_url(robots_url)
                # rp.read() performs a network request; mocked in tests
                rp.read()
                self.robot_cache[base_url] = rp
            
            return self.robot_cache[base_url].can_fetch(self.user_agent, url)
        except Exception as e:
            self.logger.error(f"Error checking robots.txt for {url}: {e}")
            # Default to allowed if robots.txt cannot be processed
            return True

    def fetch_page(self, url: str) -> str:
        """
        Fetches the HTML content of a page.
        """
        try:
            response = requests.get(
                url, 
                timeout=5, 
                headers={"User-Agent": self.user_agent}
            )
            response.raise_for_status()
            return response.text
        except Exception as e:
            self.logger.error(f"Error fetching {url}: {e}")
            return ""

    def extract_text(self, html: str) -> str:
        """
        Strips HTML tags and returns clean text.
        """
        if not html:
            return ""
        soup = BeautifulSoup(html, "html.parser")
        # Remove script and style elements
        for script_or_style in soup(["script", "style"]):
            script_or_style.decompose()
        # Get text with a space separator to avoid merging words
        return soup.get_text(separator=" ", strip=True)

    def _extract_links(self, html: str, base_url: str) -> list[str]:
        """
        Internal helper to find all links in the HTML.
        """
        soup = BeautifulSoup(html, "html.parser")
        links = []
        for a in soup.find_all("a", href=True):
            link = urljoin(base_url, a["href"])
            # Only include http/https links
            if urlparse(link).scheme in ["http", "https"]:
                links.append(link)
        return links

    def crawl(self, seeds: list[str], limit: int = 10) -> dict[str, str]:
        """
        Crawls starting from seeds until the limit is reached.
        Returns a mapping of URL to cleaned text content.
        """
        results = {}
        queue = list(seeds)
        visited = set()

        while queue and len(results) < limit:
            url = queue.pop(0)
            # Normalize URL by removing fragments and trailing slashes
            normalized_url = url.split('#')[0].rstrip('/')
            
            if not normalized_url or normalized_url in visited:
                continue
            
            visited.add(normalized_url)

            if not self.can_fetch(url):
                continue

            html = self.fetch_page(url)
            if not html:
                continue

            text = self.extract_text(html)
            results[url] = text

            # If we haven't hit the limit, discover new links
            if len(results) < limit:
                for link in self._extract_links(html, url):
                    norm_link = link.split('#')[0].rstrip('/')
                    if norm_link not in visited:
                        queue.append(link)
        
        return results
