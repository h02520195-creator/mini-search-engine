import pytest
from src.tokenizer import tokenize

def test_tokenize_basic():
    text = "The quick brown fox jumps over the lazy dog"
    expected = ["quick", "brown", "fox", "jumps", "over", "lazy", "dog"]
    assert tokenize(text) == expected

def test_tokenize_lowercase():
    text = "HELLO WORLD"
    expected = ["hello", "world"]
    assert tokenize(text) == expected

def test_tokenize_punctuation():
    text = "Hello, world! This is a test... 123."
    # 'a', 'is', 'this' are stopwords. 'test', '123', 'hello', 'world' remain.
    # Note: 'this' is in our STOPWORDS list.
    expected = ["hello", "world", "test", "123"]
    assert tokenize(text) == expected

def test_tokenize_stopwords():
    text = "the and in is a an"
    assert tokenize(text) == []

def test_tokenize_empty_string():
    assert tokenize("") == []

def test_tokenize_only_punctuation():
    text = "!!! @#$ %^& *()"
    assert tokenize(text) == []

def test_tokenize_whitespace():
    text = "  hello   world  \n\t "
    assert tokenize(text) == ["hello", "world"]

def test_tokenize_alphanumeric_mix():
    text = "Python 3.11 is great!"
    # 'is' is a stopword. '.' is removed.
    expected = ["python", "311", "great"]
    assert tokenize(text) == expected

def test_tokenize_no_valid_tokens():
    text = "the is and"
    assert tokenize(text) == []

def test_tokenize_hyphenated_words():
    # Spec says remove non-alphanumeric then split by whitespace.
    # "state-of-the-art" -> "stateoftheart"
    text = "state-of-the-art"
    assert tokenize(text) == ["stateoftheart"]
