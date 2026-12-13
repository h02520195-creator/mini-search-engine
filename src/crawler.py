import requests
from bs4 import BeautifulSoup
from urllib.robotparser import RobotFileParser
from urllib.parse import urljoin, urlparse
from collections import deque

class WebCrawler:
    def __init__(self, user_agent: str = 'SearchBot'):
        self.user_agent = user_agent
        self._robot_parsers = {}

    def can_fetch(self, url: str) -> bool:
        parsed_url = urlparse(url)
        if not parsed_url.scheme or not parsed_url.netloc:
            return False
        
        domain = f"{parsed_url.scheme}://{parsed_url.netloc}"
        robots_url = urljoin(domain, "/robots.txt")
        
        if domain not in self._robot_parsers:
            rp = RobotFileParser()
            rp.set_url(robots_url)
            try:
                # rp.read() uses urllib.request.urlopen internally
                rp.read()
            except Exception:
                # If robots.txt cannot be fetched, default to allowing
                pass
            self._robot_parsers[domain] = rp
        
        return self._robot_parsers[domain].can_fetch(self.user_agent, url)

    def fetch_page(self, url: str) -> str | None:
        if not self.can_fetch(url):
            return None
        
        try:
            response = requests.get(url, headers={'User-Agent': self.user_agent}, timeout=10)
            if response.status_code == 200:
                return response.text
        except requests.RequestException:
            pass
        return None

    def parse_html(self, html: str, base_url: str) -> tuple[str, list[str]]:
        soup = BeautifulSoup(html, 'html.parser')
        
        # Extract absolute links
        links = []
        for a in soup.find_all('a', href=True):
            absolute_link = urljoin(base_url, a['href'])
            # Only include http/https links
            if urlparse(absolute_link).scheme in ('http', 'https'):
                links.append(absolute_link)
        
        # Extract clean text from body
        body = soup.find('body')
        target = body if body else soup
        
        # Remove script and style elements
        for element in target(["script", "style"]):
            element.decompose()
            
        # Get text and normalize whitespace
        text = target.get_text(separator=' ')
        clean_text = ' '.join(text.split())
        
        return clean_text, links

    def crawl(self, seed_url: str, max_pages: int = 5) -> dict[str, str]:
        results = {}
        visited = set()
        queue = deque([seed_url])
        
        while queue and len(results) < max_pages:
            url = queue.popleft()
            
            # Normalize URL by removing fragments
            parsed = urlparse(url)
            normalized_url = parsed._replace(fragment='').geturl()
            
            if normalized_url in visited:
                continue
            
            visited.add(normalized_url)
            
            html_content = self.fetch_page(normalized_url)
            if html_content is None:
                continue
                
            text, links = self.parse_html(html_content, normalized_url)
            results[normalized_url] = text
            
            for link in links:
                link_parsed = urlparse(link)
                link_normalized = link_parsed._replace(fragment='').geturl()
                if link_normalized not in visited:
                    queue.append(link_normalized)
                    
        return results
