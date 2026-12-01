"""Idempotent realistic seed data for Udyambag / KLS GIT Belagavi vendors and student squads."""

from __future__ import annotations

import hashlib
from datetime import timedelta
from sqlalchemy.orm import Session

from .ai_engine import generate_reqd_md, mask_phone
from .database import Base, SessionLocal, engine
from .media_gen import ensure_system_carousel, ensure_vendor_carousel
from .models import (
    Agreement,
    DMMessage,
    DMThread,
    OfferProposal,
    PostComment,
    PostInterest,
    Project,
    SavedPost,
    SocialPost,
    Sprint,
    Storefront,
    StudentSquad,
    UserProfile,
    Vendor,
    utcnow,
)


SEED_VENDORS = [
    {
        "name": "Annapurna Mess & Tiffin",
        "slug": "annapurna-mess-tiffin",
        "category": "Food & Tiffin",
        "neighborhood": "Udyambag, Belagavi",
        "landmark": "50m from KLS GIT Back Gate, Udyambag",
        "owner_name": "Smt. Sunita Kulkarni",
        "phone": "919845120001",
        "upi_id": "annapurnamess@okicici",
        "language_detected": "kn",
        "raw_transcript": "ನಮ್ಮಲ್ಲಿ ದಿನನಿತ್ಯ ವಿದ್ಯಾರ್ಥಿಗಳಿಗೆ ಶುದ್ಧ ಸಸ್ಯಾಹಾರಿ ಊಟ, ಜೋಳದ ರೊಟ್ಟಿ ಊಟ 75 ರೂ., ಟಿಫಿನ್ ಬಾಕ್ಸ್ 70 ರೂ. ಸಿಗುತ್ತದೆ.",
        "visibility_score": 88,
        "estimated_weekly_uplift_inr": 5400,
        "missing_assets": [
            "Automated weekly hostel mess pass renewal reminder",
        ],
        "audit_summary": {
            "ai_mode": "smart_fallback",
            "headline": "Digitized from 24/100 to 88/100 visibility after QR + WhatsApp Tiffin launch.",
            "strengths": [
                "Authentic Belagavi Jolada Rotti & Chapati thalis loved by hostelites",
                "Zero delivery fee within 400m of KLS GIT campus",
            ],
            "blind_spots": ["Previously relied only on word-of-mouth & chalk slate"],
            "quick_wins": ["Daily 11 AM WhatsApp broadcast for lunch box count"],
        },
        "sprint": {
            "title": "Annapurna Mess — Bilingual QR Tiffin & WhatsApp Pass",
            "description": "Digitized daily thali menu in English, Kannada & Hindi with 1-tap hostel pre-ordering.",
            "status": "launched",
            "tags": ["QR Digital Menu", "WhatsApp Catalog", "UPI Promo Kit"],
            "squad_name": "MK + RJ",
            "squad_members": ["MK", "RJ"],
            "hours_ago_claimed": 46,
            "hours_ago_launched": 4,
            "impact_clicks": 184,
            "credits_awarded": 3,
            "badge_code": "GIT-RESCUE-001",
            "checklist": [
                {"id": "chk-1", "title": "Pin Annapurna Mess on Google Maps with Back Gate directions", "done": True, "category": "Google Maps SEO"},
                {"id": "chk-2", "title": "Build EN/KN/HI tiffin menu with ₹75 Thali & Monthly Pass", "done": True, "category": "QR Digital Menu"},
                {"id": "chk-3", "title": "Verify WhatsApp pre-order flow & UPI QR standee", "done": True, "category": "WhatsApp Catalog"},
                {"id": "chk-4", "title": "Paste laminated A4 QR poster at mess counter", "done": True, "category": "UPI Promo Kit"},
            ],
        },
        "storefront": {
            "tagline_en": "Homestyle Belagavi Jolada Rotti & Student Tiffin since 2014",
            "tagline_kn": "2014 ರಿಂದ ಶುದ್ಧ ಮನೆಯೂಟ — ಬೆಳಗಾವಿ ಜೋಳದ ರೊಟ್ಟಿ ಮತ್ತು ವಿದ್ಯಾರ್ಥಿ ಟಿಫಿನ್",
            "tagline_hi": "2014 से शुद्ध घर जैसा बेलगावी जोला रोटी और स्टूडेंट टिफिन",
            "accent_color": "#FF5500",
            "open_hours": "7:30 AM – 2:30 PM, 7:00 PM – 9:45 PM",
            "promo_banner_en": "Free Gulab Jamun on Friday Thali with KLS GIT ID!",
            "promo_banner_kn": "KLS GIT ವಿದ್ಯಾರ್ಥಿಗಳಿಗೆ ಶುಕ್ರವಾರದ ಊಟದೊಂದಿಗೆ ಉಚಿತ ಗುಲಾಬ್ ಜಾಮೂನ್!",
            "promo_banner_hi": "KLS GIT छात्रों को शुक्रवार की थाली के साथ मुफ्त गुलाब जामुन!",
            "view_count": 312,
            "whatsapp_order_clicks": 184,
            "items": [
                {
                    "id": "am-1",
                    "category_en": "Daily Thalis",
                    "category_kn": "ದಿನದ ಊಟ",
                    "category_hi": "डेली थाली",
                    "name_en": "Belagavi Jolada Rotti Special Thali",
                    "name_kn": "ಬೆಳಗಾವಿ ಜೋಳದ ರೊಟ್ಟಿ ವಿಶೇಷ ಊಟ",
                    "name_hi": "बेलगावी जोला रोटी स्पेशल थाली",
                    "description_en": "2 Jolada Rotti, Yennegayi Brinjal, Jhunka, Rice, Sambar & Curd",
                    "price_inr": 85,
                    "popular": True,
                    "available": True,
                },
                {
                    "id": "am-2",
                    "category_en": "Daily Thalis",
                    "category_kn": "ದಿನದ ಊಟ",
                    "category_hi": "डेली थाली",
                    "name_en": "Standard Chapati Student Mini Meal",
                    "name_kn": "ವಿದ್ಯಾರ್ಥಿ ಚಪಾತಿ ಮಿನಿ ಊಟ",
                    "name_hi": "स्टूडेंट चपाती मिनी मील",
                    "description_en": "3 soft wheat chapatis, dal fry, seasonal sabzi & rice",
                    "price_inr": 70,
                    "popular": True,
                    "available": True,
                },
                {
                    "id": "am-3",
                    "category_en": "Morning Tiffin",
                    "category_kn": "ಬೆಳಗಿನ ತಿಂಡಿ",
                    "category_hi": "सुबह का टिफिन",
                    "name_en": "3 Fluffy Idlis + Vada + Filter Kaapi",
                    "name_kn": "3 ಇಡ್ಲಿ + ವಡೆ + ಫಿಲ್ಟರ್ ಕಾಫಿ",
                    "name_hi": "3 इडली + वड़ा + फिल्टर कॉफ़ी",
                    "description_en": "Served hot from 7:30 AM before 8 AM lectures",
                    "price_inr": 45,
                    "popular": False,
                    "available": True,
                },
                {
                    "id": "am-4",
                    "category_en": "Hostel Packs",
                    "category_kn": "ಹಾಸ್ಟೆಲ್ ಪ್ಯಾಕ್",
                    "category_hi": "हॉस्टल पैक",
                    "name_en": "Monthly Lunch + Dinner Tiffin Pass (50 Meals)",
                    "name_kn": "ತಿಂಗಳ ಊಟದ ಪಾಸ್ (50 ಊಟ)",
                    "name_hi": "मासिक टिफिन पास (50 मील)",
                    "description_en": "Best value for Udyambag & Bhagyanagar PG students",
                    "price_inr": 2950,
                    "popular": True,
                    "available": True,
                },
            ],
        },
    },
    {
        "name": "Guruprasad Xerox & Spiral Binding",
        "slug": "guruprasad-xerox-spiral",
        "category": "Stationery & Print",
        "neighborhood": "Udyambag, Belagavi",
        "landmark": "Opposite KLS GIT Main Gate, Khanapur Road",
        "owner_name": "Prashant Deshpande",
        "phone": "919845120002",
        "upi_id": "guruprasadxerox@ybl",
        "language_detected": "mr",
        "raw_transcript": "आमच्याकडे प्रोजेक्ट बाइंडिंग, कलर प्रिंट, ब्लॅक अँड व्हाइट झेरॉक्स आणि लॅब मॅन्युअल मिळतात. एक्झामच्या वेळी खूप गर्दी होते.",
        "visibility_score": 41,
        "estimated_weekly_uplift_inr": 4800,
        "missing_assets": [
            "WhatsApp PDF pre-queue link so students skip 20-minute morning lines",
            "QR price card for A4 B&W, color & hardbound thesis",
            "UPI sticker linked with instant print pickup token",
        ],
        "audit_summary": {
            "ai_mode": "smart_fallback",
            "headline": "High footfall opposite GIT gate, losing rush-hour orders due to manual USB queue.",
            "strengths": ["Prime location opposite KLS GIT main gate", "Competitive ₹1.50/page bulk student pricing"],
            "blind_spots": ["No WhatsApp PDF queue", "No transparent thesis binding price sheet"],
            "quick_wins": ["Launch WhatsApp Print-Drop storefront & QR poster at entrance"],
        },
        "sprint": {
            "title": "Guruprasad Xerox — WhatsApp PDF Queue & Thesis Pricing QR",
            "description": "Eliminate exam-week queues by letting KLS GIT students send PDFs & pay via UPI before pickup.",
            "status": "in_progress",
            "tags": ["WhatsApp Catalog", "QR Digital Menu", "UPI Promo Kit"],
            "squad_name": "AK + MK",
            "squad_members": ["AK", "MK"],
            "hours_ago_claimed": 14,
            "hours_ago_launched": None,
            "impact_clicks": 47,
            "credits_awarded": 2,
            "badge_code": None,
            "checklist": [
                {"id": "chk-1", "title": "Update Google Maps hours (7:45 AM exam-week opening)", "done": True, "category": "Google Maps SEO"},
                {"id": "chk-2", "title": "Publish ₹/page & Spiral/Hardbound rate card on storefront", "done": True, "category": "QR Digital Menu"},
                {"id": "chk-3", "title": "Test WhatsApp 'Send PDF + Pickup Time' order template", "done": False, "category": "WhatsApp Catalog"},
                {"id": "chk-4", "title": "Laminate and stick Shop QR Poster on glass door", "done": False, "category": "UPI Promo Kit"},
            ],
        },
        "storefront": {
            "tagline_en": "Skip the Exam Queue — Send PDF on WhatsApp & Pick Up Ready Prints",
            "tagline_kn": "ಪರೀಕ್ಷಾ ಸರತಿ ತಪ್ಪಿಸಿ — WhatsApp ನಲ್ಲಿ PDF ಕಳುಹಿಸಿ ಪ್ರಿಂಟ್ ಪಡೆಯಿರಿ",
            "tagline_hi": "एग्ज़ाम की लाइन से बचें — WhatsApp पर PDF भेजें और तैयार प्रिंट लें",
            "accent_color": "#0EA5E9",
            "open_hours": "7:45 AM – 9:30 PM",
            "promo_banner_en": "Final Year Project Hardbound: Free Gold Embossing for 3+ Copies!",
            "promo_banner_kn": "ಅಂತಿಮ ವರ್ಷದ ಪ್ರಾಜೆಕ್ಟ್ ಬೈಂಡಿಂಗ್: 3+ ಪ್ರತಿಗಳಿಗೆ ಉಚಿತ ಗೋಲ್ಡ್ ಎಂಬಾಸಿಂಗ್!",
            "promo_banner_hi": "फाइनल ईयर प्रोजेक्ट बाइंडिंग: 3+ कॉपी पर मुफ्त गोल्ड एम्बॉसिंग!",
            "view_count": 92,
            "whatsapp_order_clicks": 47,
            "items": [
                {
                    "id": "gx-1",
                    "category_en": "Xerox & Prints",
                    "category_kn": "ಜೆರಾಕ್ಸ್ ಮತ್ತು ಪ್ರಿಂಟ್",
                    "category_hi": "ज़ेरॉक्स और प्रिंट",
                    "name_en": "B&W Double-Sided Laser Print (10+ Pages)",
                    "name_kn": "ಕಪ್ಪು-ಬಿಳುಪು ಎರಡೂ ಬದಿ ಪ್ರಿಂಟ್ (10+ ಪುಟ)",
                    "name_hi": "B&W डबल-साइड लेज़र प्रिंट (10+ पेज)",
                    "description_en": "Per page rate — crisp 75 GSM paper ready in 2 mins",
                    "price_inr": 2,
                    "popular": True,
                    "available": True,
                },
                {
                    "id": "gx-2",
                    "category_en": "Binding",
                    "category_kn": "ಬೈಂಡಿಂಗ್",
                    "category_hi": "बाइंडिंग",
                    "name_en": "Spiral Binding + Milky Cover Sheet",
                    "name_kn": "ಸ್ಪೈರಲ್ ಬೈಂಡಿಂಗ್ + ಕವರ್",
                    "name_hi": "स्पाइरल बाइंडिंग + कवर शीट",
                    "description_en": "Ideal for VTU lab journals, assignment & seminar reports",
                    "price_inr": 35,
                    "popular": True,
                    "available": True,
                },
                {
                    "id": "gx-3",
                    "category_en": "Final Year Thesis",
                    "category_kn": "ಅಂತಿಮ ವರ್ಷದ ಥೀಸಿಸ್",
                    "category_hi": "फाइनल ईयर थीसिस",
                    "name_en": "Hardbound Black & Gold Project Report",
                    "name_kn": "ಹಾರ್ಡ್‌ಬೌಂಡ್ ಗೋಲ್ಡ್ ಪ್ರಾಜೆಕ್ಟ್ ವರದಿ",
                    "name_hi": "हार्डबाउंड ब्लैक-गोल्ड प्रोजेक्ट रिपोर्ट",
                    "description_en": "VTU format spine lettering + 80 GSM executive bond paper",
                    "price_inr": 240,
                    "popular": True,
                    "available": True,
                },
                {
                    "id": "gx-4",
                    "category_en": "Stationery",
                    "category_kn": "ಸ್ಟೇಷನರಿ",
                    "category_hi": "स्टेशनरी",
                    "name_en": "100-Page Practical Graph & Record Book",
                    "name_kn": "100 ಪುಟಗಳ ಪ್ರಾಯೋಗಿಕ ರೆಕಾರ್ಡ್ ಬುಕ್",
                    "name_hi": "100 पेज प्रैक्टिकल रिकॉर्ड बुक",
                    "description_en": "College-ruled + unruled sheets combo",
                    "price_inr": 65,
                    "popular": False,
                    "available": True,
                },
            ],
        },
    },
    {
        "name": "Sai Krupa Tailors",
        "slug": "sai-krupa-tailors",
        "category": "Tailoring & Apparel",
        "neighborhood": "Udyambag, Belagavi",
        "landmark": "2nd Cross, Near Udyambag Post Office",
        "owner_name": "Ramesh & Rekha Shinde",
        "phone": "919845120003",
        "upi_id": "saikrupatailors@okaxis",
        "language_detected": "kn",
        "raw_transcript": "ನಾವು ಕಾಲೇಜು ಯೂನಿಫಾರ್ಮ್, ಬ್ಲೇಜರ್ ಫಿಟ್ಟಿಂಗ್, ಜೀನ್ಸ್ ಆಲ್ಟರೇಷನ್ ಮತ್ತು ಲೇಡೀಸ್ ಬ್ಲೌಸ್ ಹೊಲಿಗೆ ಮಾಡುತ್ತೇವೆ. ಆದರೆ ಹೊಸ ವಿದ್ಯಾರ್ಥಿಗಳಿಗೆ ನಮ್ಮ ಅಂಗಡಿ ಎಲ್ಲಿದೆ ಅಂತ ಗೊತ್ತಿಲ್ಲ.",
        "visibility_score": 21,
        "estimated_weekly_uplift_inr": 4200,
        "missing_assets": [
            "No Google Maps listing — hidden inside 2nd Cross residential lane",
            "No digital rate card for urgent placement-week blazer/pant alterations",
            "No WhatsApp appointment or photo-estimate flow",
            "No UPI QR standee for contactless advance payments",
        ],
        "audit_summary": {
            "ai_mode": "smart_fallback",
            "headline": "Skilled 18-year tailoring shop invisible on Google Maps to 4,000+ nearby students.",
            "strengths": ["Fast 3-hour emergency alteration turnaround", "Trusted for placement-season formal wear"],
            "blind_spots": ["Zero online discoverability on 2nd Cross", "No transparent price menu"],
            "quick_wins": ["Pin Google Maps + launch WhatsApp measurement booking & QR rate card"],
        },
        "sprint": {
            "title": "Sai Krupa Tailors — Google Maps Pin & Express Alteration Catalog",
            "description": "Help KLS GIT students find 2nd Cross lane and book same-day placement suit & pant alterations via WhatsApp.",
            "status": "open",
            "tags": ["Google Maps SEO", "WhatsApp Catalog", "QR Digital Menu", "UPI Promo Kit"],
            "squad_name": None,
            "squad_members": [],
            "hours_ago_claimed": None,
            "hours_ago_launched": None,
            "impact_clicks": 0,
            "credits_awarded": 2,
            "badge_code": None,
            "checklist": [
                {"id": "chk-1", "title": "Add Google Maps pin with landmark photo from Udyambag Main Rd", "done": False, "category": "Google Maps SEO"},
                {"id": "chk-2", "title": "Verify alteration & stitching prices in EN/KN/HI storefront", "done": False, "category": "QR Digital Menu"},
                {"id": "chk-3", "title": "Set up WhatsApp 1-tap drop-off slot message", "done": False, "category": "WhatsApp Catalog"},
                {"id": "chk-4", "title": "Print & deliver laminated Shop QR Poster", "done": False, "category": "UPI Promo Kit"},
            ],
        },
        "storefront": {
            "tagline_en": "Same-Day Placement Formal Fit, Jeans Alterations & Custom Stitching",
            "tagline_kn": "ಒಂದೇ ದಿನದಲ್ಲಿ ಫಾರ್ಮಲ್ ಫಿಟ್ಟಿಂಗ್, ಜೀನ್ಸ್ ಆಲ್ಟರೇಷನ್ ಮತ್ತು ಸ್ಟಿಚಿಂಗ್",
            "tagline_hi": "सेम-डे प्लेसमेंट फॉर्मल फिटिंग, जींस अल्टरेशन और सिलाई",
            "accent_color": "#8B5CF6",
            "open_hours": "9:30 AM – 8:30 PM (Closed Tuesday)",
            "promo_banner_en": "Placement Season Offer: ₹50 Off on Formal Blazer + Trouser Fit!",
            "promo_banner_kn": "ಪ್ಲೇಸ್‌ಮೆಂಟ್ ಆಫರ್: ಬ್ಲೇಜರ್ + ಪ್ಯಾಂಟ್ ಫಿಟ್ಟಿಂಗ್ ಮೇಲೆ ₹50 ರಿಯಾಯಿತಿ!",
            "promo_banner_hi": "प्लेसमेंट ऑफर: ब्लेज़र + ट्राउज़र फिटिंग पर ₹50 की छूट!",
            "view_count": 14,
            "whatsapp_order_clicks": 0,
            "items": [
                {
                    "id": "sk-1",
                    "category_en": "Express Alterations",
                    "category_kn": "ತ್ವರಿತ ಆಲ್ಟರೇಷನ್",
                    "category_hi": "एक्सप्रेस अल्टरेशन",
                    "name_en": "Trouser / Jeans Hemming & Waist Taper",
                    "name_kn": "ಪ್ಯಾಂಟ್ / ಜೀನ್ಸ್ ಲೆಂಥ್ ಮತ್ತು ವೇಸ್ಟ್ ಫಿಟ್",
                    "name_hi": "पैंट / जींस लेंथ और कमर फिटिंग",
                    "description_en": "3-hour express delivery for campus interviews & events",
                    "price_inr": 80,
                    "popular": True,
                    "available": True,
                },
                {
                    "id": "sk-2",
                    "category_en": "Formal & Uniform",
                    "category_kn": "ಫಾರ್ಮಲ್ ಮತ್ತು ಯೂನಿಫಾರ್ಮ್",
                    "category_hi": "फॉर्मल और यूनिफॉर्म",
                    "name_en": "Lab Apron / Workshop Coat Name Embroidery + Fit",
                    "name_kn": "ಲ್ಯಾಬ್ ಕೋಟ್ ಹೆಸರು ಕಸೂತಿ ಮತ್ತು ಫಿಟ್",
                    "name_hi": "लैब कोट नाम कढ़ाई और फिटिंग",
                    "description_en": "Neat department & roll-number stitch in 24 hours",
                    "price_inr": 120,
                    "popular": True,
                    "available": True,
                },
                {
                    "id": "sk-3",
                    "category_en": "Custom Tailoring",
                    "category_kn": "ಕಸ್ಟಮ್ ಹೊಲಿಗೆ",
                    "category_hi": "कस्टम सिलाई",
                    "name_en": "Custom Cotton Shirt / Kurti Stitching",
                    "name_kn": "ಕಾಟನ್ ಶರ್ಟ್ / ಕುರ್ತಿ ಹೊಲಿಗೆ",
                    "name_hi": "कॉटन शर्ट / कुर्ती सिलाई",
                    "description_en": "Bring your fabric — custom measurements & collar styling",
                    "price_inr": 450,
                    "popular": False,
                    "available": True,
                },
            ],
        },
    },
    {
        "name": "Gokul Chai & Poha Corner",
        "slug": "gokul-chai-poha-corner",
        "category": "Food & Tiffin",
        "neighborhood": "Udyambag, Belagavi",
        "landmark": "Angol–Udyambag Cross, Near GIT Bus Stop",
        "owner_name": "Basavaraj Patil",
        "phone": "919845120004",
        "upi_id": "gokulchai@okhdfcbank",
        "language_detected": "hi",
        "raw_transcript": "सुबह 6:30 बजे से गरमागरम कांदा पोहा, अदरक चाय, बन मस्का और उप्पीट मिलता है। कॉलेज के छात्र ग्रुप में आर्डर करते हैं।",
        "visibility_score": 91,
        "estimated_weekly_uplift_inr": 3900,
        "missing_assets": ["Group tea-flask delivery tracker"],
        "audit_summary": {
            "ai_mode": "smart_fallback",
            "headline": "Campus morning hotspot — QR group-order feature boosted ticket size by 32%.",
            "strengths": ["Opens at 6:30 AM for early labs & gym goers", "Belagavi's crispest Kanda Poha & Chai"],
            "blind_spots": ["Long cash-change delays during 10:45 AM lecture break"],
            "quick_wins": ["1-tap 'Hostel Gang Chai Flask' WhatsApp bundle"],
        },
        "sprint": {
            "title": "Gokul Chai — 10-Min Break Pre-Order & UPI Group Flask",
            "description": "Launched live QR menu & group chai-flask WhatsApp ordering for KLS GIT breaks.",
            "status": "launched",
            "tags": ["QR Digital Menu", "WhatsApp Catalog", "UPI Promo Kit", "Google Maps SEO"],
            "squad_name": "RJ + AK",
            "squad_members": ["RJ", "AK"],
            "hours_ago_claimed": 52,
            "hours_ago_launched": 9,
            "impact_clicks": 236,
            "credits_awarded": 3,
            "badge_code": "GIT-RESCUE-002",
            "checklist": [
                {"id": "chk-1", "title": "Verify Google Maps 6:30 AM breakfast pin", "done": True, "category": "Google Maps SEO"},
                {"id": "chk-2", "title": "Launch EN/KN/HI chai & poha menu with group combos", "done": True, "category": "QR Digital Menu"},
                {"id": "chk-3", "title": "Configure WhatsApp pre-order for 10:45 AM break", "done": True, "category": "WhatsApp Catalog"},
                {"id": "chk-4", "title": "Mount waterproof QR poster on tea stall cart", "done": True, "category": "UPI Promo Kit"},
            ],
        },
        "storefront": {
            "tagline_en": "Hot Belagavi Kanda Poha, Ginger Chai & Bun Maska from 6:30 AM",
            "tagline_kn": "ಬೆಳಿಗ್ಗೆ 6:30 ರಿಂದ ಬಿಸಿ ಬೆಳಗಾವಿ ಕಾಂದಾ ಪೋಹಾ, ಶುಂಠಿ ಚಹಾ ಮತ್ತು ಬನ್ ಮಸ್ಕಾ",
            "tagline_hi": "सुबह 6:30 से गरमागरम बेलगावी कांदा पोहा, अदरक चाय और बन मस्का",
            "accent_color": "#EA580C",
            "open_hours": "6:30 AM – 8:30 PM",
            "promo_banner_en": "Hackathon Night Special: 6-Cup Masala Chai Flask @ ₹75!",
            "promo_banner_kn": "ಹ್ಯಾಕಥಾನ್ ವಿಶೇಷ: 6 ಕಪ್ ಮಸಾಲಾ ಚಹಾ ಫ್ಲಾಸ್ಕ್ ಕೇವಲ ₹75!",
            "promo_banner_hi": "हैकथॉन स्पेशल: 6 कप मसाला चाय फ्लास्क सिर्फ ₹75!",
            "view_count": 408,
            "whatsapp_order_clicks": 236,
            "items": [
                {
                    "id": "gc-1",
                    "category_en": "Morning Classics",
                    "category_kn": "ಬೆಳಗಿನ ತಿಂಡಿ",
                    "category_hi": "सुबह का नाश्ता",
                    "name_en": "Belagavi Kanda Poha + Sev + Lemon",
                    "name_kn": "ಬೆಳಗಾವಿ ಕಾಂದಾ ಪೋಹಾ + ಸೇವ್",
                    "name_hi": "बेलगावी कांदा पोहा + सेव",
                    "description_en": "Flattened rice tempered with peanuts, curry leaves & crisp sev",
                    "price_inr": 25,
                    "popular": True,
                    "available": True,
                },
                {
                    "id": "gc-2",
                    "category_en": "Chai & Coffee",
                    "category_kn": "ಚಹಾ ಮತ್ತು ಕಾಫಿ",
                    "category_hi": "चाय और कॉफ़ी",
                    "name_en": "Kadak Adrak Elaichi Chai",
                    "name_kn": "ಕಡಕ್ ಶುಂಠಿ ಏಲಕ್ಕಿ ಚಹಾ",
                    "name_hi": "कड़क अदरक इलायची चाय",
                    "description_en": "Freshly pounded ginger & cardamom in buffalo milk",
                    "price_inr": 15,
                    "popular": True,
                    "available": True,
                },
                {
                    "id": "gc-3",
                    "category_en": "Squad Combos",
                    "category_kn": "ಸ್ಕ್ವಾಡ್ ಕಾಂಬೊ",
                    "category_hi": "स्क्वाड कॉम्बो",
                    "name_en": "6-Cup Chai Flask + 4 Bun Maska Pack",
                    "name_kn": "6 ಕಪ್ ಚಹಾ + 4 ಬನ್ ಮಸ್ಕಾ ಪ್ಯಾಕ್",
                    "name_hi": "6 कप चाय फ्लास्क + 4 बन मस्का पैक",
                    "description_en": "Built for project teams & hostel study sessions",
                    "price_inr": 155,
                    "popular": True,
                    "available": True,
                },
            ],
        },
    },
    {
        "name": "Shree Ganesh Cycle & EV Repair",
        "slug": "shree-ganesh-cycle-ev",
        "category": "Repair & EV",
        "neighborhood": "Udyambag, Belagavi",
        "landmark": "Near GIT Hostel Turn, Udyambag Industrial Road",
        "owner_name": "Ganesh & Kiran Mhetre",
        "phone": "919845120005",
        "upi_id": "ganeshevrepair@okicici",
        "language_detected": "kn",
        "raw_transcript": "ಇವಿ ಸ್ಕೂಟರ್ ಪಂಕ್ಚರ್, ಬ್ರೇಕ್ ಪ್ಯಾಡ್, ಚಾರ್ಜಿಂಗ್ ಪಾಯಿಂಟ್ ಮತ್ತು ಗೇರ್ ಸೈಕಲ್ ಸರ್ವಿಸ್ ಮಾಡುತ್ತೇವೆ. ಹಾಸ್ಟೆಲ್ ಹುಡುಗರಿಗೆ ತುರ್ತು ಸಹಾಯ ಸಿಗುತ್ತದೆ.",
        "visibility_score": 44,
        "estimated_weekly_uplift_inr": 4500,
        "missing_assets": [
            "WhatsApp SOS live-location ping for flat tires near campus",
            "Google Maps 'EV Scooter Repair Belagavi' search tags",
            "Transparent service tariff QR card",
        ],
        "audit_summary": {
            "ai_mode": "smart_fallback",
            "headline": "Only EV-capable two-wheeler shop near GIT hostel road, missing EV keywords online.",
            "strengths": ["Handles Ather/Ola/Chetak punctures & brake pads", "15A emergency charging socket"],
            "blind_spots": ["Students search 'EV puncture near me' and find zero results"],
            "quick_wins": ["Add EV keywords on Google Maps + WhatsApp SOS breakdown button"],
        },
        "sprint": {
            "title": "Shree Ganesh EV — WhatsApp Roadside SOS & Service Tariff QR",
            "description": "In-progress rescue sprint adding EV search visibility and 1-tap WhatsApp puncture SOS.",
            "status": "in_progress",
            "tags": ["Google Maps SEO", "WhatsApp Catalog", "UPI Promo Kit"],
            "squad_name": "MK + RJ",
            "squad_members": ["MK", "RJ"],
            "hours_ago_claimed": 8,
            "hours_ago_launched": None,
            "impact_clicks": 29,
            "credits_awarded": 2,
            "badge_code": None,
            "checklist": [
                {"id": "chk-1", "title": "Update Google Maps category to 'Electric Scooter & Cycle Repair'", "done": True, "category": "Google Maps SEO"},
                {"id": "chk-2", "title": "Configure transparent puncture, brake & lube tariff storefront", "done": True, "category": "QR Digital Menu"},
                {"id": "chk-3", "title": "Test WhatsApp SOS message with hostel landmark presets", "done": False, "category": "WhatsApp Catalog"},
                {"id": "chk-4", "title": "Hang weatherproof QR sign outside workshop", "done": False, "category": "UPI Promo Kit"},
            ],
        },
        "storefront": {
            "tagline_en": "15-Min Cycle & EV Scooter Puncture SOS, Brake Care & Charging",
            "tagline_kn": "15 ನಿಮಿಷದಲ್ಲಿ ಸೈಕಲ್ ಮತ್ತು ಇವಿ ಸ್ಕೂಟರ್ ಪಂಕ್ಚರ್ SOS ಮತ್ತು ಚಾರ್ಜಿಂಗ್",
            "tagline_hi": "15 मिनट में साइकिल और ईवी स्कूटर पंचर SOS, ब्रेक और चार्जिंग",
            "accent_color": "#10B981",
            "open_hours": "8:00 AM – 8:30 PM",
            "promo_banner_en": "Free Air & Brake Tension Check Every Monday for Campus Riders!",
            "promo_banner_kn": "ಪ್ರತಿ ಸೋಮವಾರ ವಿದ್ಯಾರ್ಥಿಗಳಿಗೆ ಉಚಿತ ಗಾಳಿ ಮತ್ತು ಬ್ರೇಕ್ ಚೆಕ್!",
            "promo_banner_hi": "हर सोमवार कैंपस राइडर्स के लिए मुफ्त हवा और ब्रेक चेक!",
            "view_count": 64,
            "whatsapp_order_clicks": 29,
            "items": [
                {
                    "id": "sg-1",
                    "category_en": "SOS & Puncture",
                    "category_kn": "ತುರ್ತು ಪಂಕ್ಚರ್",
                    "category_hi": "आपातकालीन पंचर",
                    "name_en": "EV Scooter Tubeless Mushroom Puncture",
                    "name_kn": "ಇವಿ ಸ್ಕೂಟರ್ ಟ್ಯೂಬ್‌ಲೆಸ್ ಪಂಕ್ಚರ್",
                    "name_hi": "ईवी स्कूटर ट्यूबलेस पंचर",
                    "description_en": "Safe rim-friendly repair for Ola, Ather, iQube & Chetak",
                    "price_inr": 100,
                    "popular": True,
                    "available": True,
                },
                {
                    "id": "sg-2",
                    "category_en": "EV Boost",
                    "category_kn": "ಇವಿ ಚಾರ್ಜಿಂಗ್",
                    "category_hi": "ईवी चार्जिंग",
                    "name_en": "30-Min 15A Emergency EV Socket Boost + Check",
                    "name_kn": "30 ನಿಮಿಷ 15A ಇವಿ ಚಾರ್ಜ್ ಬೂಸ್ಟ್",
                    "name_hi": "30 मिनट 15A इमरजेंसी ईवी चार्ज बूस्ट",
                    "description_en": "Enough range to safely get back home or hostel",
                    "price_inr": 50,
                    "popular": True,
                    "available": True,
                },
                {
                    "id": "sg-3",
                    "category_en": "Cycle Care",
                    "category_kn": "ಸೈಕಲ್ ಸೇವೆ",
                    "category_hi": "साइकिल केयर",
                    "name_en": "Gear Cycle Tune-Up, Derailleur & Chain Lube",
                    "name_kn": "ಗೇರ್ ಸೈಕಲ್ ಟ್ಯೂನ್-ಅಪ್ ಮತ್ತು ಚೈನ್ ಲೂಬ್",
                    "name_hi": "गियर साइकिल ट्यून-अप और चेन ल्यूब",
                    "description_en": "Complete wash, brake pad alignment & gear indexing",
                    "price_inr": 150,
                    "popular": False,
                    "available": True,
                },
            ],
        },
    },
    {
        "name": "Mahalaxmi Homemade Pickles & Papad",
        "slug": "mahalaxmi-pickles-papad",
        "category": "Grocery & Kirana",
        "neighborhood": "Udyambag, Belagavi",
        "landmark": "Lane 3, Udyambag Women's Co-op Corner",
        "owner_name": "Mangala Tai & Group",
        "phone": "919845120006",
        "upi_id": "mahalaxmishg@oksbi",
        "language_detected": "mr",
        "raw_transcript": "घरगुती आंब्याचे लोणचे, शेंगदाणा चटणी, ज्वारीचे पापड आणि बेळगाव स्पेशल मसाले बनवतो. हॉस्टेलच्या मुलांना घरी न्यायला पॅकिंग हवी असते.",
        "visibility_score": 19,
        "estimated_weekly_uplift_inr": 5100,
        "missing_assets": [
            "No digital catalog of 250g/500g travel-safe hostel jars",
            "No WhatsApp gift-pack order link for students going home on weekends",
            "No Google Maps storefront pin",
            "No UPI QR poster for SHG counter",
        ],
        "audit_summary": {
            "ai_mode": "smart_fallback",
            "headline": "Women's self-help group making authentic North Karnataka chutneys with zero online reach.",
            "strengths": ["Preservative-free Belagavi groundnut chutney & mango pickle", "Leak-proof hostel jar packs"],
            "blind_spots": ["Zero digital presence beyond weekend neighbors"],
            "quick_wins": ["Launch 'Hostel Travel Jar Combo' storefront for students visiting home"],
        },
        "sprint": {
            "title": "Mahalaxmi SHG — Hostel Chutney Jar Catalog & WhatsApp Packs",
            "description": "Digitize homemade North Karnataka pickles, shenga chutney & papad for campus hostel & parent orders.",
            "status": "open",
            "tags": ["WhatsApp Catalog", "QR Digital Menu", "UPI Promo Kit", "Google Maps SEO"],
            "squad_name": None,
            "squad_members": [],
            "hours_ago_claimed": None,
            "hours_ago_launched": None,
            "impact_clicks": 0,
            "credits_awarded": 2,
            "badge_code": None,
            "checklist": [
                {"id": "chk-1", "title": "Create Google Maps pin for Udyambag Lane 3 SHG counter", "done": False, "category": "Google Maps SEO"},
                {"id": "chk-2", "title": "Verify 250g/500g jar prices in EN/KN/HI catalog", "done": False, "category": "QR Digital Menu"},
                {"id": "chk-3", "title": "Enable WhatsApp Hostel Combo order builder", "done": False, "category": "WhatsApp Catalog"},
                {"id": "chk-4", "title": "Deliver printed QR Poster & UPI standee", "done": False, "category": "UPI Promo Kit"},
            ],
        },
        "storefront": {
            "tagline_en": "Handmade North Karnataka Mango Pickle, Shenga Chutney & Jowar Papad",
            "tagline_kn": "ಮನೆಯಲ್ಲೇ ತಯಾರಿಸಿದ ಮಾವಿನ ಉಪ್ಪಿನಕಾಯಿ, ಶೇಂಗಾ ಚಟ್ನಿ ಮತ್ತು ಜೋಳದ ಹಪ್ಪಳ",
            "tagline_hi": "घर का बना आम का अचार, मूंगफली चटनी और ज्वार पापड़",
            "accent_color": "#D97706",
            "open_hours": "9:00 AM – 7:30 PM",
            "promo_banner_en": "Hostel Survival Pack: Shenga Chutney + Pickle 250g @ ₹160!",
            "promo_banner_kn": "ಹಾಸ್ಟೆಲ್ ಪ್ಯಾಕ್: ಶೇಂಗಾ ಚಟ್ನಿ + ಉಪ್ಪಿನಕಾಯಿ 250g ಕೇವಲ ₹160!",
            "promo_banner_hi": "हॉस्टल पैक: शेंगा चटनी + अचार 250g सिर्फ ₹160!",
            "view_count": 9,
            "whatsapp_order_clicks": 0,
            "items": [
                {
                    "id": "mp-1",
                    "category_en": "Chutneys & Podi",
                    "category_kn": "ಚಟ್ನಿ ಪುಡಿ",
                    "category_hi": "चटनी पाउडर",
                    "name_en": "Roasted Shenga (Groundnut) Dry Chutney — 250g",
                    "name_kn": "ಹುರಿದ ಶೇಂಗಾ ಚಟ್ನಿ ಪುಡಿ — 250g",
                    "name_hi": "भुनी मूंगफली सूखी चटनी — 250g",
                    "description_en": "Zero-preservative Belagavi spice blend, lasts 4 months in hostel",
                    "price_inr": 85,
                    "popular": True,
                    "available": True,
                },
                {
                    "id": "mp-2",
                    "category_en": "Homemade Pickles",
                    "category_kn": "ಮನೆ ಉಪ್ಪಿನಕಾಯಿ",
                    "category_hi": "घर का अचार",
                    "name_en": "Traditional Khara Mango Pickle Jar — 500g",
                    "name_kn": "ಸಾಂಪ್ರದಾಯಿಕ ಮಾವಿನಕಾಯಿ ಉಪ್ಪಿನಕಾಯಿ — 500g",
                    "name_hi": "पारंपरिक खारा आम अचार — 500g",
                    "description_en": "Cold-pressed groundnut oil & hand-cut raw mangoes",
                    "price_inr": 190,
                    "popular": True,
                    "available": True,
                },
                {
                    "id": "mp-3",
                    "category_en": "Crispy Papads",
                    "category_kn": "ಹಪ್ಪಳ ಮತ್ತು ಸಂಡಿಗೆ",
                    "category_hi": "पापड़",
                    "name_en": "Sun-Dried Jowar & Sabudana Papad (20 pcs)",
                    "name_kn": "ಜೋಳ ಮತ್ತು ಸಬ್ಬಕ್ಕಿ ಹಪ್ಪಳ (20 ಪೀಸ್)",
                    "name_hi": "धूप में सूखे ज्वार और साबूदाना पापड़ (20 पीस)",
                    "description_en": "Crisp roast-or-fry papads made by Udyambag Women's SHG",
                    "price_inr": 110,
                    "popular": False,
                    "available": True,
                },
            ],
        },
    },
    {
        "name": "Belagavi Kunda & Cold Milk Bar",
        "slug": "belagavi-kunda-milk-bar",
        "category": "Food & Tiffin",
        "neighborhood": "Udyambag, Belagavi",
        "landmark": "BEMCO Cross, Udyambag Main Road",
        "owner_name": "Shivanand & Kavita",
        "phone": "919845120007",
        "upi_id": "belagavikunda@ybl",
        "language_detected": "kn",
        "raw_transcript": "ನಮ್ಮಲ್ಲಿ ಶುದ್ಧ ಬೆಳಗಾವಿ ಕುಂದಾ, ಬಾದಾಮಿ ಹಾಲು, ಮ್ಯಾಂಗೋ ಮಸ್ತಾನಿ ಮತ್ತು ಪಾರ್ಟಿ ಬಾಕ್ಸ್ ಸಿಗುತ್ತದೆ. 250 ಗ್ರಾಂ ಮತ್ತು ಅರ್ಧ ಕೆಜಿ ಪ್ಯಾಕ್ ಲಭ್ಯ.",
        "visibility_score": 29,
        "estimated_weekly_uplift_inr": 4400,
        "missing_assets": [
            "Pre-order gift-box builder for students traveling home by train/bus",
            "Multilingual dessert & milk bar QR menu",
            "Google Maps photos & 'Authentic Belagavi Kunda' tags",
        ],
        "audit_summary": {
            "ai_mode": "smart_fallback",
            "headline": "Authentic Belagavi Kunda maker missing out on weekend student home-travel gift boxes.",
            "strengths": ["Fresh daily caramelized kunda batch at 4 PM", "Popular evening cold badam milk"],
            "blind_spots": ["Students buy generic sweets elsewhere because pre-pack prices aren't online"],
            "quick_wins": ["Add 'Home-Trip 500g Kunda Box' WhatsApp pre-booking"],
        },
        "sprint": {
            "title": "Belagavi Kunda Bar — Home-Trip Gift Box & Evening Shake QR",
            "description": "Enable KLS GIT students to pre-book fresh 500g Belagavi Kunda travel boxes & cold badam milk.",
            "status": "open",
            "tags": ["QR Digital Menu", "WhatsApp Catalog", "Google Maps SEO"],
            "squad_name": None,
            "squad_members": [],
            "hours_ago_claimed": None,
            "hours_ago_launched": None,
            "impact_clicks": 0,
            "credits_awarded": 2,
            "badge_code": None,
            "checklist": [
                {"id": "chk-1", "title": "Add 'Authentic Belagavi Kunda' tags to Google Maps", "done": False, "category": "Google Maps SEO"},
                {"id": "chk-2", "title": "Review 250g/500g/1kg Kunda & Badam Milk prices", "done": False, "category": "QR Digital Menu"},
                {"id": "chk-3", "title": "Test WhatsApp travel-box reservation message", "done": False, "category": "WhatsApp Catalog"},
                {"id": "chk-4", "title": "Place QR Poster near cold milk counter", "done": False, "category": "UPI Promo Kit"},
            ],
        },
        "storefront": {
            "tagline_en": "Fresh Daily Belagavi Kunda, Chilled Badam Milk & Mango Mastani",
            "tagline_kn": "ತಾಜಾ ಬೆಳಗಾವಿ ಕುಂದಾ, ತಂಪಾದ ಬಾದಾಮಿ ಹಾಲು ಮತ್ತು ಮ್ಯಾಂಗೋ ಮಸ್ತಾನಿ",
            "tagline_hi": "ताज़ा बेलगावी कुंदा, ठंडा बादाम दूध और मैंगो मस्तानी",
            "accent_color": "#F59E0B",
            "open_hours": "10:00 AM – 10:00 PM",
            "promo_banner_en": "Weekend Train/Bus Pack: Vacuum-Sealed 500g Fresh Kunda @ ₹280!",
            "promo_banner_kn": "ವೀಕೆಂಡ್ ಟ್ರಾವೆಲ್ ಪ್ಯಾಕ್: 500g ತಾಜಾ ಬೆಳಗಾವಿ ಕುಂದಾ ₹280!",
            "promo_banner_hi": "वीकेंड ट्रैवल पैक: 500g ताज़ा बेलगावी कुंदा ₹280!",
            "view_count": 21,
            "whatsapp_order_clicks": 0,
            "items": [
                {
                    "id": "bk-1",
                    "category_en": "Belagavi Specials",
                    "category_kn": "ಬೆಳಗಾವಿ ವಿಶೇಷ",
                    "category_hi": "बेलगावी स्पेशल",
                    "name_en": "Authentic Fresh Belagavi Kunda (500g Travel Box)",
                    "name_kn": "ಅಸಲಿ ತಾಜಾ ಬೆಳಗಾವಿ ಕುಂದಾ (500g ಬಾಕ್ಸ್)",
                    "name_hi": "असली ताज़ा बेलगावी कुंदा (500g बॉक्स)",
                    "description_en": "Slow-caramelized buffalo milk fudge — leak-proof sealed box",
                    "price_inr": 280,
                    "popular": True,
                    "available": True,
                },
                {
                    "id": "bk-2",
                    "category_en": "Cold Milk Bar",
                    "category_kn": "ತಂಪು ಪಾನೀಯ",
                    "category_hi": "कोल्ड मिल्क बार",
                    "name_en": "Saffron Badam Milk (Chilled Kulhad)",
                    "name_kn": "ಕೇಸರಿ ಬಾದಾಮಿ ಹಾಲು",
                    "name_hi": "केसर बादाम मिल्क",
                    "description_en": "Loaded with roasted almond slivers & cardamom",
                    "price_inr": 45,
                    "popular": True,
                    "available": True,
                },
                {
                    "id": "bk-3",
                    "category_en": "Cold Milk Bar",
                    "category_kn": "ತಂಪು ಪಾನೀಯ",
                    "category_hi": "कोल्ड मिल्क बार",
                    "name_en": "Belagavi Special Mango Mastani",
                    "name_kn": "ಬೆಳಗಾವಿ ಸ್ಪೆಷಲ್ ಮ್ಯಾಂಗೋ ಮಸ್ತಾನಿ",
                    "name_hi": "बेलगावी स्पेशल मैंगो मस्तानी",
                    "description_en": "Thick Alphonso shake topped with vanilla scoop & dry fruits",
                    "price_inr": 80,
                    "popular": False,
                    "available": True,
                },
            ],
        },
    },
    {
        "name": "Vidyapeeth Book Depot & Lab Manuals",
        "slug": "vidyapeeth-book-depot",
        "category": "Stationery & Print",
        "neighborhood": "Udyambag, Belagavi",
        "landmark": "KLS GIT Knowledge Chowk, Udyambag",
        "owner_name": "Nagesh Joshi",
        "phone": "919845120008",
        "upi_id": "vidyapeethbooks@okicici",
        "language_detected": "en",
        "raw_transcript": "We stock VTU engineering textbooks, drafter kits, scientific calculators, Arduino starter kits and semester lab manuals.",
        "visibility_score": 86,
        "estimated_weekly_uplift_inr": 5200,
        "missing_assets": ["Used textbook buyback alert feed"],
        "audit_summary": {
            "ai_mode": "smart_fallback",
            "headline": "Digitized inventory catalog drove 142+ student WhatsApp reservations in week 1.",
            "strengths": ["Stocks hard-to-find VTU lab kits & drafters", "Accepts semester book buyback"],
            "blind_spots": ["Freshers didn't know Arduino kits were available locally"],
            "quick_wins": ["Highlight 'Same-Day Hostel Lab Kit' bundle on QR storefront"],
        },
        "sprint": {
            "title": "Vidyapeeth Books — VTU Lab Kit & Calculator Reservation QR",
            "description": "Live digital catalog for textbooks, scientific calculators & mini-project electronics.",
            "status": "launched",
            "tags": ["WhatsApp Catalog", "QR Digital Menu", "UPI Promo Kit"],
            "squad_name": "AK + MK",
            "squad_members": ["AK", "MK"],
            "hours_ago_claimed": 60,
            "hours_ago_launched": 15,
            "impact_clicks": 142,
            "credits_awarded": 3,
            "badge_code": "GIT-RESCUE-003",
            "checklist": [
                {"id": "chk-1", "title": "Update Google Maps with 'VTU Books & Arduino Kits'", "done": True, "category": "Google Maps SEO"},
                {"id": "chk-2", "title": "Digitize semester manuals & lab kit catalog", "done": True, "category": "QR Digital Menu"},
                {"id": "chk-3", "title": "Test WhatsApp stock-check & hold message", "done": True, "category": "WhatsApp Catalog"},
                {"id": "chk-4", "title": "Display QR Poster at engineering books counter", "done": True, "category": "UPI Promo Kit"},
            ],
        },
        "storefront": {
            "tagline_en": "VTU Textbooks, Lab Manuals, Calculators & Mini-Project Kits",
            "tagline_kn": "ವಿಟಿಯು ಪಠ್ಯಪುಸ್ತಕಗಳು, ಲ್ಯಾಬ್ ಮ್ಯಾನ್ಯುಯಲ್ ಮತ್ತು ಪ್ರಾಜೆಕ್ಟ್ ಕಿಟ್ಸ್",
            "tagline_hi": "वीटीयू किताबें, लैब मैनुअल, कैलकुलेटर और प्रोजेक्ट किट्स",
            "accent_color": "#2563EB",
            "open_hours": "8:30 AM – 8:30 PM",
            "promo_banner_en": "Sell Back Old Semester Books for 50% Instant UPI Credit!",
            "promo_banner_kn": "ಹಳೆಯ ಸೆಮಿಸ್ಟರ್ ಪುಸ್ತಕಗಳನ್ನು ಮಾರಿ 50% UPI ಕ್ರೆಡಿಟ್ ಪಡೆಯಿರಿ!",
            "promo_banner_hi": "पुरानी सेमेस्टर किताबें बेचकर 50% तुरंत UPI क्रेडिट पाएं!",
            "view_count": 265,
            "whatsapp_order_clicks": 142,
            "items": [
                {
                    "id": "vb-1",
                    "category_en": "Lab Essentials",
                    "category_kn": "ಲ್ಯಾಬ್ ಸಾಮಗ್ರಿ",
                    "category_hi": "लैब सामग्री",
                    "name_en": "VTU Semester Lab Manual + Observation Book Set",
                    "name_kn": "ವಿಟಿಯು ಸೆಮಿಸ್ಟರ್ ಲ್ಯಾಬ್ ಮ್ಯಾನ್ಯುಯಲ್ ಸೆಟ್",
                    "name_hi": "वीटीयू सेमेस्टर लैब मैनुअल सेट",
                    "description_en": "Updated syllabus edition for CSE / ECE / Mechanical",
                    "price_inr": 140,
                    "popular": True,
                    "available": True,
                },
                {
                    "id": "vb-2",
                    "category_en": "Electronics & Makers",
                    "category_kn": "ಎಲೆಕ್ಟ್ರಾನಿಕ್ಸ್ ಕಿಟ್",
                    "category_hi": "इलेक्ट्रॉनिक्स किट",
                    "name_en": "Arduino Uno + Breadboard + Jumper Wire Starter Kit",
                    "name_kn": "ಆರ್ಡುಯಿನೋ ಯುನೋ ಸ್ಟಾರ್ಟರ್ ಕಿಟ್",
                    "name_hi": "आर्डुइनो उनो स्टार्टर किट",
                    "description_en": "Tested before handover — ideal for 1st/2nd year hackathons",
                    "price_inr": 590,
                    "popular": True,
                    "available": True,
                },
                {
                    "id": "vb-3",
                    "category_en": "Instruments",
                    "category_kn": "ಉಪಕರಣಗಳು",
                    "category_hi": "उपकरण",
                    "name_en": "Mini Drafter + Engineering Drawing Sheet Tube",
                    "name_kn": "ಮಿನಿ ಡ್ರಾಫ್ಟರ್ + ಡ್ರಾಯಿಂಗ್ ಶೀಟ್ ಟ್ಯೂಬ್",
                    "name_hi": "मिनी ड्राफ्टर + ड्रॉइंग शीट ट्यूब",
                    "description_en": "Sturdy steel scale & waterproof carry tube",
                    "price_inr": 360,
                    "popular": False,
                    "available": True,
                },
            ],
        },
    },
]


SEED_SQUADS = [
    {
        "code": "MK",
        "name": "MuhammadMaaz Kole",
        "role": "AI Systems & Full-Stack Lead",
        "department": "CSE · KLS GIT Belagavi",
        "skills": ["FastAPI", "Groq AI Audits", "WhatsApp Flows", "QR Storefronts"],
        "avatar_color": "#FF5500",
        "businesses_digitized": 2,
        "live_customer_clicks": 326,
        "experiential_credits": 6,
        "badges": [
            {
                "badge_id": "GIT-RESCUE-001",
                "title": "Tiffin Digitizer · Verified Campus Impact",
                "vendor_name": "Annapurna Mess & Tiffin",
                "vendor_slug": "annapurna-mess-tiffin",
                "awarded_at": "2026-11-30",
            },
            {
                "badge_id": "GIT-RESCUE-003",
                "title": "Campus Maker Enabler · Verified Campus Impact",
                "vendor_name": "Vidyapeeth Book Depot & Lab Manuals",
                "vendor_slug": "vidyapeeth-book-depot",
                "awarded_at": "2026-11-29",
            },
        ],
    },
    {
        "code": "RJ",
        "name": "Rashmi Jiddi",
        "role": "Frontend UX & Multilingual Lead",
        "department": "CSE · KLS GIT Belagavi",
        "skills": ["Street-to-Digital UI", "Kannada/Hindi Localization", "QR Poster Print", "Field Onboarding"],
        "avatar_color": "#0EA5E9",
        "businesses_digitized": 2,
        "live_customer_clicks": 420,
        "experiential_credits": 6,
        "badges": [
            {
                "badge_id": "GIT-RESCUE-001",
                "title": "Tiffin Digitizer · Verified Campus Impact",
                "vendor_name": "Annapurna Mess & Tiffin",
                "vendor_slug": "annapurna-mess-tiffin",
                "awarded_at": "2026-11-30",
            },
            {
                "badge_id": "GIT-RESCUE-002",
                "title": "Morning Chai Catalyst · Verified Campus Impact",
                "vendor_name": "Gokul Chai & Poha Corner",
                "vendor_slug": "gokul-chai-poha-corner",
                "awarded_at": "2026-11-28",
            },
        ],
    },
    {
        "code": "AK",
        "name": "Mohammed Arsh Kotwal",
        "role": "AI Prompt & Campus Impact Lead",
        "department": "CSE · KLS GIT Belagavi",
        "skills": ["Google Maps SEO", "Prompt Engineering", "UPI Promo Kits", "Vendor QA"],
        "avatar_color": "#10B981",
        "businesses_digitized": 2,
        "live_customer_clicks": 378,
        "experiential_credits": 6,
        "badges": [
            {
                "badge_id": "GIT-RESCUE-002",
                "title": "Morning Chai Catalyst · Verified Campus Impact",
                "vendor_name": "Gokul Chai & Poha Corner",
                "vendor_slug": "gokul-chai-poha-corner",
                "awarded_at": "2026-11-28",
            },
            {
                "badge_id": "GIT-RESCUE-003",
                "title": "Campus Maker Enabler · Verified Campus Impact",
                "vendor_name": "Vidyapeeth Book Depot & Lab Manuals",
                "vendor_slug": "vidyapeeth-book-depot",
                "awarded_at": "2026-11-29",
            },
        ],
    },
]


SEED_STUDENT_SYSTEMS = [
    {
        "slug": "bilingual-tiffin-qr-whatsapp",
        "author_handle": "maaz_mk",
        "title": "Bilingual Tiffin QR & WhatsApp Hostel Pre-Order System",
        "caption": "Built this 0-cost mobile menu + WhatsApp pre-order stack for Belagavi messes & chai corners! Vendors get English/ಕನ್ನಡ/हिंदी toggles, instant UPI QR checkout, and printable A4 posters. Tap 'Adopt & Customize' to clone it for your shop in 30 seconds.",
        "category": "Food & Tiffin",
        "tags": ["QR Digital Menu", "WhatsApp Catalog", "UPI Promo Kit"],
        "demo_slug": "annapurna-mess-tiffin",
        "adoptions_count": 4,
        "likes_count": 38,
        "highlights": [
            "EN / ಕನ್ನಡ / हिंदी live language switch",
            "1-tap WhatsApp meal pre-order cart",
            "Auto-generated UPI QR + A4 Counter Poster",
        ],
        "reqd_md": (
            "# System Spec: Bilingual Tiffin QR & WhatsApp Stack\n\n"
            "- **Target Shops:** Messes, Tiffin Centers, Chai & Poha Corners\n"
            "- **Stack:** React Mobile Storefront + FastAPI + UPI Deep-Link QR\n\n"
            "## What Gets Customized Per Vendor\n"
            "1. Daily Thali / Snack menu & ₹ prices extracted from voice note\n"
            "2. Shop WhatsApp number & Merchant UPI ID (`upi://pay`)\n"
            "3. Student discount banner & printable A4 counter QR poster\n"
        ),
    },
    {
        "slug": "exam-pdf-print-queue-system",
        "author_handle": "arsh_ak",
        "title": "Zero-Queue WhatsApp PDF-to-Print & Thesis Tariff System",
        "caption": "Tired of 20-minute queues outside Xerox shops before 9 AM labs? Our system lets students pick B&W/Color/Spiral options, pay via UPI QR, and drop PDFs on WhatsApp for instant pickup!",
        "category": "Stationery & Print",
        "tags": ["WhatsApp Catalog", "QR Digital Menu", "UPI Promo Kit"],
        "demo_slug": "guruprasad-xerox-spiral",
        "adoptions_count": 3,
        "likes_count": 29,
        "highlights": [
            "Transparent ₹/page & spiral binding tariff",
            "WhatsApp PDF pickup-slot order builder",
            "Exam-week Google Maps hours & landmark SEO",
        ],
        "reqd_md": (
            "# System Spec: Exam-Week Print Queue & Thesis Catalog\n\n"
            "- **Target Shops:** Xerox, Spiral Binding, Book Depots\n"
            "- **Key Workflow:** Student selects print specs -> sends WhatsApp pickup ping -> pays UPI QR\n"
        ),
    },
    {
        "slug": "ev-cycle-sos-tariff-kit",
        "author_handle": "rashmi_rj",
        "title": "EV Scooter & Cycle Roadside SOS + Service Tariff Kit",
        "caption": "Designed specifically for Udyambag & hostel-road repair shops! Helps riders find EV puncture & 15A emergency charging support fast with transparent ₹ rate cards.",
        "category": "Repair & EV",
        "tags": ["Google Maps SEO", "WhatsApp Catalog", "UPI Promo Kit"],
        "demo_slug": "shree-ganesh-cycle-ev",
        "adoptions_count": 2,
        "likes_count": 24,
        "highlights": [
            "15-min WhatsApp Breakdown SOS button",
            "EV & Cycle service tariff in EN / KN / HI",
            "Weatherproof QR sticker + Google Maps EV SEO",
        ],
        "reqd_md": (
            "# System Spec: EV & Cycle Roadside SOS Micro-Site\n\n"
            "- **Target Shops:** Two-wheeler puncture, EV repair, bicycle workshops\n"
            "- **Key Workflow:** Rider scans or opens link -> taps SOS repair -> sends WhatsApp pin\n"
        ),
    },
    {
        "slug": "shg-hostel-jar-catalog",
        "author_handle": "rashmi_rj",
        "title": "Women's SHG & Local Tailor Express Booking Catalog",
        "caption": "Built for home-based SHGs & lane-interior tailors so hidden neighborhood businesses get discovered on Maps and receive structured WhatsApp pack/alteration bookings!",
        "category": "Tailoring & Apparel",
        "tags": ["Google Maps SEO", "WhatsApp Catalog", "QR Digital Menu"],
        "demo_slug": "sai-krupa-tailors",
        "adoptions_count": 3,
        "likes_count": 31,
        "highlights": [
            "Lane-level Google Maps pin & landmark guide",
            "WhatsApp slot & combo pack builder",
            "Multilingual showcase + zero-commission UPI",
        ],
        "reqd_md": (
            "# System Spec: SHG & Tailor Booking Catalog\n\n"
            "- **Target Shops:** Home Food SHGs, Tailors, Boutiques\n"
            "- **Key Workflow:** Customer picks jar pack or alteration -> books pickup slot on WhatsApp\n"
        ),
    },
]


def seed_database(db: Session) -> dict:
    """Populate initial Belagavi micro-businesses and student squad profiles idempotently."""
    now = utcnow()
    vendors_created = 0
    squads_created = 0

    if db.query(StudentSquad).count() == 0:
        for sq in SEED_SQUADS:
            db.add(StudentSquad(**sq))
            squads_created += 1

    if db.query(Vendor).count() == 0:
        for item in SEED_VENDORS:
            initial_score = item.get("initial_visibility_score") or (
                26 if item["sprint"]["status"] == "launched" else item["visibility_score"]
            )
            vendor = Vendor(
                name=item["name"],
                slug=item["slug"],
                category=item["category"],
                neighborhood=item["neighborhood"],
                landmark=item["landmark"],
                owner_name=item["owner_name"],
                phone=item["phone"],
                upi_id=item["upi_id"],
                language_detected=item["language_detected"],
                raw_transcript=item["raw_transcript"],
                initial_visibility_score=initial_score,
                visibility_score=item["visibility_score"],
                estimated_weekly_uplift_inr=item["estimated_weekly_uplift_inr"],
                missing_assets=item["missing_assets"],
                audit_summary=item["audit_summary"],
            )
            db.add(vendor)
            db.flush()

            sp = item["sprint"]
            claimed_at = (
                now - timedelta(hours=sp["hours_ago_claimed"])
                if sp["hours_ago_claimed"] is not None
                else None
            )
            deadline_at = claimed_at + timedelta(hours=48) if claimed_at else None
            launched_at = (
                now - timedelta(hours=sp["hours_ago_launched"])
                if sp["hours_ago_launched"] is not None
                else None
            )

            sprint = Sprint(
                vendor_id=vendor.id,
                title=sp["title"],
                description=sp["description"],
                status=sp["status"],
                tags=sp["tags"],
                squad_name=sp["squad_name"],
                squad_members=sp["squad_members"],
                claimed_at=claimed_at,
                deadline_at=deadline_at,
                launched_at=launched_at,
                checklist=sp["checklist"],
                impact_clicks=sp["impact_clicks"],
                credits_awarded=sp["credits_awarded"],
                badge_code=sp["badge_code"],
            )
            db.add(sprint)

            sf = item["storefront"]
            storefront = Storefront(
                vendor_id=vendor.id,
                slug=item["slug"],
                tagline_en=sf["tagline_en"],
                tagline_kn=sf["tagline_kn"],
                tagline_hi=sf["tagline_hi"],
                accent_color=sf["accent_color"],
                open_hours=sf["open_hours"],
                upi_id=item["upi_id"],
                whatsapp_number=item["phone"],
                promo_banner_en=sf["promo_banner_en"],
                promo_banner_kn=sf["promo_banner_kn"],
                promo_banner_hi=sf["promo_banner_hi"],
                items=sf["items"],
                view_count=sf["view_count"],
                whatsapp_order_clicks=sf["whatsapp_order_clicks"],
            )
            db.add(storefront)
            vendors_created += 1

    db.commit()

    # Seed unified IG UserProfiles (Students MK/RJ/AK + sample builders AND 8 Vendors)
    posts_created = 0
    profiles_created = 0
    student_handles = {
        "MK": ("maaz_mk", "919845000001"),
        "RJ": ("rashmi_rj", "919845000002"),
        "AK": ("arsh_ak", "919845000003"),
    }
    for sq in db.query(StudentSquad).all():
        handle, s_phone = student_handles.get(sq.code, (sq.code.lower(), "919845000009"))
        if not db.query(UserProfile).filter(UserProfile.handle == handle).first():
            db.add(
                UserProfile(
                    handle=handle,
                    display_name=sq.name,
                    role="student",
                    bio=f"{sq.role} · {sq.department}",
                    neighborhood="KLS GIT Campus, Udyambag",
                    phone_masked=mask_phone(s_phone),
                    phone_raw=s_phone,
                    avatar_color=sq.avatar_color,
                    skills_or_category=sq.skills,
                    verified=True,
                    squad_code=sq.code,
                )
            )
            profiles_created += 1

    if not db.query(UserProfile).filter(UserProfile.handle == "priya_ux").first():
        db.add(
            UserProfile(
                handle="priya_ux",
                display_name="Priya Deshmukh",
                role="student",
                bio="UI/UX & WhatsApp Commerce Builder · CSE KLS GIT",
                neighborhood="KLS GIT Campus, Udyambag",
                phone_masked=mask_phone("919845000004"),
                phone_raw="919845000004",
                avatar_color="#8B5CF6",
                skills_or_category=["Figma", "React", "Kannada Localization"],
                verified=True,
                squad_code="PD",
            )
        )
        profiles_created += 1

    for v in db.query(Vendor).all():
        v_handle = v.slug.replace("-", "_")[:28]
        if not db.query(UserProfile).filter(UserProfile.handle == v_handle).first():
            db.add(
                UserProfile(
                    handle=v_handle,
                    display_name=v.name,
                    role="vendor",
                    bio=f"{v.category} · {v.landmark}",
                    neighborhood=v.neighborhood,
                    phone_masked=mask_phone(v.phone),
                    phone_raw=v.phone,
                    avatar_color="#FF5500",
                    skills_or_category=[v.category],
                    verified=True,
                    vendor_id=v.id,
                )
            )
            profiles_created += 1
    db.commit()

    if db.query(SocialPost).count() == 0:
        # 1. Seed Case 2: Student System Showcase posts
        for sys_item in SEED_STUDENT_SYSTEMS:
            imgs = ensure_system_carousel(
                slug=sys_item["slug"],
                title=sys_item["title"],
                author_handle=sys_item["author_handle"],
                category=sys_item["category"],
                highlights=sys_item["highlights"],
                shops_used=sys_item["adoptions_count"],
            )
            post = SocialPost(
                post_type="student_system",
                author_handle=sys_item["author_handle"],
                title=sys_item["title"],
                caption=sys_item["caption"],
                images=imgs,
                tags=sys_item["tags"],
                category=sys_item["category"],
                reqd_md=sys_item["reqd_md"],
                voice_transcript="Student walkthrough: 30-second setup for any local Belagavi shop.",
                voice_language="en",
                ai_notes={
                    "headline": f"Proven reusable system adopted by {sys_item['adoptions_count']} Udyambag shops.",
                    "highlights": sys_item["highlights"],
                    "customizable_fields": ["Shop Name & Landmark", "Menu Items & ₹ Prices", "WhatsApp + UPI QR"],
                },
                demo_slug=sys_item["demo_slug"],
                status="open",
                budget_inr=1200,
                timeline_text="48 Hours",
                likes_count=sys_item["likes_count"],
                adoptions_count=sys_item["adoptions_count"],
            )
            db.add(post)
            db.flush()
            db.add(
                PostComment(
                    post_id=post.id,
                    author_handle="priya_ux" if sys_item["author_handle"] != "priya_ux" else "maaz_mk",
                    author_role="student",
                    body="Tested the Kannada + Hindi toggle on a real shop phone — super clean!",
                )
            )
            posts_created += 1

        # 2. Seed Case 1: Vendor Request posts linked to each Vendor & Sprint
        vendors = db.query(Vendor).all()
        for idx, v in enumerate(vendors):
            sp = db.query(Sprint).filter(Sprint.vendor_id == v.id).first()
            sf = db.query(Storefront).filter(Storefront.vendor_id == v.id).first()
            v_profile = db.query(UserProfile).filter(UserProfile.vendor_id == v.id).first()
            author_handle = v_profile.handle if v_profile else "annapurna_mess_tiffin"

            imgs = ensure_vendor_carousel(
                slug=v.slug,
                vendor_name=v.name,
                category=v.category,
                landmark=v.landmark,
                score=v.visibility_score,
                uplift=v.estimated_weekly_uplift_inr,
                missing_assets=v.missing_assets or [],
                items=(sf.items if sf else []),
            )

            audit_payload = {
                "vendor_name": v.name,
                "category": v.category,
                "landmark": v.landmark,
                "visibility_score": v.visibility_score,
                "estimated_weekly_uplift_inr": v.estimated_weekly_uplift_inr,
                "missing_assets": v.missing_assets or [],
                "recommended_tags": sp.tags if sp else [],
                "storefront": {"items": sf.items if sf else []},
            }
            reqd_md = generate_reqd_md(audit_payload, v.raw_transcript)

            post_status = "open"
            completion_summary = None
            if sp and sp.status == "launched":
                post_status = "completed"
                completion_summary = f"Launched bilingual QR Storefront + WhatsApp catalog by {sp.squad_name} ({sp.badge_code})."
            elif sp and sp.status in {"in_progress", "pending_verification"}:
                post_status = "in_progress"

            post = SocialPost(
                post_type="vendor_request",
                author_handle=author_handle,
                title=sp.title if sp else f"{v.name} — Digital Storefront Request",
                caption=(
                    f"Looking for a KLS GIT student squad to digitize {v.name} ({v.landmark})! "
                    f"Swipe slides for shopfront & blind spots, and open Rescue Kit below for reqd.md + voice note."
                ),
                images=imgs,
                tags=sp.tags if sp else [],
                category=v.category,
                reqd_md=reqd_md,
                voice_transcript=v.raw_transcript,
                voice_language=v.language_detected,
                ai_notes=v.audit_summary or {},
                vendor_id=v.id,
                sprint_id=sp.id if sp else None,
                demo_slug=v.slug,
                posted_by_scout="maaz_mk" if idx % 3 == 0 else None,
                status=post_status,
                budget_inr=1500 + (idx * 250),
                timeline_text="48 Hours",
                completion_summary=completion_summary,
                likes_count=12 + (idx * 3),
                adoptions_count=0,
            )
            db.add(post)
            db.flush()
            if sp and sp.status in {"in_progress", "launched"}:
                db.add(
                    PostComment(
                        post_id=post.id,
                        author_handle="arsh_ak",
                        author_role="student",
                        body=f"Squad {sp.squad_name} reviewed reqd.md & voice note — live QR menu verified!",
                    )
                )
            posts_created += 1

        db.commit()

    # 3. Seed Saved Posts, Sample DM Threads, Offers, Agreements & Active/Completed Projects
    if db.query(DMThread).count() == 0:
        open_vendor_post = (
            db.query(SocialPost)
            .filter(SocialPost.post_type == "vendor_request", SocialPost.status == "open")
            .first()
        )
        in_prog_post = (
            db.query(SocialPost)
            .filter(SocialPost.post_type == "vendor_request", SocialPost.status == "in_progress")
            .first()
        )
        completed_post = (
            db.query(SocialPost)
            .filter(SocialPost.post_type == "vendor_request", SocialPost.status == "completed")
            .first()
        )
        student_sys_post = (
            db.query(SocialPost)
            .filter(SocialPost.post_type == "student_system")
            .first()
        )

        # Saved posts for MK
        for p in [open_vendor_post, student_sys_post]:
            if p:
                db.add(SavedPost(user_handle="maaz_mk", post_id=p.id))

        # Thread 1: Open / In Negotiation Case 1 DM between Sai Krupa Tailors & MK
        if open_vendor_post:
            open_vendor_post.status = "in_negotiation"
            th1 = DMThread(
                post_id=open_vendor_post.id,
                vendor_handle=open_vendor_post.author_handle,
                student_handle="maaz_mk",
                last_message_preview="Proposed Terms: ₹1,500 · 48 Hours — Bilingual QR alteration menu + Maps pin",
            )
            db.add(th1)
            db.flush()
            db.add(
                PostInterest(
                    post_id=open_vendor_post.id,
                    user_handle="maaz_mk",
                    message="Can build your Google Maps pin & 3-language alteration menu in 48 hours.",
                    thread_id=th1.id,
                )
            )
            db.add(
                DMMessage(
                    thread_id=th1.id,
                    sender_handle="maaz_mk",
                    message_type="text",
                    body="Namaskara! Saw your Sai Krupa Tailors request. I can deliver the Google Maps pin, Kannada/Hindi/English rate card, and WhatsApp slot booking.",
                )
            )
            off1 = OfferProposal(
                post_id=open_vendor_post.id,
                thread_id=th1.id,
                proposer_handle="maaz_mk",
                proposer_role="student",
                vendor_handle=open_vendor_post.author_handle,
                student_handle="maaz_mk",
                case_type="case1_vendor_request",
                proposed_cost_inr=1500,
                timeline_text="48 Hours",
                scope_summary="Google Maps pin + 3-language QR alteration catalog + laminated counter poster",
                modifications=["Add placement blazer express 3-hour badge"],
                status="pending",
            )
            db.add(off1)
            db.flush()
            db.add(
                DMMessage(
                    thread_id=th1.id,
                    sender_handle="maaz_mk",
                    message_type="proposal",
                    body="Proposed Terms: ₹1,500 · 48 Hours — Google Maps pin + 3-language QR alteration catalog",
                    proposal_data={
                        "offer_id": off1.id,
                        "cost_inr": 1500,
                        "timeline_text": "48 Hours",
                        "scope_summary": off1.scope_summary,
                        "modifications": off1.modifications,
                        "status": "pending",
                    },
                )
            )

        # Thread 2: Fully Signed Agreement + Active Project (Guruprasad Xerox)
        if in_prog_post:
            th2 = DMThread(
                post_id=in_prog_post.id,
                vendor_handle=in_prog_post.author_handle,
                student_handle="arsh_ak",
                last_message_preview="Agreement signed by both parties — Project active!",
            )
            db.add(th2)
            db.flush()
            off2 = OfferProposal(
                post_id=in_prog_post.id,
                thread_id=th2.id,
                proposer_handle="arsh_ak",
                proposer_role="student",
                vendor_handle=in_prog_post.author_handle,
                student_handle="arsh_ak",
                case_type="case1_vendor_request",
                proposed_cost_inr=1800,
                timeline_text="48 Hours",
                scope_summary="WhatsApp PDF-to-Print dropbox + Thesis hardbound price QR + UPI sticker",
                modifications=["Include 7:45 AM exam-week hours highlight"],
                status="accepted",
            )
            db.add(off2)
            db.flush()
            ag2_md = (
                f"# SkillSwap Street Service Agreement — {in_prog_post.title}\n\n"
                f"- **Vendor:** @{in_prog_post.author_handle}\n"
                f"- **Student:** @arsh_ak\n"
                f"- **Agreed Cost:** ₹1,800\n"
                f"- **Timeline:** 48 Hours\n"
            )
            ag2_hash = hashlib.sha256(ag2_md.encode("utf-8")).hexdigest()
            ag2 = Agreement(
                post_id=in_prog_post.id,
                offer_id=off2.id,
                thread_id=th2.id,
                vendor_handle=in_prog_post.author_handle,
                student_handle="arsh_ak",
                title=f"Service Agreement — {in_prog_post.title}",
                agreed_cost_inr=1800,
                timeline_text="48 Hours",
                agreement_markdown=ag2_md,
                agreement_json={"scope_and_deliverables": ["WhatsApp PDF queue", "Thesis pricing QR", "UPI sticker"]},
                agreement_hash=ag2_hash,
                vendor_signature={"signer_handle": in_prog_post.author_handle, "typed_name": "Prashant Deshpande", "signed_at": now.isoformat() + "Z", "agreement_hash": ag2_hash},
                student_signature={"signer_handle": "arsh_ak", "typed_name": "Mohammed Arsh Kotwal", "signed_at": now.isoformat() + "Z", "agreement_hash": ag2_hash},
                status="fully_signed",
                ai_mode="smart_fallback",
            )
            db.add(ag2)
            db.flush()
            db.add(
                Project(
                    post_id=in_prog_post.id,
                    agreement_id=ag2.id,
                    thread_id=th2.id,
                    vendor_handle=in_prog_post.author_handle,
                    student_handle="arsh_ak",
                    title=ag2.title,
                    status="active",
                    checklist=[
                        {"id": "m-1", "title": "Publish ₹/page & Spiral/Hardbound rate card", "done": True, "category": "Deliverable"},
                        {"id": "m-2", "title": "Configure WhatsApp PDF pickup-slot order message", "done": False, "category": "Deliverable"},
                        {"id": "m-3", "title": "Stick laminated Shop QR Poster at counter", "done": False, "category": "Deliverable"},
                    ],
                    deliverable_url=f"/shop/{in_prog_post.demo_slug}",
                    storefront_slug=in_prog_post.demo_slug,
                )
            )

        # Thread 3: Completed Agreement & Completed Project (Annapurna Mess)
        if completed_post:
            th3 = DMThread(
                post_id=completed_post.id,
                vendor_handle=completed_post.author_handle,
                student_handle="rashmi_rj",
                last_message_preview="Project completed & verified at counter!",
            )
            db.add(th3)
            db.flush()
            ag3_md = (
                f"# SkillSwap Street Service Agreement — {completed_post.title}\n\n"
                f"- **Vendor:** @{completed_post.author_handle}\n"
                f"- **Student:** @rashmi_rj\n"
                f"- **Agreed Cost:** ₹2,000\n"
            )
            ag3_hash = hashlib.sha256(ag3_md.encode("utf-8")).hexdigest()
            ag3 = Agreement(
                post_id=completed_post.id,
                thread_id=th3.id,
                vendor_handle=completed_post.author_handle,
                student_handle="rashmi_rj",
                title=f"Service Agreement — {completed_post.title}",
                agreed_cost_inr=2000,
                timeline_text="48 Hours",
                agreement_markdown=ag3_md,
                agreement_json={"scope_and_deliverables": ["EN/KN/HI Tiffin Menu", "Hostel Pass WhatsApp Order", "UPI QR Poster"]},
                agreement_hash=ag3_hash,
                vendor_signature={"signer_handle": completed_post.author_handle, "typed_name": "Sunita Kulkarni", "signed_at": now.isoformat() + "Z", "agreement_hash": ag3_hash},
                student_signature={"signer_handle": "rashmi_rj", "typed_name": "Rashmi Jiddi", "signed_at": now.isoformat() + "Z", "agreement_hash": ag3_hash},
                status="fully_signed",
                ai_mode="smart_fallback",
            )
            db.add(ag3)
            db.flush()
            db.add(
                Project(
                    post_id=completed_post.id,
                    agreement_id=ag3.id,
                    thread_id=th3.id,
                    vendor_handle=completed_post.author_handle,
                    student_handle="rashmi_rj",
                    title=ag3.title,
                    status="completed",
                    checklist=[
                        {"id": "m-1", "title": "EN/KN/HI Tiffin Menu Live", "done": True, "category": "Deliverable"},
                        {"id": "m-2", "title": "WhatsApp Pre-Order & UPI QR Verified", "done": True, "category": "Deliverable"},
                    ],
                    deliverable_url=f"/shop/{completed_post.demo_slug}",
                    completion_summary=completed_post.completion_summary,
                    storefront_slug=completed_post.demo_slug,
                    completed_at=now - timedelta(hours=4),
                )
            )

        # Thread 4: Case 2 Modification discussion on Student System Post
        if student_sys_post:
            th4 = DMThread(
                post_id=student_sys_post.id,
                vendor_handle="belagavi_kunda_milk_bar",
                student_handle=student_sys_post.author_handle,
                last_message_preview="Interested in customizing this with vacuum-sealed 500g Kunda travel boxes!",
            )
            db.add(th4)
            db.flush()
            db.add(
                DMMessage(
                    thread_id=th4.id,
                    sender_handle="belagavi_kunda_milk_bar",
                    message_type="text",
                    body="Namaskara! Loved your QR system. Can we modify it to include 250g/500g Belagavi Kunda travel-box pre-orders?",
                )
            )

        db.commit()

    return {
        "vendors_created": vendors_created,
        "squads_created": squads_created,
        "profiles_created": profiles_created,
        "posts_created": posts_created,
        "total_vendors": db.query(Vendor).count(),
        "total_sprints": db.query(Sprint).count(),
        "total_squads": db.query(StudentSquad).count(),
        "total_posts": db.query(SocialPost).count(),
    }


def main():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        summary = seed_database(db)
        print(f"Seed complete: {summary}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
