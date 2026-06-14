import requests
import pandas as pd
from pathlib import Path
from bs4 import BeautifulSoup



BASE_URL = "https://quotes.toscrape.com/page/{}/"
SAVE_DIR = Path("scraped_data")
SAVE_DIR.mkdir(exist_ok=True)

TAG_NAME = "life"




def download_pages():
    page = 1

    print("=" * 50)
    print("Downloading Pages...")
    print("=" * 50)

    while True:
        url = BASE_URL.format(page)

        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()

        except requests.RequestException as e:
            print(f"Request Error: {e}")
            break

        soup = BeautifulSoup(response.text, "lxml")

        quotes = soup.select("div.quote")

        if not quotes:
            print("\nNo more pages found.")
            break

        file_path = SAVE_DIR / f"quotes{page}.html"

        with open(file_path, "w", encoding="utf-8") as f:
            f.write(response.text)

        print(f"Downloaded Page {page}")

        page += 1




def extract_quotes(tag_name="life"):
    all_quotes = []

    html_files = sorted(SAVE_DIR.glob("quotes*.html"))

    if not html_files:
        print("No HTML files found.")
        return all_quotes

    print("\n" + "=" * 50)
    print("Extracting Quotes...")
    print("=" * 50)

    for file in html_files:

        with open(file, "r", encoding="utf-8") as f:
            soup = BeautifulSoup(f.read(), "lxml")

        quotes = soup.select("div.quote")

        for quote in quotes:

            tags = [
                tag.get_text(strip=True)
                for tag in quote.select(".tags .tag")
            ]

            if tag_name in tags:

                text = quote.select_one("span.text").get_text(strip=True)
                author = quote.select_one("small.author").get_text(strip=True)

                all_quotes.append({
                    "Quote": text,
                    "Author": author,
                    "Tags": ", ".join(tags)
                })

    return all_quotes




def save_to_csv(data, filename="life_quotes.csv"):

    if not data:
        print("No data available to save.")
        return

    df = pd.DataFrame(data)

    df.to_csv(
        filename,
        index=False,
        encoding="utf-8"
    )

    print(f"\nCSV Saved Successfully: {filename}")

    print("\nFirst 5 Records:\n")
    print(df.head())




def main():

    download_pages()

    quotes = extract_quotes(TAG_NAME)

    print(f"\nTotal '{TAG_NAME}' Quotes Found: {len(quotes)}")

    save_to_csv(quotes)




if __name__ == "__main__":
    main()