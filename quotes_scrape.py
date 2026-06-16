'''
Sierra Andreason IS 303-A07
Quote Scrape Analysis Pipeline

Goals: Make a data pipeline that scrapes data from the website: books.toscrape.com
with Quotes per author, tag frequency, and the most prolific authors, organized into a database using 
ORW and Peewee

Inputs: Data source - URL (https://quotes.toscrape.com/), three pages worth 

Processes: def_fetch-scrapes/fetches daata
def_extract-extracts the data
def_store - stores the data
def_analyze-analyzes, queries, and groups data
def_visualize-function that holds matplotlib data for graph

Outputs: printed analysis, prolific_quotes.png, quotes.db.

'''
#Imports
import time
import requests
from bs4 import BeautifulSoup
from peewee import SqliteDatabase, Model, CharField, TextField
import pandas as pd
import matplotlib.pyplot as plt

db = SqliteDatabase("quotes.db")


class Quote(Model):
    author = CharField()
    quote_body = TextField(unique=True)
    tags = TextField()

    class Meta:
        database = db


def fetch(url):
    try:
        response = requests.get(url, timeout=10)
    except requests.exceptions.RequestException as e:
        print(f"Request failed for {url}: {e}")
        return None
    if response.status_code == 200:
        return BeautifulSoup(response.text, "html.parser")
    print(f"Failed to fetch {url}. Status code: {response.status_code}")
    return None


def scrape_quotes(base_url, max_pages=3):
    scraped_data = []
    page_num = 1

    while page_num <= max_pages:
        url = f"{base_url}page/{page_num}/"
        print(f"Scraping: {url}")

        soup = fetch(url)
        if not soup:
            break

        quote_blocks = soup.find_all("div", class_="quote")
        if not quote_blocks:
            print("No more quotes found -- stopping.")
            break

        for block in quote_blocks:
            text = block.find("span", class_="text").get_text(strip=True)
            author = block.find("small", class_="author").get_text(strip=True)
            tag_elements = block.find_all("a", class_="tag")
            tags_string = ", ".join(tag.get_text(strip=True) for tag in tag_elements)

            scraped_data.append({
                "quote_body": text,
                "author": author,
                "tags": tags_string,
            })

        page_num += 1
        time.sleep(1)

    return scraped_data


def store_data(records):
    """Insert scraped records, skipping any that violate the unique
    constraint on quote_body. Returns how many were attempted."""
    if not records:
        return 0
    with db.atomic():
        Quote.insert_many(records).on_conflict_ignore().execute()
    return len(records)


def analyze():
    """Query the DB fresh and return a DataFrame, printing a summary."""
    query = Quote.select().dicts()
    df = pd.DataFrame(list(query))

    if df.empty:
        print("No data in the database yet.")
        return df

    summary_stats = (
        df.groupby("author")
        .agg(total_quotes=("quote_body", "count"))
        .sort_values(by="total_quotes", ascending=False)
    )

    print("\n--- SUMMARY STATISTICS: QUOTES PER AUTHOR ---")
    print(summary_stats)

    return df


def visualize(df):
    if df.empty:
        print("Nothing to visualize.")
        return

    quote_count = (
        df.groupby("author")["quote_body"]
        .count()
        .sort_values(ascending=False)
    )

    quote_count.plot(kind="bar", figsize=(10, 6), color="skyblue")
    plt.title("Total Quotes per Author")
    plt.xlabel("Author")
    plt.ylabel("Quote Count")
    plt.tight_layout()
    plt.savefig("quotes_per_author.png")
    plt.show()


def main(url, max_pages=3):
    print("Setting up database...")
    db.connect()
    db.create_tables([Quote], safe=True)

    print("Step 1: Scraping...")
    full_quotes = scrape_quotes(url, max_pages=max_pages)

    if full_quotes:
        print("Step 2: Storing...")
        attempted = store_data(full_quotes)
        print(f"Attempted to store {attempted} quotes (duplicates skipped automatically).")

        print("Step 3: Analyzing...")
        df = analyze()

        print("Step 4: Visualizing...")
        visualize(df)
    else:
        print("No quotes were found. Skipping the rest.")

    db.close()
    print("Pipeline complete!")


if __name__ == "__main__":
    main("https://quotes.toscrape.com/")