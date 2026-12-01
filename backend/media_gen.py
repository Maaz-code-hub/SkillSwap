"""Generate lightweight local SVG carousel slides for seeded IG posts."""

from __future__ import annotations

import html
from pathlib import Path
from typing import List


UPLOADS_DIR = Path(__file__).resolve().parent / "uploads"
DEMO_MEDIA_DIR = UPLOADS_DIR / "demo"


def _make_svg(
    bg: str,
    accent: str,
    badge: str,
    title: str,
    subtitle: str,
    bullets: List[str],
    footer: str,
) -> str:
    bullet_svg = ""
    y = 285
    for b in bullets[:3]:
        safe_b = html.escape(b[:58])
        bullet_svg += (
            f'<rect x="64" y="{y}" width="672" height="54" rx="12" fill="#FFFFFF" stroke="#0F172A" stroke-width="3"/>'
            f'<text x="88" y="{y + 34}" font-family="system-ui, sans-serif" font-size="22" font-weight="700" fill="#0F172A">{safe_b}</text>'
        )
        y += 72

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="800" height="600" viewBox="0 0 800 600">
  <rect width="800" height="600" fill="{bg}"/>
  <rect x="32" y="32" width="736" height="536" rx="28" fill="#FAF8F5" stroke="#0F172A" stroke-width="6"/>
  <rect x="32" y="32" width="736" height="128" rx="24" fill="{accent}" stroke="#0F172A" stroke-width="6"/>
  <rect x="64" y="56" width="290" height="36" rx="18" fill="#0F172A"/>
  <text x="209" y="80" text-anchor="middle" font-family="system-ui, sans-serif" font-size="16" font-weight="800" fill="#FFFFFF">{html.escape(badge)}</text>
  <text x="64" y="136" font-family="system-ui, sans-serif" font-size="32" font-weight="800" fill="#FFFFFF">{html.escape(title[:36])}</text>
  <text x="64" y="218" font-family="system-ui, sans-serif" font-size="23" font-weight="700" fill="#0F172A">{html.escape(subtitle[:56])}</text>
  <text x="64" y="252" font-family="system-ui, sans-serif" font-size="16" font-weight="600" fill="#475569">Udyambag · KLS GIT Neighborhood Rescue</text>
  {bullet_svg}
  <rect x="64" y="510" width="672" height="40" rx="10" fill="#0F172A"/>
  <text x="84" y="536" font-family="system-ui, sans-serif" font-size="16" font-weight="700" fill="#FBBF24">{html.escape(footer[:64])}</text>
</svg>"""


def ensure_vendor_carousel(
    slug: str,
    vendor_name: str,
    category: str,
    landmark: str,
    score: int,
    uplift: int,
    missing_assets: List[str],
    items: List[dict],
) -> List[str]:
    """Create 3 carousel SVG slides for a vendor request post and return their /uploads URLs."""
    DEMO_MEDIA_DIR.mkdir(parents=True, exist_ok=True)
    slides = [
        (
            f"{slug}-1.svg",
            _make_svg(
                bg="#FED7AA",
                accent="#FF5500",
                badge="SLIDE 1/3 · SHOPFRONT SNAPSHOT",
                title=vendor_name,
                subtitle=f"{category} · {landmark}",
                bullets=[
                    f"Current Digital Score: {score}/100",
                    f"Potential Uplift: +Rs.{uplift:,}/week",
                    "Tap 'Rescue Kit & Audio' below for reqd.md",
                ],
                footer="Verified Udyambag Micro-Business · Swipe ->",
            ),
        ),
        (
            f"{slug}-2.svg",
            _make_svg(
                bg="#E0F2FE",
                accent="#0284C7",
                badge="SLIDE 2/3 · BLIND SPOTS & MENU",
                title="What Needs Digitizing",
                subtitle="Extracted from Shop Photo & Voice Note",
                bullets=[
                    *(missing_assets[:2] or ["Missing bilingual QR storefront"]),
                    *(
                        [f"Top Item: {items[0]['name_en']} - Rs.{items[0]['price_inr']}"]
                        if items
                        else ["Needs WhatsApp 1-tap order catalog"]
                    ),
                ],
                footer="AI Auto-Compiled reqd.md + Audio Notes Attached ->",
            ),
        ),
        (
            f"{slug}-3.svg",
            _make_svg(
                bg="#D1FAE5",
                accent="#059669",
                badge="SLIDE 3/3 · 48H SPRINT GOAL",
                title="Target Digital Deliverable",
                subtitle="Launch EN / KN / HI Storefront + QR Poster",
                bullets=[
                    "Mobile Menu + WhatsApp 1-Tap Order Builder",
                    "Instant Merchant UPI Payment QR Standee",
                    "Google Maps Pin + Campus Discount Banner",
                ],
                footer="Claim 48h Build to Earn Verified Campus Credits!",
            ),
        ),
    ]
    urls = []
    for fname, svg_content in slides:
        fpath = DEMO_MEDIA_DIR / fname
        fpath.write_text(svg_content, encoding="utf-8")
        urls.append(f"/uploads/demo/{fname}")
    return urls


def ensure_system_carousel(
    slug: str,
    title: str,
    author_handle: str,
    category: str,
    highlights: List[str],
    shops_used: int,
) -> List[str]:
    """Create 3 carousel SVG slides for a student system showcase post."""
    DEMO_MEDIA_DIR.mkdir(parents=True, exist_ok=True)
    slides = [
        (
            f"sys-{slug}-1.svg",
            _make_svg(
                bg="#EDE9FE",
                accent="#6D28D9",
                badge="SYSTEM 1/3 · READY SOLUTION",
                title=title,
                subtitle=f"Built by @{author_handle} · {category}",
                bullets=highlights[:3],
                footer=f"Live Proven System · Adopted by {shops_used} Local Shops",
            ),
        ),
        (
            f"sys-{slug}-2.svg",
            _make_svg(
                bg="#FEF3C7",
                accent="#D97706",
                badge="SYSTEM 2/3 · VENDOR FLOW",
                title="How Vendors Use This",
                subtitle="Zero coding required — 30-second setup",
                bullets=[
                    "1. Tap 'Adopt & Customize' on this post",
                    "2. Speak or upload your shop menu & prices",
                    "3. Get your own live QR Poster + WhatsApp link",
                ],
                footer="1-Click Fork & Customize in 48 Hours ->",
            ),
        ),
        (
            f"sys-{slug}-3.svg",
            _make_svg(
                bg="#DCFCE7",
                accent="#16A34A",
                badge="SYSTEM 3/3 · LIVE DEMO & DOCS",
                title="Includes reqd.md + Storefront",
                subtitle="Preview live demo & architecture notes inline",
                bullets=[
                    "English / Kannada / Hindi toggle built in",
                    "UPI Deep-Link QR + WhatsApp order tracker",
                    "Printable A4 Counter Poster included",
                ],
                footer="Open Live Demo or Tap Adopt & Customize!",
            ),
        ),
    ]
    urls = []
    for fname, svg_content in slides:
        fpath = DEMO_MEDIA_DIR / fname
        fpath.write_text(svg_content, encoding="utf-8")
        urls.append(f"/uploads/demo/{fname}")
    return urls
