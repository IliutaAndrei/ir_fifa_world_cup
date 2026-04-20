import json
import os
import re

from bs4 import BeautifulSoup


def clean_html_to_text(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")

    for tag in soup([
        "script",
        "style",
        "nav",
        "footer",
        "header",
        "aside",
        "table",
        "sup",
    ]):
        tag.decompose()

    main_content = soup.find("div", {"id": "mw-content-text"})

    if main_content is None:
        main_content = soup.body

    if main_content is None:
        return ""

    noisy_selectors = [
        ".navbox",
        ".infobox",
        ".reference",
        ".reflist",
        ".catlinks",
        ".mw-editsection",
        ".metadata",
        ".toc",
        ".sidebar",
    ]

    for selector in noisy_selectors:
        for element in main_content.select(selector):
            element.decompose()

    text = main_content.get_text(separator=" ", strip=True)

    text = re.sub(r"\[\s*\d+\s*\]", " ", text)

    text = re.sub(r"\s+", " ", text).strip()

    return text


def process_raw_pages(input_path: str, output_path: str) -> None:
    with open(input_path, "r", encoding="utf-8") as file:
        raw_pages = json.load(file)

    processed_pages = []

    for page in raw_pages:
        clean_text = clean_html_to_text(page["html"])

        processed_pages.append(
            {
                "url": page["url"],
                "title": page["title"],
                "text": clean_text,
            }
        )

    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(processed_pages, file, ensure_ascii=False, indent=2)

    print(f"[DONE] Saved processed pages to {output_path}")


if __name__ == "__main__":
    process_raw_pages(
        "data/raw/raw_pages.json",
        "data/processed/clean_pages.json",
    )