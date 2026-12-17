#!/usr/bin/env python3
"""Read prices, stock and lead-time text off vendor and used-market pages through the lab Pi rig.

The rig (CLAUDE.md, "Onshape: signing in through the browser") is a headed Chrome on a virtual display whose
traffic leaves through a lab Pi on BYU's network, with DevTools on 127.0.0.1:9222. This script attaches to that
Chrome over CDP, opens each URL in its own tab, and records what the page shows: the title, the price (JSON-LD,
meta tags, site-specific selectors, then the first dollar amounts in the text), stock and lead-time phrases, and
for eBay and LabX search pages the first listings with their prices.

It never signs in, never clicks anything but the page itself loading, and stops on any page that shows a captcha,
a bot check or a login wall (status "blocked"). Nothing is ordered and no vendor is contacted.

    python rig_read.py urls.csv reads.csv [--only ID,ID] [--shots DIR]

urls.csv columns: read_id, line, component, kind, url[, variant_hint]
variant_hint: for Shopify and WooCommerce pages with sizes or powers, a substring of the variant's name (e.g.
800W, 12"x12") that picks its price; a Shopify ?variant=<id> in the URL picks it too
kind: vendor | ebay_search | ebay_item | labx_search | labx_item | alibaba | other
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import re
import sys
import time

from playwright.sync_api import sync_playwright

CDP = "http://127.0.0.1:9222"
BLOCK_PATTERNS = [
    r"pardon our interruption", r"verify you are (a )?human", r"are you a robot", r"captcha",
    r"just a moment\.\.\.", r"attention required", r"unusual traffic", r"access denied",
    r"slide to verify", r"please slide", r"security check", r"checking your browser",
    r"failed to verify your browser", r"request blocked", r"bot detection",
    r"access has been restricted", r"detected something unusual",
]
STOCK_RE = re.compile(
    r"([^.\n]{0,80}\b(in stock|out of stock|backorder(ed)?|ships? (in|within|today|tomorrow|from)|"
    r"usually ships|delivery (by|in|time|date)|estimated delivery|lead time|available( now| today)?|"
    r"made to order|arrives|get it by|delivers|business days|working days|dispatch(ed)? (in|within)|"
    r"\d+ ?(available|sold|left))\b[^.\n]{0,80})",
    re.I)
PRICE_RE = re.compile(r"(US ?\$|USD ?|\$)\s?(\d{1,3}(?:,\d{3})*(?:\.\d{2})?|\d+(?:\.\d{2})?)")


def now_utc() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def jsonld_offers(page) -> list[dict]:
    out = []
    for raw in page.eval_on_selector_all('script[type="application/ld+json"]', "els => els.map(e => e.textContent)"):
        try:
            data = json.loads(raw)
        except Exception:
            continue
        stack = [data]
        while stack:
            d = stack.pop()
            if isinstance(d, list):
                stack.extend(d)
            elif isinstance(d, dict):
                t = d.get("@type")
                if t in ("Offer", "AggregateOffer") or (isinstance(t, list) and "Offer" in t):
                    out.append({k: d.get(k) for k in ("price", "lowPrice", "highPrice", "priceCurrency",
                                                       "availability", "sku", "mpn")})
                for v in d.values():
                    if isinstance(v, (dict, list)):
                        stack.append(v)
    return out


def meta_price(page) -> str:
    js = """() => {
      const q = s => { const e = document.querySelector(s); return e ? (e.getAttribute('content') || e.textContent || '').trim() : ''; };
      return [q('meta[property="product:price:amount"]'), q('meta[property="og:price:amount"]'),
              q('[itemprop="price"]')].filter(Boolean).join(' | ');
    }"""
    try:
        return page.evaluate(js)
    except Exception:
        return ""


def ebay_listings(page, n=12) -> list[dict]:
    js = """(n) => {
      const seen = new Set(); const out = [];
      for (const a of document.querySelectorAll('a[href*="/itm/"]')) {
        const href = a.href.split('?')[0];
        if (seen.has(href) || /\\/itm\\/123456/.test(href)) continue;
        let card = a.closest('li') || a.parentElement;
        const text = (card ? card.innerText : a.innerText || '').replace(/\\s+/g, ' ').trim();
        if (!text || /Shop on eBay/i.test(text)) continue;
        seen.add(href); out.push({url: href, text: text.slice(0, 400)});
        if (out.length >= n) break;
      }
      return out;
    }"""
    return page.evaluate(js, n)


def labx_listings(page, n=12) -> list[dict]:
    js = """(n) => {
      const seen = new Set(); const out = [];
      for (const a of document.querySelectorAll('a[href*="/item/"]')) {
        const href = a.href.split('?')[0];
        if (seen.has(href)) continue;
        // LabX puts the condition, the title and the price inside the item's own anchor
        const text = (a.innerText || '').replace(/\\s+/g, ' ').trim();
        if (!text) continue;
        seen.add(href); out.push({url: href, text: text.slice(0, 400)});
        if (out.length >= n) break;
      }
      return out;
    }"""
    return page.evaluate(js, n)


def ebay_item(page) -> dict:
    js = """() => {
      const t = s => { const e = document.querySelector(s); return e ? e.innerText.replace(/\\s+/g,' ').trim() : ''; };
      return {price: t('.x-price-primary'), title: t('h1.x-item-title__mainTitle') || t('h1'),
              condition: t('.x-item-condition-text') || t('[data-testid="x-item-condition"]'),
              shipping: t('.ux-labels-values--shipping') || t('[data-testid="ux-labels-values--shipping"]'),
              delivery: t('.ux-labels-values--deliverto') || t('[data-testid="ux-labels-values--deliverto"]'),
              location: t('.ux-labels-values--itemLocation'), ended: t('.vi-ended-msg, .d-statusmessage')};
    }"""
    try:
        return page.evaluate(js)
    except Exception:
        return {}


def shopify_variants(page) -> dict | None:
    """Shopify stores serve the product as JSON at <product path>.js; read it from the page's own origin (a plain
    GET, as the page's scripts do) to get each variant's price, not just the first one's."""
    js = """async () => {
      if (!/\\/products\\//.test(location.pathname)) return null;
      try {
        const r = await fetch(location.pathname.replace(/\\/$/, '') + '.js', {credentials: 'omit'});
        if (!r.ok) return null;
        const d = await r.json();
        if (!d || !d.variants) return null;
        return {title: d.title, variants: d.variants.map(v => ({id: v.id, title: v.title, price: v.price,
                available: v.available, sku: v.sku}))};
      } catch (e) { return null; }
    }"""
    try:
        return page.evaluate(js)
    except Exception:
        return None


def woo_variants(page) -> list | None:
    """WooCommerce product pages carry every size's price in form.variations_form[data-product_variations]."""
    js = """() => {
      const f = document.querySelector('form.variations_form');
      if (!f) return null;
      try {
        const d = JSON.parse(f.getAttribute('data-product_variations') || 'null');
        if (!d) return null;
        return d.map(v => ({attrs: Object.values(v.attributes || {}).join(' / '), price: v.display_price,
                            in_stock: v.is_in_stock, sku: v.sku || ''}));
      } catch (e) { return null; }
    }"""
    try:
        return page.evaluate(js)
    except Exception:
        return None


def _norm(t: str) -> str:
    return re.sub(r"[^a-z0-9.]", "", (t or "").lower())


def read_one(ctx, row: dict, shots: str | None) -> dict:
    rec = {k: row.get(k, "") for k in ("read_id", "line", "component", "kind", "url")}
    rec.update(read_utc=now_utc(), status="", final_url="", title="", price="", price_source="", stock_text="",
               listings="", extra="")
    page = ctx.new_page()
    try:
        resp = page.goto(row["url"], wait_until="domcontentloaded", timeout=45000)
        time.sleep(5)
        try:
            page.wait_for_load_state("networkidle", timeout=8000)
        except Exception:
            pass
        rec["final_url"] = page.url
        rec["title"] = (page.title() or "")[:200]
        body = page.inner_text("body")[:40000] if page.query_selector("body") else ""
        code = resp.status if resp else 0
        # a bot wall is a short page or a telling title; long pages often carry "protected by reCAPTCHA" in a
        # newsletter form, which is not a block
        title_hit = any(re.search(p, rec["title"].lower()) for p in BLOCK_PATTERNS)
        body_hit = len(body) < 1500 and any(re.search(p, body.lower()) for p in BLOCK_PATTERNS)
        if title_hit or body_hit or code in (403, 429):
            rec["status"] = f"blocked (HTTP {code})"
            if shots:
                page.screenshot(path=f"{shots}/{row['read_id']}.png")
            return rec
        rec["status"] = f"ok (HTTP {code})"
        kind = row.get("kind", "vendor")
        if kind == "ebay_search":
            rec["listings"] = json.dumps(ebay_listings(page), ensure_ascii=False)
        elif kind == "labx_search":
            rec["listings"] = json.dumps(labx_listings(page), ensure_ascii=False)
        elif kind == "ebay_item":
            info = ebay_item(page)
            rec["price"], rec["price_source"] = info.get("price", ""), "ebay .x-price-primary"
            rec["extra"] = json.dumps(info, ensure_ascii=False)
        hint = _norm(row.get("variant_hint", ""))
        if kind == "vendor" and "/products/" in rec["final_url"]:
            sv = shopify_variants(page)
            if sv:
                m = re.search(r"[?&]variant=(\d+)", row["url"])
                want = int(m.group(1)) if m else None
                pick = next((v for v in sv["variants"] if v["id"] == want), None) if want else None
                if pick is None and hint:
                    pick = next((v for v in sv["variants"] if hint in _norm(v["title"])), None)
                if pick is None and len(sv["variants"]) == 1:
                    pick = sv["variants"][0]
                if pick is not None:
                    rec["price"] = f"{pick['price'] / 100:.2f}"
                    rec["price_source"] = (f"Shopify variant {pick['id']} '{pick['title']}' "
                                           f"available={pick['available']} sku={pick.get('sku') or ''}")
                rec["extra"] = json.dumps({"variants": [f"{v['title']}: {v['price'] / 100:.2f}"
                                                        f"{'' if v['available'] else ' (unavailable)'}"
                                                        for v in sv["variants"]][:40]}, ensure_ascii=False)
        if kind == "vendor" and not rec["price"]:
            wv = woo_variants(page)
            if wv:
                rec["extra"] = json.dumps({"variants": [f"{v['attrs']} ({v['sku']}): {v['price']}"
                                                        f"{'' if v['in_stock'] else ' (out of stock)'}"
                                                        for v in wv][:40]}, ensure_ascii=False)
                pick = next((v for v in wv if hint and (hint in _norm(v["attrs"]) or hint in _norm(v["sku"]))),
                            None)
                if pick is not None:
                    rec["price"] = f"{float(pick['price']):.2f}"
                    rec["price_source"] = (f"WooCommerce variation '{pick['attrs']}' sku={pick['sku']} "
                                           f"in_stock={pick['in_stock']}")
        if not rec["price"] and kind not in ("ebay_search", "labx_search"):
            offers = jsonld_offers(page)
            if offers:
                o = offers[0]
                rec["price"] = str(o.get("price") or o.get("lowPrice") or "")
                rec["price_source"] = "JSON-LD offer " + json.dumps(o, ensure_ascii=False)[:300]
            if not rec["price"]:
                mp = meta_price(page)
                if mp:
                    rec["price"], rec["price_source"] = mp, "meta/itemprop"
            if not rec["price"]:
                found = [m.group(0) for m in PRICE_RE.finditer(body)][:8]
                rec["price"] = "; ".join(found)
                rec["price_source"] = "first dollar amounts in the page text" if found else "none found"
        stock = []
        for m in STOCK_RE.finditer(body):
            s = re.sub(r"\s+", " ", m.group(1)).strip()
            if s and s not in stock:
                stock.append(s)
            if len(stock) >= 6:
                break
        rec["stock_text"] = " || ".join(stock)
        if shots:
            page.screenshot(path=f"{shots}/{row['read_id']}.png")
    except Exception as e:  # network errors, timeouts
        rec["status"] = f"error: {type(e).__name__}: {str(e)[:150]}"
    finally:
        page.close()
    return rec


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("urls")
    ap.add_argument("out")
    ap.add_argument("--only", default="")
    ap.add_argument("--shots", default="")
    ap.add_argument("--pause", type=float, default=2.0)
    a = ap.parse_args()
    rows = list(csv.DictReader(open(a.urls, newline="")))
    if a.only:
        keep = set(a.only.split(","))
        rows = [r for r in rows if r["read_id"] in keep]
    fields = ["read_id", "line", "component", "kind", "url", "read_utc", "status", "final_url", "title", "price",
              "price_source", "stock_text", "listings", "extra"]
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(CDP)
        ctx = browser.contexts[0] if browser.contexts else browser.new_context()
        new = not __import__("os").path.exists(a.out)
        with open(a.out, "a", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=fields)
            if new:
                w.writeheader()
            for r in rows:
                rec = read_one(ctx, r, a.shots or None)
                w.writerow(rec)
                fh.flush()
                print(f"{rec['read_id']:>10} {rec['status'][:22]:22} {rec['price'][:40]!r:44} {rec['title'][:50]}",
                      flush=True)
                time.sleep(a.pause)
    return 0


if __name__ == "__main__":
    sys.exit(main())
