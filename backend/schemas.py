"""Pydantic v2 request and response schemas for SkillSwap Street."""

from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class ChecklistItem(BaseModel):
    id: str
    title: str
    done: bool = False
    category: str = "Digital Launch"


class StorefrontItem(BaseModel):
    id: str
    category_en: str
    category_kn: str
    category_hi: str
    name_en: str
    name_kn: str
    name_hi: str
    description_en: str = ""
    price_inr: int
    popular: bool = False
    available: bool = True


class AuditRequest(BaseModel):
    vendor_name: Optional[str] = Field(default=None, description="Optional shop name override")
    owner_name: Optional[str] = Field(default=None)
    category: Optional[str] = Field(default=None)
    neighborhood: Optional[str] = Field(default="Udyambag, Belagavi")
    landmark: Optional[str] = Field(default="Near KLS GIT Gate, Udyambag")
    phone: Optional[str] = Field(default="919845011223")
    upi_id: Optional[str] = Field(default=None)
    language: Optional[str] = Field(default="auto")
    transcript: Optional[str] = Field(
        default="",
        description="Voice transcript or handwritten menu text in Kannada, Hindi, Marathi, or English",
    )
    image_base64: Optional[str] = Field(
        default=None,
        description="Optional base64 data URI or raw base64 of shopfront / handwritten menu photo",
    )
    preview_only: bool = Field(
        default=False,
        description="If true, returns a Preview Audit Packet without committing Vendor/Sprint/Post yet",
    )


class ClaimSprintRequest(BaseModel):
    squad_members: List[str] = Field(
        default=["MK", "RJ"],
        min_length=1,
        max_length=3,
        description="Student codes forming the 2-student rescue squad (e.g. ['MK', 'RJ'])",
    )


class ToggleChecklistRequest(BaseModel):
    item_id: str
    done: bool


class CompleteSprintRequest(BaseModel):
    proof_note: Optional[str] = Field(
        default="QR poster pasted at shop counter & WhatsApp catalog tested live."
    )
    proof_photo_url: Optional[str] = None
    self_verified: bool = False


class VerifySprintRequest(BaseModel):
    verifier_handle: Optional[str] = None
    approved: bool = True
    feedback: Optional[str] = None


class UpdateStorefrontRequest(BaseModel):
    open_hours: Optional[str] = None
    promo_banner_en: Optional[str] = None
    promo_banner_kn: Optional[str] = None
    promo_banner_hi: Optional[str] = None
    items: Optional[List[StorefrontItem]] = None


class VendorOut(BaseModel):
    id: int
    name: str
    slug: str
    category: str
    neighborhood: str
    landmark: str
    owner_name: str
    phone: str
    upi_id: str
    language_detected: str
    raw_transcript: str
    shop_photo_url: Optional[str] = None
    initial_visibility_score: int = 28
    visibility_score: int
    estimated_weekly_uplift_inr: int
    missing_assets: List[str]
    audit_summary: Dict[str, Any]
    created_at: datetime

    model_config = {"from_attributes": True}


class SprintOut(BaseModel):
    id: int
    vendor_id: int
    title: str
    description: str
    status: str
    tags: List[str]
    squad_name: Optional[str] = None
    squad_members: List[str] = []
    claimed_at: Optional[datetime] = None
    deadline_at: Optional[datetime] = None
    launched_at: Optional[datetime] = None
    checklist: List[ChecklistItem] = []
    proof_note: Optional[str] = None
    proof_photo_url: Optional[str] = None
    verified_by_handle: Optional[str] = None
    impact_clicks: int = 0
    credits_awarded: int = 2
    badge_code: Optional[str] = None
    created_at: datetime
    vendor: VendorOut

    model_config = {"from_attributes": True}


class StorefrontOut(BaseModel):
    id: int
    vendor_id: int
    slug: str
    vendor_name: str
    category: str
    neighborhood: str
    landmark: str
    owner_name: str
    initial_visibility_score: int = 28
    visibility_score: int
    sprint_status: str
    squad_name: Optional[str] = None
    tagline_en: str
    tagline_kn: str
    tagline_hi: str
    accent_color: str
    open_hours: str
    upi_id: str
    whatsapp_number: str
    promo_banner_en: str
    promo_banner_kn: str
    promo_banner_hi: str
    items: List[StorefrontItem]
    view_count: int
    whatsapp_order_clicks: int


class AuditResponse(BaseModel):
    ai_mode: str
    preview_only: bool = False
    vendor: Optional[VendorOut] = None
    sprint: Optional[SprintOut] = None
    storefront_slug: Optional[str] = None
    audit: Dict[str, Any]
    # Preview Audit Packet fields (always present for immediate pre-publish review)
    vendor_name: str = ""
    category: str = ""
    language_detected: str = "en"
    visibility_score: int = 28
    estimated_weekly_uplift_inr: int = 3500
    missing_assets: List[str] = []
    recommended_tags: List[str] = []
    checklist: List[ChecklistItem] = []
    storefront: Dict[str, Any] = {}
    reqd_md: str = ""


class StudentSquadOut(BaseModel):
    id: int
    code: str
    name: str
    role: str
    department: str
    skills: List[str]
    avatar_color: str
    businesses_digitized: int
    live_customer_clicks: int
    experiential_credits: int
    badges: List[Dict[str, Any]]

    model_config = {"from_attributes": True}


class LoginOrRegisterRequest(BaseModel):
    handle: Optional[str] = None
    display_name: str
    role: str = Field(default="student", pattern="^(vendor|student)$")
    phone: Optional[str] = "919845011223"
    neighborhood: Optional[str] = "Udyambag, Belagavi"
    bio: Optional[str] = ""
    skills_or_category: List[str] = []


class UserProfileOut(BaseModel):
    id: int
    handle: str
    display_name: str
    role: str
    bio: str
    neighborhood: str
    phone_masked: str
    phone_raw: Optional[str] = None
    avatar_color: str
    skills_or_category: List[str]
    verified: bool
    vendor_id: Optional[int] = None
    squad_code: Optional[str] = None
    stats: Dict[str, Any] = {}
    badges: List[Dict[str, Any]] = []
    created_at: datetime

    model_config = {"from_attributes": True}


class CommentCreateRequest(BaseModel):
    author_handle: str
    author_role: str = "student"
    body: str = Field(min_length=1, max_length=600)


class CommentOut(BaseModel):
    id: int
    post_id: int
    author_handle: str
    author_role: str
    body: str
    created_at: datetime

    model_config = {"from_attributes": True}


class CreateVendorPostRequest(BaseModel):
    author_handle: str
    posted_by_scout: Optional[str] = None
    vendor_name: str
    owner_name: Optional[str] = None
    category: Optional[str] = None
    landmark: str = "Near KLS GIT Gate, Udyambag"
    phone: str = "919845011223"
    upi_id: Optional[str] = None
    caption: str = ""
    voice_transcript: str = ""
    voice_language: str = "auto"
    voice_note_url: Optional[str] = None
    images: List[str] = []
    budget_inr: int = 1500
    timeline_text: str = "48 Hours"
    claim_immediately: bool = False
    claiming_squad_members: List[str] = []


class CreateStudentSystemRequest(BaseModel):
    author_handle: str
    title: str
    caption: str
    category: str = "Food & Tiffin"
    tags: List[str] = ["QR Digital Menu", "WhatsApp Catalog"]
    images: List[str] = []
    reqd_md: str = ""
    demo_slug: str = "annapurna-mess-tiffin"
    tech_notes: List[str] = []
    budget_inr: int = 1200
    timeline_text: str = "48 Hours"


class AdoptSystemRequest(BaseModel):
    vendor_handle: Optional[str] = None
    vendor_name: str
    landmark: str = "Udyambag, Belagavi"
    phone: str = "919845099887"
    customization_notes: str = ""
    voice_transcript: str = ""


class SocialPostOut(BaseModel):
    id: int
    post_type: str
    author_handle: str
    author_name: str
    author_role: str
    author_avatar_color: str
    author_verified: bool
    title: str
    caption: str
    images: List[str]
    tags: List[str]
    category: str
    reqd_md: str
    voice_note_url: Optional[str] = None
    voice_transcript: str
    voice_language: str
    ai_notes: Dict[str, Any]
    vendor_id: Optional[int] = None
    sprint_id: Optional[int] = None
    sprint_status: Optional[str] = None
    sprint_squad: Optional[str] = None
    sprint_deadline_at: Optional[datetime] = None
    visibility_score: Optional[int] = None
    weekly_uplift_inr: Optional[int] = None
    demo_slug: Optional[str] = None
    posted_by_scout: Optional[str] = None
    status: str = "open"
    budget_inr: int = 1500
    timeline_text: str = "48 Hours"
    completion_summary: Optional[str] = None
    is_saved: bool = False
    interests_count: int = 0
    active_project_id: Optional[int] = None
    contact_unlocked_phone: Optional[str] = None
    contact_masked: str
    likes_count: int
    adoptions_count: int
    comments: List[CommentOut] = []
    created_at: datetime


# --- Mobile + Demo OTP Auth, DMs, Offers, Agreements & Projects ---


class SendOTPRequest(BaseModel):
    phone: str = Field(min_length=10, max_length=15)


class VerifyOTPRequest(BaseModel):
    phone: str = Field(min_length=10, max_length=15)
    otp: str = Field(min_length=4, max_length=6)
    role: str = Field(default="student", pattern="^(vendor|student)$")
    display_name: Optional[str] = None
    handle: Optional[str] = None
    bio: Optional[str] = ""
    neighborhood: Optional[str] = "Udyambag, Belagavi"
    skills_or_category: List[str] = []


class SessionOut(BaseModel):
    token: str
    user: UserProfileOut


class SavePostRequest(BaseModel):
    user_handle: str


class ShowInterestRequest(BaseModel):
    post_id: Optional[int] = None
    user_handle: str
    message: Optional[str] = None


class CreateDMThreadRequest(BaseModel):
    post_id: int
    user_handle: str
    initial_message: Optional[str] = None


class DMMessageCreateRequest(BaseModel):
    sender_handle: str
    body: str = Field(min_length=1, max_length=2000)


class DMMessageOut(BaseModel):
    id: int
    thread_id: int
    sender_handle: str
    message_type: str
    body: str
    proposal_data: Optional[Dict[str, Any]] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class ProposeOfferRequest(BaseModel):
    post_id: int
    thread_id: int
    proposer_handle: str
    proposed_cost_inr: int = Field(ge=0, le=500000, default=1500)
    timeline_text: str = "48 Hours"
    scope_summary: str = ""
    modifications: List[str] = []


class RespondOfferRequest(BaseModel):
    responder_handle: str
    action: str = Field(pattern="^(accept|reject)$")
    reason: Optional[str] = None


class OfferProposalOut(BaseModel):
    id: int
    post_id: int
    thread_id: int
    proposer_handle: str
    proposer_role: str
    vendor_handle: str
    student_handle: str
    case_type: str
    proposed_cost_inr: int
    timeline_text: str
    scope_summary: str
    modifications: List[str] = []
    status: str
    rejection_reason: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class GenerateAgreementRequest(BaseModel):
    offer_id: Optional[int] = None
    thread_id: Optional[int] = None
    post_id: Optional[int] = None


class SignAgreementRequest(BaseModel):
    signer_handle: str
    typed_name: str = Field(min_length=2, max_length=120)
    signature_data_url: str = Field(min_length=10)


class AgreementOut(BaseModel):
    id: int
    post_id: int
    offer_id: Optional[int] = None
    thread_id: int
    vendor_handle: str
    student_handle: str
    title: str
    agreed_cost_inr: int
    timeline_text: str
    agreement_markdown: str
    agreement_json: Dict[str, Any]
    agreement_hash: str
    vendor_signature: Optional[Dict[str, Any]] = None
    student_signature: Optional[Dict[str, Any]] = None
    status: str
    ai_mode: str
    project_id: Optional[int] = None
    created_at: datetime


class DMThreadOut(BaseModel):
    id: int
    post_id: int
    post_title: str
    post_type: str
    post_status: str
    vendor_handle: str
    vendor_name: str
    student_handle: str
    student_name: str
    last_message_preview: str
    updated_at: datetime
    offers: List[OfferProposalOut] = []
    agreement: Optional[AgreementOut] = None
    project_id: Optional[int] = None


class CreateProjectRequest(BaseModel):
    agreement_id: int


class ToggleProjectChecklistRequest(BaseModel):
    item_id: str
    done: bool


class CompleteProjectRequest(BaseModel):
    completion_summary: str = "Delivered live solution & verified on counter."
    deliverable_url: Optional[str] = None


class ProjectOut(BaseModel):
    id: int
    post_id: int
    agreement_id: int
    thread_id: Optional[int] = None
    vendor_handle: str
    vendor_name: str
    student_handle: str
    student_name: str
    title: str
    status: str
    checklist: List[ChecklistItem] = []
    deliverable_url: Optional[str] = None
    completion_summary: Optional[str] = None
    storefront_slug: Optional[str] = None
    post_status: str = "in_progress"
    agreed_cost_inr: int = 0
    timeline_text: str = "48 Hours"
    created_at: datetime
    completed_at: Optional[datetime] = None
