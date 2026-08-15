import math
import os
import re
from collections import Counter
from typing import Any

NOTES = [
    {"id": 1, "text": "Binary search requires a sorted array and repeatedly halves the search range using a midpoint comparison."},
    {"id": 2, "text": "Insertion sort builds a sorted list one element at a time by shifting larger elements to the right."},
    {"id": 3, "text": "FastAPI uses Pydantic models to validate request bodies and automatically generates Swagger documentation."},
    {"id": 4, "text": "SQL joins combine rows from two tables using a matching column, such as inner join, left join, and full join."},
    {"id": 5, "text": "Prompt engineering structures a task, context, constraints, and desired output format to guide an LLM's response."},
]

STOPWORDS = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "at",
    "by",
    "for",
    "from",
    "in",
    "is",
    "it",
    "of",
    "on",
    "or",
    "such",
    "the",
    "to",
    "uses",
    "using",
    "that",
    "with",
    "this",
    "be",
    "when",
    "which",
    "its",
    "into",
    "then",
    "also",
    "these",
    "can",
    "will",
    "should",
    "may",
}

TOPIC_HINTS = {
    "binary search": "Binary search",
    "insertion sort": "Insertion sort",
    "fastapi": "FastAPI",
    "pydantic": "Pydantic",
    "swagger documentation": "Swagger documentation",
    "sql joins": "SQL joins",
    "inner join": "Inner join",
    "left join": "Left join",
    "full join": "Full join",
    "prompt engineering": "Prompt engineering",
    "llm": "LLM",
}


VOCABULARY = [
    "sort",
    "search",
    "binary",
    "insertion",
    "sql",
    "join",
    "fastapi",
    "pydantic",
    "prompt",
    "llm",
    "database",
    "validate",
]


def normalize_text(text: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9\s']", " ", text)
    return re.sub(r"\s+", " ", cleaned).strip().lower()


def tokenize(text: str) -> list[str]:
    normalized = normalize_text(text)
    return [token for token in normalized.split(" ") if token]


def tokenize_for_embedding(text: str) -> list[str]:
    normalized = text.lower()
    return [token for token in re.split(r"[^A-Za-z0-9]+", normalized) if token]


def mock_embed(text: str) -> list[float]:
    tokens = tokenize_for_embedding(text)
    token_counts = Counter(tokens)
    return [float(token_counts[word]) for word in VOCABULARY]


def cosine_similarity(a: list[float], b: list[float]) -> float:
    if not a or not b or len(a) != len(b):
        return 0.0

    dot_product = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(y * y for y in b))

    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot_product / (norm_a * norm_b)


NOTE_EMBEDDINGS = [mock_embed(note["text"]) for note in NOTES]


def extract_topics(text: str) -> list[str]:
    normalized = normalize_text(text)
    topics: list[str] = []

    for hint, label in TOPIC_HINTS.items():
        if hint in normalized and label not in topics:
            topics.append(label)

    if topics:
        return topics

    tokens = tokenize(text)
    candidates = [token for token in tokens if token not in STOPWORDS]
    return sorted(set(candidates), key=candidates.index)[:3]


def extract_keywords(text: str, max_keywords: int = 4) -> list[str]:
    tokens = [token for token in tokenize(text) if token not in STOPWORDS]
    most_common = Counter(tokens).most_common(max_keywords)
    return [word for word, _count in most_common]


def summarize_notes(raw_text: str) -> dict[str, Any]:
    """Mock summary helper.

    topic:
      - if the input has a non-empty first line, use that first line verbatim
      - otherwise fall back to the most frequent non-stopword token
      - if no candidate exists, return "untitled"

    key_points:
      - split on '.', '!', or '?' and take up to 3 non-empty sentences
      - strip whitespace from each sentence

    difficulty:
      - based on total word count: < 40 words => "easy", 40-100 => "medium", > 100 => "hard"
    """
    text = raw_text or ""
    clean_text = text.strip()

    word_tokens = tokenize(text)
    word_count = len(word_tokens)

    if clean_text:
        first_line = next((line.strip() for line in text.splitlines() if line.strip()), "")
    else:
        first_line = ""

    if first_line:
        topic = first_line
    else:
        nonstop_tokens = [token for token in word_tokens if token not in STOPWORDS]
        if nonstop_tokens:
            token_counts = Counter(nonstop_tokens)
            topic = token_counts.most_common(1)[0][0]
        else:
            topic = "untitled"

    sentences = [sentence.strip() for sentence in re.split(r"[.!?]", text) if sentence.strip()]
    key_points = sentences[:3]

    if word_count < 40:
        difficulty = "easy"
    elif word_count <= 100:
        difficulty = "medium"
    else:
        difficulty = "hard"

    if not clean_text and topic == "":
        topic = "untitled"

    return {
        "topic": topic,
        "key_points": key_points,
        "difficulty": difficulty,
    }


def search_notes(query: str, limit: int = 5) -> list[dict[str, Any]]:
    query_embedding = mock_embed(query)
    scored: list[dict[str, Any]] = []

    for note, embedding in zip(NOTES, NOTE_EMBEDDINGS):
        score = cosine_similarity(query_embedding, embedding)
        scored.append({"id": note["id"], "text": note["text"], "score": round(score, 4)})

    scored.sort(key=lambda item: item["score"], reverse=True)
    return scored[:limit]


def is_real_mode() -> bool:
    return os.getenv("AI_MODE", "mock").strip().lower() == "real"
