"""SQLAlchemy ORM models for SkillSwap Street (Core Sprints + IG Social Platform)."""

from datetime import datetime, timezone
from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import relationship

from .database import Base


def utcnow() -> datetime:
    """Return timezone-naive UTC datetime compatible with SQLite."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


class UserProfile(Base):
    """Unified account profile for Vendors and Students (zero-friction OTP/Demo login)."""

    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True, index=True)
    handle = Column(String(60), unique=True, index=True, nullable=False)
    display_name = Column(String(120), nullable=False)
    role = Column(String(20), nullable=False, index=True)  # "vendor" | "student"
    bio = Column(Text, default="")
    neighborhood = Column(String(120), default="Udyambag, Belagavi")
    phone_masked = Column(String(40), default="+91 ••••• ••223")
    phone_raw = Column(String(30), default="919845011223")
    avatar_color = Column(String(30), default="#FF5500")
    skills_or_category = Column(JSON, default=list)
    verified = Column(Boolean, default=True)
    vendor_id = Column(Integer, ForeignKey("vendors.id"), nullable=True)
    squad_code = Column(String(30), nullable=True)
    created_at = Column(DateTime, default=utcnow)


class Vendor(Base):
    __tablename__ = "vendors"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(160), nullable=False)
    slug = Column(String(180), unique=True, index=True, nullable=False)
    category = Column(String(80), nullable=False)
    neighborhood = Column(String(120), default="Udyambag, Belagavi")
    landmark = Column(String(160), default="Near KLS GIT Campus Gate")
    owner_name = Column(String(120), default="Local Proprietor")
    phone = Column(String(30), default="919845000000")
    upi_id = Column(String(120), default="vendor@okicici")
    language_detected = Column(String(30), default="kn")
    raw_transcript = Column(Text, default="")
    shop_photo_url = Column(Text, nullable=True)
    initial_visibility_score = Column(Integer, default=28)
    visibility_score = Column(Integer, default=28)
    estimated_weekly_uplift_inr = Column(Integer, default=3500)
    missing_assets = Column(JSON, default=list)
    audit_summary = Column(JSON, default=dict)
    created_at = Column(DateTime, default=utcnow)

    sprints = relationship("Sprint", back_populates="vendor", cascade="all, delete-orphan")
    storefront = relationship(
        "Storefront", back_populates="vendor", uselist=False, cascade="all, delete-orphan"
    )


class Sprint(Base):
    __tablename__ = "sprints"

    id = Column(Integer, primary_key=True, index=True)
    vendor_id = Column(Integer, ForeignKey("vendors.id"), nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text, default="")
    status = Column(String(30), default="open", index=True)  # open | in_progress | pending_verification | launched
    tags = Column(JSON, default=list)
    squad_name = Column(String(80), nullable=True)
    squad_members = Column(JSON, default=list)
    claimed_at = Column(DateTime, nullable=True)
    deadline_at = Column(DateTime, nullable=True)
    launched_at = Column(DateTime, nullable=True)
    checklist = Column(JSON, default=list)
    proof_note = Column(Text, nullable=True)
    proof_photo_url = Column(Text, nullable=True)
    verified_by_handle = Column(String(60), nullable=True)
    impact_clicks = Column(Integer, default=0)
    credits_awarded = Column(Integer, default=2)
    badge_code = Column(String(60), nullable=True)
    created_at = Column(DateTime, default=utcnow)

    vendor = relationship("Vendor", back_populates="sprints")


class Storefront(Base):
    __tablename__ = "storefronts"

    id = Column(Integer, primary_key=True, index=True)
    vendor_id = Column(Integer, ForeignKey("vendors.id"), unique=True, nullable=False)
    slug = Column(String(180), unique=True, index=True, nullable=False)
    tagline_en = Column(String(220), default="")
    tagline_kn = Column(String(220), default="")
    tagline_hi = Column(String(220), default="")
    accent_color = Column(String(30), default="#FF5500")
    open_hours = Column(String(80), default="8:00 AM - 9:30 PM")
    upi_id = Column(String(120), default="vendor@okicici")
    whatsapp_number = Column(String(30), default="919845000000")
    promo_banner_en = Column(String(220), default="10% Student Discount with KLS GIT ID!")
    promo_banner_kn = Column(String(220), default="KLS GIT ವಿದ್ಯಾರ್ಥಿಗಳಿಗೆ 10% ರಿಯಾಯಿತಿ!")
    promo_banner_hi = Column(String(220), default="KLS GIT छात्रों के लिए 10% विशेष छूट!")
    items = Column(JSON, default=list)
    view_count = Column(Integer, default=0)
    whatsapp_order_clicks = Column(Integer, default=0)
    created_at = Column(DateTime, default=utcnow)

    vendor = relationship("Vendor", back_populates="storefront")


class StudentSquad(Base):
    __tablename__ = "student_squads"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(30), unique=True, index=True, nullable=False)
    name = Column(String(120), nullable=False)
    role = Column(String(120), nullable=False)
    department = Column(String(120), default="CSE · KLS GIT Belagavi")
    skills = Column(JSON, default=list)
    avatar_color = Column(String(30), default="#FF5500")
    businesses_digitized = Column(Integer, default=0)
    live_customer_clicks = Column(Integer, default=0)
    experiential_credits = Column(Integer, default=0)
    badges = Column(JSON, default=list)


class SocialPost(Base):
    """Instagram-style 2-sided post: either a Vendor Request or a Student System Showcase."""

    __tablename__ = "social_posts"

    id = Column(Integer, primary_key=True, index=True)
    post_type = Column(String(30), nullable=False, index=True)  # "vendor_request" | "student_system"
    author_handle = Column(String(60), ForeignKey("user_profiles.handle"), nullable=False, index=True)
    title = Column(String(200), nullable=False)
    caption = Column(Text, nullable=False)
    images = Column(JSON, default=list)  # 2-3 carousel image URLs
    tags = Column(JSON, default=list)
    category = Column(String(80), default="Food & Tiffin")
    # Inline Docs Bundle (replaces external dead links)
    reqd_md = Column(Text, default="")
    voice_note_url = Column(Text, nullable=True)
    voice_transcript = Column(Text, default="")
    voice_language = Column(String(20), default="kn")
    ai_notes = Column(JSON, default=dict)
    # Cross-links to Sprint / Live Storefront / Adoption count
    vendor_id = Column(Integer, ForeignKey("vendors.id"), nullable=True)
    sprint_id = Column(Integer, ForeignKey("sprints.id"), nullable=True)
    demo_slug = Column(String(180), nullable=True)
    posted_by_scout = Column(String(60), nullable=True)  # Student handle if Scout Assist used
    status = Column(String(30), default="open", index=True)  # open | in_negotiation | in_progress | completed
    budget_inr = Column(Integer, default=1500)
    timeline_text = Column(String(80), default="48 Hours")
    completion_summary = Column(Text, nullable=True)
    likes_count = Column(Integer, default=0)
    adoptions_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=utcnow)

    comments = relationship("PostComment", back_populates="post", cascade="all, delete-orphan")


class PostComment(Base):
    __tablename__ = "post_comments"

    id = Column(Integer, primary_key=True, index=True)
    post_id = Column(Integer, ForeignKey("social_posts.id"), nullable=False, index=True)
    author_handle = Column(String(60), nullable=False)
    author_role = Column(String(20), default="student")
    body = Column(Text, nullable=False)
    created_at = Column(DateTime, default=utcnow)

    post = relationship("SocialPost", back_populates="comments")


class AdoptionRequest(Base):
    """Tracks when a Vendor adopts/customizes a Student's System post (1-click Remix)."""

    __tablename__ = "adoption_requests"

    id = Column(Integer, primary_key=True, index=True)
    system_post_id = Column(Integer, ForeignKey("social_posts.id"), nullable=False)
    student_handle = Column(String(60), nullable=False)
    vendor_handle = Column(String(60), nullable=False)
    vendor_name = Column(String(160), nullable=False)
    customization_notes = Column(Text, default="")
    generated_shop_slug = Column(String(180), nullable=False)
    generated_sprint_id = Column(Integer, nullable=False)
    status = Column(String(30), default="in_progress")
    created_at = Column(DateTime, default=utcnow)


class SessionToken(Base):
    """Issued upon Mobile + Demo OTP verification."""

    __tablename__ = "sessions"

    id = Column(Integer, primary_key=True, index=True)
    token = Column(String(120), unique=True, index=True, nullable=False)
    user_handle = Column(String(60), ForeignKey("user_profiles.handle"), nullable=False, index=True)
    created_at = Column(DateTime, default=utcnow)
    expires_at = Column(DateTime, nullable=False)


class SavedPost(Base):
    """User bookmarks / saved IG posts."""

    __tablename__ = "saved_posts"

    id = Column(Integer, primary_key=True, index=True)
    user_handle = Column(String(60), ForeignKey("user_profiles.handle"), nullable=False, index=True)
    post_id = Column(Integer, ForeignKey("social_posts.id"), nullable=False, index=True)
    created_at = Column(DateTime, default=utcnow)


class PostInterest(Base):
    """Tracks users showing interest on a post & linking to a 1-on-1 DM thread."""

    __tablename__ = "post_interests"

    id = Column(Integer, primary_key=True, index=True)
    post_id = Column(Integer, ForeignKey("social_posts.id"), nullable=False, index=True)
    user_handle = Column(String(60), ForeignKey("user_profiles.handle"), nullable=False, index=True)
    message = Column(Text, default="")
    thread_id = Column(Integer, ForeignKey("dm_threads.id"), nullable=True)
    created_at = Column(DateTime, default=utcnow)


class DMThread(Base):
    """1-on-1 Personal DM conversation linked to a post between Vendor & Student."""

    __tablename__ = "dm_threads"

    id = Column(Integer, primary_key=True, index=True)
    post_id = Column(Integer, ForeignKey("social_posts.id"), nullable=False, index=True)
    vendor_handle = Column(String(60), ForeignKey("user_profiles.handle"), nullable=False, index=True)
    student_handle = Column(String(60), ForeignKey("user_profiles.handle"), nullable=False, index=True)
    last_message_preview = Column(String(240), default="")
    updated_at = Column(DateTime, default=utcnow)
    created_at = Column(DateTime, default=utcnow)


class DMMessage(Base):
    __tablename__ = "dm_messages"

    id = Column(Integer, primary_key=True, index=True)
    thread_id = Column(Integer, ForeignKey("dm_threads.id"), nullable=False, index=True)
    sender_handle = Column(String(60), nullable=False)
    message_type = Column(String(20), default="text")  # text | proposal | system
    body = Column(Text, nullable=False)
    proposal_data = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=utcnow)


class OfferProposal(Base):
    """Negotiated scope/cost/timeline proposal for Case 1 or Case 2."""

    __tablename__ = "offers"

    id = Column(Integer, primary_key=True, index=True)
    post_id = Column(Integer, ForeignKey("social_posts.id"), nullable=False, index=True)
    thread_id = Column(Integer, ForeignKey("dm_threads.id"), nullable=False, index=True)
    proposer_handle = Column(String(60), nullable=False)
    proposer_role = Column(String(20), nullable=False)  # student | vendor
    vendor_handle = Column(String(60), nullable=False)
    student_handle = Column(String(60), nullable=False)
    case_type = Column(String(40), default="case1_vendor_request")  # case1_vendor_request | case2_student_solution
    proposed_cost_inr = Column(Integer, default=1500)
    timeline_text = Column(String(80), default="48 Hours")
    scope_summary = Column(Text, default="")
    modifications = Column(JSON, default=list)
    status = Column(String(20), default="pending", index=True)  # pending | accepted | rejected
    rejection_reason = Column(Text, nullable=True)
    created_at = Column(DateTime, default=utcnow)


class Agreement(Base):
    """AI-generated Legal & Scope Agreement with Dual Digital Signatures + SHA-256 Hash."""

    __tablename__ = "agreements"

    id = Column(Integer, primary_key=True, index=True)
    post_id = Column(Integer, ForeignKey("social_posts.id"), nullable=False, index=True)
    offer_id = Column(Integer, ForeignKey("offers.id"), nullable=True)
    thread_id = Column(Integer, ForeignKey("dm_threads.id"), nullable=False)
    vendor_handle = Column(String(60), nullable=False, index=True)
    student_handle = Column(String(60), nullable=False, index=True)
    title = Column(String(220), nullable=False)
    agreed_cost_inr = Column(Integer, default=1500)
    timeline_text = Column(String(80), default="48 Hours")
    agreement_markdown = Column(Text, nullable=False)
    agreement_json = Column(JSON, default=dict)
    agreement_hash = Column(String(128), nullable=False)
    vendor_signature = Column(JSON, nullable=True)
    student_signature = Column(JSON, nullable=True)
    status = Column(
        String(40), default="draft", index=True
    )  # draft | pending_vendor_signature | pending_student_signature | fully_signed
    ai_mode = Column(String(40), default="smart_fallback")
    created_at = Column(DateTime, default=utcnow)


class Project(Base):
    """Active Project Workspace assigned to Student once Agreement is fully signed."""

    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    post_id = Column(Integer, ForeignKey("social_posts.id"), nullable=False, index=True)
    agreement_id = Column(Integer, ForeignKey("agreements.id"), nullable=False)
    thread_id = Column(Integer, ForeignKey("dm_threads.id"), nullable=True)
    vendor_handle = Column(String(60), nullable=False, index=True)
    student_handle = Column(String(60), nullable=False, index=True)
    title = Column(String(220), nullable=False)
    status = Column(String(30), default="active", index=True)  # active | completed
    checklist = Column(JSON, default=list)
    deliverable_url = Column(String(240), nullable=True)
    completion_summary = Column(Text, nullable=True)
    storefront_slug = Column(String(180), nullable=True)
    created_at = Column(DateTime, default=utcnow)
    completed_at = Column(DateTime, nullable=True)
