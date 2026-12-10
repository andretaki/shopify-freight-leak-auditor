"""Unit tests for shopify-freight-leak-auditor."""

from audit_shopify_weights import find_zero_weight_leaks, normalize_domain, render_markdown


def test_normalize_domain() -> None:
    assert normalize_domain("https://ExampleStore.com/collections/all") == "examplestore.com"
    assert normalize_domain("http://shop.test/") == "shop.test"


def test_flags_only_shippable_zero_gram_high_ticket() -> None:
    sample = [
        {
            "title": "Heavy Steel Welding Table",
            "handle": "welding-table",
            "variants": [
                {"price": "7200.00", "grams": 0, "sku": "TBL-1", "title": "5x5", "requires_shipping": True},
                {"price": "7200.00", "grams": 450000, "sku": "TBL-2", "title": "Weighed", "requires_shipping": True},
            ],
        },
        {
            "title": "Extended Warranty Plan",
            "handle": "warranty",
            "variants": [
                {"price": "599.00", "grams": 0, "sku": "WRN-1", "title": "3 Year", "requires_shipping": True},
            ],
        },
        {
            "title": "Small Bracket",
            "handle": "bracket",
            "variants": [
                {"price": "45.00", "grams": 0, "sku": "BRK-1", "title": "Default", "requires_shipping": True},
            ],
        },
        {
            "title": "Digital CAD License",
            "handle": "cad",
            "variants": [
                {"price": "999.00", "grams": 0, "sku": "CAD-1", "title": "Seat", "requires_shipping": False},
            ],
        },
    ]
    leaks = find_zero_weight_leaks("shop.test", sample, min_price=250.0)
    assert len(leaks) == 1
    assert leaks[0].sku == "TBL-1"
    md = render_markdown("shop.test", 4, 250.0, leaks, top=10)
    assert "$7,200.00" in md
    assert "TBL-1" in md
