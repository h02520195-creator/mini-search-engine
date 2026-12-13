import pytest
from unittest.mock import MagicMock, patch
from src.crawler import WebCrawler

@pytest.fixture
def crawler():
    return WebCrawler(user_agent='TestBot')

def test_can_fetch_allowed(crawler):
    with patch('urllib.robotparser.RobotFileParser.read') as mock_read:
        with patch('urllib.robotparser.RobotFileParser.can_fetch') as mock_can_fetch:
            mock_can_fetch.return_value = True
            assert crawler.can_fetch("http://example.com/page") is True
            mock_read.assert_called_once()
            mock_can_fetch.assert_called_with('TestBot', "http://example.com/page")

def test_can_fetch_disallowed(crawler):
    with patch('urllib.robotparser.RobotFileParser.read') as mock_read:
        with patch('urllib.robotparser.RobotFileParser.can_fetch') as mock_can_fetch:
            mock_can_fetch.return_value = False
            assert crawler.can_fetch("http://example.com/private") is False

def test_fetch_page_success(crawler):
    with patch.object(WebCrawler, 'can_fetch', return_value=True):
        with patch('requests.get') as mock_get:
            mock_response = MagicMock()
            mock_response.status_code = 200
            mock_response.text = "<html><body>Hello World</body></html>"
            mock_get.return_value = mock_response
            
            content = crawler.fetch_page("http://example.com")
            assert content == "<html><body>Hello World</body></html>"

def test_fetch_page_disallowed(crawler):
    with patch.object(WebCrawler, 'can_fetch', return_value=False):
        content = crawler.fetch_page("http://example.com/blocked")
        assert content is None

def test_fetch_page_error(crawler):
    with patch.object(WebCrawler, 'can_fetch', return_value=True):
        with patch('requests.get', side_effect=Exception("Network error")):
            content = crawler.fetch_page("http://example.com")
            assert content is None

def test_parse_html(crawler):
    html = """
    <html>
        <head><title>Title</title></head>
        <body>
            <style> .css { color: red; } </style>
            <h1>Header</h1>
            <p>Paragraph with <a href="/link1">Link 1</a>.</p>
            <script> console.log('hi'); </script>
            <a href="http://other.com/link2">Link 2</a>
        </body>
    </html>
    """
    text, links = crawler.parse_html(html, "http://example.com/start")
    
    assert "Header Paragraph with Link 1 . Link 2" in text
    assert "console.log" not in text
    assert ".css" not in text
    assert "http://example.com/link1" in links
    assert "http://other.com/link2" in links

def test_crawl_limit(crawler):
    # Mock fetch_page to return simple HTML with a link to the next page
    def mock_fetch(url):
        page_num = int(url.split('/')[-1])
        next_page = page_num + 1
        return f"<html><body>Page {page_num} <a href='/page/{next_page}'>Next</a></body></html>"

    with patch.object(WebCrawler, 'fetch_page', side_effect=mock_fetch):
        results = crawler.crawl("http://example.com/page/1", max_pages=3)
        
        assert len(results) == 3
        assert "http://example.com/page/1" in results
        assert "http://example.com/page/2" in results
        assert "http://example.com/page/3" in results
        assert "Page 1 Next" in results["http://example.com/page/1"]

def test_crawl_bfs_order(crawler):
    # Seed links to A and B. A links to C. B links to D.
    # BFS should visit Seed, A, B, C, D.
    pages = {
        "http://seed.com": "<html><body>Seed <a href='/a'>A</a> <a href='/b'>B</a></body></html>",
        "http://seed.com/a": "<html><body>Page A <a href='/c'>C</a></body></html>",
        "http://seed.com/b": "<html><body>Page B <a href='/d'>D</a></body></html>",
        "http://seed.com/c": "<html><body>Page C</body></html>",
        "http://seed.com/d": "<html><body>Page D</body></html>",
    }
    
    def mock_fetch(url):
        return pages.get(url)

    with patch.object(WebCrawler, 'fetch_page', side_effect=mock_fetch):
        # Limit to 4 pages: Seed, A, B, C
        results = crawler.crawl("http://seed.com", max_pages=4)
        assert len(results) == 4
        assert "http://seed.com/c" in results
        assert "http://seed.com/d" not in results

def test_can_fetch_invalid_url(crawler):
    assert crawler.can_fetch("not-a-url") is False
