#!/usr/bin/env python3
"""shopify-freight-leak-auditor: Flag high-ticket Shopify SKUs set to 0g weight.

Zero external dependencies (Python 3.9+ stdlib only).
Built by PHASEKIND (https://www.phasekind.com/start) from production industrial
distribution ops (Alliance Chemical & Oakspan Supply, Austin/Taylor TX).
"""

from __future__ import annotations

import argparse
import csv
import json
import ssl
import sys
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path

UA = "shopify-freight-leak-auditor/1.0 (+https://github.com/andretaki/shopify-freight-leak-auditor)"
DIGITAL_HINTS = ("warranty", "gift card", "protection plan", "download", "ebook", "digital", "membership", "fee")


@dataclass
class LeakRow:
    price: float
    grams: int
    sku: str
    title: str
    variant: str
    url: str


def normalize_domain(raw: str) -> str:
    d = raw.strip().lower()
    for prefix in ("https://", "http://"):
        if d.startswith(prefix):
            d = d[len(prefix) :]
    return d.split("/")[0].strip()


def fetch_products(domain: str, pages: int = 2, limit: int = 250, timeout: int = 12) -> list[dict]:
    ctx = ssl.create_default_context()
    all_products: list[dict] = []
    for page in range(1, pages + 1):
        url = f"https://{domain}/products.json?limit={limit}&page={page}"
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        try:
            with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
                if resp.status != 200:
                    break
                payload = json.loads(resp.read(10_000_000).decode("utf-8", errors="replace"))
        except (urllib.error.URLError, json.JSONDecodeError, TimeoutError) as exc:
            if page == 1:
                raise RuntimeError(f"Could not read {url}: {exc}") from exc
            break
        batch = payload.get("products") or []
        if not batch:
            break
        all_products.extend(batch)
        if len(batch) < limit:
            break
    return all_products


def find_zero_weight_leaks(
    domain: str,
    products: list[dict],
    min_price: float = 250.0,
    include_digital: bool = False,
) -> list[LeakRow]:
    leaks: list[LeakRow] = []
    for p in products:
        title = (p.get("title") or "").strip()
        handle = (p.get("handle") or "").strip()
        low_title = title.lower()
        if not include_digital and any(h in low_title for h in DIGITAL_HINTS):
            continue
        for v in p.get("variants") or []:
            if not v.get("requires_shipping", True):
                continue
            try:
                price = float(v.get("price") or 0)
            except (TypeError, ValueError):
                continue
            grams = int(v.get("grams") or 0)
            if price >= min_price and grams == 0:
                leaks.append(
                    LeakRow(
                        price=price,
                        grams=grams,
                        sku=(v.get("sku") or "").strip(),
                        title=title,
                        variant=(v.get("title") or "").strip(),
                        url=f"https://{domain}/products/{handle}",
                    )
                )
    leaks.sort(key=lambda r: r.price, reverse=True)
    return leaks


def render_markdown(domain: str, total_products: int, min_price: float, leaks: list[LeakRow], top: int) -> str:
    lines = [
        f"# Shopify Zero-Weight Freight Leak Audit — `{domain}`",
        "",
        f"- **Products sampled:** {total_products}",
        f"- **Price threshold:** >= `${min_price:,.2f}`",
        f"- **Zero-weight (`0g`) shippable variants found:** **{len(leaks)}**",
        "",
    ]
    if not leaks:
        lines.append("No high-ticket zero-weight shippable variants found in sampled pages.")
        return "\n".join(lines) + "\n"

    lines.extend(["| Price | SKU | Product | Variant | URL |", "|---:|---|---|---|---|"])
    for r in leaks[:top]:
        sku = f"`{r.sku}`" if r.sku else "*(blank)*"
        lines.append(f"| ${r.price:,.2f} | {sku} | {r.title} | {r.variant} | {r.url} |")
    if len(leaks) > top:
        lines.append(f"\n*...and {len(leaks) - top} more variants.*")
    lines.extend(
        [
            "",
            "---",
            "Why this matters: When heavy or oversized SKUs sit at `0g` in Shopify, weight-based carrier rules,",
            "parcel-vs-LTL cutoffs, and free-shipping thresholds silently under-quote freight and bleed margin.",
            "",
            "Built by [PHASEKIND](https://www.phasekind.com/start) — try our live AI Phone & Quote Desk at `(737) 306-1163`.",
        ]
    )
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Audit any Shopify store's public /products.json for high-ticket 0g freight leaks."
    )
    parser.add_argument("domain", help="Store domain (e.g. yourstore.com)")
    parser.add_argument("--min-price", type=float, default=250.0, help="Minimum SKU price in USD (default: 250)")
    parser.add_argument("--pages", type=int, default=2, help="Pages of 250 products to scan (default: 2)")
    parser.add_argument("--top", type=int, default=25, help="Rows to display in Markdown output (default: 25)")
    parser.add_argument("--include-digital", action="store_true", help="Include warranties/gift cards/fees")
    parser.add_argument("--csv", type=Path, help="Optional path to export full CSV")
    parser.add_argument("--md", type=Path, help="Optional path to write Markdown report")
    args = parser.parse_args(argv)

    domain = normalize_domain(args.domain)
    products = fetch_products(domain, pages=args.pages)
    leaks = find_zero_weight_leaks(domain, products, min_price=args.min_price, include_digital=args.include_digital)
    md = render_markdown(domain, len(products), args.min_price, leaks, top=args.top)
    print(md)

    if args.md:
        args.md.write_text(md, encoding="utf-8")
    if args.csv:
        with args.csv.open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["price_usd", "grams", "sku", "title", "variant", "url"])
            for r in leaks:
                w.writerow([f"{r.price:.2f}", r.grams, r.sku, r.title, r.variant, r.url])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
