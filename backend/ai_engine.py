"""AI Audit & Storefront Scaffolding Engine (Groq Live + Deterministic Smart Fallback)."""

from __future__ import annotations

import hashlib
import json
import os
import re
from typing import Any, Dict, List, Optional
import httpx


GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
TEXT_MODEL = "llama-3.3-70b-versatile"
VISION_MODEL = "llama-3.2-11b-vision-preview"


def slugify(text: str) -> str:
    """Convert shop name to a clean URL slug."""
    cleaned = re.sub(r"[^a-zA-Z0-9\s-]", "", text.lower()).strip()
    slug = re.sub(r"[\s_-]+", "-", cleaned)
    return slug or "local-shop"


def detect_language(text: str, hint: Optional[str] = None) -> str:
    """Detect Kannada, Hindi/Marathi (Devanagari), or English from transcript."""
    if hint and hint in {"kn", "hi", "mr", "en"}:
        return hint
    if re.search(r"[\u0C80-\u0CFF]", text):
        return "kn"
    if re.search(r"[\u0900-\u097F]", text):
        # Heuristic: Marathi common markers
        if any(w in text for w in ["आहे", "आणि", "रुपये", "येथे", "भाऊ", "कांदा"]):
            return "mr"
        return "hi"
    lowered = text.lower()
    if any(w in lowered for w in ["namaskara", "bisi", "anna", "oota", "beku", "belagavi", "kelsa"]):
        return "kn"
    if any(w in lowered for w in ["bhaiya", "chai", "nashta", "dukaan", "khana", "sasta"]):
        return "hi"
    return "en"


def _infer_category(text: str, explicit: Optional[str] = None) -> str:
    if explicit and explicit.strip():
        return explicit.strip()
    t = text.lower()
    if any(k in t for k in ["mess", "tiffin", "thali", "chai", "poha", "idli", "dosa", "roti", "tea", "snack", "food", "bakery", "juice", "ಮೆಸ್", "ತಿಂಡಿ", "चाय", "पोहा", "टिफिन"]):
        return "Food & Tiffin"
    if any(k in t for k in ["xerox", "print", "spiral", "binding", "stationery", "lamination", "notes", "book", "झेरॉक्स", "प्रिंट"]):
        return "Stationery & Print"
    if any(k in t for k in ["tailor", "stitch", "blouse", "alteration", "uniform", "kurta", "silai", "ಟೈಲರ್", "टेलर"]):
        return "Tailoring & Apparel"
    if any(k in t for k in ["cycle", "ev", "scooter", "puncture", "repair", "mechanic", "bike", "service", "ಸೈಕಲ್", "रिपेयर"]):
        return "Repair & EV"
    if any(k in t for k in ["kirana", "grocery", "dairy", "milk", "rice", "provision", "mart"]):
        return "Grocery & Kirana"
    if any(k in t for k in ["mobile", "laptop", "charger", "screen", "electronics", "sim"]):
        return "Electronics & Mobile"
    return "Neighborhood Micro-Business"


CATEGORY_PRESETS: Dict[str, Dict[str, Any]] = {
    "Food & Tiffin": {
        "accent_color": "#FF5500",
        "tags": ["QR Digital Menu", "WhatsApp Catalog", "UPI Promo Kit", "Google Maps SEO"],
        "missing_assets": [
            "Scannable QR table/counter menu in EN + ಕನ್ನಡ + हिंदी",
            "WhatsApp 1-tap hostel pre-order link before 12 PM rush",
            "Google Maps pin with student combo photos & opening hours",
            "Printed UPI standee with 10% KLS GIT student combo offer",
        ],
        "tagline_en": "Fresh home-style meals & hot snacks near KLS GIT, Udyambag",
        "tagline_kn": "KLS GIT ಹತ್ತಿರ ತಾಜಾ ಮನೆಯೂಟ ಮತ್ತು ಬಿಸಿ ತಿಂಡಿಗಳು",
        "tagline_hi": "KLS GIT के पास ताज़ा घर जैसा खाना और गरमागरम नाश्ता",
        "items": [
            {
                "id": "item-1",
                "category_en": "Daily Specials",
                "category_kn": "ದಿನದ ವಿಶೇಷ",
                "category_hi": "आज का स्पेशल",
                "name_en": "Full Student Thali / Meal",
                "name_kn": "ವಿದ್ಯಾರ್ಥಿ ಪೂರ್ಣ ಊಟ",
                "name_hi": "फुल स्टूडेंट थाली",
                "description_en": "2 chapatis, rice, dal, sabzi, buttermilk & pickle",
                "price_inr": 75,
                "popular": True,
                "available": True,
            },
            {
                "id": "item-2",
                "category_en": "Quick Bites",
                "category_kn": "ತ್ವರಿತ ತಿಂಡಿ",
                "category_hi": "झटपट नाश्ता",
                "name_en": "Belagavi Kanda Poha + Ginger Chai",
                "name_kn": "ಬೆಳಗಾವಿ ಕಾಂದಾ ಪೋಹಾ + ಶುಂಠಿ ಚಹಾ",
                "name_hi": "बेलगावी कांदा पोहा + अदरक चाय",
                "description_en": "Steaming hot morning combo with crispy sev & lemon",
                "price_inr": 35,
                "popular": True,
                "available": True,
            },
            {
                "id": "item-3",
                "category_en": "Beverages",
                "category_kn": "ಪಾನೀಯಗಳು",
                "category_hi": "पेय पदार्थ",
                "name_en": "Special Masala Chai (Flask / Cup)",
                "name_kn": "ಸ್ಪೆಷಲ್ ಮಸಾಲಾ ಚಹಾ",
                "name_hi": "स्पेशल मसाला चाय",
                "description_en": "Brewed fresh with cardamom & crushed ginger",
                "price_inr": 15,
                "popular": False,
                "available": True,
            },
            {
                "id": "item-4",
                "category_en": "Evening Combos",
                "category_kn": "ಸಂಜೆ ಕಾಂಬೊ",
                "category_hi": "शाम का कॉम्बो",
                "name_en": "Crispy Mirchi Bhajji & Bun Maska",
                "name_kn": "ಮೆಣಸಿನಕಾಯಿ ಬಜ್ಜಿ ಮತ್ತು ಬನ್ ಮಸ್ಕಾ",
                "name_hi": "मिर्ची भज्जी और बन मस्का",
                "description_en": "Campus evening favorite served hot with green chutney",
                "price_inr": 40,
                "popular": True,
                "available": True,
            },
        ],
    },
    "Stationery & Print": {
        "accent_color": "#0EA5E9",
        "tags": ["WhatsApp Catalog", "QR Digital Menu", "UPI Promo Kit", "Google Maps SEO"],
        "missing_assets": [
            "WhatsApp PDF-to-Print dropbox link to avoid exam-week queues",
            "Transparent ₹/page price chart QR poster for lab manuals & theses",
            "Google Maps listing with 'Open till 9:30 PM' & KLS GIT landmark tags",
            "UPI instant-pay sticker for rapid printout pickup",
        ],
        "tagline_en": "Fast Xerox, Lab Record Binding & Project Prints — Zero Queue",
        "tagline_kn": "ವೇಗದ ಜೆರಾಕ್ಸ್, ಲ್ಯಾಬ್ ರೆಕಾರ್ಡ್ ಬೈಂಡಿಂಗ್ ಮತ್ತು ಪ್ರಾಜೆಕ್ಟ್ ಪ್ರಿಂಟ್ಸ್",
        "tagline_hi": "तेज़ ज़ेरॉक्स, लैब रिकॉर्ड बाइंडिंग और प्रोजेक्ट प्रिंट्स",
        "items": [
            {
                "id": "item-1",
                "category_en": "Printing & Xerox",
                "category_kn": "ಪ್ರಿಂಟಿಂಗ್ ಮತ್ತು ಜೆರಾಕ್ಸ್",
                "category_hi": "प्रिंटिंग और ज़ेरॉक्स",
                "name_en": "B&W Double-Sided Print (per page)",
                "name_kn": "ಕಪ್ಪು-ಬಿಳುಪು ಎರಡೂ ಬದಿ ಪ್ರಿಂಟ್",
                "name_hi": "ब्लैक एंड व्हाइट डबल-साइड प्रिंट",
                "description_en": "Crisp 75 GSM paper — send PDF on WhatsApp before walking in",
                "price_inr": 2,
                "popular": True,
                "available": True,
            },
            {
                "id": "item-2",
                "category_en": "Binding & Thesis",
                "category_kn": "ಬೈಂಡಿಂಗ್ ಮತ್ತು ಥೀಸಿಸ್",
                "category_hi": "बाइंडिंग और थीसिस",
                "name_en": "Spiral Binding + Transparent Cover",
                "name_kn": "ಸ್ಪೈರಲ್ ಬೈಂಡಿಂಗ್ + ಪಾರದರ್ಶಕ ಕವರ್",
                "name_hi": "स्पाइरल बाइंडिंग + ट्रांसपेरेंट कवर",
                "description_en": "Ready in 5 minutes for project reports & lab journals",
                "price_inr": 35,
                "popular": True,
                "available": True,
            },
            {
                "id": "item-3",
                "category_en": "Color & Posters",
                "category_kn": "ಕಲರ್ ಪ್ರಿಂಟ್",
                "category_hi": "कलर प्रिंट",
                "name_en": "A4 Glossy Color Print / Certificate",
                "name_kn": "A4 ಗ್ಲಾಸಿ ಕಲರ್ ಪ್ರಿಂಟ್",
                "name_hi": "A4 ग्लॉसी कलर प्रिंट",
                "description_en": "High-DPI inkjet for hackathon certificates & resumes",
                "price_inr": 15,
                "popular": False,
                "available": True,
            },
        ],
    },
    "Tailoring & Apparel": {
        "accent_color": "#8B5CF6",
        "tags": ["WhatsApp Catalog", "Google Maps SEO", "QR Digital Menu", "UPI Promo Kit"],
        "missing_assets": [
            "WhatsApp photo-booking slot for urgent hostel alterations",
            "QR rate card outside shop with transparent turnaround times",
            "Google Maps photos showing uniform & blazer tailoring work",
            "UPI advance booking QR for festive & placement-season orders",
        ],
        "tagline_en": "Same-day alterations, formal blazer fit & custom stitching",
        "tagline_kn": "ಒಂದೇ ದಿನದಲ್ಲಿ ಆಲ್ಟರೇಷನ್ ಮತ್ತು ಕಸ್ಟಮ್ ಸ್ಟಿಚಿಂಗ್",
        "tagline_hi": "सेम-डे अल्टरेशन, ब्लेज़र फिटिंग और कस्टम सिलाई",
        "items": [
            {
                "id": "item-1",
                "category_en": "Express Alterations",
                "category_kn": "ತ್ವರಿತ ಆಲ್ಟರೇಷನ್",
                "category_hi": "एक्सप्रेस अल्टरेशन",
                "name_en": "Jeans / Trouser Length & Waist Fit",
                "name_kn": "ಜೀನ್ಸ್ / ಪ್ಯಾಂಟ್ ಫಿಟ್ಟಿಂಗ್",
                "category_desc": "",
                "name_hi": "जींस / ट्राउज़र फिटिंग",
                "description_en": "Same-day 3-hour turnaround for college & placement wear",
                "price_inr": 80,
                "popular": True,
                "available": True,
            },
            {
                "id": "item-2",
                "category_en": "Custom Stitching",
                "category_kn": "ಕಸ್ಟಮ್ ಸ್ಟಿಚಿಂಗ್",
                "category_hi": "कस्टम सिलाई",
                "name_en": "Placement Formal Shirt / Kurta Tailoring",
                "name_kn": "ಫಾರ್ಮಲ್ ಶರ್ಟ್ / ಕುರ್ತಾ ಸ್ಟಿಚಿಂಗ್",
                "name_hi": "फॉर्मल शर्ट / कुर्ता सिलाई",
                "description_en": "Precision measured fit with reinforced collar & cuffs",
                "price_inr": 450,
                "popular": True,
                "available": True,
            },
            {
                "id": "item-3",
                "category_en": "Repairs",
                "category_kn": "ರಿಪೇರಿ",
                "category_hi": "रिपेयर",
                "name_en": "Backpack Zip & Lab Coat Repair",
                "name_kn": "ಬ್ಯಾಗ್ ಜಿಪ್ ಮತ್ತು ಲ್ಯಾಬ್ ಕೋಟ್ ರಿಪೇರಿ",
                "name_hi": "बैग ज़िप और लैब कोट रिपेयर",
                "description_en": "Heavy-duty slider replacement while you wait",
                "price_inr": 60,
                "popular": False,
                "available": True,
            },
        ],
    },
    "Repair & EV": {
        "accent_color": "#10B981",
        "tags": ["Google Maps SEO", "WhatsApp Catalog", "UPI Promo Kit", "QR Digital Menu"],
        "missing_assets": [
            "WhatsApp SOS puncture & battery-check ping near GIT campus road",
            "Google Maps 'EV Charging & Cycle Repair' searchable keywords",
            "Transparent spare-parts & service QR menu card",
            "UPI instant payment QR with digital service receipt",
        ],
        "tagline_en": "Quick Cycle, Two-Wheeler & EV Scooter Rescue in Udyambag",
        "tagline_kn": "ಉದ್ಯಮಬಾಗ್‌ನಲ್ಲಿ ವೇಗದ ಸೈಕಲ್ ಮತ್ತು ಇವಿ ಸ್ಕೂಟರ್ ರಿಪೇರಿ",
        "tagline_hi": "उद्यमबाग में तेज़ साइकिल और ईवी स्कूटर रिपेयर",
        "items": [
            {
                "id": "item-1",
                "category_en": "Emergency Rescue",
                "category_kn": "ತುರ್ತು ಸೇವೆ",
                "category_hi": "आपातकालीन सेवा",
                "name_en": "Tubeless Puncture Fix & Nitrogen Top-Up",
                "name_kn": "ಟ್ಯೂಬ್‌ಲೆಸ್ ಪಂಕ್ಚರ್ ರಿಪೇರಿ",
                "name_hi": "ट्यूबलेस पंचर रिपेयर",
                "description_en": "15-minute roadside or shop service near KLS GIT gate",
                "price_inr": 90,
                "popular": True,
                "available": True,
            },
            {
                "id": "item-2",
                "category_en": "EV & Scooter Care",
                "category_kn": "ಇವಿ ಮತ್ತು ಸ್ಕೂಟರ್ ಸೇವೆ",
                "category_hi": "ईवी और स्कूटर केयर",
                "name_en": "EV Brake Pad Check & Fast Charge Top-Up",
                "name_kn": "ಇವಿ ಬ್ರೇಕ್ ಮತ್ತು ಫಾಸ್ಟ್ ಚಾರ್ಜ್",
                "name_hi": "ईवी ब्रेक चेक और फास्ट चार्ज",
                "description_en": "Includes 30-min 15A socket boost & brake tensioning",
                "price_inr": 120,
                "popular": True,
                "available": True,
            },
            {
                "id": "item-3",
                "category_en": "Bicycle Tune-Up",
                "category_kn": "ಸೈಕಲ್ ಟ್ಯೂನ್-ಅಪ್",
                "category_hi": "साइकिल ट्यून-अप",
                "name_en": "Full Gear Cycle Wash, Chain Lube & Truing",
                "name_kn": "ಸೈಕಲ್ ವಾಶ್ ಮತ್ತು ಚೈನ್ ಲೂಬ್",
                "name_hi": "फुल साइकिल वॉश और चेन ल्यूब",
                "description_en": "Smooth morning commute setup for hostel riders",
                "price_inr": 150,
                "popular": False,
                "available": True,
            },
        ],
    },
}


def _extract_custom_items_from_transcript(transcript: str) -> List[Dict[str, Any]]:
    """Parse explicit 'Item Name - ₹50' or 'Item Name 50rs' lines if present in transcript."""
    items: List[Dict[str, Any]] = []
    # Match patterns like "Masala Chai - 15", "Poha ₹25", "Spiral Binding Rs 40"
    pattern = re.compile(
        r"([A-Za-z][A-Za-z0-9 &/+]{2,40}?)\s*(?:-|–|:|@)?\s*(?:₹|rs\.?|inr)?\s*(\d{1,4})(?:\s*(?:rs|inr|₹|/-))?",
        re.IGNORECASE,
    )
    seen = set()
    for idx, match in enumerate(pattern.finditer(transcript)):
        raw_name = match.group(1).strip(" ,.-:")
        price = int(match.group(2))
        if price <= 0 or price > 9999 or len(raw_name) < 3:
            continue
        # Skip false positives like "10 years" or "2026"
        if any(bad in raw_name.lower() for bad in ["year", "since", "road", "gate", "phone", "call", "am", "pm", "score"]):
            continue
        key = raw_name.lower()
        if key in seen:
            continue
        seen.add(key)
        items.append(
            {
                "id": f"custom-{idx + 1}",
                "category_en": "Featured Menu",
                "category_kn": "ಪ್ರಮುಖ ಮೆನು",
                "category_hi": "मुख्य मेनू",
                "name_en": raw_name.title(),
                "name_kn": raw_name.title(),
                "name_hi": raw_name.title(),
                "description_en": "Extracted directly from vendor menu / voice intake",
                "price_inr": price,
                "popular": idx < 2,
                "available": True,
            }
        )
        if len(items) >= 6:
            break
    return items


def _smart_fallback_audit(
    vendor_name: Optional[str],
    owner_name: Optional[str],
    category: Optional[str],
    neighborhood: str,
    landmark: str,
    phone: str,
    upi_id: Optional[str],
    language: Optional[str],
    transcript: str,
    has_image: bool,
) -> Dict[str, Any]:
    """Deterministic high-quality fallback engine when GROQ_API_KEY is absent or unavailable."""
    combined_text = f"{vendor_name or ''} {category or ''} {transcript or ''}".strip()
    inferred_cat = _infer_category(combined_text, category)
    preset = CATEGORY_PRESETS.get(inferred_cat, CATEGORY_PRESETS["Food & Tiffin"])
    lang = detect_language(transcript or "", language)

    # Derive shop name if omitted
    resolved_name = (vendor_name or "").strip()
    if not resolved_name:
        m = re.search(r"(?:shop|store|mess|center|corner|studio|name)\s*(?:is|:)?\s*([A-Z][A-Za-z0-9 &' -]{3,35})", transcript or "")
        if m:
            resolved_name = m.group(1).strip()
        elif inferred_cat == "Food & Tiffin":
            resolved_name = "Udyambag Home Mess & Chai Point"
        elif inferred_cat == "Stationery & Print":
            resolved_name = "Campus Express Xerox & Binding"
        elif inferred_cat == "Tailoring & Apparel":
            resolved_name = "Navaratna Express Tailors"
        elif inferred_cat == "Repair & EV":
            resolved_name = "Belagavi EV & Cycle Rescue"
        else:
            resolved_name = "Udyambag Neighborhood Store"

    slug_base = slugify(resolved_name)
    resolved_upi = (upi_id or f"{slug_base.replace('-', '')[:14]}@okicici").lower()

    extracted_items = _extract_custom_items_from_transcript(transcript or "")
    storefront_items = extracted_items if len(extracted_items) >= 2 else preset["items"]

    # Deterministic score based on digital readiness signals in input
    score = 22
    if phone and len(phone) >= 10:
        score += 8
    if upi_id:
        score += 10
    if has_image:
        score += 5
    if len(transcript or "") > 60:
        score += 4
    visibility_score = min(max(score, 18), 48)
    weekly_uplift = 2800 + (100 - visibility_score) * 45

    checklist = [
        {"id": "chk-1", "title": "Verify shop pin & opening hours on Google Maps", "done": False, "category": "Google Maps SEO"},
        {"id": "chk-2", "title": "Review AI-generated EN/KN/HI storefront prices with owner", "done": False, "category": "QR Digital Menu"},
        {"id": "chk-3", "title": "Test 1-tap WhatsApp order & UPI QR payment flow live", "done": False, "category": "WhatsApp Catalog"},
        {"id": "chk-4", "title": "Print & laminate A4 Shop QR Poster at counter", "done": False, "category": "UPI Promo Kit"},
    ]

    return {
        "ai_mode": "smart_fallback",
        "vendor_name": resolved_name,
        "owner_name": owner_name or "Local Proprietor",
        "category": inferred_cat,
        "neighborhood": neighborhood or "Udyambag, Belagavi",
        "landmark": landmark or "Near KLS GIT Gate, Udyambag",
        "phone": phone or "919845011223",
        "upi_id": resolved_upi,
        "language_detected": lang,
        "visibility_score": visibility_score,
        "estimated_weekly_uplift_inr": weekly_uplift,
        "missing_assets": preset["missing_assets"],
        "recommended_tags": preset["tags"],
        "audit_summary": {
            "ai_mode": "smart_fallback",
            "headline": f"{resolved_name} scores {visibility_score}/100 in campus digital discoverability.",
            "strengths": [
                f"Strong footfall potential near {landmark or 'KLS GIT Campus'}",
                "High repeat-purchase category for hostel & day-scholar students",
            ],
            "blind_spots": preset["missing_assets"][:3],
            "quick_wins": [
                "Deploy bilingual QR storefront poster at counter within 48 hours",
                "Enable WhatsApp pre-order bundle to cut peak-hour wait times",
            ],
        },
        "sprint_title": f"{resolved_name} — 48h Digital Storefront & QR Rescue",
        "sprint_description": (
            f"Rescue sprint for {resolved_name} ({inferred_cat}) near {landmark}. "
            f"Goal: launch mobile QR menu, WhatsApp ordering, and UPI promo kit to unlock ~₹{weekly_uplift:,}/week uplift."
        ),
        "checklist": checklist,
        "storefront": {
            "tagline_en": preset["tagline_en"],
            "tagline_kn": preset["tagline_kn"],
            "tagline_hi": preset["tagline_hi"],
            "accent_color": preset["accent_color"],
            "open_hours": "7:30 AM – 9:30 PM",
            "promo_banner_en": "10% Student Discount with KLS GIT ID!",
            "promo_banner_kn": "KLS GIT ವಿದ್ಯಾರ್ಥಿಗಳಿಗೆ 10% ರಿಯಾಯಿತಿ!",
            "promo_banner_hi": "KLS GIT छात्रों के लिए 10% विशेष छूट!",
            "items": storefront_items,
        },
    }


def _strip_json_fences(raw: str) -> str:
    cleaned = raw.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
        cleaned = re.sub(r"\s*```$", "", cleaned)
    return cleaned.strip()


async def run_shop_audit(
    vendor_name: Optional[str],
    owner_name: Optional[str],
    category: Optional[str],
    neighborhood: str,
    landmark: str,
    phone: str,
    upi_id: Optional[str],
    language: Optional[str],
    transcript: str,
    image_base64: Optional[str] = None,
) -> Dict[str, Any]:
    """Run AI Digital Blind-Spot Audit via Groq API with seamless Smart Fallback."""
    api_key = os.getenv("GROQ_API_KEY", "").strip()
    if not api_key or api_key.startswith("gsk_demo") or api_key == "your_groq_api_key_here":
        return _smart_fallback_audit(
            vendor_name=vendor_name,
            owner_name=owner_name,
            category=category,
            neighborhood=neighborhood,
            landmark=landmark,
            phone=phone,
            upi_id=upi_id,
            language=language,
            transcript=transcript,
            has_image=bool(image_base64),
        )

    system_prompt = (
        "You are SkillSwap Street's AI Co-Founder for neighborhood micro-businesses in Belagavi (around KLS GIT / Udyambag). "
        "Analyze the vendor's voice transcript (Kannada, Hindi, Marathi, or English) and/or shopfront/menu photo, "
        "and return STRICT JSON ONLY matching this schema:\n"
        "{\n"
        '  "vendor_name": string,\n'
        '  "category": string,\n'
        '  "language_detected": "kn"|"hi"|"mr"|"en",\n'
        '  "visibility_score": integer (15-65),\n'
        '  "estimated_weekly_uplift_inr": integer (1500-9500),\n'
        '  "missing_assets": [string, ... (4 items)],\n'
        '  "recommended_tags": [string, ... (subset of "WhatsApp Catalog", "QR Digital Menu", "UPI Promo Kit", "Google Maps SEO")],\n'
        '  "headline": string,\n'
        '  "strengths": [string, string],\n'
        '  "quick_wins": [string, string],\n'
        '  "sprint_title": string,\n'
        '  "sprint_description": string,\n'
        '  "tagline_en": string,\n'
        '  "tagline_kn": string (Kannada script),\n'
        '  "tagline_hi": string (Devanagari script),\n'
        '  "items": [\n'
        '    {"id": "item-1", "category_en": string, "category_kn": string, "category_hi": string, '
        '"name_en": string, "name_kn": string, "name_hi": string, "description_en": string, '
        '"price_inr": integer, "popular": boolean, "available": true}\n'
        "  ]\n"
        "}"
    )

    user_text = (
        f"Vendor name hint: {vendor_name or 'Unknown'}\n"
        f"Category hint: {category or 'Auto-detect'}\n"
        f"Neighborhood: {neighborhood}, Landmark: {landmark}\n"
        f"Transcript / Menu notes: {transcript or 'Photo-only intake'}"
    )

    use_vision = bool(image_base64)
    model = VISION_MODEL if use_vision else TEXT_MODEL

    if use_vision:
        img_url = image_base64 if image_base64.startswith("data:") else f"data:image/jpeg;base64,{image_base64}"
        user_content: Any = [
            {"type": "text", "text": user_text},
            {"type": "image_url", "image_url": {"url": img_url}},
        ]
    else:
        user_content = user_text

    payload = {
        "model": model,
        "temperature": 0.25,
        "max_tokens": 1400,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content},
        ],
    }
    if not use_vision:
        payload["response_format"] = {"type": "json_object"}

    try:
        async with httpx.AsyncClient(timeout=20.0) as client:
            resp = await client.post(
                GROQ_API_URL,
                headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
                json=payload,
            )
            resp.raise_for_status()
            data = resp.json()
            raw_content = data["choices"][0]["message"]["content"]
            parsed = json.loads(_strip_json_fences(raw_content))

        fallback = _smart_fallback_audit(
            vendor_name=parsed.get("vendor_name") or vendor_name,
            owner_name=owner_name,
            category=parsed.get("category") or category,
            neighborhood=neighborhood,
            landmark=landmark,
            phone=phone,
            upi_id=upi_id,
            language=parsed.get("language_detected") or language,
            transcript=transcript,
            has_image=bool(image_base64),
        )
        # Overlay Groq-generated rich fields onto validated base structure
        fallback["ai_mode"] = f"groq_live:{model}"
        fallback["visibility_score"] = int(parsed.get("visibility_score", fallback["visibility_score"]))
        fallback["estimated_weekly_uplift_inr"] = int(
            parsed.get("estimated_weekly_uplift_inr", fallback["estimated_weekly_uplift_inr"])
        )
        if parsed.get("missing_assets"):
            fallback["missing_assets"] = parsed["missing_assets"][:4]
        if parsed.get("recommended_tags"):
            fallback["recommended_tags"] = parsed["recommended_tags"][:4]
        fallback["audit_summary"].update(
            {
                "ai_mode": f"groq_live:{model}",
                "headline": parsed.get("headline", fallback["audit_summary"]["headline"]),
                "strengths": parsed.get("strengths", fallback["audit_summary"]["strengths"]),
                "blind_spots": parsed.get("missing_assets", fallback["missing_assets"])[:3],
                "quick_wins": parsed.get("quick_wins", fallback["audit_summary"]["quick_wins"]),
            }
        )
        fallback["sprint_title"] = parsed.get("sprint_title", fallback["sprint_title"])
        fallback["sprint_description"] = parsed.get("sprint_description", fallback["sprint_description"])
        if parsed.get("tagline_en"):
            fallback["storefront"]["tagline_en"] = parsed["tagline_en"]
        if parsed.get("tagline_kn"):
            fallback["storefront"]["tagline_kn"] = parsed["tagline_kn"]
        if parsed.get("tagline_hi"):
            fallback["storefront"]["tagline_hi"] = parsed["tagline_hi"]
        if isinstance(parsed.get("items"), list) and len(parsed["items"]) >= 2:
            fallback["storefront"]["items"] = parsed["items"]
        return fallback

    except Exception:
        # Seamless fallback when Groq is rate-limited, offline, or returns malformed output
        return _smart_fallback_audit(
            vendor_name=vendor_name,
            owner_name=owner_name,
            category=category,
            neighborhood=neighborhood,
            landmark=landmark,
            phone=phone,
            upi_id=upi_id,
            language=language,
            transcript=transcript,
            has_image=bool(image_base64),
        )


def mask_phone(phone: str) -> str:
    """Mask vendor phone on public IG feed cards to protect against spam."""
    digits = re.sub(r"\D", "", phone or "")
    if len(digits) < 4:
        return "+91 ••••• ••000"
    return f"+91 ••••• ••{digits[-3:]}"


def generate_reqd_md(audit_result: Dict[str, Any], transcript: str = "") -> str:
    """Auto-compile a clean reqd.md specification from vendor photos & voice note."""
    name = audit_result.get("vendor_name", "Neighborhood Shop")
    category = audit_result.get("category", "Micro-Business")
    landmark = audit_result.get("landmark", "Udyambag, Belagavi")
    score = audit_result.get("visibility_score", 25)
    uplift = audit_result.get("estimated_weekly_uplift_inr", 3500)
    assets = audit_result.get("missing_assets", [])
    tags = audit_result.get("recommended_tags", [])
    items = audit_result.get("storefront", {}).get("items", [])

    asset_lines = "\n".join(f"- [ ] {a}" for a in assets)
    item_lines = "\n".join(
        f"| {it.get('name_en')} | ₹{it.get('price_inr')} | {it.get('category_en')} |"
        for it in items[:6]
    )
    tag_str = ", ".join(f"`{t}`" for t in tags)

    return (
        f"# reqd.md — {name}\n\n"
        f"- **Category:** {category}\n"
        f"- **Location:** {landmark}\n"
        f"- **Current Digital Score:** {score}/100\n"
        f"- **Estimated Weekly Uplift:** +₹{uplift:,}/week\n"
        f"- **Recommended Modules:** {tag_str}\n\n"
        f"## 1. Vendor Voice Note Summary\n"
        f"> {transcript or 'Captured via on-site shopfront photo intake.'}\n\n"
        f"## 2. Required Deliverables (48-Hour Sprint)\n"
        f"{asset_lines}\n\n"
        f"## 3. Extracted Menu / Service Catalog\n"
        f"| Item / Service | Price | Category |\n"
        f"| :--- | :--- | :--- |\n"
        f"{item_lines}\n\n"
        f"## 4. Acceptance Criteria\n"
        f"- Multilingual mobile storefront (`EN / ಕನ್ನಡ / हिंदी`) verified with proprietor\n"
        f"- 1-tap WhatsApp order builder & UPI QR tested live\n"
        f"- Laminated A4 Shop QR Poster displayed at counter\n"
    )


async def generate_legal_agreement(
    post_title: str,
    post_type: str,
    vendor_name: str,
    vendor_handle: str,
    vendor_location: str,
    student_name: str,
    student_handle: str,
    agreed_cost_inr: int,
    timeline_text: str,
    scope_summary: str,
    modifications: List[str],
    dm_context: List[str],
) -> Dict[str, Any]:
    """Generate a structured Legal & Scope Agreement via Groq AI or deterministic Smart Fallback."""
    case_label = (
        "Case 2: Existing Student Solution Customization"
        if post_type == "student_system"
        else "Case 1: Vendor Rescue & Custom Digital Build"
    )
    deliverables = [
        scope_summary or f"Deliverable implementation for {post_title}",
        *(modifications or []),
        "Responsive Mobile Storefront (English / ಕನ್ನಡ / हिंदी)",
        "WhatsApp 1-Tap Order Builder + UPI Deep-Link QR + Printable A4 Counter Poster",
    ]
    # Deduplicate deliverables cleanly while preserving order
    seen_d = set()
    clean_deliverables = []
    for d in deliverables:
        key = d.strip()
        if key and key.lower() not in seen_d:
            seen_d.add(key.lower())
            clean_deliverables.append(key)

    payment_terms = (
        "₹0 upfront platform commission; 50% milestone upon live storefront preview & 50% via UPI upon final counter QR verification."
        if agreed_cost_inr > 0
        else "Zero-fee campus experiential credit build (₹0 cash fee; verified impact credit awarded upon sign-off)."
    )

    fallback_json = {
        "title": f"SkillSwap Street Service Agreement — {post_title}",
        "case_type": case_label,
        "parties": {
            "vendor": f"{vendor_name} (@{vendor_handle}, {vendor_location})",
            "student": f"{student_name} (@{student_handle}, KLS GIT Belagavi)",
        },
        "scope_and_deliverables": clean_deliverables,
        "agreed_cost_inr": agreed_cost_inr,
        "payment_terms": payment_terms,
        "timeline": timeline_text or "48 Hours",
        "revision_policy": "Up to 2 rounds of menu, pricing, or regional-language adjustments included within 7 days of launch.",
        "ip_and_usage_rights": "Vendor receives full perpetual commercial usage rights to their shop storefront, QR poster, and WhatsApp catalog; Student retains portfolio & template rights for non-competing academic showcase.",
        "confidentiality_and_cancellation": "Both parties agree not to share private phone numbers, UPI logs, or customer lists with third parties. Either party may cancel prior to final handover with written DM notice and zero penalty if work has not commenced.",
    }

    api_key = os.getenv("GROQ_API_KEY", "").strip()
    ai_mode = "smart_fallback"

    if api_key and not api_key.startswith("gsk_demo") and api_key != "your_groq_api_key_here":
        prompt = (
            "Draft a concise, enforceable micro-business software/digitalization Service Agreement JSON "
            "with keys: title, scope_and_deliverables (list of strings), payment_terms (string), "
            "revision_policy (string), ip_and_usage_rights (string), confidentiality_and_cancellation (string).\n"
            f"Context: {case_label}\n"
            f"Post: {post_title}\n"
            f"Vendor: {vendor_name} (@{vendor_handle}) in {vendor_location}\n"
            f"Student: {student_name} (@{student_handle})\n"
            f"Cost: ₹{agreed_cost_inr}, Timeline: {timeline_text}\n"
            f"Scope: {scope_summary}\n"
            f"Modifications: {modifications}\n"
            f"DM Negotiation Excerpts: {dm_context[-6:]}"
        )
        try:
            async with httpx.AsyncClient(timeout=18.0) as client:
                resp = await client.post(
                    GROQ_API_URL,
                    headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
                    json={
                        "model": TEXT_MODEL,
                        "temperature": 0.2,
                        "max_tokens": 900,
                        "response_format": {"type": "json_object"},
                        "messages": [
                            {"role": "system", "content": "Return strict JSON only."},
                            {"role": "user", "content": prompt},
                        ],
                    },
                )
                resp.raise_for_status()
                raw = resp.json()["choices"][0]["message"]["content"]
                parsed = json.loads(_strip_json_fences(raw))
                for k in [
                    "title",
                    "scope_and_deliverables",
                    "payment_terms",
                    "revision_policy",
                    "ip_and_usage_rights",
                    "confidentiality_and_cancellation",
                ]:
                    if parsed.get(k):
                        fallback_json[k] = parsed[k]
                ai_mode = f"groq_live:{TEXT_MODEL}"
        except Exception:
            ai_mode = "smart_fallback"

    deliv_md = "\n".join(f"- {d}" for d in fallback_json["scope_and_deliverables"])
    md = (
        f"# {fallback_json['title']}\n\n"
        f"**Agreement Type:** {fallback_json['case_type']}\n\n"
        f"## 1. Parties\n"
        f"- **Vendor (Client):** {fallback_json['parties']['vendor']}\n"
        f"- **Student Builder (Provider):** {fallback_json['parties']['student']}\n\n"
        f"## 2. Scope & Deliverables\n"
        f"{deliv_md}\n\n"
        f"## 3. Agreed Cost & Payment Terms\n"
        f"- **Agreed Cost:** ₹{agreed_cost_inr:,}\n"
        f"- **Payment Terms:** {fallback_json['payment_terms']}\n\n"
        f"## 4. Timeline & Deadline\n"
        f"- **Delivery Window:** {fallback_json['timeline']} from dual digital signature.\n\n"
        f"## 5. Revision Policy\n"
        f"{fallback_json['revision_policy']}\n\n"
        f"## 6. IP & Usage Rights\n"
        f"{fallback_json['ip_and_usage_rights']}\n\n"
        f"## 7. Confidentiality & Cancellation\n"
        f"{fallback_json['confidentiality_and_cancellation']}\n"
    )
    agreement_hash = hashlib.sha256(md.encode("utf-8")).hexdigest()

    return {
        "ai_mode": ai_mode,
        "title": fallback_json["title"],
        "agreement_markdown": md,
        "agreement_json": fallback_json,
        "agreement_hash": agreement_hash,
    }


