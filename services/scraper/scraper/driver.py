from selenium import webdriver
from selenium.webdriver.chrome.options import Options


def make_driver(headless: bool = True) -> webdriver.Chrome:
    opts = Options()
    if headless:
        opts.add_argument("--headless=new")
    opts.add_argument("--no-sandbox")
    opts.add_argument("--disable-dev-shm-usage")
    opts.add_argument("--disable-gpu")
    opts.add_argument("--lang=uk-UA")
    opts.add_argument("--window-size=1366,900")
    return webdriver.Chrome(options=opts)
