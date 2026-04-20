import re

STOPWORDS = {
    "a","an","the","and","or","but","if","then","else",
    "is","are","was","were","be","been","being",
    "of","in","on","at","to","for","with","by","from",
    "as","that","this","these","those","it","its",
    "into","about","over","after","before","between",
    "during","without","within","also","than","such",
    "their","there","have","has","had","he","she","they",
    "them","his","her","you","your","we","our","i",
    "will","would","can","could","should","may","might",
    "do","does","did","done","not","no","yes",
    "who","whom","which","what","when","where","why","how",
    "all","any","some","more","most","other","another",
    "one","two","three","first","second","third","fifa", "world", "cup"
}


def preprocess_text(text: str) -> list[str]:

    text = text.lower()

    text = re.sub(r"[^a-z0-9\s]", " ", text)

    tokens = text.split()

    filtered_tokens = [
        token for token in tokens
        if token not in STOPWORDS and len(token) > 1
    ]

    return filtered_tokens