from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
import csv
import time
from datetime import datetime
from typing import List, Dict, Optional

#Enter your keyword here
SEARCH_KEY = 'horse for sale'
class IkmanScraper:
    def __init__(self):
        """Initialize Chrome WebDriver with options."""
        chrome_options = Options()
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)

        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=chrome_options)
        self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        self.wait = WebDriverWait(self.driver, 10)

    def navigate_to_vehicles(self) -> None:
        """Navigate to ikman.lk and click on Vehicles category."""
        print("Opening ikman.lk...")
        self.driver.get("https://ikman.lk/en/ads")

        try:
            vehicles_link = self.wait.until(
                EC.element_to_be_clickable(
                    (By.XPATH, "//a[contains(text(), 'Vehicles') or contains(@href, 'vehicles')]"))
            )
            vehicles_link.click()
            print("Clicked on Vehicles category")
            time.sleep(2)
        except Exception as e:
            print(f"Error clicking Vehicles: {e}")

    def search_keyword(self) -> None:
        """Search for 'lancer ex' in the search box."""
        try:
            search_box = self.wait.until(
                EC.presence_of_element_located((By.XPATH,
                                                "//input[@placeholder='What are you looking for?' or @name='query' or contains(@class, 'search')]"))
            )
            search_box.clear()
            search_box.send_keys(SEARCH_KEY)

            search_button = self.driver.find_element(By.XPATH, "//button[contains(@class, 'search') or @type='submit']")
            search_button.click()
            print(f"Searched for {SEARCH_KEY}")
            time.sleep(3)
        except Exception as e:
            print(f"Error searching: {e}")

    def get_ad_titles(self) -> List[str]:
        """Extract advertisement titles from current page."""
        titles = []
        try:
            ad_elements = self.driver.find_elements(By.XPATH,
                                                    "//div[contains(@class, 'ad--top') or contains(@class, 'ad-item')]//h2 | //a[contains(@class, 'card-title')] | //h3[contains(@class, 'title')]")

            for element in ad_elements:
                title = element.text.strip()
                if title and SEARCH_KEY in title.lower():
                    titles.append(title)
        except Exception as e:
            print(f"Error getting titles: {e}")

        return titles

    def get_ad_links(self) -> List[str]:
        """Get links to individual advertisements."""
        links = []
        try:
            ad_links = self.driver.find_elements(By.XPATH, "//a[contains(@href, '/ad/')]")

            for link in ad_links:
                href = link.get_attribute('href')
                if href and '/ad/' in href:
                    links.append(href)
        except Exception as e:
            print(f"Error getting ad links: {e}")

        return list(set(links))

    def scrape_ad_details(self, ad_url: str) -> Optional[Dict[str, str]]:
        """Scrape individual ad details using BeautifulSoup."""
        try:
            self.driver.get(ad_url)
            time.sleep(2)

            html_content = self.driver.page_source
            soup = BeautifulSoup(html_content, 'html.parser')

            # Extract title
            title_elem = soup.find('h1') or soup.find('h2', class_='title') or soup.find(class_='ad-title')
            title = title_elem.text.strip() if title_elem else "N/A"

            # Extract price
            price_elem = soup.find(class_='price') or soup.find('span', string=lambda x: x and 'Rs' in x) or soup.find(
                text=lambda x: x and 'Rs' in x)
            if price_elem:
                price = price_elem.strip() if isinstance(price_elem, str) else price_elem.text.strip()
            else:
                price = "N/A"

            # Extract posted date
            posted_elem = soup.find(string=lambda x: x and 'Posted on' in x) or soup.find(class_='posted-date')
            if posted_elem:
                posted_on = posted_elem.strip() if isinstance(posted_elem, str) else posted_elem.text.strip()
            else:
                posted_on = "N/A"

            # Extract location
            location_elem = soup.find(class_='location') or soup.find('span', string=lambda x: x and any(
                city in x for city in ['Colombo', 'Matara', 'Kandy', 'Galle']))
            location = location_elem.text.strip() if location_elem else "N/A"

            return {
                'title': title,
                'price': price,
                'posted_on': posted_on,
                'location': location
            }

        except Exception as e:
            print(f"Error scraping {ad_url}: {e}")
            return None

    def go_to_next_page(self) -> bool:
        """Navigate to next page if available."""
        try:
            next_button = self.driver.find_element(By.XPATH,
                                                   "//a[contains(text(), 'Next') or contains(@class, 'next') or contains(@aria-label, 'next')]")
            if next_button.is_enabled():
                next_button.click()
                print("Moving to next page...")
                time.sleep(3)
                return True
        except Exception as e:
            print("No more pages or error navigating to next page")

        return False

    def scrape_all_pages(self) -> List[Dict[str, str]]:
        """Scrape all pages with pagination."""
        all_data = []
        page_num = 1

        while True:
            print(f"\nScraping page {page_num}...")

            # Get ad titles for console output
            titles = self.get_ad_titles()
            print(f"Advertisement titles on page {page_num}:")
            print(titles)

            # Get ad links
            ad_links = self.get_ad_links()
            print(f"Found {len(ad_links)} ads on page {page_num}")

            # Scrape each ad
            for i, link in enumerate(ad_links[:10], 1):  # Limit to first 10 ads per page
                print(f"Scraping ad {i}/{len(ad_links[:10])}: {link}")
                ad_data = self.scrape_ad_details(link)
                if ad_data:
                    all_data.append(ad_data)
                time.sleep(1)  # Be respectful to the server

            # Try to go to next page
            if not self.go_to_next_page():
                break

            page_num += 1
            if page_num > 5:  # Limit to 5 pages to avoid excessive scraping
                break

        return all_data

    def save_to_csv(self, data: List[Dict[str, str]], filename: str = "ikman_vehicles.csv") -> None:
        """Save scraped data to CSV file."""
        if not data:
            print("No data to save")
            return

        fieldnames = ['title', 'price', 'posted_on', 'location']

        try:
            with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()

                for row in data:
                    writer.writerow(row)

            print(f"Data saved to {filename}")
            print(f"Total records: {len(data)}")

        except Exception as e:
            print(f"Error saving CSV: {e}")

    def close(self) -> None:
        """Close the WebDriver."""
        self.driver.quit()


def main() -> None:
    """Main function to run the scraper."""
    scraper = IkmanScraper()

    try:
        # Navigate and search
        scraper.navigate_to_vehicles()
        scraper.search_keyword()

        # Scrape all pages
        all_vehicle_data = scraper.scrape_all_pages()

        # Save to CSV
        if all_vehicle_data:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"ikman_{timestamp}.csv"
            scraper.save_to_csv(all_vehicle_data, filename)
        else:
            print("No data was scraped")

    except Exception as e:
        print(f"Scraping failed: {e}")
    finally:
        scraper.close()


if __name__ == "__main__":
    main()