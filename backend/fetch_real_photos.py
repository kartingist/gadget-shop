"""Fetch real studio/product photos from Wikimedia Commons for remaining items and grade to Dark Studio 4:3."""

from __future__ import annotations

import io
from pathlib import Path

import requests
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

OUT_DIR = Path(__file__).resolve().parent.parent / "frontend" / "public" / "images" / "products"

QUERIES: dict[str, list[str]] = {
    "au-02": ["headphone amplifier DAC knob", "audio DAC amplifier"],
    "au-04": ["in-ear monitors earphones", "earphones braided cable"],
    "in-01": ["wireless gaming mouse black", "computer mouse black"],
    "in-02": ["trackball mouse", "logitech trackball"],
    "in-03": ["computer mousepad black", "desk pad keyboard"],
    "in-04": ["wacom graphics tablet pen", "drawing tablet stylus"],
    "in-05": ["3dconnexion spacemouse", "3d mouse controller"],
    "dp-01": ["4k computer monitor desk", "ips monitor black"],
    "dp-02": ["laptop external display", "flat panel display lcd"],
    "dp-03": ["thunderbolt dock usb-c", "usb-c hub aluminum"],
    "dp-04": ["led desk lamp modern", "architect desk lamp black"],
    "dp-05": ["usb-c braided cable", "usb type-c cable"],
    "pw-01": ["usb-c charger block", "gan charger usb-c"],
    "pw-02": ["power bank usb-c black", "portable charger powerbank"],
    "pw-03": ["usb-c soldering iron", "ts100 soldering iron"],
    "pw-04": ["precision screwdriver bit set", "ifixit screwdriver bits"],
    "pw-05": ["m.2 nvme ssd", "solid state drive m2"],
}

HEADERS = {"User-Agent": "ModulShopFetcher/1.0 (https://localhost; dev@modul.tech)"}


def search_wikimedia_image(query: str) -> str | None:
    params = {
        "action": "query",
        "list": "search",
        "srsearch": query,
        "srnamespace": 6,
        "srlimit": 6,
        "format": "json",
    }
    r = requests.get("https://commons.wikimedia.org/w/api.php", params=params, headers=HEADERS, timeout=10)
    r.raise_for_status()
    hits = r.json().get("query", {}).get("search", [])
    for hit in hits:
        title = hit["title"]
        if not title.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
            continue
        info_r = requests.get(
            "https://commons.wikimedia.org/w/api.php",
            params={
                "action": "query",
                "titles": title,
                "prop": "imageinfo",
                "iiprop": "url|size",
                "iiurlwidth": 960,
                "format": "json",
            },
            headers=HEADERS,
            timeout=10,
        )
        pages = info_r.json().get("query", {}).get("pages", {})
        for page in pages.values():
            ii = (page.get("imageinfo") or [{}])[0]
            url = ii.get("thumburl") or ii.get("url")
            if url and ii.get("width", 0) >= 400:
                return url
    return None


def grade_dark_studio(img: Image.Image, target_size=(800, 600)) -> Image.Image:
    img = img.convert("RGB")
    # Center crop to 4:3
    tw, th = target_size
    w, h = img.size
    target_ratio = tw / th
    cur_ratio = w / h
    if cur_ratio > target_ratio:
        new_w = int(h * target_ratio)
        left = (w - new_w) // 2
        img = img.crop((left, 0, left + new_w, h))
    else:
        new_h = int(w / target_ratio)
        top = (h - new_h) // 2
        img = img.crop((0, top, w, top + new_h))
    img = img.resize(target_size, Image.Resampling.LANCZOS)

    # Subtle contrast & studio dark vignette (#141416)
    img = ImageEnhance.Contrast(img).enhance(1.12)
    img = ImageEnhance.Brightness(img).enhance(0.88)

    vignette = Image.new("L", target_size, 0)
    draw = ImageDraw.Draw(vignette)
    draw.ellipse((-80, -60, tw + 80, th + 60), fill=255)
    vignette = vignette.filter(ImageFilter.GaussianBlur(70))

    dark_bg = Image.new("RGB", target_size, (20, 20, 22))
    return Image.composite(img, dark_bg, vignette)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for pid, q_list in QUERIES.items():
        dest = OUT_DIR / f"{pid}.jpg"
        if dest.exists():
            print(f"[SKIP] {pid} already exists")
            continue
        url = None
        for q in q_list:
            url = search_wikimedia_image(q)
            if url:
                break
        if not url:
            print(f"[WARN] No image found for {pid}")
            continue
        resp = requests.get(url, headers=HEADERS, timeout=15)
        resp.raise_for_status()
        raw = Image.open(io.BytesIO(resp.content))
        graded = grade_dark_studio(raw)
        graded.save(dest, "JPEG", quality=90)
        print(f"[OK] {pid} <- {url[:65]}...")


if __name__ == "__main__":
    main()
