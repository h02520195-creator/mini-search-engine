import re

class Tokenizer:
    """
    Provides text processing utilities for the search engine.
    """

    def tokenize(self, text: str) -> list[str]:
        """
        Tokenizes the input text by:
        1) Converting to lowercase.
        2) Removing punctuation and non-alphanumeric characters using regex.
        3) Splitting by whitespace.
        4) Filtering out empty strings.

        Args:
            text (str): The input string to tokenize.

        Returns:
            list[str]: A list of tokens.
        """
        if text is None or not isinstance(text, str):
            return []

        # 1) Convert text to lowercase
        text = text.lower()

        # 2) Remove punctuation and non-alphanumeric characters using regex
        # We replace non-alphanumeric characters with a space to prevent 
        # words from being merged (e.g., "hello,world" -> "hello world").
        text = re.sub(r'[^a-z0-9\s]', ' ', text)

        # 3) Split by whitespace
        # 4) Filter out empty strings
        # The split() method with no arguments automatically handles multiple 
        # whitespaces and discards empty strings from the resulting list.
        tokens = text.split()

        return tokens
