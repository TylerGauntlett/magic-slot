#!/usr/bin/env python3
"""T-0102, ladder rung 2: read seller pages from a CI runner and print what each says about price and stock.

Run by .github/workflows/bom-prices.yml. Usage:
  python3 lanes/bom/read_prices.py --register              every row of release/bom/bom.csv, on its own page (T-0502)
  python3 lanes/bom/read_prices.py lanes/bom/price_urls.txt    the list: substitutes, second sellers, pages with a hint
Prints, per page: HTTP status, title, every JSON-LD / microdata / meta price with its currency and availability,
Shopify variant prices, and up to 25 page lines that hold a dollar figure or a stock word. It decides nothing:
a session reads the log and writes what the page said, with the date, into build_bom.py.
"""
import csv, html, json, pathlib, re, sys, urllib.request, urllib.error, datetime

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
STOCK = re.compile(r"(?i)in stock|out of stock|unavailable|sold out|backorder|on demand|available|ships|lead time|discontinu|notify me")
MONEY = re.compile(r"(?:US\s?)?\$\s?\d{1,4}(?:,\d{3})*\.\d{2}")


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,application/xhtml+xml",
                                               "Accept-Language": "en-US,en;q=0.9"})
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace") if e.fp else ""
    except Exception as e:  # noqa: BLE001
        return f"error {type(e).__name__}: {e}", ""


def offers(obj, out):
    if isinstance(obj, list):
        for o in obj:
            offers(o, out)
    elif isinstance(obj, dict):
        if "price" in obj or "lowPrice" in obj:
            out.append({k: obj.get(k) for k in ("name", "sku", "price", "lowPrice", "highPrice", "priceCurrency", "availability",
                                                 "inventoryLevel") if obj.get(k) is not None})
        for k, v in obj.items():
            if k in ("name", "sku", "mpn") and isinstance(v, str) and "price" not in obj:
                out.append({k: v})
            if isinstance(v, (dict, list)):
                offers(v, out)


def read(label, url, want=None):
    status, page = fetch(url)
    print(f"=== {label} {url}\nstatus: {status}  bytes: {len(page)}")
    m = re.search(r"(?is)<title[^>]*>(.*?)</title>", page)
    print("title:", html.unescape(m.group(1)).strip()[:200] if m else None)
    found = []
    for block in re.findall(r'(?is)<script[^>]+application/ld\+json[^>]*>(.*?)</script>', page):
        try:
            offers(json.loads(block.strip()), found)
        except Exception:  # noqa: BLE001
            pass
    for f in found[:20]:
        print("ld+json:", json.dumps(f)[:300])
    for m in re.finditer(r'(?i)<meta[^>]+(?:property|itemprop|name)="(og:price:amount|product:price:amount|price|og:availability|product:availability|availability)"[^>]+content="([^"]*)"', page):
        print("meta:", m.group(1), m.group(2))
    for m in re.finditer(r'(?i)itemprop="(price|availability)"[^>]*(?:content|href)="([^"]*)"', page):
        print("itemprop:", m.group(1), m.group(2))
    for m in re.finditer(r'"variants"\s*:\s*(\[.*?\])\s*[,}]', page):
        try:
            for v in json.loads(m.group(1))[:12]:
                p = v.get("price")
                p = p / 100 if isinstance(p, int) else p
                print("variant:", v.get("title") or v.get("name"), "| price", p, "| available", v.get("available"), "| sku", v.get("sku"))
            break
        except Exception:  # noqa: BLE001
            continue
    text = re.sub(r"(?is)<(script|style|noscript)[^>]*>.*?</\1>", " ", page)
    text = html.unescape(re.sub(r"(?s)<[^>]+>", "\n", text))
    lines = [re.sub(r"\s+", " ", l).strip() for l in text.splitlines()]
    lines = [l for l in lines if l and len(l) < 300]
    keep = []
    for i, l in enumerate(lines):
        if MONEY.search(l) or STOCK.search(l):
            ctx = " | ".join(lines[max(0, i - 1): i + 2])
            if ctx not in keep:
                keep.append(ctx)
    for k in keep[:25]:
        print("line:", k[:280])
    # The product's own stock box (Magento, WooCommerce, BigCommerce themes): a shop's menu can fill the 25 lines above (SparkFun).
    for m in list(re.finditer(r'(?is)<(?:div|span|p|link)[^>]+(?:class|id|title)="[^"]*(?:stock|availability|backorder)[^"]*"[^>]*>(.{0,400})', page))[:12]:
        t = re.sub(r"\s+", " ", html.unescape(re.sub(r"(?s)<[^>]*>?", " ", m.group(1)))).strip()
        if t:
            print("stock box:", t[:160])
    if want:  # a third field in the list: a regex for the lines this page must be searched for
        rx = re.compile(want)
        hits = [" | ".join(lines[max(0, i - 2): i + 3]) for i, l in enumerate(lines) if rx.search(l)]
        for h in hits[:15]:
            print("want:", h[:400])
        for m in list(rx.finditer(page))[:4]:  # also in the raw page (prices held in scripts)
            print("raw:", re.sub(r"\s+", " ", page[max(0, m.start() - 150): m.end() + 150]))
    if re.search(r"/products/[^/?#]+$", url) and "cdn/shop" in page:   # a Shopify page prints one price; its .js lists every length and pack (T-0533)
        _, js = fetch(url + ".js")
        try:
            for v in json.loads(js)["variants"][:60]:
                print("shopify:", v.get("title"), "| price", v["price"] / 100, "| available", v.get("available"), "| sku", v.get("sku"))
        except Exception as e:  # noqa: BLE001
            print("shopify: no variant list,", type(e).__name__)
    print()


def register(path=pathlib.Path(__file__).resolve().parents[2] / "release" / "bom" / "bom.csv"):
    """Each register row once, as (IDs, url, row): rows that share a page are read together."""
    pages = {}
    for r in csv.DictReader(open(path, newline="")):
        pages.setdefault(r["url"], []).append(r)
    return [("+".join(r["id"] for r in rs), url, rs) for url, rs in pages.items()]


if __name__ == "__main__":
    print("read at", datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"))
    if sys.argv[1] == "--register":
        for ids, url, rs in register():
            for r in rs:
                print(f"--- {r['id']} register: {r['unit_price_usd']} read {r['date_verified']} | {r['part'][:90]}")
            # Show the page's text round the register's own price and the seller's part number, so a log line proves the row.
            keys = {r["unit_price_usd"] for r in rs} | {r["vendor_part_no"] for r in rs if len(r["vendor_part_no"]) > 3}
            read(ids, url, "|".join(re.escape(k) for k in sorted(keys)))
        sys.exit()
    for raw in open(sys.argv[1]):
        raw = raw.strip()
        if raw and not raw.startswith("#"):
            label, url, *want = raw.split(None, 2)
            read(label, url, want[0] if want else None)
