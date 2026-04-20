import json
import os
import time
import random
from collections import deque
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup


BASE_URL = "https://en.wikipedia.org"
SEED_URLS = [
    "https://en.wikipedia.org/wiki/FIFA_World_Cup",
    "https://en.wikipedia.org/wiki/2022_FIFA_World_Cup",
    "https://en.wikipedia.org/wiki/FIFA_World_Cup_final",
    "https://en.wikipedia.org/wiki/FIFA_World_Cup_records_and_statistics",
]

MAX_PAGES = 30
REQUEST_TIMEOUT = 10

HEADERS = {
    "User-Agent": "EduardAndrei-IR-University-Project/1.0 (educational crawler; respectful rate limiting)"
}


def is_valid_wikipedia_link(href: str) -> bool:
    if not href:
        return False

    if not href.startswith("/wiki/"):
        return False

    forbidden_prefixes = [
        "/wiki/File:",
        "/wiki/Category:",
        "/wiki/Help:",
        "/wiki/Portal:",
        "/wiki/Special:",
        "/wiki/Template:",
        "/wiki/Talk:",
        "/wiki/Wikipedia:",
    ]

    for prefix in forbidden_prefixes:
        if href.startswith(prefix):
            return False

    return True


def is_relevant_url(url: str) -> bool:
    lowered = url.lower()

    keywords = [
        "fifa_world_cup",
        "world_cup",
        "fifa_world_cup_final",
        "fifa_world_cup_records_and_statistics",
        "fifa_world_cup_qualifiers",
        "fifa_world_cup_trophy",
        "2022_fifa_world_cup",
        "2018_fifa_world_cup",
        "2014_fifa_world_cup",
        "2010_fifa_world_cup",
        "2006_fifa_world_cup",
        "2002_fifa_world_cup",
        "1998_fifa_world_cup",
        "1994_fifa_world_cup",
        "1990_fifa_world_cup",
        "1986_fifa_world_cup",
        "1982_fifa_world_cup",
        "1978_fifa_world_cup",
        "1974_fifa_world_cup",
        "1970_fifa_world_cup",
        "1966_fifa_world_cup",
        "1962_fifa_world_cup",
        "1958_fifa_world_cup",
        "1954_fifa_world_cup",
        "1950_fifa_world_cup",
        "1938_fifa_world_cup",
        "1934_fifa_world_cup",
        "1930_fifa_world_cup",
        "2026_fifa_world_cup",
        "2030_fifa_world_cup",
        "2034_fifa_world_cup",
    ]

    forbidden_keywords = [
        "women",
        "club",
        "video_games",
    ]

    if any(bad in lowered for bad in forbidden_keywords):
        return False

    return any(keyword in lowered for keyword in keywords)


def normalize_url(url: str) -> str:
    parsed = urlparse(url)
    return f"{parsed.scheme}://{parsed.netloc}{parsed.path}"


def fetch_page(url: str) -> str | None:
    try:
        time.sleep(random.uniform(1.0, 2.0))

        response = requests.get(url, headers=HEADERS, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()

        content_type = response.headers.get("Content-Type", "")
        if "text/html" not in content_type:
            return None

        return response.text

    except requests.RequestException as exc:
        print(f"[ERROR] Could not fetch {url}: {exc}")
        return None

def extract_links(html: str) -> list[str]:
    soup = BeautifulSoup(html, "html.parser")
    links = []

    for a_tag in soup.find_all("a", href=True):
        href = a_tag["href"]

        if not is_valid_wikipedia_link(href):
            continue

        full_url = urljoin(BASE_URL, href)
        full_url = normalize_url(full_url)

        if is_relevant_url(full_url):
            links.append(full_url)

    return links


def extract_title(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    title_tag = soup.find("title")
    if title_tag:
        return title_tag.get_text(strip=True)
    return "Untitled"


def crawl(seed_urls: list[str], max_pages: int = 30) -> list[dict]:
    visited = set()
    queue = deque(seed_urls)
    crawled_pages = []

    while queue and len(crawled_pages) < max_pages:
        current_url = normalize_url(queue.popleft())

        if current_url in visited:
            continue

        if not is_relevant_url(current_url):
            continue

        print(f"[CRAWLING] {current_url}")
        html = fetch_page(current_url)

        if html is None:
            visited.add(current_url)
            continue

        title = extract_title(html)
        links = extract_links(html)

        crawled_pages.append(
            {
                "url": current_url,
                "title": title,
                "html": html,
            }
        )

        visited.add(current_url)

        for link in links:
            if link not in visited:
                queue.append(link)

    return crawled_pages


def save_raw_pages(pages: list[dict], output_path: str) -> None:
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(pages, file, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    pages = crawl(SEED_URLS, MAX_PAGES)
    save_raw_pages(pages, "data/raw/raw_pages.json")
    print(f"[DONE] Saved {len(pages)} pages to data/raw/raw_pages.json")