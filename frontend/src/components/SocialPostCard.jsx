import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import {
  Heart,
  MessageCircle,
  Bookmark,
  ChevronLeft,
  ChevronRight,
  FileText,
  Volume2,
  Sparkles,
  QrCode,
  ExternalLink,
  Copy,
  Check,
  Download,
  Lock,
  Unlock,
  Send,
  ShieldCheck,
  UserCheck,
  IndianRupee,
  Clock,
  CheckCircle2,
  FolderKanban,
} from 'lucide-react';
import { api } from '../api/client';

export default function SocialPostCard({
  post,
  currentUser,
  onLike,
  onToggleSave,
  onShowInterest,
  onCommentAdded,
  onOpenAdopt,
  onOpenQrPoster,
  onOpenAuth,
}) {
  const [slideIdx, setSlideIdx] = useState(0);
  const [drawerOpen, setDrawerOpen] = useState(false);
  const [drawerTab, setDrawerTab] = useState('voice'); // 'voice' | 'ai' | 'reqd'
  const [copiedMd, setCopiedMd] = useState(false);
  const [commentText, setCommentText] = useState('');
  const [commentBusy, setCommentBusy] = useState(false);
  const [likedLocal, setLikedLocal] = useState(false);
  const [speaking, setSpeaking] = useState(false);

  const images = post.images?.length ? post.images : ['/uploads/demo/annapurna-mess-tiffin-1.svg'];
  const totalSlides = images.length;
  const isVendorPost = post.post_type === 'vendor_request';
  const isCompleted = post.status === 'completed';

  const handleLike = async () => {
    setLikedLocal(true);
    await onLike(post.id);
  };

  const handleSpeakTranscript = () => {
    if (!window.speechSynthesis || !post.voice_transcript) return;
    window.speechSynthesis.cancel();
    if (speaking) {
      setSpeaking(false);
      return;
    }
    const utter = new SpeechSynthesisUtterance(post.voice_transcript);
    utter.lang =
      post.voice_language === 'kn'
        ? 'kn-IN'
        : post.voice_language === 'hi'
        ? 'hi-IN'
        : post.voice_language === 'mr'
        ? 'mr-IN'
        : 'en-IN';
    utter.onend = () => setSpeaking(false);
    utter.onerror = () => setSpeaking(false);
    setSpeaking(true);
    window.speechSynthesis.speak(utter);
  };

  const handleCopyMd = () => {
    navigator.clipboard?.writeText(post.reqd_md || '');
    setCopiedMd(true);
    setTimeout(() => setCopiedMd(false), 1800);
  };

  const handleDownloadMd = () => {
    const blob = new Blob([post.reqd_md || '# reqd.md'], { type: 'text/markdown;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${post.demo_slug || post.author_handle}-reqd.md`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const submitComment = async (e) => {
    e.preventDefault();
    if (!currentUser) {
      onOpenAuth?.();
      return;
    }
    if (!commentText.trim()) return;
    try {
      setCommentBusy(true);
      const created = await api.addComment(post.id, {
        author_handle: currentUser.handle,
        author_role: currentUser.role,
        body: commentText.trim(),
      });
      onCommentAdded(post.id, created);
      setCommentText('');
    } finally {
      setCommentBusy(false);
    }
  };

  const statusPill =
    post.status === 'completed'
      ? { text: 'COMPLETED', cls: 'bg-emerald-300 text-slate-950' }
      : post.status === 'in_progress'
      ? { text: 'AGREEMENT SIGNED / IN PROGRESS', cls: 'bg-violet-300 text-slate-950' }
      : post.status === 'in_negotiation'
      ? { text: 'IN NEGOTIATION', cls: 'bg-sky-300 text-slate-950' }
      : { text: 'OPEN', cls: 'bg-amber-300 text-slate-950' };

  return (
    <article className="street-card overflow-hidden bg-white">
      {/* Author Header */}
      <div className="px-4 py-3 flex items-center justify-between gap-2 border-b-2 border-slate-900/10">
        <div className="flex items-center gap-2.5 min-w-0">
          <Link
            to={`/profile/${post.author_handle}`}
            className={`w-10 h-10 rounded-full p-[2px] shrink-0 ${
              isVendorPost
                ? 'bg-gradient-to-tr from-[#FF5500] to-amber-400'
                : 'bg-gradient-to-tr from-violet-600 to-sky-400'
            }`}
          >
            <div
              className="w-full h-full rounded-full border-2 border-white flex items-center justify-center text-white font-display font-extrabold text-xs"
              style={{ backgroundColor: post.author_avatar_color || '#FF5500' }}
            >
              {post.author_name.slice(0, 2).toUpperCase()}
            </div>
          </Link>

          <div className="min-w-0">
            <div className="flex items-center gap-1.5 flex-wrap">
              <Link
                to={`/profile/${post.author_handle}`}
                className="font-display font-extrabold text-sm text-slate-950 hover:underline truncate"
              >
                {post.author_name}
              </Link>
              {post.author_verified && (
                <ShieldCheck className="w-4 h-4 text-sky-600 shrink-0" />
              )}
              <span
                className={`px-1.5 py-0.5 rounded text-[10px] font-extrabold uppercase ${
                  isVendorPost ? 'bg-orange-100 text-orange-900' : 'bg-sky-100 text-sky-900'
                }`}
              >
                {isVendorPost ? 'Vendor' : 'Student'}
              </span>
              <span className="text-[11px] font-bold text-slate-500 truncate">
                @{post.author_handle}
              </span>
            </div>
            <div className="text-[11px] font-semibold text-slate-600 flex items-center gap-2 truncate">
              <span>{post.category}</span>
              {post.posted_by_scout && (
                <span className="inline-flex items-center gap-0.5 text-sky-700 font-bold">
                  <UserCheck className="w-3 h-3" /> Scout: @{post.posted_by_scout}
                </span>
              )}
            </div>
          </div>
        </div>

        <span
          className={`px-2.5 py-1 rounded-full text-[10px] font-extrabold border-2 border-slate-900 shrink-0 ${statusPill.cls}`}
        >
          {statusPill.text}
        </span>
      </div>

      {/* Swipeable Carousel */}
      <div className="relative bg-slate-950 aspect-[4/3] overflow-hidden select-none">
        <img
          src={images[slideIdx]}
          alt={`${post.title} slide ${slideIdx + 1}`}
          className="w-full h-full object-contain bg-[#FAF8F5]"
        />

        {isCompleted && (
          <div className="absolute top-3 left-3 px-3 py-1 rounded-full bg-emerald-400 border-2 border-slate-900 text-slate-950 text-xs font-extrabold flex items-center gap-1 shadow-street-sm">
            <CheckCircle2 className="w-4 h-4" />
            COMPLETED & DELIVERED
          </div>
        )}

        {totalSlides > 1 && (
          <>
            <span className="absolute top-3 right-3 px-2.5 py-0.5 rounded-full bg-slate-950/80 text-white text-[11px] font-extrabold">
              {slideIdx + 1} / {totalSlides}
            </span>

            {slideIdx > 0 && (
              <button
                type="button"
                onClick={() => setSlideIdx((i) => Math.max(0, i - 1))}
                className="absolute left-2.5 top-1/2 -translate-y-1/2 w-8 h-8 rounded-full bg-white/90 border-2 border-slate-900 flex items-center justify-center shadow-street-sm hover:bg-white"
              >
                <ChevronLeft className="w-4 h-4 text-slate-950" />
              </button>
            )}

            {slideIdx < totalSlides - 1 && (
              <button
                type="button"
                onClick={() => setSlideIdx((i) => Math.min(totalSlides - 1, i + 1))}
                className="absolute right-2.5 top-1/2 -translate-y-1/2 w-8 h-8 rounded-full bg-white/90 border-2 border-slate-900 flex items-center justify-center shadow-street-sm hover:bg-white"
              >
                <ChevronRight className="w-4 h-4 text-slate-950" />
              </button>
            )}

            <div className="absolute bottom-3 left-1/2 -translate-x-1/2 flex gap-1.5 bg-slate-950/60 px-2.5 py-1 rounded-full">
              {images.map((_, idx) => (
                <button
                  key={idx}
                  onClick={() => setSlideIdx(idx)}
                  className={`w-2 h-2 rounded-full transition ${
                    idx === slideIdx ? 'bg-[#FF5500] scale-125' : 'bg-white/60'
                  }`}
                />
              ))}
            </div>
          </>
        )}
      </div>

      {/* Budget & Timeline Strip */}
      <div className="px-4 py-2 bg-[#FAF8F5] border-t-2 border-slate-900/10 flex flex-wrap items-center justify-between gap-2 text-xs font-bold text-slate-700">
        <div className="flex items-center gap-3">
          <span className="inline-flex items-center gap-1 text-slate-950">
            <IndianRupee className="w-3.5 h-3.5 text-[#FF5500]" />
            Budget/Base: ₹{(post.budget_inr || 1500).toLocaleString('en-IN')}
          </span>
          <span className="inline-flex items-center gap-1">
            <Clock className="w-3.5 h-3.5 text-sky-600" />
            {post.timeline_text || '48 Hours'}
          </span>
        </div>
        <span>{post.interests_count || 0} interested</span>
      </div>

      {/* IG Action Bar */}
      <div className="px-4 py-3 flex flex-wrap items-center justify-between gap-2 border-t border-slate-200">
        <div className="flex items-center gap-2.5">
          <button
            type="button"
            onClick={handleLike}
            className="inline-flex items-center gap-1 text-sm font-extrabold text-slate-900 hover:text-[#FF5500]"
          >
            <Heart className={`w-5 h-5 ${likedLocal ? 'fill-[#FF5500] text-[#FF5500]' : ''}`} />
            <span>{post.likes_count}</span>
          </button>

          <button
            type="button"
            onClick={() => onToggleSave?.(post.id)}
            className={`p-1.5 rounded-lg border-2 transition ${
              post.is_saved
                ? 'border-slate-950 bg-amber-200 text-slate-950'
                : 'border-slate-300 text-slate-700 hover:border-slate-900'
            }`}
            title={post.is_saved ? 'Saved' : 'Save / Bookmark'}
          >
            <Bookmark className={`w-4 h-4 ${post.is_saved ? 'fill-slate-950' : ''}`} />
          </button>

          <button
            type="button"
            onClick={() => setDrawerOpen((o) => !o)}
            className={`inline-flex items-center gap-1 px-2.5 py-1 rounded-lg border-2 border-slate-900 text-xs font-extrabold transition ${
              drawerOpen ? 'bg-slate-950 text-white' : 'bg-amber-100 text-slate-950 hover:bg-amber-200'
            }`}
          >
            <FileText className="w-3.5 h-3.5" />
            Rescue Kit
          </button>

          {post.demo_slug && (
            <button
              type="button"
              onClick={() => onOpenQrPoster?.(post.demo_slug)}
              className="p-1.5 rounded-lg border border-slate-300 hover:border-slate-900 text-slate-700"
              title="Open QR Poster"
            >
              <QrCode className="w-4 h-4" />
            </button>
          )}
        </div>

        {/* Right Primary Actions */}
        <div className="flex items-center gap-2 flex-wrap">
          {post.demo_slug && (
            <Link
              to={`/shop/${post.demo_slug}`}
              className="street-btn bg-white hover:bg-slate-100 text-slate-950 px-3 py-1.5 text-xs"
            >
              <ExternalLink className="w-3.5 h-3.5 text-[#FF5500]" />
              {isVendorPost ? 'Storefront' : 'Demo'}
            </Link>
          )}

          {post.active_project_id && (
            <Link
              to={`/projects/${post.active_project_id}`}
              className="street-btn bg-violet-600 hover:bg-violet-700 text-white px-3 py-1.5 text-xs"
            >
              <FolderKanban className="w-3.5 h-3.5" />
              Project
            </Link>
          )}

          {!isCompleted && (
            <button
              type="button"
              onClick={() => onShowInterest?.(post)}
              className="street-btn bg-[#FF5500] hover:bg-[#e64d00] text-white px-3 py-1.5 text-xs"
            >
              <MessageCircle className="w-3.5 h-3.5" />
              {isVendorPost ? 'Show Interest / DM' : 'Request Mods / DM'}
            </button>
          )}
        </div>
      </div>

      {/* Caption & Completion Banner */}
      <div className="px-4 pb-3 space-y-2">
        {isCompleted && post.completion_summary && (
          <div className="p-2.5 rounded-xl bg-emerald-50 border-2 border-emerald-600 text-xs font-bold text-emerald-950">
            ✓ {post.completion_summary}
          </div>
        )}

        <div className="text-sm text-slate-900">
          <span className="font-extrabold mr-1.5">@{post.author_handle}</span>
          <span className="font-bold">{post.title} — </span>
          <span className="text-slate-700">{post.caption}</span>
        </div>

        <div className="flex flex-wrap gap-1.5">
          {(post.tags || []).map((tag) => (
            <span
              key={tag}
              className="px-2 py-0.5 rounded-md bg-[#FAF8F5] border border-slate-300 text-[11px] font-bold text-slate-700"
            >
              #{tag.replace(/\s+/g, '')}
            </span>
          ))}
        </div>
      </div>

      {/* Native Inline Rescue Kit Drawer */}
      {drawerOpen && (
        <div className="mx-4 mb-4 border-2 border-slate-900 rounded-2xl overflow-hidden bg-[#FAF8F5]">
          <div className="flex border-b-2 border-slate-900 bg-white text-xs font-extrabold">
            <button
              type="button"
              onClick={() => setDrawerTab('voice')}
              className={`flex-1 py-2 px-2 flex items-center justify-center gap-1 ${
                drawerTab === 'voice' ? 'bg-slate-950 text-white' : 'text-slate-700'
              }`}
            >
              <Volume2 className="w-3.5 h-3.5" />
              Voice Note
            </button>
            <button
              type="button"
              onClick={() => setDrawerTab('ai')}
              className={`flex-1 py-2 px-2 flex items-center justify-center gap-1 border-x-2 border-slate-900 ${
                drawerTab === 'ai' ? 'bg-slate-950 text-white' : 'text-slate-700'
              }`}
            >
              <Sparkles className="w-3.5 h-3.5" />
              AI Notes
            </button>
            <button
              type="button"
              onClick={() => setDrawerTab('reqd')}
              className={`flex-1 py-2 px-2 flex items-center justify-center gap-1 ${
                drawerTab === 'reqd' ? 'bg-slate-950 text-white' : 'text-slate-700'
              }`}
            >
              <FileText className="w-3.5 h-3.5" />
              reqd.md
            </button>
          </div>

          <div className="p-3.5 space-y-2.5 text-xs">
            {drawerTab === 'voice' && (
              <div className="space-y-2.5">
                <div className="flex items-center justify-between">
                  <span className="font-extrabold uppercase text-slate-600">
                    Language: {(post.voice_language || 'en').toUpperCase()}
                  </span>
                  <button
                    type="button"
                    onClick={handleSpeakTranscript}
                    className="px-2.5 py-1 rounded-lg bg-amber-200 border border-slate-900 font-extrabold flex items-center gap-1"
                  >
                    <Volume2 className="w-3.5 h-3.5" />
                    {speaking ? 'Stop Audio' : 'Play Voice Summary'}
                  </button>
                </div>

                {post.voice_note_url && (
                  <audio controls src={post.voice_note_url} className="w-full h-9" />
                )}

                <p className="p-2.5 rounded-xl bg-white border border-slate-300 font-semibold text-slate-800 leading-relaxed">
                  “{post.voice_transcript || post.caption}”
                </p>
              </div>
            )}

            {drawerTab === 'ai' && (
              <div className="space-y-2">
                {post.visibility_score != null && (
                  <div className="flex flex-wrap gap-2">
                    <span className="px-2.5 py-1 rounded-lg bg-orange-100 border border-slate-900 font-extrabold">
                      Digital Score: {post.visibility_score}/100
                    </span>
                    <span className="px-2.5 py-1 rounded-lg bg-emerald-100 border border-slate-900 font-extrabold text-emerald-900">
                      Est. Uplift: +₹{post.weekly_uplift_inr?.toLocaleString('en-IN')}/wk
                    </span>
                  </div>
                )}

                {post.ai_notes?.headline && (
                  <p className="font-bold text-slate-900">{post.ai_notes.headline}</p>
                )}

                {(post.ai_notes?.blind_spots || post.ai_notes?.highlights || []).map((pt, i) => (
                  <div
                    key={i}
                    className="bg-white border border-slate-300 rounded-lg px-2.5 py-1.5 font-semibold"
                  >
                    • {pt}
                  </div>
                ))}

                <div className="p-2.5 rounded-xl bg-white border-2 border-slate-900 flex items-center justify-between gap-2">
                  {post.contact_unlocked_phone ? (
                    <>
                      <span className="inline-flex items-center gap-1.5 font-extrabold text-emerald-800">
                        <Unlock className="w-3.5 h-3.5" />
                        Unlocked: +{post.contact_unlocked_phone}
                      </span>
                      <a
                        href={`https://wa.me/${post.contact_unlocked_phone}`}
                        target="_blank"
                        rel="noreferrer"
                        className="px-2.5 py-1 rounded-lg bg-[#25D366] text-slate-950 font-extrabold"
                      >
                        WhatsApp
                      </a>
                    </>
                  ) : (
                    <span className="inline-flex items-center gap-1.5 font-bold text-slate-600">
                      <Lock className="w-3.5 h-3.5 text-slate-500" />
                      Privacy Protected ({post.contact_masked}) — Sign agreement to unlock phone
                    </span>
                  )}
                </div>
              </div>
            )}

            {drawerTab === 'reqd' && (
              <div className="space-y-2">
                <div className="flex justify-end gap-2">
                  <button
                    type="button"
                    onClick={handleCopyMd}
                    className="px-2.5 py-1 rounded-lg bg-white border border-slate-900 font-bold flex items-center gap-1"
                  >
                    {copiedMd ? <Check className="w-3 h-3" /> : <Copy className="w-3 h-3" />}
                    {copiedMd ? 'Copied' : 'Copy reqd.md'}
                  </button>
                  <button
                    type="button"
                    onClick={handleDownloadMd}
                    className="px-2.5 py-1 rounded-lg bg-slate-950 text-white font-bold flex items-center gap-1"
                  >
                    <Download className="w-3 h-3" />
                    Download .md
                  </button>
                </div>
                <pre className="p-3 rounded-xl bg-slate-950 text-emerald-300 text-[11px] font-mono whitespace-pre-wrap max-h-56 overflow-y-auto">
                  {post.reqd_md}
                </pre>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Comments */}
      <div className="px-4 pb-3.5 pt-1 border-t border-slate-200 space-y-2">
        {(post.comments || []).slice(-2).map((c) => (
          <div key={c.id} className="text-xs text-slate-800">
            <span className="font-extrabold mr-1.5">@{c.author_handle}</span>
            <span>{c.body}</span>
          </div>
        ))}

        <form onSubmit={submitComment} className="flex items-center gap-2 pt-1">
          <MessageCircle className="w-4 h-4 text-slate-400 shrink-0" />
          <input
            type="text"
            value={commentText}
            onChange={(e) => setCommentText(e.target.value)}
            placeholder={
              currentUser
                ? `Comment as @${currentUser.handle}...`
                : 'Sign in with OTP to comment...'
            }
            className="flex-1 text-xs bg-[#FAF8F5] border border-slate-300 rounded-lg px-2.5 py-1.5 focus:outline-none focus:border-slate-900"
          />
          <button
            type="submit"
            disabled={commentBusy || !commentText.trim()}
            className="p-1.5 rounded-lg bg-slate-950 text-white disabled:opacity-40"
          >
            <Send className="w-3.5 h-3.5" />
          </button>
        </form>
      </div>
    </article>
  );
}
