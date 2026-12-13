import pytest
from src.tokenizer import Tokenizer

def test_tokenize_basic():
    tokenizer = Tokenizer()
    assert tokenizer.tokenize("Hello World") == ["hello", "world"]

def test_tokenize_lowercase():
    tokenizer = Tokenizer()
    assert tokenizer.tokenize("PyThOn Is AwEsOmE") == ["python", "is", "awesome"]

def test_tokenize_punctuation():
    tokenizer = Tokenizer()
    # Punctuation should be replaced by space and then split
    assert tokenizer.tokenize("hello, world!") == ["hello", "world"]
    assert tokenizer.tokenize("it's a test-case.") == ["it", "s", "a", "test", "case"]

def test_tokenize_numbers():
    tokenizer = Tokenizer()
    assert tokenizer.tokenize("Python 3.11.0") == ["python", "3", "11", "0"]

def test_tokenize_whitespace():
    tokenizer = Tokenizer()
    # Multiple spaces, tabs, and newlines should be handled
    assert tokenizer.tokenize("  word1 \n word2 \t word3  ") == ["word1", "word2", "word3"]

def test_tokenize_empty_and_null():
    tokenizer = Tokenizer()
    assert tokenizer.tokenize("") == []
    assert tokenizer.tokenize("   ") == []
    assert tokenizer.tokenize(None) == []
    # Handle non-string input gracefully
    assert tokenizer.tokenize(123) == []

def test_tokenize_special_characters_only():
    tokenizer = Tokenizer()
    assert tokenizer.tokenize("!@#$%^&*()_+") == []

def test_tokenize_unicode_and_emojis():
    tokenizer = Tokenizer()
    # Emojis and non-ASCII characters are non-alphanumeric (a-z0-9) and should be removed
    assert tokenizer.tokenize("Search 🔍 Engine 🚀") == ["search", "engine"]
    # Non-English alphanumeric characters like 'é' are removed in this strict implementation
    assert tokenizer.tokenize("café au lait") == ["caf", "au", "lait"]

def test_tokenize_mixed_alphanumeric():
    tokenizer = Tokenizer()
    assert tokenizer.tokenize("user_name123") == ["user", "name123"]
