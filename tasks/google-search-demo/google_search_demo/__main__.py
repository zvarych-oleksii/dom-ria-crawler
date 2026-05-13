import sys
import time

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


def make_driver() -> webdriver.Chrome:
    opts = Options()
    opts.add_argument("--lang=uk-UA")
    opts.add_argument("--window-size=1366,900")
    return webdriver.Chrome(options=opts)


def click_consent_if_present(driver: webdriver.Chrome) -> None:
    try:
        btn = driver.find_element(
            By.XPATH,
            "//button[.//div[contains(., 'Прийняти все') or contains(., 'Accept all')]]",
        )
        btn.click()
        time.sleep(0.5)
    except Exception:
        pass


def print_results(driver: webdriver.Chrome) -> None:
    titles = driver.find_elements(By.CSS_SELECTOR, "h3")
    for t in titles:
        text = t.text.strip()
        if text:
            print(f"- {text}")


def go_next_page(driver: webdriver.Chrome) -> bool:
    try:
        next_btn = driver.find_element(By.ID, "pnnext")
        next_btn.click()
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "h3"))
        )
        return True
    except Exception:
        return False


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: python -m google_search_demo <query>", file=sys.stderr)
        return 2
    query = " ".join(sys.argv[1:])
    driver = make_driver()
    try:
        driver.get("https://www.google.com")
        click_consent_if_present(driver)
        box = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.NAME, "q"))
        )
        box.send_keys(query)
        box.send_keys(Keys.RETURN)
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "h3"))
        )

        max_pages = 5
        page = 1
        while True:
            print(f"\n=== Page {page} ===")
            print_results(driver)
            if page >= max_pages:
                break
            if not go_next_page(driver):
                break
            page += 1
    finally:
        driver.quit()
    return 0


if __name__ == "__main__":
    sys.exit(main())
