import re
from collections import Counter

STOP_WORDS = {
    "the", "is", "a", "an", "and", "or", "but", "to",
    "of", "in", "on", "for", "with", "it", "this", "that",
    "was", "were", "are", "am", "be", "been", "i", "we",
    "you", "my", "our", "very", "so", "as", "at", "by",
    "from", "have", "has", "had", "not", "they", "he",
    "she", "their", "its", "me", "do", "does"
}

def clean_text(text):
    if not isinstance(text, str):
        return ""

    text = text.lower().strip()
    text = re.sub(r"[^a-z\s]", " ", text)
    text = re.sub(r"\s+", " ", text)

    return text

def tokenize_text(text):
    cleaned = clean_text(text)
    words = cleaned.split()

    words = [
        word for word in words
        if word not in STOP_WORDS and len(word) > 1
    ]

    return words

def get_word_frequency(reviews):
    all_words = []

    for review in reviews:
        all_words.extend(tokenize_text(review))

    return Counter(all_words)

def get_top_words(reviews, limit=10):
    frequency = get_word_frequency(reviews)
    return frequency.most_common(limit)