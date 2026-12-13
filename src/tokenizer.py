import re

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "but", "by", "for", "if", "in",
    "into", "is", "it", "no", "not", "of", "on", "or", "such", "that", "the",
    "their", "then", "there", "these", "they", "this", "to", "was", "will", "with"
}

def tokenize(text: str) -> list[str]:
    """
    Converts input text to lowercase, removes non-alphanumeric characters,
    splits by whitespace, and filters out common English stopwords.
    """
    if not text:
        return []

    # Convert to lowercase
    text = text.lower()

    # Remove non-alphanumeric characters (excluding whitespace)
    text = re.sub(r'[^a-z0-9\s]', '', text)

    # Split by whitespace (handles multiple spaces, tabs, newlines)
    tokens = text.split()

    # Filter out stopwords
    filtered_tokens = [token for token in tokens if token not in STOPWORDS]

    return filtered_tokens
