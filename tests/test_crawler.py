import pytest
from unittest.mock import MagicMock, patch
from src.crawler import WebCrawler

@patch("urllib.robotparser.RobotFileParser.read")
@patch("urllib.robotparser.RobotFileParser.can_fetch")
def test_can_fetch(mock_can_fetch, mock_read):
    mock_read.return_value = None
    mock_can_fetch.return_value = True
    
    crawler = WebCrawler()
    assert crawler.can_fetch("http://example.com/allowed") is True
    
    mock_can_fetch.return_value = False
    # Clear cache to force re-check
    crawler.robot_cache = {}
    assert crawler.can_fetch("http://example.com/disallowed") is False

@patch("requests.get")
def test_fetch_page_success(mock_get):
    mock_response = MagicMock()
    mock_response.text = "<html><body>Hello</body></html>"
    mock_response.status_code = 200
    mock_get.return_value = mock_response
    
    crawler = WebCrawler()
    content = crawler.fetch_page("http://example.com")
    assert content == "<html><body>Hello</body></html>"
    mock_get.assert_called_once()
