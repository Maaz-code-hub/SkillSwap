"""FastAPI application for SkillSwap Street: AI Co-Founder for Neighborhood Micro-Businesses."""

from __future__ import annotations

from contextlib import asynccontextmanager
from datetime import timedelta
import os
from pathlib import Path
from typing import List, Optional
import uuid

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, File, Form, Header, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text
from sqlalchemy.orm import Session, joinedload

from .ai_engine import (
    generate_legal_agreement,
    generate_reqd_md,
    mask_phone,
    run_shop_audit,
    slugify,
)
from .database import Base, SessionLocal, engine, get_db
from .media_gen import UPLOADS_DIR, ensure_system_carousel, ensure_vendor_carousel
from .models import (
    AdoptionRequest,
    Agreement,
    DMMessage,
    DMThread,
    OfferProposal,
    PostComment,
    PostInterest,
    Project,
    SavedPost,
    SessionToken,
    SocialPost,
    Sprint,
    Storefront,
    StudentSquad,
    UserProfile,
    Vendor,
    utcnow,
)
from .schemas import (
    AdoptSystemRequest,
    AgreementOut,
    AuditRequest,
    AuditResponse,
    ClaimSprintRequest,
    CommentCreateRequest,
    CommentOut,
    CompleteProjectRequest,
    CompleteSprintRequest,
    CreateDMThreadRequest,
    CreateProjectRequest,
    CreateStudentSystemRequest,
    CreateVendorPostRequest,
    DMMessageCreateRequest,
    DMMessageOut,
    DMThreadOut,
    GenerateAgreementRequest,
    LoginOrRegisterRequest,
    OfferProposalOut,
    ProjectOut,
    ProposeOfferRequest,
    RespondOfferRequest,
    SavePostRequest,
    SendOTPRequest,
    SessionOut,
    ShowInterestRequest,
    SignAgreementRequest,
    SocialPostOut,
    SprintOut,
    StorefrontOut,
    StudentSquadOut,
    ToggleChecklistRequest,
    ToggleProjectChecklistRequest,
    UpdateStorefrontRequest,
    UserProfileOut,
    VerifyOTPRequest,
    VerifySprintRequest,
)
from .seed import seed_database

# Load .env from project root if present
ROOT_ENV = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(ROOT_ENV)


def _ensure_sqlite_columns():
    """Safely add new columns to existing SQLite tables without wiping user data."""
    with engine.begin() as conn:
        v_cols = {row[1] for row in conn.execute(text("PRAGMA table_info(vendors)"))}
        if "initial_visibility_score" not in v_cols:
            conn.execute(text("ALTER TABLE vendors ADD COLUMN initial_visibility_score INTEGER DEFAULT 28"))
            conn.execute(text("UPDATE vendors SET initial_visibility_score = visibility_score"))

        s_cols = {row[1] for row in conn.execute(text("PRAGMA table_info(sprints)"))}
        if "proof_note" not in s_cols:
            conn.execute(text("ALTER TABLE sprints ADD COLUMN proof_note TEXT"))
        if "proof_photo_url" not in s_cols:
            conn.execute(text("ALTER TABLE sprints ADD COLUMN proof_photo_url TEXT"))
        if "verified_by_handle" not in s_cols:
            conn.execute(text("ALTER TABLE sprints ADD COLUMN verified_by_handle VARCHAR(60)"))

        p_cols = {row[1] for row in conn.execute(text("PRAGMA table_info(social_posts)"))}
        if "status" not in p_cols:
            conn.execute(text("ALTER TABLE social_posts ADD COLUMN status VARCHAR(30) DEFAULT 'open'"))
        if "budget_inr" not in p_cols:
            conn.execute(text("ALTER TABLE social_posts ADD COLUMN budget_inr INTEGER DEFAULT 1500"))
        if "timeline_text" not in p_cols:
            conn.execute(text("ALTER TABLE social_posts ADD COLUMN timeline_text VARCHAR(80) DEFAULT '48 Hours'"))
        if "completion_summary" not in p_cols:
            conn.execute(text("ALTER TABLE social_posts ADD COLUMN completion_summary TEXT"))


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize SQLite schema and auto-seed Belagavi demo data on startup."""
    Base.metadata.create_all(bind=engine)
    _ensure_sqlite_columns()
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title="SkillSwap Street API",
    description="AI Co-Founder for Neighborhood Micro-Businesses around KLS GIT / Belagavi",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=str(UPLOADS_DIR)), name="uploads")


def _unique_slug(db: Session, base_name: str) -> str:
    base = slugify(base_name)
    candidate = base
    counter = 2
    while db.query(Vendor).filter(Vendor.slug == candidate).first() is not None:
        candidate = f"{base}-{counter}"
        counter += 1
    return candidate


@app.get("/api/health")
def health_check(db: Session = Depends(get_db)):
    groq_configured = bool(os.getenv("GROQ_API_KEY", "").strip())
    return {
        "status": "ok",
        "ai_mode": "groq_live" if groq_configured else "smart_fallback",
        "vendors": db.query(Vendor).count(),
        "sprints": db.query(Sprint).count(),
        "squads": db.query(StudentSquad).count(),
    }


@app.get("/api/sprints", response_model=List[SprintOut])
def list_sprints(status: Optional[str] = None, db: Session = Depends(get_db)):
    query = db.query(Sprint).options(joinedload(Sprint.vendor)).order_by(Sprint.id.desc())
    if status and status in {"open", "in_progress", "pending_verification", "launched"}:
        query = query.filter(Sprint.status == status)
    return query.all()


@app.get("/api/sprints/{sprint_id}", response_model=SprintOut)
def get_sprint(sprint_id: int, db: Session = Depends(get_db)):
    sprint = (
        db.query(Sprint)
        .options(joinedload(Sprint.vendor))
        .filter(Sprint.id == sprint_id)
        .first()
    )
    if not sprint:
        raise HTTPException(status_code=404, detail="Sprint not found")
    return sprint


@app.post("/api/audit", response_model=AuditResponse)
async def create_audit_and_sprint(payload: AuditRequest, db: Session = Depends(get_db)):
    """Ingest vendor voice transcript and/or image (base64), run AI Blind-Spot Audit, and scaffold Sprint + Storefront."""
    if not (payload.transcript or "").strip() and not payload.image_base64 and not (payload.vendor_name or "").strip():
        raise HTTPException(
            status_code=400,
            detail="Provide at least a vendor name, voice/menu transcript, or shopfront photo.",
        )

    audit_result = await run_shop_audit(
        vendor_name=payload.vendor_name,
        owner_name=payload.owner_name,
        category=payload.category,
        neighborhood=payload.neighborhood or "Udyambag, Belagavi",
        landmark=payload.landmark or "Near KLS GIT Gate, Udyambag",
        phone=payload.phone or "919845011223",
        upi_id=payload.upi_id,
        language=payload.language,
        transcript=payload.transcript or "",
        image_base64=payload.image_base64,
    )

    reqd_md = generate_reqd_md(audit_result, payload.transcript or "")

    if payload.preview_only:
        return AuditResponse(
            ai_mode=audit_result["ai_mode"],
            preview_only=True,
            audit=audit_result["audit_summary"],
            vendor_name=audit_result["vendor_name"],
            category=audit_result["category"],
            language_detected=audit_result["language_detected"],
            visibility_score=audit_result["visibility_score"],
            estimated_weekly_uplift_inr=audit_result["estimated_weekly_uplift_inr"],
            missing_assets=audit_result["missing_assets"],
            recommended_tags=audit_result["recommended_tags"],
            checklist=audit_result["checklist"],
            storefront=audit_result["storefront"],
            reqd_md=reqd_md,
        )

    slug = _unique_slug(db, audit_result["vendor_name"])

    vendor = Vendor(
        name=audit_result["vendor_name"],
        slug=slug,
        category=audit_result["category"],
        neighborhood=audit_result["neighborhood"],
        landmark=audit_result["landmark"],
        owner_name=audit_result["owner_name"],
        phone=audit_result["phone"],
        upi_id=audit_result["upi_id"],
        language_detected=audit_result["language_detected"],
        raw_transcript=payload.transcript or "[Photo Intake]",
        shop_photo_url=payload.image_base64[:120000] if payload.image_base64 else None,
        initial_visibility_score=audit_result["visibility_score"],
        visibility_score=audit_result["visibility_score"],
        estimated_weekly_uplift_inr=audit_result["estimated_weekly_uplift_inr"],
        missing_assets=audit_result["missing_assets"],
        audit_summary=audit_result["audit_summary"],
    )
    db.add(vendor)
    db.flush()

    sprint = Sprint(
        vendor_id=vendor.id,
        title=audit_result["sprint_title"],
        description=audit_result["sprint_description"],
        status="open",
        tags=audit_result["recommended_tags"],
        checklist=audit_result["checklist"],
        impact_clicks=0,
        credits_awarded=2,
    )
    db.add(sprint)
    db.flush()

    sf_data = audit_result["storefront"]
    storefront = Storefront(
        vendor_id=vendor.id,
        slug=slug,
        tagline_en=sf_data["tagline_en"],
        tagline_kn=sf_data["tagline_kn"],
        tagline_hi=sf_data["tagline_hi"],
        accent_color=sf_data["accent_color"],
        open_hours=sf_data["open_hours"],
        upi_id=audit_result["upi_id"],
        whatsapp_number=audit_result["phone"],
        promo_banner_en=sf_data["promo_banner_en"],
        promo_banner_kn=sf_data["promo_banner_kn"],
        promo_banner_hi=sf_data["promo_banner_hi"],
        items=sf_data["items"],
    )
    db.add(storefront)
    db.flush()

    # Also auto-publish an IG-style Vendor Request post with 3 carousel slides & reqd.md
    v_handle = slug.replace("-", "_")[:28]
    v_profile = db.query(UserProfile).filter(UserProfile.handle == v_handle).first()
    if not v_profile:
        v_profile = UserProfile(
            handle=v_handle,
            display_name=vendor.name,
            role="vendor",
            bio=f"{vendor.category} · {vendor.landmark}",
            neighborhood=vendor.neighborhood,
            phone_masked=mask_phone(vendor.phone),
            phone_raw=vendor.phone,
            avatar_color="#FF5500",
            skills_or_category=[vendor.category],
            verified=True,
            vendor_id=vendor.id,
        )
        db.add(v_profile)
        db.flush()

    carousel_imgs = ensure_vendor_carousel(
        slug=slug,
        vendor_name=vendor.name,
        category=vendor.category,
        landmark=vendor.landmark,
        score=vendor.visibility_score,
        uplift=vendor.estimated_weekly_uplift_inr,
        missing_assets=vendor.missing_assets or [],
        items=sf_data["items"],
    )
    reqd_md = generate_reqd_md(audit_result, payload.transcript or "")
    db.add(
        SocialPost(
            post_type="vendor_request",
            author_handle=v_profile.handle,
            title=sprint.title,
            caption=(
                f"30-Second Shop Rescue audit for {vendor.name} ({vendor.landmark}). "
                f"Open Rescue Kit below for reqd.md, voice transcript & AI notes!"
            ),
            images=carousel_imgs,
            tags=sprint.tags,
            category=vendor.category,
            reqd_md=reqd_md,
            voice_transcript=vendor.raw_transcript,
            voice_language=vendor.language_detected,
            ai_notes=vendor.audit_summary,
            vendor_id=vendor.id,
            sprint_id=sprint.id,
            demo_slug=slug,
        )
    )
    db.commit()

    sprint_loaded = (
        db.query(Sprint)
        .options(joinedload(Sprint.vendor))
        .filter(Sprint.id == sprint.id)
        .first()
    )

    return AuditResponse(
        ai_mode=audit_result["ai_mode"],
        preview_only=False,
        vendor=vendor,
        sprint=sprint_loaded,
        storefront_slug=slug,
        audit=audit_result["audit_summary"],
        vendor_name=vendor.name,
        category=vendor.category,
        language_detected=vendor.language_detected,
        visibility_score=vendor.visibility_score,
        estimated_weekly_uplift_inr=vendor.estimated_weekly_uplift_inr,
        missing_assets=vendor.missing_assets or [],
        recommended_tags=sprint.tags or [],
        checklist=sprint.checklist or [],
        storefront=audit_result["storefront"],
        reqd_md=reqd_md,
    )


@app.post("/api/audit/upload", response_model=AuditResponse)
async def create_audit_multipart(
    vendor_name: Optional[str] = Form(default=None),
    owner_name: Optional[str] = Form(default=None),
    category: Optional[str] = Form(default=None),
    neighborhood: str = Form(default="Udyambag, Belagavi"),
    landmark: str = Form(default="Near KLS GIT Gate, Udyambag"),
    phone: str = Form(default="919845011223"),
    upi_id: Optional[str] = Form(default=None),
    language: str = Form(default="auto"),
    transcript: str = Form(default=""),
    image: Optional[UploadFile] = File(default=None),
    db: Session = Depends(get_db),
):
    """Multipart alternative for direct file uploads of handwritten menus or shopfronts."""
    import base64

    image_b64 = None
    if image is not None:
        raw_bytes = await image.read()
        if raw_bytes:
            mime = image.content_type or "image/jpeg"
            encoded = base64.b64encode(raw_bytes).decode("ascii")
            image_b64 = f"data:{mime};base64,{encoded}"

    req = AuditRequest(
        vendor_name=vendor_name,
        owner_name=owner_name,
        category=category,
        neighborhood=neighborhood,
        landmark=landmark,
        phone=phone,
        upi_id=upi_id,
        language=language,
        transcript=transcript,
        image_base64=image_b64,
    )
    return await create_audit_and_sprint(req, db)


@app.post("/api/sprints/{sprint_id}/claim", response_model=SprintOut)
def claim_sprint(sprint_id: int, payload: ClaimSprintRequest, db: Session = Depends(get_db)):
    sprint = (
        db.query(Sprint)
        .options(joinedload(Sprint.vendor))
        .filter(Sprint.id == sprint_id)
        .first()
    )
    if not sprint:
        raise HTTPException(status_code=404, detail="Sprint not found")
    if sprint.status == "launched":
        raise HTTPException(status_code=400, detail="Sprint is already launched")

    members = [m.strip().upper() for m in payload.squad_members if m.strip()]
    if not members:
        members = ["MK", "RJ"]

    now = utcnow()
    sprint.status = "in_progress"
    sprint.squad_members = members
    sprint.squad_name = " + ".join(members)
    sprint.claimed_at = now
    sprint.deadline_at = now + timedelta(hours=48)
    db.commit()
    db.refresh(sprint)
    return sprint


@app.post("/api/sprints/{sprint_id}/checklist", response_model=SprintOut)
def toggle_checklist_item(
    sprint_id: int, payload: ToggleChecklistRequest, db: Session = Depends(get_db)
):
    sprint = (
        db.query(Sprint)
        .options(joinedload(Sprint.vendor))
        .filter(Sprint.id == sprint_id)
        .first()
    )
    if not sprint:
        raise HTTPException(status_code=404, detail="Sprint not found")

    updated = []
    found = False
    for item in sprint.checklist or []:
        if item.get("id") == payload.item_id:
            updated.append({**item, "done": payload.done})
            found = True
        else:
            updated.append(item)

    if not found:
        raise HTTPException(status_code=404, detail="Checklist item not found")

    sprint.checklist = updated
    db.commit()
    db.refresh(sprint)
    return sprint


def _mint_launch_badge_and_credits(sprint: Sprint, db: Session, verifier_handle: Optional[str] = None):
    """Transition sprint to launched, mint GIT-RESCUE badge, and credit squad members."""
    now = utcnow()
    members = sprint.squad_members or ["MK", "RJ"]
    if not sprint.squad_name:
        sprint.squad_members = members
        sprint.squad_name = " + ".join(members)
    if not sprint.claimed_at:
        sprint.claimed_at = now - timedelta(hours=12)
        sprint.deadline_at = sprint.claimed_at + timedelta(hours=48)

    sprint.checklist = [{**item, "done": True} for item in (sprint.checklist or [])]
    sprint.status = "launched"
    sprint.launched_at = now
    sprint.credits_awarded = 3
    sprint.badge_code = f"GIT-RESCUE-{sprint.id:03d}"
    if verifier_handle:
        sprint.verified_by_handle = verifier_handle

    vendor = sprint.vendor
    if vendor.initial_visibility_score is None:
        vendor.initial_visibility_score = vendor.visibility_score
    vendor.visibility_score = min(95, max(vendor.visibility_score, vendor.initial_visibility_score + 48, 84))

    awarded_date = now.strftime("%Y-%m-%d")
    for member_code in members:
        student = db.query(StudentSquad).filter(StudentSquad.code == member_code).first()
        if student:
            student.businesses_digitized += 1
            student.experiential_credits += sprint.credits_awarded
            student.live_customer_clicks += max(sprint.impact_clicks, 12)
            existing_badges = list(student.badges or [])
            if not any(b.get("badge_id") == sprint.badge_code for b in existing_badges):
                existing_badges.insert(
                    0,
                    {
                        "badge_id": sprint.badge_code,
                        "title": f"{vendor.category} Rescue · Verified Campus Impact",
                        "vendor_name": vendor.name,
                        "vendor_slug": vendor.slug,
                        "initial_score": vendor.initial_visibility_score,
                        "final_score": vendor.visibility_score,
                        "awarded_at": awarded_date,
                    },
                )
                student.badges = existing_badges


@app.post("/api/sprints/{sprint_id}/complete", response_model=SprintOut)
def complete_sprint(
    sprint_id: int,
    payload: Optional[CompleteSprintRequest] = None,
    db: Session = Depends(get_db),
):
    sprint = (
        db.query(Sprint)
        .options(joinedload(Sprint.vendor))
        .filter(Sprint.id == sprint_id)
        .first()
    )
    if not sprint:
        raise HTTPException(status_code=404, detail="Sprint not found")

    req = payload or CompleteSprintRequest()
    if not (req.proof_note or "").strip() and not req.proof_photo_url:
        raise HTTPException(
            status_code=400,
            detail="Provide a completion summary or proof photo before submitting.",
        )

    if sprint.status != "launched":
        sprint.proof_note = req.proof_note
        if req.proof_photo_url:
            sprint.proof_photo_url = req.proof_photo_url
        sprint.checklist = [{**item, "done": True} for item in (sprint.checklist or [])]

        vendor = sprint.vendor
        if vendor.initial_visibility_score is None:
            vendor.initial_visibility_score = vendor.visibility_score
        vendor.visibility_score = min(95, max(vendor.visibility_score + 48, 84))

        if req.self_verified:
            _mint_launch_badge_and_credits(sprint, db)
        else:
            sprint.status = "pending_verification"

    db.commit()
    db.refresh(sprint)
    return sprint


@app.post("/api/sprints/{sprint_id}/verify", response_model=SprintOut)
def verify_sprint(
    sprint_id: int,
    payload: Optional[VerifySprintRequest] = None,
    db: Session = Depends(get_db),
):
    """Vendor Sign-Off / Approval transitioning pending_verification -> launched and minting badges."""
    sprint = (
        db.query(Sprint)
        .options(joinedload(Sprint.vendor))
        .filter(Sprint.id == sprint_id)
        .first()
    )
    if not sprint:
        raise HTTPException(status_code=404, detail="Sprint not found")

    req = payload or VerifySprintRequest()
    if not req.approved:
        sprint.status = "in_progress"
        if req.feedback:
            sprint.proof_note = f"Revision requested: {req.feedback}"
    elif sprint.status != "launched":
        _mint_launch_badge_and_credits(sprint, db, verifier_handle=req.verifier_handle)

    db.commit()
    db.refresh(sprint)
    return sprint


@app.get("/api/shops/{slug}", response_model=StorefrontOut)
def get_storefront(slug: str, db: Session = Depends(get_db)):
    sf = db.query(Storefront).filter(Storefront.slug == slug).first()
    if not sf:
        raise HTTPException(status_code=404, detail="Storefront not found")

    vendor = db.query(Vendor).filter(Vendor.id == sf.vendor_id).first()
    sprint = db.query(Sprint).filter(Sprint.vendor_id == sf.vendor_id).order_by(Sprint.id.desc()).first()

    # Increment storefront view counter for live impact metrics
    sf.view_count += 1
    db.commit()
    db.refresh(sf)

    return StorefrontOut(
        id=sf.id,
        vendor_id=sf.vendor_id,
        slug=sf.slug,
        vendor_name=vendor.name,
        category=vendor.category,
        neighborhood=vendor.neighborhood,
        landmark=vendor.landmark,
        owner_name=vendor.owner_name,
        initial_visibility_score=vendor.initial_visibility_score or vendor.visibility_score,
        visibility_score=vendor.visibility_score,
        sprint_status=sprint.status if sprint else "open",
        squad_name=sprint.squad_name if sprint else None,
        tagline_en=sf.tagline_en,
        tagline_kn=sf.tagline_kn,
        tagline_hi=sf.tagline_hi,
        accent_color=sf.accent_color,
        open_hours=sf.open_hours,
        upi_id=sf.upi_id,
        whatsapp_number=sf.whatsapp_number,
        promo_banner_en=sf.promo_banner_en,
        promo_banner_kn=sf.promo_banner_kn,
        promo_banner_hi=sf.promo_banner_hi,
        items=sf.items,
        view_count=sf.view_count,
        whatsapp_order_clicks=sf.whatsapp_order_clicks,
    )


@app.patch("/api/shops/{slug}", response_model=StorefrontOut)
def update_storefront(
    slug: str, payload: UpdateStorefrontRequest, db: Session = Depends(get_db)
):
    """Allow student squad or vendor to edit storefront items, promo banner, or hours."""
    sf = db.query(Storefront).filter(Storefront.slug == slug).first()
    if not sf:
        raise HTTPException(status_code=404, detail="Storefront not found")
    if payload.open_hours is not None:
        sf.open_hours = payload.open_hours
    if payload.promo_banner_en is not None:
        sf.promo_banner_en = payload.promo_banner_en
    if payload.promo_banner_kn is not None:
        sf.promo_banner_kn = payload.promo_banner_kn
    if payload.promo_banner_hi is not None:
        sf.promo_banner_hi = payload.promo_banner_hi
    if payload.items is not None:
        sf.items = [it.model_dump() for it in payload.items]
    db.commit()
    return get_storefront(slug, db)


@app.post("/api/shops/{slug}/track-order")
def track_whatsapp_order_click(slug: str, db: Session = Depends(get_db)):
    sf = db.query(Storefront).filter(Storefront.slug == slug).first()
    if not sf:
        raise HTTPException(status_code=404, detail="Storefront not found")
    sf.whatsapp_order_clicks += 1

    sprint = db.query(Sprint).filter(Sprint.vendor_id == sf.vendor_id).order_by(Sprint.id.desc()).first()
    if sprint:
        sprint.impact_clicks += 1
        for member_code in sprint.squad_members or []:
            student = db.query(StudentSquad).filter(StudentSquad.code == member_code).first()
            if student:
                student.live_customer_clicks += 1

    db.commit()
    return {
        "slug": slug,
        "whatsapp_order_clicks": sf.whatsapp_order_clicks,
        "impact_clicks": sprint.impact_clicks if sprint else 0,
    }


@app.get("/api/squads", response_model=List[StudentSquadOut])
def list_squads(db: Session = Depends(get_db)):
    return (
        db.query(StudentSquad)
        .order_by(StudentSquad.experiential_credits.desc(), StudentSquad.live_customer_clicks.desc())
        .all()
    )


# ---------------------------------------------------------------------------
# IG-Style 2-Sided Social Platform Endpoints (Profiles, Media, Feed, Adopt)
# ---------------------------------------------------------------------------


def _serialize_post(
    post: SocialPost,
    db: Session,
    viewer_handle: Optional[str] = None,
) -> SocialPostOut:
    author = db.query(UserProfile).filter(UserProfile.handle == post.author_handle).first()
    sprint = db.query(Sprint).filter(Sprint.id == post.sprint_id).first() if post.sprint_id else None
    vendor = db.query(Vendor).filter(Vendor.id == post.vendor_id).first() if post.vendor_id else None
    comments = (
        db.query(PostComment)
        .filter(PostComment.post_id == post.id)
        .order_by(PostComment.id.asc())
        .all()
    )

    is_saved = False
    if viewer_handle:
        is_saved = (
            db.query(SavedPost)
            .filter(SavedPost.user_handle == viewer_handle, SavedPost.post_id == post.id)
            .first()
            is not None
        )
    interests_count = db.query(PostInterest).filter(PostInterest.post_id == post.id).count()
    active_proj = (
        db.query(Project).filter(Project.post_id == post.id).order_by(Project.id.desc()).first()
    )

    # Privacy Guard: Unlock raw phone ONLY if viewer claimed sprint, is in active project, or owns post
    viewer = (
        db.query(UserProfile).filter(UserProfile.handle == viewer_handle).first()
        if viewer_handle
        else None
    )
    unlocked_phone = None
    if author:
        is_owner = viewer_handle == author.handle
        is_claimed_squad = bool(
            sprint
            and sprint.status in {"in_progress", "pending_verification", "launched"}
            and viewer
            and viewer.squad_code
            and viewer.squad_code in (sprint.squad_members or [])
        )
        is_project_partner = bool(
            active_proj
            and viewer_handle in {active_proj.vendor_handle, active_proj.student_handle}
        )
        if is_owner or is_claimed_squad or is_project_partner:
            unlocked_phone = author.phone_raw

    resolved_status = post.status or "open"
    if sprint and resolved_status == "open":
        if sprint.status == "launched":
            resolved_status = "completed"
        elif sprint.status in {"in_progress", "pending_verification"}:
            resolved_status = "in_progress"

    return SocialPostOut(
        id=post.id,
        post_type=post.post_type,
        author_handle=post.author_handle,
        author_name=author.display_name if author else post.author_handle,
        author_role=author.role if author else "student",
        author_avatar_color=author.avatar_color if author else "#FF5500",
        author_verified=author.verified if author else True,
        title=post.title,
        caption=post.caption,
        images=post.images or [],
        tags=post.tags or [],
        category=post.category,
        reqd_md=post.reqd_md or "",
        voice_note_url=post.voice_note_url,
        voice_transcript=post.voice_transcript or "",
        voice_language=post.voice_language or "en",
        ai_notes=post.ai_notes or {},
        vendor_id=post.vendor_id,
        sprint_id=post.sprint_id,
        sprint_status=sprint.status if sprint else None,
        sprint_squad=sprint.squad_name if sprint else None,
        sprint_deadline_at=sprint.deadline_at if sprint else None,
        visibility_score=vendor.visibility_score if vendor else None,
        weekly_uplift_inr=vendor.estimated_weekly_uplift_inr if vendor else None,
        demo_slug=post.demo_slug,
        posted_by_scout=post.posted_by_scout,
        status=resolved_status,
        budget_inr=post.budget_inr or 1500,
        timeline_text=post.timeline_text or "48 Hours",
        completion_summary=post.completion_summary,
        is_saved=is_saved,
        interests_count=interests_count,
        active_project_id=active_proj.id if active_proj else None,
        contact_unlocked_phone=unlocked_phone,
        contact_masked=author.phone_masked if author else "+91 ••••• ••000",
        likes_count=post.likes_count,
        adoptions_count=post.adoptions_count,
        comments=[CommentOut.model_validate(c) for c in comments],
        created_at=post.created_at,
    )


@app.get("/api/profiles", response_model=List[UserProfileOut])
def list_profiles(role: Optional[str] = None, db: Session = Depends(get_db)):
    q = db.query(UserProfile).order_by(UserProfile.id.asc())
    if role in {"vendor", "student"}:
        q = q.filter(UserProfile.role == role)
    return q.all()


@app.get("/api/profiles/{handle}", response_model=UserProfileOut)
def get_profile(
    handle: str,
    viewer_handle: Optional[str] = None,
    db: Session = Depends(get_db),
):
    prof = db.query(UserProfile).filter(UserProfile.handle == handle).first()
    if not prof:
        raise HTTPException(status_code=404, detail="Profile not found")

    stats = {}
    badges = []
    if prof.role == "student" and prof.squad_code:
        sq = db.query(StudentSquad).filter(StudentSquad.code == prof.squad_code).first()
        if sq:
            stats = {
                "businesses_digitized": sq.businesses_digitized,
                "live_customer_clicks": sq.live_customer_clicks,
                "experiential_credits": sq.experiential_credits,
            }
            badges = sq.badges or []
    elif prof.role == "vendor" and prof.vendor_id:
        v = db.query(Vendor).filter(Vendor.id == prof.vendor_id).first()
        sp = db.query(Sprint).filter(Sprint.vendor_id == prof.vendor_id).order_by(Sprint.id.desc()).first()
        if v:
            stats = {
                "initial_visibility_score": v.initial_visibility_score or v.visibility_score,
                "current_visibility_score": v.visibility_score,
                "weekly_uplift_inr": v.estimated_weekly_uplift_inr,
                "sprint_status": sp.status if sp else "open",
                "sprint_id": sp.id if sp else None,
            }
            if sp and sp.badge_code:
                badges = [
                    {
                        "badge_id": sp.badge_code,
                        "title": f"{v.category} Digitized · {sp.squad_name or 'Campus Squad'}",
                        "vendor_name": v.name,
                        "vendor_slug": v.slug,
                        "initial_score": v.initial_visibility_score or v.visibility_score,
                        "final_score": v.visibility_score,
                    }
                ]

    return UserProfileOut(
        id=prof.id,
        handle=prof.handle,
        display_name=prof.display_name,
        role=prof.role,
        bio=prof.bio,
        neighborhood=prof.neighborhood,
        phone_masked=prof.phone_masked,
        phone_raw=prof.phone_raw if viewer_handle == prof.handle else None,
        avatar_color=prof.avatar_color,
        skills_or_category=prof.skills_or_category or [],
        verified=prof.verified,
        vendor_id=prof.vendor_id,
        squad_code=prof.squad_code,
        stats=stats,
        badges=badges,
        created_at=prof.created_at,
    )


@app.post("/api/auth/login", response_model=UserProfileOut)
def login_or_register(payload: LoginOrRegisterRequest, db: Session = Depends(get_db)):
    """Zero-friction OTP / Demo login & instant profile creation for Vendors or Students."""
    raw_handle = (payload.handle or payload.display_name).strip().lower().replace("_", "-")
    clean_handle = slugify(raw_handle).replace("-", "_")[:28] or "user_profile"

    existing = db.query(UserProfile).filter(UserProfile.handle == clean_handle).first()
    if existing:
        return existing

    # Ensure unique handle if collision on display_name
    candidate = clean_handle
    idx = 2
    while db.query(UserProfile).filter(UserProfile.handle == candidate).first() is not None:
        candidate = f"{clean_handle[:22]}_{idx}"
        idx += 1

    phone = payload.phone or "919845011223"
    squad_code = None
    if payload.role == "student":
        words = [w for w in payload.display_name.strip().split() if w]
        initials = "".join(w[0].upper() for w in words[:3]) or "ST"
        if len(initials) == 1 and len(words[0]) >= 2:
            initials = words[0][:2].upper()
        base_code = initials
        c_idx = 2
        while db.query(StudentSquad).filter(StudentSquad.code == base_code).first() is not None:
            base_code = f"{initials}{c_idx}"
            c_idx += 1
        squad_code = base_code
        db.add(
            StudentSquad(
                code=squad_code,
                name=payload.display_name.strip(),
                role="Student System Builder",
                department=f"KLS GIT · {payload.neighborhood or 'Belagavi'}",
                skills=payload.skills_or_category or ["React", "FastAPI", "QR Systems"],
                avatar_color="#0EA5E9",
                businesses_digitized=0,
                live_customer_clicks=0,
                experiential_credits=0,
                badges=[],
            )
        )

    profile = UserProfile(
        handle=candidate,
        display_name=payload.display_name.strip(),
        role=payload.role,
        bio=payload.bio.strip()
        if payload.bio
        else (
            f"Local Micro-Business · {payload.neighborhood}"
            if payload.role == "vendor"
            else f"KLS GIT Student Builder · {payload.neighborhood}"
        ),
        neighborhood=payload.neighborhood or "Udyambag, Belagavi",
        phone_masked=mask_phone(phone),
        phone_raw=phone,
        avatar_color="#FF5500" if payload.role == "vendor" else "#0EA5E9",
        skills_or_category=payload.skills_or_category
        or (["Neighborhood Store"] if payload.role == "vendor" else ["React", "FastAPI", "QR Systems"]),
        verified=True,
        squad_code=squad_code,
    )
    db.add(profile)
    db.commit()
    db.refresh(profile)
    return profile


@app.post("/api/media/upload")
async def upload_media_file(file: UploadFile = File(...)):
    """Store compressed photos or recorded audio voice notes in backend/uploads/."""
    UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
    orig_name = file.filename or "upload.bin"
    ext = Path(orig_name).suffix.lower() or ".bin"
    if ext not in {".jpg", ".jpeg", ".png", ".webp", ".svg", ".webm", ".mp3", ".wav", ".ogg", ".m4a"}:
        ext = ".bin"
    filename = f"{uuid.uuid4().hex[:12]}{ext}"
    dest = UPLOADS_DIR / filename
    data = await file.read()
    dest.write_bytes(data)
    return {"url": f"/uploads/{filename}", "size_bytes": len(data)}


@app.get("/api/posts/saved", response_model=List[SocialPostOut])
def list_saved_posts(user_handle: str, db: Session = Depends(get_db)):
    saved_ids = [
        row.post_id
        for row in db.query(SavedPost).filter(SavedPost.user_handle == user_handle).all()
    ]
    if not saved_ids:
        return []
    posts = (
        db.query(SocialPost)
        .filter(SocialPost.id.in_(saved_ids))
        .order_by(SocialPost.id.desc())
        .all()
    )
    return [_serialize_post(p, db, viewer_handle=user_handle) for p in posts]


@app.get("/api/posts", response_model=List[SocialPostOut])
def list_posts(
    post_type: Optional[str] = None,
    author_handle: Optional[str] = None,
    category: Optional[str] = None,
    viewer_handle: Optional[str] = None,
    sprint_status: Optional[str] = None,
    saved_only: bool = False,
    my_projects_only: bool = False,
    db: Session = Depends(get_db),
):
    q = db.query(SocialPost).order_by(SocialPost.id.desc())
    if post_type in {"vendor_request", "student_system"}:
        q = q.filter(SocialPost.post_type == post_type)
    if author_handle:
        q = q.filter(SocialPost.author_handle == author_handle)
    if category and category != "All":
        q = q.filter(SocialPost.category == category)

    if saved_only and viewer_handle:
        saved_ids = [
            r.post_id
            for r in db.query(SavedPost).filter(SavedPost.user_handle == viewer_handle).all()
        ]
        if not saved_ids:
            return []
        q = q.filter(SocialPost.id.in_(saved_ids))

    if my_projects_only and viewer_handle:
        proj_post_ids = [
            p.post_id
            for p in db.query(Project)
            .filter(
                (Project.vendor_handle == viewer_handle) | (Project.student_handle == viewer_handle)
            )
            .all()
        ]
        if not proj_post_ids:
            return []
        q = q.filter(SocialPost.id.in_(proj_post_ids))

    if sprint_status and sprint_status in {"open", "in_progress", "pending_verification", "launched"}:
        q = q.join(Sprint, SocialPost.sprint_id == Sprint.id).filter(
            Sprint.status == sprint_status
        )

    posts = q.all()
    return [_serialize_post(p, db, viewer_handle=viewer_handle) for p in posts]


@app.post("/api/posts/{post_id}/save")
def toggle_save_post(post_id: int, payload: SavePostRequest, db: Session = Depends(get_db)):
    post = db.query(SocialPost).filter(SocialPost.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    existing = (
        db.query(SavedPost)
        .filter(SavedPost.user_handle == payload.user_handle, SavedPost.post_id == post_id)
        .first()
    )
    if existing:
        db.delete(existing)
        db.commit()
        return {"post_id": post_id, "saved": False}
    db.add(SavedPost(user_handle=payload.user_handle, post_id=post_id))
    db.commit()
    return {"post_id": post_id, "saved": True}


@app.post("/api/posts/vendor-request", response_model=SocialPostOut)
async def create_vendor_request_post(
    payload: CreateVendorPostRequest, db: Session = Depends(get_db)
):
    """Create a Vendor Request IG Post (directly or via Student Scout Assist) + auto-generate reqd.md, Sprint & Storefront."""
    audit_result = await run_shop_audit(
        vendor_name=payload.vendor_name,
        owner_name=payload.owner_name,
        category=payload.category,
        neighborhood="Udyambag, Belagavi",
        landmark=payload.landmark,
        phone=payload.phone,
        upi_id=payload.upi_id,
        language=payload.voice_language,
        transcript=payload.voice_transcript or payload.caption,
        image_base64=None,
    )

    slug = _unique_slug(db, audit_result["vendor_name"])
    vendor = Vendor(
        name=audit_result["vendor_name"],
        slug=slug,
        category=audit_result["category"],
        neighborhood=audit_result["neighborhood"],
        landmark=audit_result["landmark"],
        owner_name=audit_result["owner_name"],
        phone=audit_result["phone"],
        upi_id=audit_result["upi_id"],
        language_detected=audit_result["language_detected"],
        raw_transcript=payload.voice_transcript or payload.caption,
        initial_visibility_score=audit_result["visibility_score"],
        visibility_score=audit_result["visibility_score"],
        estimated_weekly_uplift_inr=audit_result["estimated_weekly_uplift_inr"],
        missing_assets=audit_result["missing_assets"],
        audit_summary=audit_result["audit_summary"],
    )
    db.add(vendor)
    db.flush()

    now = utcnow()
    claim_members = [m.strip().upper() for m in payload.claiming_squad_members if m.strip()]
    if payload.claim_immediately and not claim_members and payload.posted_by_scout:
        scout_prof = db.query(UserProfile).filter(UserProfile.handle == payload.posted_by_scout).first()
        if scout_prof and scout_prof.squad_code:
            claim_members = [scout_prof.squad_code]

    sprint = Sprint(
        vendor_id=vendor.id,
        title=audit_result["sprint_title"],
        description=audit_result["sprint_description"],
        status="in_progress" if payload.claim_immediately else "open",
        tags=audit_result["recommended_tags"],
        squad_members=claim_members if payload.claim_immediately else [],
        squad_name=" + ".join(claim_members) if (payload.claim_immediately and claim_members) else None,
        claimed_at=now if payload.claim_immediately else None,
        deadline_at=(now + timedelta(hours=48)) if payload.claim_immediately else None,
        checklist=audit_result["checklist"],
        impact_clicks=0,
        credits_awarded=2,
    )
    db.add(sprint)
    db.flush()

    sf_data = audit_result["storefront"]
    db.add(
        Storefront(
            vendor_id=vendor.id,
            slug=slug,
            tagline_en=sf_data["tagline_en"],
            tagline_kn=sf_data["tagline_kn"],
            tagline_hi=sf_data["tagline_hi"],
            accent_color=sf_data["accent_color"],
            open_hours=sf_data["open_hours"],
            upi_id=audit_result["upi_id"],
            whatsapp_number=audit_result["phone"],
            promo_banner_en=sf_data["promo_banner_en"],
            promo_banner_kn=sf_data["promo_banner_kn"],
            promo_banner_hi=sf_data["promo_banner_hi"],
            items=sf_data["items"],
        )
    )

    # Ensure author profile exists
    author = db.query(UserProfile).filter(UserProfile.handle == payload.author_handle).first()
    if not author:
        author = UserProfile(
            handle=payload.author_handle,
            display_name=vendor.name,
            role="vendor",
            bio=f"{vendor.category} · {vendor.landmark}",
            neighborhood=vendor.neighborhood,
            phone_masked=mask_phone(vendor.phone),
            phone_raw=vendor.phone,
            avatar_color="#FF5500",
            skills_or_category=[vendor.category],
            verified=True,
            vendor_id=vendor.id,
        )
        db.add(author)
        db.flush()

    # Use uploaded carousel images or generate 3 crisp fallback slides
    fallback_imgs = ensure_vendor_carousel(
        slug=slug,
        vendor_name=vendor.name,
        category=vendor.category,
        landmark=vendor.landmark,
        score=vendor.visibility_score,
        uplift=vendor.estimated_weekly_uplift_inr,
        missing_assets=vendor.missing_assets or [],
        items=sf_data["items"],
    )
    images = [img for img in payload.images if img][:3]
    if len(images) < 2:
        images = images + fallback_imgs[len(images) : 3]

    reqd_md = generate_reqd_md(audit_result, payload.voice_transcript or payload.caption)
    post = SocialPost(
        post_type="vendor_request",
        author_handle=author.handle,
        title=sprint.title,
        caption=payload.caption or f"Help digitize {vendor.name} near {vendor.landmark}!",
        images=images,
        tags=sprint.tags,
        category=vendor.category,
        reqd_md=reqd_md,
        voice_note_url=payload.voice_note_url,
        voice_transcript=payload.voice_transcript or payload.caption,
        voice_language=audit_result["language_detected"],
        ai_notes=vendor.audit_summary,
        vendor_id=vendor.id,
        sprint_id=sprint.id,
        demo_slug=slug,
        posted_by_scout=payload.posted_by_scout,
        status="in_progress" if payload.claim_immediately else "open",
        budget_inr=payload.budget_inr,
        timeline_text=payload.timeline_text,
    )
    db.add(post)
    db.commit()
    db.refresh(post)
    return _serialize_post(post, db, viewer_handle=payload.author_handle)


@app.post("/api/posts/student-system", response_model=SocialPostOut)
def create_student_system_post(
    payload: CreateStudentSystemRequest, db: Session = Depends(get_db)
):
    """Publish a Student 'My System (Solution)' showcase post that Vendors can Adopt & Customize."""
    author = db.query(UserProfile).filter(UserProfile.handle == payload.author_handle).first()
    if not author:
        raise HTTPException(status_code=404, detail="Student profile not found")

    sys_slug = slugify(payload.title)[:24]
    fallback_imgs = ensure_system_carousel(
        slug=f"{sys_slug}-{uuid.uuid4().hex[:4]}",
        title=payload.title,
        author_handle=author.handle,
        category=payload.category,
        highlights=payload.tech_notes or [
            "Multilingual EN / KN / HI storefront",
            "WhatsApp 1-tap order builder",
            "Printable A4 Counter QR Poster",
        ],
        shops_used=1,
    )
    images = [img for img in payload.images if img][:3]
    if len(images) < 2:
        images = images + fallback_imgs[len(images) : 3]

    reqd_md = payload.reqd_md.strip() or (
        f"# System Spec: {payload.title}\n\n"
        f"- **Author:** @{author.handle}\n"
        f"- **Category:** {payload.category}\n\n"
        f"## Overview\n{payload.caption}\n"
    )
    post = SocialPost(
        post_type="student_system",
        author_handle=author.handle,
        title=payload.title,
        caption=payload.caption,
        images=images,
        tags=payload.tags,
        category=payload.category,
        reqd_md=reqd_md,
        voice_transcript="Student system demo ready for 48-hour vendor customization.",
        voice_language="en",
        ai_notes={
            "headline": f"Reusable {payload.category} solution built by @{author.handle}.",
            "highlights": payload.tech_notes or payload.tags,
            "customizable_fields": ["Shop Name & Landmark", "Menu Items & ₹ Prices", "WhatsApp + UPI QR"],
        },
        demo_slug=payload.demo_slug,
        status="open",
        budget_inr=payload.budget_inr,
        timeline_text=payload.timeline_text,
    )
    db.add(post)
    db.commit()
    db.refresh(post)
    return _serialize_post(post, db, viewer_handle=author.handle)


@app.post("/api/posts/{post_id}/like")
def like_post(post_id: int, db: Session = Depends(get_db)):
    post = db.query(SocialPost).filter(SocialPost.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    post.likes_count += 1
    db.commit()
    return {"post_id": post.id, "likes_count": post.likes_count}


@app.post("/api/posts/{post_id}/comments", response_model=CommentOut)
def add_comment(post_id: int, payload: CommentCreateRequest, db: Session = Depends(get_db)):
    post = db.query(SocialPost).filter(SocialPost.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    comment = PostComment(
        post_id=post.id,
        author_handle=payload.author_handle,
        author_role=payload.author_role,
        body=payload.body.strip(),
    )
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return comment


@app.post("/api/posts/{post_id}/adopt")
async def adopt_student_system(
    post_id: int, payload: AdoptSystemRequest, db: Session = Depends(get_db)
):
    """1-Click 'Adopt & Customize': Vendor clones a Student's System post into their own live shop & 48h sprint."""
    sys_post = db.query(SocialPost).filter(SocialPost.id == post_id).first()
    if not sys_post or sys_post.post_type != "student_system":
        raise HTTPException(status_code=404, detail="Student system post not found")

    student_profile = (
        db.query(UserProfile).filter(UserProfile.handle == sys_post.author_handle).first()
    )
    squad_code = student_profile.squad_code if student_profile and student_profile.squad_code else "MK"

    audit_result = await run_shop_audit(
        vendor_name=payload.vendor_name,
        owner_name=payload.vendor_name,
        category=sys_post.category,
        neighborhood="Udyambag, Belagavi",
        landmark=payload.landmark,
        phone=payload.phone,
        upi_id=None,
        language="auto",
        transcript=f"{payload.voice_transcript} {payload.customization_notes}".strip(),
        image_base64=None,
    )

    slug = _unique_slug(db, payload.vendor_name)
    vendor = Vendor(
        name=audit_result["vendor_name"],
        slug=slug,
        category=audit_result["category"],
        neighborhood=audit_result["neighborhood"],
        landmark=audit_result["landmark"],
        owner_name=payload.vendor_name,
        phone=payload.phone,
        upi_id=audit_result["upi_id"],
        language_detected=audit_result["language_detected"],
        raw_transcript=payload.voice_transcript or payload.customization_notes,
        initial_visibility_score=audit_result["visibility_score"],
        visibility_score=audit_result["visibility_score"],
        estimated_weekly_uplift_inr=audit_result["estimated_weekly_uplift_inr"],
        missing_assets=audit_result["missing_assets"],
        audit_summary=audit_result["audit_summary"],
    )
    db.add(vendor)
    db.flush()

    now = utcnow()
    sprint = Sprint(
        vendor_id=vendor.id,
        title=f"{vendor.name} — Customizing '{sys_post.title[:48]}'",
        description=(
            f"Vendor adopted @{sys_post.author_handle}'s system. Customization: "
            f"{payload.customization_notes or 'Tailor menu, Kannada labels & UPI QR.'}"
        ),
        status="in_progress",
        tags=sys_post.tags or audit_result["recommended_tags"],
        squad_members=[squad_code],
        squad_name=f"@{sys_post.author_handle} ({squad_code})",
        claimed_at=now,
        deadline_at=now + timedelta(hours=48),
        checklist=audit_result["checklist"],
        impact_clicks=0,
        credits_awarded=2,
    )
    db.add(sprint)
    db.flush()

    sf_data = audit_result["storefront"]
    db.add(
        Storefront(
            vendor_id=vendor.id,
            slug=slug,
            tagline_en=sf_data["tagline_en"],
            tagline_kn=sf_data["tagline_kn"],
            tagline_hi=sf_data["tagline_hi"],
            accent_color=sf_data["accent_color"],
            open_hours=sf_data["open_hours"],
            upi_id=audit_result["upi_id"],
            whatsapp_number=payload.phone,
            promo_banner_en=sf_data["promo_banner_en"],
            promo_banner_kn=sf_data["promo_banner_kn"],
            promo_banner_hi=sf_data["promo_banner_hi"],
            items=sf_data["items"],
        )
    )
    db.flush()

    sys_post.adoptions_count += 1
    adoption = AdoptionRequest(
        system_post_id=sys_post.id,
        student_handle=sys_post.author_handle,
        vendor_handle=payload.vendor_handle or slug.replace("-", "_")[:28],
        vendor_name=vendor.name,
        customization_notes=payload.customization_notes,
        generated_shop_slug=slug,
        generated_sprint_id=sprint.id,
    )
    db.add(adoption)
    db.commit()

    return {
        "adoption_id": adoption.id,
        "system_post_id": sys_post.id,
        "adoptions_count": sys_post.adoptions_count,
        "generated_shop_slug": slug,
        "generated_sprint_id": sprint.id,
        "student_handle": sys_post.author_handle,
        "student_contact_phone": student_profile.phone_raw if student_profile else "919845000007",
    }


# ---------------------------------------------------------------------------
# Mobile + Demo OTP (1234) Authentication & Session Endpoints
# ---------------------------------------------------------------------------


def _extract_bearer_token(authorization: Optional[str], token_param: Optional[str] = None) -> Optional[str]:
    if authorization and authorization.lower().startswith("bearer "):
        return authorization.split(" ", 1)[1].strip()
    return token_param


@app.post("/api/auth/send-otp")
def send_demo_otp(payload: SendOTPRequest):
    digits = "".join(ch for ch in payload.phone if ch.isdigit())
    if len(digits) < 10:
        raise HTTPException(status_code=400, detail="Enter a valid 10-digit mobile number.")
    return {
        "ok": True,
        "phone": digits[-10:],
        "demo_otp": "1234",
        "message": f"Demo OTP 1234 sent via simulated SMS to +91 {digits[-10:]}",
    }


@app.post("/api/auth/verify-otp", response_model=SessionOut)
def verify_demo_otp(payload: VerifyOTPRequest, db: Session = Depends(get_db)):
    if payload.otp.strip() != "1234":
        raise HTTPException(status_code=400, detail="Invalid OTP. Use Demo OTP 1234.")

    digits = "".join(ch for ch in payload.phone if ch.isdigit())
    if len(digits) < 10:
        raise HTTPException(status_code=400, detail="Enter a valid 10-digit mobile number.")
    norm_phone = f"91{digits[-10:]}" if not digits.startswith("91") else digits

    # Match by handle or phone if user already exists
    user = None
    if payload.handle:
        user = db.query(UserProfile).filter(UserProfile.handle == payload.handle.strip().lower()).first()
    if not user:
        user = (
            db.query(UserProfile)
            .filter((UserProfile.phone_raw == norm_phone) | (UserProfile.phone_raw == digits[-10:]))
            .first()
        )

    if not user:
        if not (payload.display_name or "").strip():
            raise HTTPException(
                status_code=400,
                detail="New account: please provide your Name / Shop Name.",
            )
        reg = LoginOrRegisterRequest(
            handle=payload.handle,
            display_name=payload.display_name.strip(),
            role=payload.role,
            phone=norm_phone,
            neighborhood=payload.neighborhood or "Udyambag, Belagavi",
            bio=payload.bio or "",
            skills_or_category=payload.skills_or_category,
        )
        user = login_or_register(reg, db)

    token = f"sss_{uuid.uuid4().hex}"
    db.add(
        SessionToken(
            token=token,
            user_handle=user.handle,
            expires_at=utcnow() + timedelta(days=7),
        )
    )
    db.commit()
    enriched = get_profile(user.handle, viewer_handle=user.handle, db=db)
    return SessionOut(token=token, user=enriched)


@app.get("/api/auth/me", response_model=UserProfileOut)
def get_current_session_user(
    authorization: Optional[str] = Header(default=None),
    token: Optional[str] = None,
    db: Session = Depends(get_db),
):
    tok = _extract_bearer_token(authorization, token)
    if not tok:
        raise HTTPException(status_code=401, detail="Missing session token")
    sess = db.query(SessionToken).filter(SessionToken.token == tok).first()
    if not sess or sess.expires_at < utcnow():
        raise HTTPException(status_code=401, detail="Session expired or invalid")
    return get_profile(sess.user_handle, viewer_handle=sess.user_handle, db=db)


@app.post("/api/auth/logout")
def logout_session(
    authorization: Optional[str] = Header(default=None),
    token: Optional[str] = None,
    db: Session = Depends(get_db),
):
    tok = _extract_bearer_token(authorization, token)
    if tok:
        db.query(SessionToken).filter(SessionToken.token == tok).delete()
        db.commit()
    return {"ok": True}


# ---------------------------------------------------------------------------
# Interests, 1-on-1 Personal DMs & Term Negotiation
# ---------------------------------------------------------------------------


def _serialize_agreement(ag: Agreement, db: Session) -> AgreementOut:
    proj = db.query(Project).filter(Project.agreement_id == ag.id).first()
    return AgreementOut(
        id=ag.id,
        post_id=ag.post_id,
        offer_id=ag.offer_id,
        thread_id=ag.thread_id,
        vendor_handle=ag.vendor_handle,
        student_handle=ag.student_handle,
        title=ag.title,
        agreed_cost_inr=ag.agreed_cost_inr,
        timeline_text=ag.timeline_text,
        agreement_markdown=ag.agreement_markdown,
        agreement_json=ag.agreement_json or {},
        agreement_hash=ag.agreement_hash,
        vendor_signature=ag.vendor_signature,
        student_signature=ag.student_signature,
        status=ag.status,
        ai_mode=ag.ai_mode,
        project_id=proj.id if proj else None,
        created_at=ag.created_at,
    )


def _serialize_thread(th: DMThread, db: Session) -> DMThreadOut:
    post = db.query(SocialPost).filter(SocialPost.id == th.post_id).first()
    vendor = db.query(UserProfile).filter(UserProfile.handle == th.vendor_handle).first()
    student = db.query(UserProfile).filter(UserProfile.handle == th.student_handle).first()
    offers = (
        db.query(OfferProposal)
        .filter(OfferProposal.thread_id == th.id)
        .order_by(OfferProposal.id.desc())
        .all()
    )
    ag = (
        db.query(Agreement)
        .filter(Agreement.thread_id == th.id)
        .order_by(Agreement.id.desc())
        .first()
    )
    proj = db.query(Project).filter(Project.thread_id == th.id).order_by(Project.id.desc()).first()
    return DMThreadOut(
        id=th.id,
        post_id=th.post_id,
        post_title=post.title if post else f"Post #{th.post_id}",
        post_type=post.post_type if post else "vendor_request",
        post_status=post.status if post else "open",
        vendor_handle=th.vendor_handle,
        vendor_name=vendor.display_name if vendor else th.vendor_handle,
        student_handle=th.student_handle,
        student_name=student.display_name if student else th.student_handle,
        last_message_preview=th.last_message_preview or "",
        updated_at=th.updated_at,
        offers=[OfferProposalOut.model_validate(o) for o in offers],
        agreement=_serialize_agreement(ag, db) if ag else None,
        project_id=proj.id if proj else None,
    )


def _get_or_create_thread(
    post: SocialPost, actor_handle: str, initial_message: Optional[str], db: Session
) -> DMThread:
    actor = db.query(UserProfile).filter(UserProfile.handle == actor_handle).first()
    if not actor:
        raise HTTPException(status_code=404, detail="User profile not found")

    if post.post_type == "vendor_request":
        vendor_handle = post.author_handle
        student_handle = actor_handle if actor.role == "student" else actor_handle
    else:
        student_handle = post.author_handle
        vendor_handle = actor_handle if actor.role == "vendor" else actor_handle

    if vendor_handle == student_handle:
        raise HTTPException(status_code=400, detail="Cannot start a DM thread with yourself")

    existing = (
        db.query(DMThread)
        .filter(
            DMThread.post_id == post.id,
            DMThread.vendor_handle == vendor_handle,
            DMThread.student_handle == student_handle,
        )
        .first()
    )
    if existing:
        if initial_message:
            db.add(
                DMMessage(
                    thread_id=existing.id,
                    sender_handle=actor_handle,
                    message_type="text",
                    body=initial_message,
                )
            )
            existing.last_message_preview = initial_message[:200]
            existing.updated_at = utcnow()
            db.commit()
        return existing

    intro = (
        initial_message
        or (
            f"Hi @{post.author_handle}! I'm interested in building '{post.title}'. Let's discuss scope & timeline."
            if post.post_type == "vendor_request"
            else f"Namaskara @{post.author_handle}! I'd like to adopt & customize '{post.title}' for my shop."
        )
    )
    thread = DMThread(
        post_id=post.id,
        vendor_handle=vendor_handle,
        student_handle=student_handle,
        last_message_preview=intro[:200],
    )
    db.add(thread)
    db.flush()
    db.add(
        DMMessage(
            thread_id=thread.id,
            sender_handle=actor_handle,
            message_type="text",
            body=intro,
        )
    )
    if post.status == "open":
        post.status = "in_negotiation"
    db.commit()
    db.refresh(thread)
    return thread


@app.post("/api/interests")
def show_interest(payload: ShowInterestRequest, db: Session = Depends(get_db)):
    """Record interest on a post and auto-open/return a 1-on-1 DM Thread."""
    if not payload.post_id:
        raise HTTPException(status_code=400, detail="post_id is required")
    return show_interest_on_post(payload.post_id, payload, db)


@app.post("/api/posts/{post_id}/interest")
def show_interest_on_post(
    post_id: int, payload: ShowInterestRequest, db: Session = Depends(get_db)
):
    post = db.query(SocialPost).filter(SocialPost.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    if post.status == "completed":
        raise HTTPException(status_code=400, detail="This post is already completed.")

    thread = _get_or_create_thread(post, payload.user_handle, payload.message, db)
    existing_int = (
        db.query(PostInterest)
        .filter(PostInterest.post_id == post_id, PostInterest.user_handle == payload.user_handle)
        .first()
    )
    if not existing_int:
        existing_int = PostInterest(
            post_id=post_id,
            user_handle=payload.user_handle,
            message=payload.message or "",
            thread_id=thread.id,
        )
        db.add(existing_int)
        db.commit()
        db.refresh(existing_int)

    return {
        "interest_id": existing_int.id,
        "thread_id": thread.id,
        "thread": _serialize_thread(thread, db),
    }


@app.post("/api/dm/threads", response_model=DMThreadOut)
def create_or_get_dm_thread(payload: CreateDMThreadRequest, db: Session = Depends(get_db)):
    post = db.query(SocialPost).filter(SocialPost.id == payload.post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    thread = _get_or_create_thread(post, payload.user_handle, payload.initial_message, db)
    existing_int = (
        db.query(PostInterest)
        .filter(PostInterest.post_id == post.id, PostInterest.user_handle == payload.user_handle)
        .first()
    )
    if not existing_int:
        db.add(
            PostInterest(
                post_id=post.id,
                user_handle=payload.user_handle,
                message=payload.initial_message or "",
                thread_id=thread.id,
            )
        )
        db.commit()
    return _serialize_thread(thread, db)


@app.get("/api/dm/threads", response_model=List[DMThreadOut])
def list_dm_threads(user_handle: str, db: Session = Depends(get_db)):
    threads = (
        db.query(DMThread)
        .filter(
            (DMThread.vendor_handle == user_handle) | (DMThread.student_handle == user_handle)
        )
        .order_by(DMThread.updated_at.desc(), DMThread.id.desc())
        .all()
    )
    return [_serialize_thread(th, db) for th in threads]


@app.get("/api/dm/threads/{thread_id}/messages", response_model=List[DMMessageOut])
def get_dm_messages(thread_id: int, db: Session = Depends(get_db)):
    th = db.query(DMThread).filter(DMThread.id == thread_id).first()
    if not th:
        raise HTTPException(status_code=404, detail="DM thread not found")
    return (
        db.query(DMMessage)
        .filter(DMMessage.thread_id == thread_id)
        .order_by(DMMessage.id.asc())
        .all()
    )


@app.post("/api/dm/threads/{thread_id}/messages", response_model=DMMessageOut)
def send_dm_message(
    thread_id: int, payload: DMMessageCreateRequest, db: Session = Depends(get_db)
):
    th = db.query(DMThread).filter(DMThread.id == thread_id).first()
    if not th:
        raise HTTPException(status_code=404, detail="DM thread not found")
    msg = DMMessage(
        thread_id=thread_id,
        sender_handle=payload.sender_handle,
        message_type="text",
        body=payload.body.strip(),
    )
    th.last_message_preview = payload.body.strip()[:200]
    th.updated_at = utcnow()
    db.add(msg)
    db.commit()
    db.refresh(msg)
    return msg


# ---------------------------------------------------------------------------
# Case 1 & Case 2 Offer / Modification Proposals & Accept/Reject
# ---------------------------------------------------------------------------


@app.post("/api/offers/propose", response_model=OfferProposalOut)
def propose_offer_terms(payload: ProposeOfferRequest, db: Session = Depends(get_db)):
    post = db.query(SocialPost).filter(SocialPost.id == payload.post_id).first()
    th = db.query(DMThread).filter(DMThread.id == payload.thread_id).first()
    if not post or not th:
        raise HTTPException(status_code=404, detail="Post or DM thread not found")
    if post.status == "completed":
        raise HTTPException(status_code=400, detail="Post is already completed.")

    proposer = db.query(UserProfile).filter(UserProfile.handle == payload.proposer_handle).first()
    case_type = (
        "case2_student_solution" if post.post_type == "student_system" else "case1_vendor_request"
    )
    offer = OfferProposal(
        post_id=post.id,
        thread_id=th.id,
        proposer_handle=payload.proposer_handle,
        proposer_role=proposer.role if proposer else "student",
        vendor_handle=th.vendor_handle,
        student_handle=th.student_handle,
        case_type=case_type,
        proposed_cost_inr=payload.proposed_cost_inr,
        timeline_text=payload.timeline_text,
        scope_summary=payload.scope_summary or f"Deliver {post.title}",
        modifications=payload.modifications or [],
        status="pending",
    )
    db.add(offer)
    db.flush()

    summary_text = (
        f"Proposed Terms: ₹{offer.proposed_cost_inr:,} · {offer.timeline_text} — {offer.scope_summary}"
    )
    db.add(
        DMMessage(
            thread_id=th.id,
            sender_handle=payload.proposer_handle,
            message_type="proposal",
            body=summary_text,
            proposal_data={
                "offer_id": offer.id,
                "cost_inr": offer.proposed_cost_inr,
                "timeline_text": offer.timeline_text,
                "scope_summary": offer.scope_summary,
                "modifications": offer.modifications,
                "status": "pending",
            },
        )
    )
    th.last_message_preview = summary_text[:200]
    th.updated_at = utcnow()
    if post.status == "open":
        post.status = "in_negotiation"
    db.commit()
    db.refresh(offer)
    return offer


@app.post("/api/offers/{offer_id}/respond", response_model=OfferProposalOut)
def respond_to_offer(
    offer_id: int, payload: RespondOfferRequest, db: Session = Depends(get_db)
):
    offer = db.query(OfferProposal).filter(OfferProposal.id == offer_id).first()
    if not offer:
        raise HTTPException(status_code=404, detail="Offer not found")
    post = db.query(SocialPost).filter(SocialPost.id == offer.post_id).first()
    th = db.query(DMThread).filter(DMThread.id == offer.thread_id).first()

    if payload.action == "reject":
        offer.status = "rejected"
        offer.rejection_reason = payload.reason or "Terms did not align; open to other proposals."
        # Keep post open if no accepted offers exist
        other_accepted = (
            db.query(OfferProposal)
            .filter(
                OfferProposal.post_id == offer.post_id,
                OfferProposal.status == "accepted",
                OfferProposal.id != offer.id,
            )
            .first()
        )
        if post and not other_accepted and post.status == "in_negotiation":
            post.status = "open"
        if th:
            msg_body = f"Offer #{offer.id} rejected by @{payload.responder_handle}: {offer.rejection_reason}"
            db.add(
                DMMessage(
                    thread_id=th.id,
                    sender_handle=payload.responder_handle,
                    message_type="system",
                    body=msg_body,
                )
            )
            th.last_message_preview = msg_body[:200]
            th.updated_at = utcnow()
    else:
        offer.status = "accepted"
        if post and post.status == "open":
            post.status = "in_negotiation"
        if th:
            msg_body = (
                f"Offer #{offer.id} ACCEPTED by @{payload.responder_handle} "
                f"(₹{offer.proposed_cost_inr:,} · {offer.timeline_text}). Ready to generate Legal Agreement!"
            )
            db.add(
                DMMessage(
                    thread_id=th.id,
                    sender_handle=payload.responder_handle,
                    message_type="system",
                    body=msg_body,
                )
            )
            th.last_message_preview = msg_body[:200]
            th.updated_at = utcnow()

    db.commit()
    db.refresh(offer)
    return offer


# ---------------------------------------------------------------------------
# AI Legal & Scope Agreement + Dual Digital Signatures + Project Handover
# ---------------------------------------------------------------------------


@app.post("/api/agreements/generate", response_model=AgreementOut)
async def generate_agreement(payload: GenerateAgreementRequest, db: Session = Depends(get_db)):
    offer = None
    if payload.offer_id:
        offer = db.query(OfferProposal).filter(OfferProposal.id == payload.offer_id).first()
    elif payload.thread_id:
        offer = (
            db.query(OfferProposal)
            .filter(OfferProposal.thread_id == payload.thread_id, OfferProposal.status == "accepted")
            .order_by(OfferProposal.id.desc())
            .first()
        )
        if not offer:
            offer = (
                db.query(OfferProposal)
                .filter(OfferProposal.thread_id == payload.thread_id)
                .order_by(OfferProposal.id.desc())
                .first()
            )

    thread_id = offer.thread_id if offer else payload.thread_id
    if not thread_id:
        raise HTTPException(status_code=400, detail="Provide offer_id or thread_id")

    th = db.query(DMThread).filter(DMThread.id == thread_id).first()
    if not th:
        raise HTTPException(status_code=404, detail="DM thread not found")
    post = db.query(SocialPost).filter(SocialPost.id == (offer.post_id if offer else th.post_id)).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")

    vendor = db.query(UserProfile).filter(UserProfile.handle == th.vendor_handle).first()
    student = db.query(UserProfile).filter(UserProfile.handle == th.student_handle).first()
    msgs = (
        db.query(DMMessage)
        .filter(DMMessage.thread_id == th.id)
        .order_by(DMMessage.id.asc())
        .all()
    )

    cost = offer.proposed_cost_inr if offer else (post.budget_inr or 1500)
    timeline = offer.timeline_text if offer else (post.timeline_text or "48 Hours")
    scope = offer.scope_summary if offer else post.caption
    mods = offer.modifications if offer else []

    ag_data = await generate_legal_agreement(
        post_title=post.title,
        post_type=post.post_type,
        vendor_name=vendor.display_name if vendor else th.vendor_handle,
        vendor_handle=th.vendor_handle,
        vendor_location=vendor.neighborhood if vendor else "Udyambag, Belagavi",
        student_name=student.display_name if student else th.student_handle,
        student_handle=th.student_handle,
        agreed_cost_inr=cost,
        timeline_text=timeline,
        scope_summary=scope,
        modifications=mods or [],
        dm_context=[f"@{m.sender_handle}: {m.body}" for m in msgs],
    )

    agreement = Agreement(
        post_id=post.id,
        offer_id=offer.id if offer else None,
        thread_id=th.id,
        vendor_handle=th.vendor_handle,
        student_handle=th.student_handle,
        title=ag_data["title"],
        agreed_cost_inr=cost,
        timeline_text=timeline,
        agreement_markdown=ag_data["agreement_markdown"],
        agreement_json=ag_data["agreement_json"],
        agreement_hash=ag_data["agreement_hash"],
        status="draft",
        ai_mode=ag_data["ai_mode"],
    )
    db.add(agreement)
    db.flush()

    db.add(
        DMMessage(
            thread_id=th.id,
            sender_handle=th.student_handle,
            message_type="system",
            body=f"AI Legal & Scope Agreement #{agreement.id} generated (SHA-256: {agreement.agreement_hash[:12]}...). Both parties can now digitally sign!",
        )
    )
    th.last_message_preview = f"Agreement #{agreement.id} ready for digital signatures"
    th.updated_at = utcnow()
    db.commit()
    db.refresh(agreement)
    return _serialize_agreement(agreement, db)


@app.get("/api/agreements/{agreement_id}", response_model=AgreementOut)
def get_agreement(agreement_id: int, db: Session = Depends(get_db)):
    ag = db.query(Agreement).filter(Agreement.id == agreement_id).first()
    if not ag:
        raise HTTPException(status_code=404, detail="Agreement not found")
    return _serialize_agreement(ag, db)


def _create_project_for_agreement(ag: Agreement, db: Session) -> Project:
    existing = db.query(Project).filter(Project.agreement_id == ag.id).first()
    if existing:
        return existing

    post = db.query(SocialPost).filter(SocialPost.id == ag.post_id).first()
    deliverables = (ag.agreement_json or {}).get("scope_and_deliverables") or [
        "Confirm vendor requirements & menu items",
        "Customize storefront & regional language toggles",
        "Verify WhatsApp ordering & UPI QR payment flow",
        "Deliver QR poster & final handover",
    ]
    checklist = [
        {"id": f"m-{idx + 1}", "title": str(d), "done": False, "category": "Deliverable"}
        for idx, d in enumerate(deliverables[:5])
    ]
    slug = post.demo_slug if post and post.demo_slug else None
    project = Project(
        post_id=ag.post_id,
        agreement_id=ag.id,
        thread_id=ag.thread_id,
        vendor_handle=ag.vendor_handle,
        student_handle=ag.student_handle,
        title=ag.title,
        status="active",
        checklist=checklist,
        deliverable_url=f"/shop/{slug}" if slug else None,
        storefront_slug=slug,
    )
    db.add(project)
    db.flush()

    if post:
        post.status = "in_progress"
        if post.sprint_id:
            sp = db.query(Sprint).filter(Sprint.id == post.sprint_id).first()
            st_prof = db.query(UserProfile).filter(UserProfile.handle == ag.student_handle).first()
            if sp and sp.status == "open":
                sp.status = "in_progress"
                sp.claimed_at = utcnow()
                sp.deadline_at = sp.claimed_at + timedelta(hours=48)
                code = st_prof.squad_code if st_prof and st_prof.squad_code else "MK"
                sp.squad_members = [code]
                sp.squad_name = f"@{ag.student_handle} ({code})"

    return project


@app.post("/api/agreements/{agreement_id}/sign", response_model=AgreementOut)
def sign_agreement(
    agreement_id: int, payload: SignAgreementRequest, db: Session = Depends(get_db)
):
    ag = db.query(Agreement).filter(Agreement.id == agreement_id).first()
    if not ag:
        raise HTTPException(status_code=404, detail="Agreement not found")

    if payload.signer_handle not in {ag.vendor_handle, ag.student_handle}:
        raise HTTPException(
            status_code=403,
            detail="Only the Vendor or Student named on this agreement can sign it.",
        )

    sig_payload = {
        "signer_handle": payload.signer_handle,
        "typed_name": payload.typed_name.strip(),
        "signature_data_url": payload.signature_data_url,
        "signed_at": utcnow().isoformat() + "Z",
        "agreement_hash": ag.agreement_hash,
    }
    if payload.signer_handle == ag.vendor_handle:
        ag.vendor_signature = sig_payload
    if payload.signer_handle == ag.student_handle:
        ag.student_signature = sig_payload

    if ag.vendor_signature and ag.student_signature:
        ag.status = "fully_signed"
        project = _create_project_for_agreement(ag, db)
        th = db.query(DMThread).filter(DMThread.id == ag.thread_id).first()
        if th:
            msg_body = (
                f"Agreement #{ag.id} FULLY SIGNED by both parties! "
                f"Project #{project.id} is now active for @{ag.student_handle}."
            )
            db.add(
                DMMessage(
                    thread_id=th.id,
                    sender_handle=payload.signer_handle,
                    message_type="system",
                    body=msg_body,
                )
            )
            th.last_message_preview = msg_body[:200]
            th.updated_at = utcnow()
    elif ag.student_signature and not ag.vendor_signature:
        ag.status = "pending_vendor_signature"
    elif ag.vendor_signature and not ag.student_signature:
        ag.status = "pending_student_signature"

    db.commit()
    db.refresh(ag)
    return _serialize_agreement(ag, db)


def _serialize_project(proj: Project, db: Session) -> ProjectOut:
    vendor = db.query(UserProfile).filter(UserProfile.handle == proj.vendor_handle).first()
    student = db.query(UserProfile).filter(UserProfile.handle == proj.student_handle).first()
    post = db.query(SocialPost).filter(SocialPost.id == proj.post_id).first()
    ag = db.query(Agreement).filter(Agreement.id == proj.agreement_id).first()
    return ProjectOut(
        id=proj.id,
        post_id=proj.post_id,
        agreement_id=proj.agreement_id,
        thread_id=proj.thread_id,
        vendor_handle=proj.vendor_handle,
        vendor_name=vendor.display_name if vendor else proj.vendor_handle,
        student_handle=proj.student_handle,
        student_name=student.display_name if student else proj.student_handle,
        title=proj.title,
        status=proj.status,
        checklist=proj.checklist or [],
        deliverable_url=proj.deliverable_url,
        completion_summary=proj.completion_summary,
        storefront_slug=proj.storefront_slug,
        post_status=post.status if post else "in_progress",
        agreed_cost_inr=ag.agreed_cost_inr if ag else 0,
        timeline_text=ag.timeline_text if ag else "48 Hours",
        created_at=proj.created_at,
        completed_at=proj.completed_at,
    )


@app.post("/api/projects", response_model=ProjectOut)
def create_project_from_agreement(payload: CreateProjectRequest, db: Session = Depends(get_db)):
    ag = db.query(Agreement).filter(Agreement.id == payload.agreement_id).first()
    if not ag:
        raise HTTPException(status_code=404, detail="Agreement not found")
    if ag.status != "fully_signed":
        raise HTTPException(status_code=400, detail="Both parties must sign before creating project")
    proj = _create_project_for_agreement(ag, db)
    db.commit()
    db.refresh(proj)
    return _serialize_project(proj, db)


@app.get("/api/projects", response_model=List[ProjectOut])
def list_projects(
    user_handle: Optional[str] = None,
    status: Optional[str] = None,
    db: Session = Depends(get_db),
):
    q = db.query(Project).order_by(Project.id.desc())
    if user_handle:
        q = q.filter(
            (Project.vendor_handle == user_handle) | (Project.student_handle == user_handle)
        )
    if status in {"active", "completed"}:
        q = q.filter(Project.status == status)
    return [_serialize_project(p, db) for p in q.all()]


@app.get("/api/projects/{project_id}", response_model=ProjectOut)
def get_project(project_id: int, db: Session = Depends(get_db)):
    proj = db.query(Project).filter(Project.id == project_id).first()
    if not proj:
        raise HTTPException(status_code=404, detail="Project not found")
    return _serialize_project(proj, db)


@app.post("/api/projects/{project_id}/checklist", response_model=ProjectOut)
def toggle_project_checklist(
    project_id: int, payload: ToggleProjectChecklistRequest, db: Session = Depends(get_db)
):
    proj = db.query(Project).filter(Project.id == project_id).first()
    if not proj:
        raise HTTPException(status_code=404, detail="Project not found")
    updated = []
    found = False
    for item in proj.checklist or []:
        if item.get("id") == payload.item_id:
            updated.append({**item, "done": payload.done})
            found = True
        else:
            updated.append(item)
    if not found:
        raise HTTPException(status_code=404, detail="Checklist item not found")
    proj.checklist = updated
    db.commit()
    db.refresh(proj)
    return _serialize_project(proj, db)


@app.post("/api/projects/{project_id}/complete", response_model=ProjectOut)
def complete_project_and_post(
    project_id: int, payload: CompleteProjectRequest, db: Session = Depends(get_db)
):
    """Mark Project completed AND automatically transition original Feed Post to Completed."""
    proj = db.query(Project).filter(Project.id == project_id).first()
    if not proj:
        raise HTTPException(status_code=404, detail="Project not found")

    now = utcnow()
    proj.status = "completed"
    proj.completed_at = now
    proj.completion_summary = payload.completion_summary
    if payload.deliverable_url:
        proj.deliverable_url = payload.deliverable_url
    proj.checklist = [{**item, "done": True} for item in (proj.checklist or [])]

    post = db.query(SocialPost).filter(SocialPost.id == proj.post_id).first()
    if post:
        post.status = "completed"
        post.completion_summary = payload.completion_summary
        if post.sprint_id:
            sp = db.query(Sprint).filter(Sprint.id == post.sprint_id).first()
            if sp and sp.status != "launched":
                st_prof = (
                    db.query(UserProfile).filter(UserProfile.handle == proj.student_handle).first()
                )
                if st_prof and st_prof.squad_code and not sp.squad_members:
                    sp.squad_members = [st_prof.squad_code]
                    sp.squad_name = f"@{proj.student_handle} ({st_prof.squad_code})"
                _mint_launch_badge_and_credits(sp, db, verifier_handle=proj.vendor_handle)

    if proj.thread_id:
        th = db.query(DMThread).filter(DMThread.id == proj.thread_id).first()
        if th:
            msg_body = f"Project #{proj.id} COMPLETED! Original post marked as Completed: {payload.completion_summary}"
            db.add(
                DMMessage(
                    thread_id=th.id,
                    sender_handle=proj.student_handle,
                    message_type="system",
                    body=msg_body,
                )
            )
            th.last_message_preview = msg_body[:200]
            th.updated_at = now

    db.commit()
    db.refresh(proj)
    return _serialize_project(proj, db)
