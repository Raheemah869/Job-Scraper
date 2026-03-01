import time
import pandas as pd
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager


def scrape_jobs(num_scrolls=3):
    """
    Scrape automation-related Python jobs from RemoteOK.

    Args:
        num_scrolls (int): Number of times to scroll page for more results

    Returns:
        pandas.DataFrame: Job listings
    """
    print("Starting job scraper...")

    options = Options()
    options.add_argument("--start-maximized")
    options.add_argument("--disable-notifications")
    options.add_argument("--disable-blink-features=AutomationControlled")

    # Use webdriver_manager so no manual chromedriver.exe path is needed
    driver = webdriver.Chrome(
        service=Service(ChromeDriverManager().install()),
        options=options
    )

    results = []

    try:
        print("Loading RemoteOK...")
        driver.get("https://remoteok.com/remote-python-jobs")
        time.sleep(5)

        for i in range(num_scrolls):
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(2)
            print(f"Scrolled {i + 1}/{num_scrolls} times")

        jobs = driver.find_elements(By.CSS_SELECTOR, "tr.job")
        print(f"Found {len(jobs)} total job listings")

        automation_keywords = [
            "automation", "automate", "scripting", "script",
            "python", "devops", "workflow", "integration", "selenium", "api"
        ]

        for idx, job in enumerate(jobs, 1):
            try:
                title = job.find_element(By.TAG_NAME, "h2").text
                company = job.find_element(By.TAG_NAME, "h3").text
                link = job.find_element(By.TAG_NAME, "a").get_attribute("href")
                full_text = job.text.lower()

                if any(keyword in full_text for keyword in automation_keywords):
                    results.append({
                        "Title": title,
                        "Company": company,
                        "Link": link,
                        "Scraped_Date": datetime.now().strftime("%Y-%m-%d %H:%M")
                    })
                    print(f"✓ Match found: {title} at {company}")

            except NoSuchElementException:
                print(f"✗ Could not parse job #{idx}")
            except Exception as e:
                print(f"✗ Error on job #{idx}: {e}")

    finally:
        driver.quit()
        print("Browser closed")

    df = pd.DataFrame(results)

    if not df.empty:
        filename = f"automation_jobs_{datetime.now().strftime('%Y%m%d')}.csv"
        df.to_csv(filename, index=False)
        print(f"\n✓ Success! Found {len(df)} automation-related jobs.")
        print(f"✓ Saved to: {filename}")
    else:
        print("\n✗ No matching jobs found.")

    return df


if __name__ == "__main__":
    scrape_jobs(num_scrolls=3)