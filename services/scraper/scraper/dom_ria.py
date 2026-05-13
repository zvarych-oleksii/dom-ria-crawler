from __future__ import annotations

import re
from datetime import datetime, timezone
from typing import Iterator
from urllib.parse import urljoin

from bs4 import BeautifulSoup
from selenium import webdriver as _wd
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from common.messages import Currency, ListingMessage, ListingType, ScrapeFilters

_PRICE_RE = re.compile(r"(?P<curr>[$€]|грн|₴)\s*(?P<amount>[\d\s\xa0]+)", re.IGNORECASE)
_CHARS_RE = re.compile(
    r"(?P<rooms>\d+)[^,]*,\s*(?P<area>[\d.,]+)\s*м[²2][^,]*,\s*"
    r"(?P<floor>\d+)\s*/\s*(?P<floors>\d+)",
)


def _parse_price(text: str) -> tuple[int | None, int | None, Currency]:
    m = _PRICE_RE.search(text or "")
    if not m:
        return None, None, Currency.USD
    amount = int(m.group("amount").replace(" ", "").replace("\xa0", ""))
    curr = m.group("curr")
    if curr == "$":
        return amount, None, Currency.USD
    if curr in ("грн", "₴"):
        return None, amount, Currency.UAH
    return None, None, Currency.USD


def _parse_characteristics(text: str) -> dict:
    m = _CHARS_RE.search(text or "")
    if not m:
        return {}
    return {
        "rooms": int(m.group("rooms")),
        "area_total": float(m.group("area").replace(",", ".")),
        "floor": int(m.group("floor")),
        "floors_total": int(m.group("floors")),
    }


def parse_card_html(
    html: str, *, listing_type: ListingType, base_url: str
) -> ListingMessage:
    soup = BeautifulSoup(html, "html.parser")
    link = soup.select_one("a[href*='realty']")
    title = link.get_text(strip=True) if link else ""
    href = urljoin(base_url, link["href"]) if link else ""

    price_text = ""
    price_node = soup.select_one(".size18.green.bold, .green.bold, .size22.bold")
    if price_node:
        price_text = price_node.get_text(strip=True)
    price_usd, price_uah, currency = _parse_price(price_text)

    chars_text = ""
    chars_node = soup.select_one(".characteristics-list")
    if chars_node:
        chars_text = chars_node.get_text(" ", strip=True)
    chars = _parse_characteristics(chars_text)

    loc_text = ""
    loc_node = soup.select_one(".row-item")
    if loc_node:
        loc_text = loc_node.get_text(",", strip=True)
    city, _, district = loc_text.partition(",")
    city = city.strip() or "Київ"
    district = district.strip() or None

    photos = [img.get("src") for img in soup.select("img[src]") if img.get("src")]

    return ListingMessage(
        source_url=href,
        title=title,
        price_usd=price_usd,
        price_uah=price_uah,
        currency=currency,
        city=city,
        district=district,
        photo_urls=photos,
        listing_type=listing_type,
        scraped_at=datetime.now(tz=timezone.utc),
        **chars,
    )


_CITY_TO_PATH = {
    "Київ": "kiev",
    "Львів": "lvov",
    "Одеса": "odessa",
}
_LISTING_TO_PATH = {
    ListingType.SALE: "prodaja",
    ListingType.RENT_LONG: "arenda",
    ListingType.RENT_DAILY: "posutochno-pochasovo",
}


def build_search_url(filters: ScrapeFilters) -> str:
    base = "https://dom.ria.com/uk/"
    city_path = _CITY_TO_PATH.get(filters.city or "Київ", "kiev")
    type_path = _LISTING_TO_PATH[filters.listing_type]
    rooms_path = ""
    if filters.rooms:
        rooms_path = "-" + "-".join(f"{r}-komnatnaya" for r in filters.rooms)
    return f"{base}{type_path}-kvartir-{city_path}{rooms_path}/"


def scrape_results(
    driver: _wd.Chrome, filters: ScrapeFilters, *, max_pages: int = 5
) -> Iterator[ListingMessage]:
    driver.get(build_search_url(filters))
    WebDriverWait(driver, 15).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, ".ticket-clear, [data-id]"))
    )
    page = 1
    while page <= max_pages:
        cards = driver.find_elements(By.CSS_SELECTOR, ".ticket-clear")
        for card in cards:
            html = card.get_attribute("outerHTML") or ""
            try:
                yield parse_card_html(
                    html,
                    listing_type=filters.listing_type,
                    base_url="https://dom.ria.com",
                )
            except Exception:
                continue
        if not _go_next_page(driver):
            break
        page += 1


def _go_next_page(driver: _wd.Chrome) -> bool:
    try:
        nxt = driver.find_element(
            By.CSS_SELECTOR,
            "a.page-link.next, a[rel='next'], .pagination .next a",
        )
        nxt.click()
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, ".ticket-clear"))
        )
        return True
    except Exception:
        return False
