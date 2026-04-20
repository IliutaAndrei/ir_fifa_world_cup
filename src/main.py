from crawler import crawl, save_raw_pages, SEED_URLS, MAX_PAGES
from extractor import process_raw_pages
from indexer import build_all_indexes


def run_pipeline() -> None:
    print("[STEP 1] Crawling pages...")
    pages = crawl(SEED_URLS, MAX_PAGES)
    save_raw_pages(pages, "data/raw/raw_pages.json")

    print("[STEP 2] Extracting clean text...")
    process_raw_pages("data/raw/raw_pages.json", "data/processed/clean_pages.json")

    print("[STEP 3] Building indexes...")
    build_all_indexes("data/processed/clean_pages.json")

    print("[DONE] Pipeline finished successfully.")


if __name__ == "__main__":
    run_pipeline()