"""Automated pytest suite for SkillSwap Street FastAPI backend."""

from __future__ import annotations

import os
from pathlib import Path
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Point tests at an isolated temporary SQLite DB before importing backend modules
TEST_DB_PATH = Path(__file__).resolve().parent / "test_skillswap.db"
os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DB_PATH}"

from backend.database import Base, get_db  # noqa: E402
from backend.main import app  # noqa: E402
from backend.seed import seed_database  # noqa: E402


engine = create_engine(
    f"sqlite:///{TEST_DB_PATH}",
    connect_args={"check_same_thread": False},
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture(scope="module")
def client():
    if TEST_DB_PATH.exists():
        TEST_DB_PATH.unlink()
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    seed_database(db)
    db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    if TEST_DB_PATH.exists():
        TEST_DB_PATH.unlink()


def test_health_and_seeded_sprints(client: TestClient):
    health = client.get("/api/health")
    assert health.status_code == 200
    hdata = health.json()
    assert hdata["status"] == "ok"
    assert hdata["vendors"] == 8
    assert hdata["sprints"] == 8
    assert hdata["squads"] == 3

    resp = client.get("/api/sprints")
    assert resp.status_code == 200
    sprints = resp.json()
    assert len(sprints) == 8
    statuses = {s["status"] for s in sprints}
    assert statuses == {"open", "in_progress", "launched"}


def test_audit_creates_vendor_sprint_and_storefront(client: TestClient):
    # First test Preview Audit Packet mode (no DB commit yet)
    preview_resp = client.post(
        "/api/audit",
        json={
            "vendor_name": "Preview Only Mess",
            "transcript": "Thali - ₹70, Poha - ₹25",
            "preview_only": True,
        },
    )
    assert preview_resp.status_code == 200
    preview = preview_resp.json()
    assert preview["preview_only"] is True
    assert preview["vendor"] is None
    assert preview["sprint"] is None
    assert "# reqd.md" in preview["reqd_md"]
    assert len(preview["checklist"]) == 4

    payload = {
        "vendor_name": "Kaveri Hot Idli & Filter Kaapi",
        "owner_name": "Shankar Bhat",
        "neighborhood": "Udyambag, Belagavi",
        "landmark": "Near GIT Engineering Canteen Road",
        "phone": "919845990011",
        "transcript": "Morning hot Thatte Idli - ₹35, Masala Dosa - ₹55, Filter Kaapi - ₹20. No online menu yet.",
        "language": "en",
    }
    resp = client.post("/api/audit", json=payload)
    assert resp.status_code == 200
    data = resp.json()
    assert data["vendor"]["name"] == "Kaveri Hot Idli & Filter Kaapi"
    assert data["vendor"]["initial_visibility_score"] == data["vendor"]["visibility_score"]
    assert 15 <= data["vendor"]["visibility_score"] <= 65
    assert data["vendor"]["estimated_weekly_uplift_inr"] > 1000
    assert len(data["vendor"]["missing_assets"]) >= 3
    assert data["sprint"]["status"] == "open"
    assert data["storefront_slug"].startswith("kaveri-hot-idli")

    # Verify generated storefront is immediately live & editable via PATCH
    shop_resp = client.get(f"/api/shops/{data['storefront_slug']}")
    assert shop_resp.status_code == 200
    shop = shop_resp.json()
    assert shop["vendor_name"] == "Kaveri Hot Idli & Filter Kaapi"
    assert len(shop["items"]) >= 3
    assert any(item["price_inr"] == 35 for item in shop["items"])

    patch_resp = client.patch(
        f"/api/shops/{data['storefront_slug']}",
        json={"promo_banner_en": "Flat ₹10 Off on Filter Kaapi Combo!"},
    )
    assert patch_resp.status_code == 200
    assert patch_resp.json()["promo_banner_en"] == "Flat ₹10 Off on Filter Kaapi Combo!"


def test_claim_checklist_and_complete_sprint_flow(client: TestClient):
    # Create an open sprint via multilingual Kannada intake
    audit_resp = client.post(
        "/api/audit",
        json={
            "vendor_name": "Basava Fresh Juice Center",
            "transcript": "ನಮ್ಮಲ್ಲಿ ತಾಜಾ ಕಬ್ಬಿನ ಹಾಲು 20 ರೂ., ಮಾವು ಜ್ಯೂಸ್ 50 ರೂ. ಸಿಗುತ್ತದೆ.",
            "phone": "919845778899",
        },
    )
    assert audit_resp.status_code == 200
    sprint_id = audit_resp.json()["sprint"]["id"]
    slug = audit_resp.json()["storefront_slug"]
    initial_score = audit_resp.json()["vendor"]["initial_visibility_score"]

    # Claim sprint with 2-student squad MK + AK
    claim_resp = client.post(
        f"/api/sprints/{sprint_id}/claim",
        json={"squad_members": ["MK", "AK"]},
    )
    assert claim_resp.status_code == 200
    claimed = claim_resp.json()
    assert claimed["status"] == "in_progress"
    assert claimed["squad_name"] == "MK + AK"
    assert claimed["deadline_at"] is not None

    # Toggle checklist item
    first_item_id = claimed["checklist"][0]["id"]
    chk_resp = client.post(
        f"/api/sprints/{sprint_id}/checklist",
        json={"item_id": first_item_id, "done": True},
    )
    assert chk_resp.status_code == 200
    assert chk_resp.json()["checklist"][0]["done"] is True

    # Track customer WhatsApp order click on storefront
    track_resp = client.post(f"/api/shops/{slug}/track-order")
    assert track_resp.status_code == 200
    assert track_resp.json()["whatsapp_order_clicks"] == 1

    # Step 4a: Submit completion proof -> pending_verification
    squads_before = {s["code"]: s for s in client.get("/api/squads").json()}
    complete_resp = client.post(
        f"/api/sprints/{sprint_id}/complete",
        json={"proof_note": "Laminated QR poster placed at juice counter."},
    )
    assert complete_resp.status_code == 200
    pending = complete_resp.json()
    assert pending["status"] == "pending_verification"
    assert pending["proof_note"] == "Laminated QR poster placed at juice counter."
    assert pending["vendor"]["visibility_score"] > initial_score

    # Step 4b: Vendor Approve / Sign-Off -> launched & mints GIT-RESCUE badge + credits
    verify_resp = client.post(
        f"/api/sprints/{sprint_id}/verify",
        json={"verifier_handle": "basava_owner", "approved": True},
    )
    assert verify_resp.status_code == 200
    completed = verify_resp.json()
    assert completed["status"] == "launched"
    assert completed["badge_code"] is not None
    assert completed["verified_by_handle"] == "basava_owner"
    assert all(item["done"] is True for item in completed["checklist"])

    squads_after = {s["code"]: s for s in client.get("/api/squads").json()}
    assert squads_after["MK"]["businesses_digitized"] == squads_before["MK"]["businesses_digitized"] + 1
    assert squads_after["AK"]["experiential_credits"] == squads_before["AK"]["experiential_credits"] + 3
    assert squads_after["MK"]["badges"][0]["initial_score"] == initial_score
    assert squads_after["MK"]["badges"][0]["final_score"] == completed["vendor"]["visibility_score"]


def test_seeded_shop_slug_lookup(client: TestClient):
    resp = client.get("/api/shops/annapurna-mess-tiffin")
    assert resp.status_code == 200
    shop = resp.json()
    assert shop["vendor_name"] == "Annapurna Mess & Tiffin"
    assert shop["upi_id"] == "annapurnamess@okicici"
    assert len(shop["items"]) == 4


def test_ig_social_feed_auth_media_and_adopt_flow(client: TestClient):
    # 1. Verify seeded Vendors, Students (MK/RJ/AK), Case 1 & Case 2 posts
    vendor_profs = client.get("/api/profiles?role=vendor").json()
    student_profs = client.get("/api/profiles?role=student").json()
    assert len(vendor_profs) >= 8
    assert len(student_profs) >= 3

    vendor_posts = client.get("/api/posts?post_type=vendor_request&sprint_status=open").json()
    student_posts = client.get("/api/posts?post_type=student_system").json()
    assert len(vendor_posts) >= 2
    assert all(p["sprint_status"] == "open" for p in vendor_posts)
    assert len(student_posts) >= 4
    assert len(vendor_posts[0]["images"]) >= 2
    assert "# reqd.md" in vendor_posts[0]["reqd_md"]

    # 1b. User creates their own Student profile via /api/auth/login
    stu_resp = client.post(
        "/api/auth/login",
        json={
            "display_name": "Test Student Builder",
            "handle": "test_student",
            "role": "student",
            "phone": "919845001122",
            "neighborhood": "KLS GIT, Udyambag",
        },
    )
    assert stu_resp.status_code == 200
    student_profile = stu_resp.json()
    assert student_profile["role"] == "student"
    assert student_profile["squad_code"] is not None

    # 2. Register a new Vendor via zero-friction login endpoint
    reg_resp = client.post(
        "/api/auth/login",
        json={
            "display_name": "Belagavi Fresh Bakery",
            "role": "vendor",
            "phone": "919845443322",
            "neighborhood": "Udyambag, Belagavi",
        },
    )
    assert reg_resp.status_code == 200
    vendor_profile = reg_resp.json()
    assert vendor_profile["role"] == "vendor"
    assert "322" in vendor_profile["phone_masked"]

    # 3. Upload a media slide via /api/media/upload
    upload_resp = client.post(
        "/api/media/upload",
        files={"file": ("shopfront.svg", b"<svg xmlns='http://www.w3.org/2000/svg'></svg>", "image/svg+xml")},
    )
    assert upload_resp.status_code == 200
    media_url = upload_resp.json()["url"]
    assert media_url.startswith("/uploads/")

    # 4. Create a Vendor Request IG post (with privacy guard check)
    v_post_resp = client.post(
        "/api/posts/vendor-request",
        json={
            "author_handle": vendor_profile["handle"],
            "posted_by_scout": student_profile["handle"],
            "vendor_name": "Belagavi Fresh Bakery",
            "landmark": "Near GIT Main Gate",
            "phone": "919845443322",
            "caption": "Need QR menu for puffs & cakes",
            "voice_transcript": "Veg Puff - ₹20, Butter Khari - ₹35, Chocolate Pastry - ₹45",
            "images": [media_url],
        },
    )
    assert v_post_resp.status_code == 200
    created_post = v_post_resp.json()
    assert len(created_post["images"]) == 3
    assert "Veg Puff" in created_post["reqd_md"]
    assert created_post["posted_by_scout"] == student_profile["handle"]

    # Public viewer (@test_student) sees masked contact before claiming
    public_view = client.get(
        f"/api/posts?post_type=vendor_request&viewer_handle={student_profile['handle']}"
    ).json()
    target_public = next(p for p in public_view if p["id"] == created_post["id"])
    assert target_public["contact_unlocked_phone"] is None

    # Like & comment on the post
    like_resp = client.post(f"/api/posts/{created_post['id']}/like")
    assert like_resp.status_code == 200
    assert like_resp.json()["likes_count"] == 1

    cmt_resp = client.post(
        f"/api/posts/{created_post['id']}/comments",
        json={"author_handle": student_profile["handle"], "author_role": "student", "body": "On it!"},
    )
    assert cmt_resp.status_code == 200

    # Claim sprint using student's squad_code -> removes from open feed & unlocks vendor phone
    claim = client.post(
        f"/api/sprints/{created_post['sprint_id']}/claim",
        json={"squad_members": [student_profile["squad_code"]]},
    )
    assert claim.status_code == 200
    open_feed_after_claim = client.get("/api/posts?post_type=vendor_request&sprint_status=open").json()
    assert all(p["id"] != created_post["id"] for p in open_feed_after_claim)

    claimed_view = client.get(
        f"/api/posts?post_type=vendor_request&sprint_status=all&viewer_handle={student_profile['handle']}"
    ).json()
    target_claimed = next(p for p in claimed_view if p["id"] == created_post["id"])
    assert target_claimed["contact_unlocked_phone"] == "919845443322"

    # 5. User-created Student posts a reusable System, and Vendor 1-click Adopts & Customizes it
    sys_post = client.post(
        "/api/posts/student-system",
        json={
            "author_handle": student_profile["handle"],
            "title": "Bakery Pre-Order & Cake Booking System",
            "caption": "Includes WhatsApp cake customization & UPI advance QR",
            "category": "Food & Tiffin",
        },
    )
    assert sys_post.status_code == 200
    sys_id = sys_post.json()["id"]

    adopt_resp = client.post(
        f"/api/posts/{sys_id}/adopt",
        json={
            "vendor_handle": vendor_profile["handle"],
            "vendor_name": "Swami Bakery Corner",
            "landmark": "Udyambag Cross",
            "phone": "919845556677",
            "voice_transcript": "Pineapple Cake - ₹320, Eggless Puff - ₹25",
            "customization_notes": "Add eggless tag on menu",
        },
    )
    assert adopt_resp.status_code == 200
    adopted = adopt_resp.json()
    assert adopted["adoptions_count"] == 1
    assert adopted["generated_shop_slug"].startswith("swami-bakery-corner")
    assert client.get(f"/api/shops/{adopted['generated_shop_slug']}").status_code == 200

    # 6. Dual-path dispatch (Publish & Claim Immediately) + Profile owner vs viewer privacy
    claim_imm_resp = client.post(
        "/api/posts/vendor-request",
        json={
            "author_handle": vendor_profile["handle"],
            "posted_by_scout": student_profile["handle"],
            "vendor_name": "Immediate Claim Chai",
            "landmark": "GIT Cross",
            "phone": "919845111222",
            "voice_transcript": "Chai - ₹15, Samosa - ₹20",
            "claim_immediately": True,
            "claiming_squad_members": [student_profile["squad_code"]],
        },
    )
    assert claim_imm_resp.status_code == 200
    assert claim_imm_resp.json()["sprint_status"] == "in_progress"

    # Profile privacy: owner sees phone_raw, non-owner sees None
    owner_prof = client.get(
        f"/api/profiles/{student_profile['handle']}?viewer_handle={student_profile['handle']}"
    ).json()
    other_prof = client.get(
        f"/api/profiles/{student_profile['handle']}?viewer_handle={vendor_profile['handle']}"
    ).json()
    assert owner_prof["phone_raw"] == "919845001122"
    assert other_prof["phone_raw"] is None


def test_otp_auth_dm_offers_agreements_signatures_and_projects_flow(client: TestClient):
    # 1. Mobile + Demo OTP (1234) Auth for new Student & Vendor
    otp_send = client.post("/api/auth/send-otp", json={"phone": "9880112233"})
    assert otp_send.status_code == 200
    assert otp_send.json()["demo_otp"] == "1234"

    bad_otp = client.post(
        "/api/auth/verify-otp",
        json={"phone": "9880112233", "otp": "9999", "role": "student", "display_name": "Bad OTP"},
    )
    assert bad_otp.status_code == 400

    stu_sess = client.post(
        "/api/auth/verify-otp",
        json={
            "phone": "9880112233",
            "otp": "1234",
            "role": "student",
            "display_name": "Kiran Student",
            "handle": "kiran_dev",
            "neighborhood": "KLS GIT Belagavi",
        },
    ).json()
    assert stu_sess["token"].startswith("sss_")
    me_resp = client.get("/api/auth/me", headers={"Authorization": f"Bearer {stu_sess['token']}"})
    assert me_resp.status_code == 200
    assert me_resp.json()["handle"] == "kiran_dev"

    ven_sess = client.post(
        "/api/auth/verify-otp",
        json={
            "phone": "9880445566",
            "otp": "1234",
            "role": "vendor",
            "display_name": "Udyambag Juice Junction",
            "handle": "juice_junction",
            "neighborhood": "Udyambag Main Rd",
        },
    ).json()
    assert ven_sess["user"]["role"] == "vendor"

    # 2. Case 1: Vendor creates post, Student saves & shows interest -> DM -> Reject -> Re-propose -> Accept
    v_post = client.post(
        "/api/posts/vendor-request",
        json={
            "author_handle": "juice_junction",
            "vendor_name": "Udyambag Juice Junction",
            "landmark": "Near GIT Gate",
            "phone": "919880445566",
            "caption": "Need digital juice menu & WhatsApp pickup",
            "voice_transcript": "Sugarcane Juice - ₹20, Mango Shake - ₹50",
            "budget_inr": 1600,
            "timeline_text": "48 Hours",
        },
    ).json()
    post_id = v_post["id"]

    # Bookmark / Save toggle
    save_on = client.post(f"/api/posts/{post_id}/save", json={"user_handle": "kiran_dev"}).json()
    assert save_on["saved"] is True
    saved_list = client.get("/api/posts/saved?user_handle=kiran_dev").json()
    assert any(p["id"] == post_id for p in saved_list)

    # Show Interest -> auto-creates 1-on-1 DM Thread
    interest = client.post(
        "/api/interests",
        json={"post_id": post_id, "user_handle": "kiran_dev", "message": "Interested!"},
    ).json()
    thread_id = interest["thread_id"]
    assert thread_id > 0

    # DM chat message
    dm_msg = client.post(
        f"/api/dm/threads/{thread_id}/messages",
        json={"sender_handle": "kiran_dev", "body": "Can we include Kannada & Hindi menu?"},
    )
    assert dm_msg.status_code == 200

    # Propose Terms #1 -> Vendor Rejects -> Post returns to 'open'
    off1 = client.post(
        "/api/offers/propose",
        json={
            "post_id": post_id,
            "thread_id": thread_id,
            "proposer_handle": "kiran_dev",
            "proposed_cost_inr": 2500,
            "timeline_text": "72 Hours",
            "scope_summary": "QR Menu + Billing",
        },
    ).json()
    rej = client.post(
        f"/api/offers/{off1['id']}/respond",
        json={"responder_handle": "juice_junction", "action": "reject", "reason": "Budget is ₹1600"},
    ).json()
    assert rej["status"] == "rejected"
    posts_after_rej = client.get(f"/api/posts?author_handle=juice_junction").json()
    assert posts_after_rej[0]["status"] == "open"

    # Propose Terms #2 -> Vendor Accepts
    off2 = client.post(
        "/api/offers/propose",
        json={
            "post_id": post_id,
            "thread_id": thread_id,
            "proposer_handle": "kiran_dev",
            "proposed_cost_inr": 1600,
            "timeline_text": "48 Hours",
            "scope_summary": "EN/KN/HI QR Menu + WhatsApp Order + UPI Poster",
            "modifications": ["Add sugar-free tag"],
        },
    ).json()
    acc = client.post(
        f"/api/offers/{off2['id']}/respond",
        json={"responder_handle": "juice_junction", "action": "accept"},
    ).json()
    assert acc["status"] == "accepted"

    # 3. AI Legal Agreement Generation & Dual Digital Signatures
    ag = client.post("/api/agreements/generate", json={"offer_id": off2["id"]}).json()
    assert ag["status"] == "draft"
    assert len(ag["agreement_hash"]) == 64
    assert "1,600" in ag["agreement_markdown"]

    # Student signs -> pending_vendor_signature
    sig_stu = client.post(
        f"/api/agreements/{ag['id']}/sign",
        json={
            "signer_handle": "kiran_dev",
            "typed_name": "Kiran Student",
            "signature_data_url": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUg==",
        },
    ).json()
    assert sig_stu["status"] == "pending_vendor_signature"

    # Vendor signs -> fully_signed & auto-creates active Project
    sig_ven = client.post(
        f"/api/agreements/{ag['id']}/sign",
        json={
            "signer_handle": "juice_junction",
            "typed_name": "Udyambag Juice Owner",
            "signature_data_url": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUg==",
        },
    ).json()
    assert sig_ven["status"] == "fully_signed"
    project_id = sig_ven["project_id"]
    assert project_id is not None

    # 4. Project Workspace Milestone & Complete -> Original Post marked Completed
    proj = client.get(f"/api/projects/{project_id}").json()
    assert proj["status"] == "active"
    assert proj["post_status"] == "in_progress"

    chk = client.post(
        f"/api/projects/{project_id}/checklist",
        json={"item_id": proj["checklist"][0]["id"], "done": True},
    ).json()
    assert chk["checklist"][0]["done"] is True

    done_proj = client.post(
        f"/api/projects/{project_id}/complete",
        json={"completion_summary": "QR poster mounted & WhatsApp order live!"},
    ).json()
    assert done_proj["status"] == "completed"
    assert done_proj["post_status"] == "completed"

    # 5. Case 2: Student Solution Post -> Vendor requests Modification -> Student Accepts
    s_post = client.post(
        "/api/posts/student-system",
        json={
            "author_handle": "kiran_dev",
            "title": "Instant Juice Bar QR Template",
            "caption": "Ready-made menu + WhatsApp cart",
            "budget_inr": 1000,
        },
    ).json()
    int2 = client.post(
        "/api/interests",
        json={"post_id": s_post["id"], "user_handle": "juice_junction", "message": "Need Marathi + combo packs"},
    ).json()
    mod_offer = client.post(
        "/api/offers/propose",
        json={
            "post_id": s_post["id"],
            "thread_id": int2["thread_id"],
            "proposer_handle": "juice_junction",
            "proposed_cost_inr": 1300,
            "timeline_text": "36 Hours",
            "scope_summary": "Customize template with Marathi toggle & combo deals",
            "modifications": ["Marathi menu", "Combo discount banner"],
        },
    ).json()
    assert mod_offer["case_type"] == "case2_student_solution"
    mod_acc = client.post(
        f"/api/offers/{mod_offer['id']}/respond",
        json={"responder_handle": "kiran_dev", "action": "accept"},
    ).json()
    assert mod_acc["status"] == "accepted"

    # Logout clears session token
    out = client.post("/api/auth/logout", headers={"Authorization": f"Bearer {stu_sess['token']}"})
    assert out.status_code == 200
    assert client.get("/api/auth/me", headers={"Authorization": f"Bearer {stu_sess['token']}"}).status_code == 401


