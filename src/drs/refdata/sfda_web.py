"""Saudi trade names from SFDA's public Drugs List page (sfda.gov.sa/en/drugs-list), which replaced the
Excel download. One scientific-name search per drug, read page by page like a person would, with a
pause between requests. We read the public page only, not the web service behind it."""
from __future__ import annotations

import html
import re
import time
import urllib.parse
import urllib.request
from typing import Callable

URL = "https://www.sfda.gov.sa/en/drugs-list"
_ROW = re.compile(r'<tr class="(?:odd|even)">(.*?)</tr>', re.S)
_CELL = re.compile(r"<td>(.*?)</td>", re.S)
_REG = re.compile(r"[?&]amp;id=([^&\"]+)|[?&]id=([^&\"]+)")


def http_text(url: str, timeout: float = 40) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "dr-s refdata (synthetic demo)"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")


def rows(page_html: str) -> list[dict]:
    out = []
    for r in _ROW.findall(page_html):
        cells = [html.unescape(re.sub(r"<[^>]+>", "", c)).strip() for c in _CELL.findall(r)]
        if len(cells) < 5:
            continue
        reg = _REG.search(r)
        out.append({"scientific": cells[0], "trade": cells[1], "trade_ar": "", "strength": cells[2], "form": cells[3],
                    "price": cells[4], "register": (reg.group(1) or reg.group(2)) if reg else "", "status": ""})
    return out


def search(scientific: str, get: Callable[[str], str] = http_text, max_pages: int = 40, pause: float = 0.5) -> list[dict]:
    """Every row for this scientific name, across result pages. Stops at an empty or repeated page."""
    found, seen = [], set()
    for page in range(max_pages):
        q = urllib.parse.urlencode({"ScientificName": scientific, **({"page": page} if page else {})})
        batch = rows(get(f"{URL}?{q}"))
        keys = {(b["trade"], b["strength"], b["register"]) for b in batch}
        if not batch or keys <= seen:
            break
        seen |= keys
        found += batch
        time.sleep(pause)
    return found
