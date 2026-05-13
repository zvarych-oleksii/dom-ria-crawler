from pathlib import Path

from common.messages import Currency, ListingType
from scraper.dom_ria import parse_card_html

FIXTURE = Path(__file__).parent / "fixtures" / "dom_ria_card.html"


def test_parse_card_extracts_fields():
    html = FIXTURE.read_text(encoding="utf-8")
    card = parse_card_html(
        html, listing_type=ListingType.SALE, base_url="https://dom.ria.com"
    )
    assert card.source_url.endswith("1234567.html")
    assert "Шевченківський" in card.title
    assert card.price_usd == 85000
    assert card.currency == Currency.USD
    assert card.rooms == 2
    assert card.area_total == 56.0
    assert card.floor == 3
    assert card.floors_total == 9
    assert card.city == "Київ"
    assert card.district == "Шевченківський"
    assert card.photo_urls
