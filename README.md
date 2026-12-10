# shopify-freight-leak-auditor

**Catch high-ticket heavy SKUs silently set to `0g` weight in Shopify before they break your LTL/parcel checkout rates and free-shipping rules.**

Zero dependencies (Python 3.9+ stdlib only). Runs in 3 seconds against any public Shopify storefront.

![Shopify Zero-Weight Freight Leak Auditor Demo](./demo.gif)

---

## Why We Built This

When you run industrial or heavy-goods B2B on Shopify (pallets, drums, welders, hoses, compressors, machinery, building materials), **one missing weight field turns a profitable order into a $300–$1,200 freight loss**:

- Weight-based parcel vs. LTL cutoffs fail silently and offer ground or free shipping on 400-lb equipment.
- Carrier rate calculators default to minimum parcel weight instead of triggering pallet/LTL rules.
- Promotional *"Free Shipping Over $99"* banners apply to $5,000+ palletized machines.

In a quick sample of real US heavy-goods Shopify distributors, this script caught:
- A **$41,975 lithium order picker** (1,500 lb capacity) set to `0g`
- **$7,200 5'×5' steel welding tables** set to `0g`
- **$5,300+ industrial plasma cutters** set to `0g` alongside free-shipping banners
- **196 high-ticket industrial hose variants** (`$250–$8,141`) set to `0g` in a single catalog

---

## Quick Start

```bash
git clone https://github.com/andretaki/shopify-freight-leak-auditor.git
cd shopify-freight-leak-auditor

# Scan any Shopify store (flags shippable variants >= $250 with 0g weight)
python3 audit_shopify_weights.py yourstore.com

# Custom threshold + export full CSV & Markdown report
python3 audit_shopify_weights.py yourstore.com --min-price 500 --pages 4 --csv leaks.csv --md report.md
```

### Example Output

```markdown
# Shopify Zero-Weight Freight Leak Audit — `example-industrial.com`

- **Products sampled:** 250
- **Price threshold:** >= `$250.00`
- **Zero-weight (`0g`) shippable variants found:** **16**

| Price | SKU | Product | Variant | URL |
|---:|---|---|---|---|
| $41,975.00 | `SKU-001` | 1,500 lb Electric Order Picker | Default Title | https://example-industrial.com/... |
| $7,200.00 | `SKU-002` | 5' x 5' Steel Welding Table | Heavy Duty | https://example-industrial.com/... |
```

---

## What It Checks (and What It Ignores)

- Reads Shopify's standard `/products.json` endpoint cleanly (no scraping hacks, no credentials required).
- Filters strictly to variants where `requires_shipping == true` and `grams == 0`.
- Skips common non-physical items by default (`warranty`, `gift card`, `protection plan`, `digital`, `download`, `fee`) to avoid false alarms — pass `--include-digital` to include them.

---

## Related Open-Source Industrial Ops Tools

We built these while running two real Texas industrial distribution operations (**Alliance Chemical** in Taylor and **Oakspan Supply** in Austin):

- **[pre-speech-price-guard](https://github.com/andretaki/pre-speech-price-guard)** — Deterministic pre-speech policy gate so AI phone desks physically cannot hallucinate or speak a price.
- **[x12-isa-validator](https://github.com/andretaki/x12-isa-validator)** — Fast X12 EDI ISA/GS/ST envelope validator before bad files hit trading partners.

---

## Want the Full Live Stack Installed Inside Your Own Accounts?

We package and install the exact fixed-price systems we run daily under **[PHASEKIND](https://www.phasekind.com/start)**:
- **LTL Freight TMS, Live Checkout Rates & UPS/Carrier Claims Audit** (89% hands-off LTL booking across 583 recent shipments; $27k+/yr in carrier leaks caught on our own bills)
- **14-Day AI Phone & Quote Desk** on your existing number (zero porting, code-blocked from quoting prices) — **try to break our live 24/7 demo desk right now at `(737) 306-1163`**
- **Supervised M365 `sales@` AI Quote Desk & Shopify B2B Net 30 Portal**

MIT License.
