# Ikman.lk Vehicle Scraper

A Selenium + BeautifulSoup scraper for ikman.lk vehicle listings. This repository contains a Python script that automates a browser to search for a keyword, visits individual ads, extracts title, price, posted date, and location, and saves results as a CSV file.

---

## Features

- Uses Selenium (Chrome) to navigate and interact with ikman.lk.
- Extracts advertisement titles and ad links from search result pages.
- Visits each ad and scrapes details using BeautifulSoup (title, price, posted on, location).
- Supports pagination (with a safety limit of 5 pages by default).
- Saves results to a timestamped CSV file.

---

## Prerequisites

- Python 3.8+
- Google Chrome installed

Python packages used (install via `pip`):

```bash
pip install selenium webdriver-manager beautifulsoup4 bs4
```

> Note: `webdriver-manager` automatically installs the matching ChromeDriver for your installed Chrome version.

---

## Configuration

- Change the search keyword by editing the `SEARCH_KEY` variable at the top of the script.

```python
# Enter your keyword here
SEARCH_KEY = 'lancer ex'
```

- The scraper limits scraping to the first 10 ads per page and up to 5 pages to be polite to the server. Adjust these limits inside `scrape_all_pages()` if needed.

---

## Usage

Run the script from the command line:

```bash
python ikman_scraper.py
```

The script will:
1. Open a Chrome browser instance using Selenium.
2. Navigate to `https://ikman.lk/en/ads` and click the Vehicles category.
3. Enter the configured search term and submit the search.
4. Iterate through result pages, collect ad links, visit each ad, and extract details.
5. Save the scraped data to a CSV file named `ikman_YYYYMMDD_HHMMSS.csv`.

---

## Main Components

- `IkmanScraper.__init__()`
  - Initializes the Chrome WebDriver with options to reduce detection.
  - Sets up `WebDriverWait`.

- `navigate_to_vehicles()`
  - Opens ikman.lk and clicks the Vehicles category link.

- `search_keyword()`
  - Locates the search box and submits the configured keyword.

- `get_ad_titles()`
  - Collects and returns ad title texts found on the current results page.

- `get_ad_links()`
  - Collects hrefs to individual ad pages from the current results page.

- `scrape_ad_details(ad_url)`
  - Loads the ad details page, parses HTML with BeautifulSoup, and extracts `title`, `price`, `posted_on`, and `location`.

- `go_to_next_page()`
  - Clicks the next page button (if present) to continue pagination.

- `scrape_all_pages()`
  - Orchestrates scraping across multiple pages and limits pages + ads per page for politeness.

- `save_to_csv(data, filename)`
  - Writes scraped records to a CSV file with UTF-8 encoding.

---


## Troubleshooting

- **Element not found / stale element**: increase `WebDriverWait` timeout or add more robust selectors.
- **ChromeDriver version mismatch**: ensure Chrome is up-to-date; `webdriver-manager` should help auto-install the correct driver.
- **Bot detection / blocked**: slow down requests, run with a real browser profile, or add randomized waits. Always obey site rules.

---

## License

This project is provided as-is for educational purposes. Use responsibly and in accordance with ikman.lk's terms of service.

---

