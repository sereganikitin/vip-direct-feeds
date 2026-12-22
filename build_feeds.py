import re
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

SOURCES = (
    ("https://vipcoll.ru/feed.xml", "vipcoll-direct.yml", "Чемоданы", True),
    ("https://www.vip-collection.ru/yml.xml", "vip-collection-direct.yml", None, None),
)
THREE_PIECE_SET = re.compile(
    r"\b(?:комплект|набор)\b.{0,30}\b(?:3(?:[-‑–]х)?|тр[её]х)\s*(?:штук|предмет|чемодан)",
    re.IGNORECASE,
)


def filtered_feed(url, category_name, keep_sets):
    with urllib.request.urlopen(url, timeout=30) as response:
        catalog = ET.fromstring(response.read())

    shop = catalog.find("shop")
    if catalog.tag != "yml_catalog" or shop is None:
        raise ValueError(f"Expected a YML catalog from {url}")

    category_id, = [
        category.get("id")
        for category in shop.findall("categories/category")
        if category.text == category_name
    ] if category_name else [None]
    offers = shop.find("offers")
    if offers is None or not offers.findall("offer"):
        raise ValueError(f"No offers in source feed {url}")

    if category_name is None:
        return ET.ElementTree(catalog)

    for offer in offers.findall("offer"):
        if offer.findtext("categoryId") == category_id:
            is_set = bool(THREE_PIECE_SET.search(offer.findtext("name", "")))
            if is_set != keep_sets:
                offers.remove(offer)
    return ET.ElementTree(catalog)


def main():
    exports = [
        (filename, filtered_feed(url, category, keep_sets))
        for url, filename, category, keep_sets in SOURCES
    ]
    destination = Path("public")
    destination.mkdir(exist_ok=True)
    for filename, catalog in exports:
        catalog.write(destination / filename, encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    main()
