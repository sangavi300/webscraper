from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import pandas as pd
from datetime import datetime
import os
def save_to_csv(data, filename='data/crypto_prices.csv'):
    os.makedirs(os.path.dirname(filename), exist_ok=True)  
    df = pd.DataFrame(data)

    if os.path.exists(filename) and os.path.getsize(filename) > 0:
        try:
            existing_df = pd.read_csv(filename)
            df = pd.concat([existing_df, df], ignore_index=True)
        except pd.errors.EmptyDataError:
            pass 

    df.to_csv(filename, index=False)
def setup_driver(headless=True):
    options = Options()
    if headless:
        options.add_argument('--headless=new')  
    options.add_argument('--disable-gpu')
    options.add_argument('--ignore-certificate-errors')
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument("--window-size=1920,1080")
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)
    return driver
def scrape_top_10_crypto(headless=True):
    url = "https://coinmarketcap.com/"
    driver = setup_driver(headless=headless)
    driver.get(url)
    crypto_data = []
    try:
        WebDriverWait(driver, 15).until(
            EC.presence_of_all_elements_located((By.XPATH, '//table//tbody/tr'))
        )
     coins = driver.find_elements(By.XPATH, '//table//tbody/tr')[:10]
        for coin in coins:
            try:
                name = coin.find_element(By.XPATH, './td[3]//p').text
                price = coin.find_element(By.XPATH, './td[4]//span').text
                change = coin.find_element(By.XPATH, './td[5]//span').text
                market_cap = coin.find_elementBy.XPATH, './td[7]//span').text
                crypto_data.append({
                    "Timestamp": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    "Name": name,
                    "Price": price,
                    "24h Change": change,
                    "Market Cap": market_cap
                })
            except Exception as e:
                print(f"⚠ Error parsing coin (data: {e}")
                continue
    except Exception as e:
        print(f"❌ Error loading page: {e}")
    driver.quit()
    return crypto_data
if __name__ == "__main__":
    print("🔍 Scraping top 10 cryptocurrencies...")
    headless_mode = True  
    data = scrape_top_10_crypto(headless=headless_mode)
    if data:
        save_to_csv(data)
        print("✅ Data saved to 'data/crypto_prices.csv'")
    else:
        print("⚠ No data scraped — skipping save.")
