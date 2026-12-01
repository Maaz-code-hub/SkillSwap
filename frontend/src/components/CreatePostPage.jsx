import React, { useRef, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Camera,
  Mic,
  Square,
  Sparkles,
  Store,
  GraduationCap,
  CheckCircle2,
  AlertCircle,
  UserCheck,
  X,
  TrendingUp,
  Zap,
  Send,
} from 'lucide-react';
import { api } from '../api/client';

/** Compress an image File client-side on Canvas to keep feed fast on mobile networks. */
async function compressImage(file, maxWidth = 1080) {
  return new Promise((resolve) => {
    const img = new Image();
    const reader = new FileReader();
    reader.onload = (e) => {
      img.onload = () => {
        const scale = Math.min(1, maxWidth / img.width);
        const canvas = document.createElement('canvas');
        canvas.width = Math.round(img.width * scale);
        canvas.height = Math.round(img.height * scale);
        const ctx = canvas.getContext('2d');
        ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
        canvas.toBlob((blob) => resolve(blob || file), 'image/jpeg', 0.82);
      };
      img.src = e.target.result;
    };
    reader.readAsDataURL(file);
  });
}

export default function CreatePostPage({ currentUser, onOpenAuth }) {
  const navigate = useNavigate();
  const [postMode, setPostMode] = useState(
    currentUser?.role === 'student' ? 'student_system' : 'vendor_request'
  );
  const [scoutAssist, setScoutAssist] = useState(currentUser?.role === 'student');

  // Shared fields
  const [images, setImages] = useState([]);
  const [uploadingImg, setUploadingImg] = useState(false);
  const [title, setTitle] = useState('');
  const [caption, setCaption] = useState('');
  const [category, setCategory] = useState('Food & Tiffin');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');

  // Vendor Request + Preview Audit Packet
  const [vendorName, setVendorName] = useState('');
  const [landmark, setLandmark] = useState('Near KLS GIT Gate, Udyambag');
  const [phone, setPhone] = useState('919845011223');
  const [voiceTranscript, setVoiceTranscript] = useState('');
  const [voiceLanguage, setVoiceLanguage] = useState('auto');
  const [voiceNoteUrl, setVoiceNoteUrl] = useState(null);
  const [recordingAudio, setRecordingAudio] = useState(false);
  const [previewPacket, setPreviewPacket] = useState(null);
  const mediaRecorderRef = useRef(null);
  const audioChunksRef = useRef([]);

  // Student System fields
  const [demoSlug, setDemoSlug] = useState('annapurna-mess-tiffin');
  const [reqdMd, setReqdMd] = useState(
    '# System Architecture\n\n- Responsive EN/KN/HI storefront\n- WhatsApp 1-tap cart order builder\n- UPI Deep-Link QR + Printable Counter Poster'
  );

  const handleMultiImageUpload = async (e) => {
    const files = Array.from(e.target.files || []).slice(0, 3 - images.length);
    if (!files.length) return;
    try {
      setUploadingImg(true);
      const uploadedUrls = [];
      for (const f of files) {
        const compressed = await compressImage(f);
        const res = await api.uploadMedia(compressed, `${f.name.split('.')[0]}.jpg`);
        uploadedUrls.push(res.url);
      }
      setImages((prev) => [...prev, ...uploadedUrls].slice(0, 3));
    } catch (err) {
      setError(err.message || 'Image upload failed');
    } finally {
      setUploadingImg(false);
    }
  };

  const toggleAudioRecording = async () => {
    if (recordingAudio && mediaRecorderRef.current) {
      mediaRecorderRef.current.stop();
      setRecordingAudio(false);
      return;
    }
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const mr = new MediaRecorder(stream);
      audioChunksRef.current = [];
      mr.ondataavailable = (ev) => {
        if (ev.data.size > 0) audioChunksRef.current.push(ev.data);
      };
      mr.onstop = async () => {
        stream.getTracks().forEach((t) => t.stop());
        const blob = new Blob(audioChunksRef.current, { type: 'audio/webm' });
        try {
          const uploaded = await api.uploadMedia(blob, 'voice-note.webm');
          setVoiceNoteUrl(uploaded.url);
        } catch {
          // ignore if offline
        }
      };
      mediaRecorderRef.current = mr;
      mr.start();
      setRecordingAudio(true);
    } catch {
      setError('Microphone permission unavailable — type or paste the vendor voice note below.');
    }
  };

  const handleRunPreviewAudit = async (e) => {
    e.preventDefault();
    setError('');
    if (!vendorName.trim()) {
      setError('Enter the Shop / Vendor Name.');
      return;
    }
    try {
      setBusy(true);
      const packet = await api.createAudit({
        vendor_name: vendorName.trim(),
        category: category || null,
        landmark,
        phone,
        language: voiceLanguage,
        transcript: voiceTranscript.trim() || caption.trim(),
        preview_only: true,
      });
      setPreviewPacket(packet);
    } catch (err) {
      setError(err.message || 'Could not generate AI preview');
    } finally {
      setBusy(false);
    }
  };

  const handleDispatchVendorPost = async (claimImmediately) => {
    setError('');
    if (!currentUser) {
      onOpenAuth?.();
      setError('Please sign in or create your Student / Vendor profile first.');
      return;
    }
    try {
      setBusy(true);
      const squadMembers =
        claimImmediately && currentUser.squad_code ? [currentUser.squad_code] : [];
      await api.createVendorPost({
        author_handle: currentUser.handle,
        posted_by_scout:
          scoutAssist && currentUser.role === 'student' ? currentUser.handle : null,
        vendor_name: vendorName.trim(),
        category,
        landmark,
        phone,
        caption: caption.trim() || `Help digitize ${vendorName.trim()} near ${landmark}!`,
        voice_transcript: voiceTranscript.trim() || caption.trim(),
        voice_language: voiceLanguage,
        voice_note_url: voiceNoteUrl,
        images,
        claim_immediately: claimImmediately,
        claiming_squad_members: squadMembers,
      });
      navigate(claimImmediately ? '/sprints' : '/');
    } catch (err) {
      setError(err.message || 'Could not publish post');
    } finally {
      setBusy(false);
    }
  };

  const handleSubmitStudentSystem = async (e) => {
    e.preventDefault();
    setError('');
    if (!currentUser) {
      onOpenAuth?.();
      setError('Please sign in or create your Student / Vendor profile first.');
      return;
    }
    if (!title.trim() || !caption.trim()) {
      setError('Enter a System Title and Description.');
      return;
    }
    try {
      setBusy(true);
      await api.createStudentSystemPost({
        author_handle: currentUser.handle,
        title: title.trim(),
        caption: caption.trim(),
        category,
        tags: ['QR Digital Menu', 'WhatsApp Catalog', 'UPI Promo Kit'],
        images,
        reqd_md: reqdMd,
        demo_slug: demoSlug,
        tech_notes: [
          'Multilingual EN / ಕನ್ನಡ / हिंदी storefront',
          '1-Tap WhatsApp order & UPI QR checkout',
          'Printable A4 Counter Poster',
        ],
      });
      navigate('/');
    } catch (err) {
      setError(err.message || 'Could not publish system post');
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="max-w-2xl mx-auto px-4 pt-6 pb-24 md:pb-12 space-y-5">
      <div>
        <h1 className="font-display text-3xl font-extrabold text-slate-950">
          Create Instagram-Style Post
        </h1>
        <p className="text-sm text-slate-600 mt-1">
          {currentUser ? (
            <>
              Posting as <strong>@{currentUser.handle}</strong> ({currentUser.role}). Upload 2–3
              compressed slides, attach voice/AI notes, preview the audit packet, and dispatch.
            </>
          ) : (
            <button
              type="button"
              onClick={onOpenAuth}
              className="font-bold text-[#FF5500] underline"
            >
              Sign in or create your Student / Vendor profile to publish →
            </button>
          )}
        </p>
      </div>

      {/* Mode Switcher */}
      <div className="grid grid-cols-2 gap-3">
        <button
          type="button"
          onClick={() => {
            setPostMode('vendor_request');
            setPreviewPacket(null);
          }}
          className={`p-3.5 rounded-2xl border-2 border-slate-900 text-left ${
            postMode === 'vendor_request'
              ? 'bg-[#FF5500] text-white shadow-street'
              : 'bg-white text-slate-800'
          }`}
        >
          <div className="font-display font-extrabold text-sm flex items-center gap-1.5">
            <Store className="w-4 h-4" />
            Vendor Rescue Post
          </div>
          <div className="text-[11px] opacity-90 mt-0.5">
            2–3 shop photos + voice note → Preview AI Audit & Dispatch
          </div>
        </button>

        <button
          type="button"
          onClick={() => {
            setPostMode('student_system');
            setPreviewPacket(null);
          }}
          className={`p-3.5 rounded-2xl border-2 border-slate-900 text-left ${
            postMode === 'student_system'
              ? 'bg-violet-700 text-white shadow-street'
              : 'bg-white text-slate-800'
          }`}
        >
          <div className="font-display font-extrabold text-sm flex items-center gap-1.5">
            <GraduationCap className="w-4 h-4" />
            Student System Post
          </div>
          <div className="text-[11px] opacity-90 mt-0.5">
            Showcase a reusable solution vendors can Adopt & Customize
          </div>
        </button>
      </div>

      <form
        onSubmit={postMode === 'vendor_request' ? handleRunPreviewAudit : handleSubmitStudentSystem}
        className="street-card p-5 sm:p-6 space-y-4"
      >
        {/* Carousel Upload */}
        <div>
          <label className="block text-xs font-extrabold uppercase text-slate-700 mb-1.5">
            Carousel Images (Up to 3 — Auto-Compressed for Fast Mobile Feed)
          </label>
          <div className="flex flex-wrap gap-3 items-center">
            {images.map((url, idx) => (
              <div
                key={idx}
                className="relative w-24 h-24 rounded-xl border-2 border-slate-900 overflow-hidden bg-slate-100"
              >
                <img src={url} alt={`Slide ${idx + 1}`} className="w-full h-full object-cover" />
                <button
                  type="button"
                  onClick={() => setImages((prev) => prev.filter((_, i) => i !== idx))}
                  className="absolute top-1 right-1 w-5 h-5 rounded-full bg-slate-950 text-white flex items-center justify-center"
                >
                  <X className="w-3 h-3" />
                </button>
              </div>
            ))}

            {images.length < 3 && (
              <label className="w-24 h-24 rounded-xl border-2 border-dashed border-slate-900 bg-[#FAF8F5] hover:bg-orange-50 flex flex-col items-center justify-center cursor-pointer text-xs font-bold text-slate-700">
                <Camera className="w-5 h-5 text-[#FF5500] mb-1" />
                {uploadingImg ? 'Uploading...' : '+ Add Photo'}
                <input
                  type="file"
                  accept="image/*"
                  multiple
                  onChange={handleMultiImageUpload}
                  className="hidden"
                />
              </label>
            )}
          </div>
        </div>

        {postMode === 'vendor_request' ? (
          <>
            {currentUser?.role === 'student' && (
              <label className="flex items-center gap-2 p-3 rounded-xl bg-sky-50 border-2 border-slate-900 text-xs font-bold text-slate-900 cursor-pointer">
                <input
                  type="checkbox"
                  checked={scoutAssist}
                  onChange={(e) => setScoutAssist(e.target.checked)}
                />
                <UserCheck className="w-4 h-4 text-sky-700" />
                <span>
                  Scout Assist Mode: Publish on behalf of a local shopkeeper as @{currentUser.handle}
                </span>
              </label>
            )}

            <div className="grid sm:grid-cols-2 gap-3">
              <div>
                <label className="block text-xs font-extrabold uppercase text-slate-700 mb-1">
                  Shop / Vendor Name
                </label>
                <input
                  type="text"
                  value={vendorName}
                  onChange={(e) => {
                    setVendorName(e.target.value);
                    setPreviewPacket(null);
                  }}
                  placeholder="e.g. Siddharoodha Rotti Mane"
                  className="w-full px-3 py-2.5 rounded-xl border-2 border-slate-900 text-sm font-semibold"
                />
              </div>
              <div>
                <label className="block text-xs font-extrabold uppercase text-slate-700 mb-1">
                  Category
                </label>
                <select
                  value={category}
                  onChange={(e) => setCategory(e.target.value)}
                  className="w-full px-3 py-2.5 rounded-xl border-2 border-slate-900 text-sm font-semibold bg-white"
                >
                  <option>Food & Tiffin</option>
                  <option>Stationery & Print</option>
                  <option>Tailoring & Apparel</option>
                  <option>Repair & EV</option>
                  <option>Grocery & Kirana</option>
                </select>
              </div>
            </div>

            <div className="grid sm:grid-cols-2 gap-3">
              <div>
                <label className="block text-xs font-extrabold uppercase text-slate-700 mb-1">
                  Udyambag Landmark
                </label>
                <input
                  type="text"
                  value={landmark}
                  onChange={(e) => setLandmark(e.target.value)}
                  className="w-full px-3 py-2 rounded-xl border-2 border-slate-900 text-sm"
                />
              </div>
              <div>
                <label className="block text-xs font-extrabold uppercase text-slate-700 mb-1">
                  Phone (Masked Publicly)
                </label>
                <input
                  type="text"
                  value={phone}
                  onChange={(e) => setPhone(e.target.value)}
                  className="w-full px-3 py-2 rounded-xl border-2 border-slate-900 text-sm"
                />
              </div>
            </div>

            <div>
              <div className="flex items-center justify-between mb-1">
                <label className="text-xs font-extrabold uppercase text-slate-700">
                  Vendor Voice Note (Audio + Multilingual Transcript)
                </label>
                <button
                  type="button"
                  onClick={toggleAudioRecording}
                  className={`px-3 py-1 rounded-lg border-2 border-slate-900 text-xs font-extrabold flex items-center gap-1 ${
                    recordingAudio ? 'bg-red-500 text-white animate-pulse' : 'bg-amber-200 text-slate-950'
                  }`}
                >
                  {recordingAudio ? <Square className="w-3 h-3" /> : <Mic className="w-3.5 h-3.5" />}
                  {recordingAudio ? 'Stop Recording' : 'Record Voice Note'}
                </button>
              </div>
              {voiceNoteUrl && (
                <div className="mb-2 p-2 rounded-xl bg-emerald-50 border border-emerald-600 flex items-center gap-2 text-xs font-bold text-emerald-900">
                  <CheckCircle2 className="w-4 h-4" />
                  <audio controls src={voiceNoteUrl} className="h-8 flex-1" />
                </div>
              )}
              <textarea
                rows={3}
                value={voiceTranscript}
                onChange={(e) => {
                  setVoiceTranscript(e.target.value);
                  setPreviewPacket(null);
                }}
                placeholder="Paste or speak Kannada / Hindi / Marathi / English menu & requirements..."
                className="w-full px-3 py-2 rounded-xl border-2 border-slate-900 text-sm"
              />
            </div>

            <div>
              <label className="block text-xs font-extrabold uppercase text-slate-700 mb-1">
                Instagram Post Caption
              </label>
              <input
                type="text"
                value={caption}
                onChange={(e) => setCaption(e.target.value)}
                placeholder="Need a KLS GIT squad to build our QR menu & WhatsApp pre-order!"
                className="w-full px-3 py-2 rounded-xl border-2 border-slate-900 text-sm"
              />
            </div>

            {error && (
              <div className="p-3 rounded-xl bg-red-50 border-2 border-red-600 text-xs font-bold text-red-800 flex items-center gap-2">
                <AlertCircle className="w-4 h-4 shrink-0" />
                <span>{error}</span>
              </div>
            )}

            <button
              type="submit"
              disabled={busy}
              className="street-btn w-full bg-slate-950 hover:bg-slate-800 text-white py-3 text-sm"
            >
              <Sparkles className="w-4 h-4 text-[#FF8C42]" />
              {busy ? 'Generating Preview Audit Packet...' : 'Step 1: Preview AI Audit & reqd.md'}
            </button>

            {/* Preview Audit Packet + Dual-Path Dispatch */}
            {previewPacket && (
              <div className="p-4 rounded-2xl border-2 border-slate-900 bg-orange-50 space-y-3">
                <div className="flex items-center justify-between">
                  <span className="px-2.5 py-0.5 rounded-full bg-emerald-200 border border-slate-900 text-[11px] font-extrabold uppercase">
                    Preview Audit Packet · {previewPacket.ai_mode}
                  </span>
                  <span className="text-xs font-extrabold text-slate-700">
                    {previewPacket.category}
                  </span>
                </div>

                <div className="grid grid-cols-2 gap-2.5">
                  <div className="p-2.5 rounded-xl bg-white border-2 border-slate-900">
                    <div className="text-[11px] font-bold text-slate-500">Initial Score</div>
                    <div className="font-display text-2xl font-extrabold text-[#FF5500]">
                      {previewPacket.visibility_score}/100
                    </div>
                  </div>
                  <div className="p-2.5 rounded-xl bg-white border-2 border-slate-900">
                    <div className="text-[11px] font-bold text-slate-500">Weekly Uplift Est.</div>
                    <div className="font-display text-xl font-extrabold text-emerald-700 flex items-center gap-1">
                      <TrendingUp className="w-4 h-4" />₹
                      {previewPacket.estimated_weekly_uplift_inr?.toLocaleString('en-IN')}
                    </div>
                  </div>
                </div>

                <div className="text-xs font-bold text-slate-800">
                  Menu Items Scaffolded: {previewPacket.storefront?.items?.length || 0} (EN / ಕನ್ನಡ /
                  हिंदी) · Checklist: {previewPacket.checklist?.length || 0} steps
                </div>

                <pre className="p-2.5 rounded-xl bg-slate-950 text-emerald-300 text-[10px] font-mono max-h-36 overflow-y-auto whitespace-pre-wrap">
                  {previewPacket.reqd_md}
                </pre>

                <div className="grid sm:grid-cols-2 gap-2.5 pt-1">
                  <button
                    type="button"
                    disabled={busy}
                    onClick={() => handleDispatchVendorPost(false)}
                    className="street-btn bg-[#FF5500] hover:bg-[#e64d00] text-white py-2.5 px-3 text-xs"
                  >
                    <Send className="w-3.5 h-3.5" />
                    Publish as Shop Request
                  </button>
                  <button
                    type="button"
                    disabled={busy}
                    onClick={() => handleDispatchVendorPost(true)}
                    className="street-btn bg-emerald-500 hover:bg-emerald-600 text-white py-2.5 px-3 text-xs"
                  >
                    <Zap className="w-3.5 h-3.5" />
                    Publish & Claim Immediately
                  </button>
                </div>
              </div>
            )}
          </>
        ) : (
          <>
            <div className="grid sm:grid-cols-2 gap-3">
              <div>
                <label className="block text-xs font-extrabold uppercase text-slate-700 mb-1">
                  System / Solution Title
                </label>
                <input
                  type="text"
                  value={title}
                  onChange={(e) => setTitle(e.target.value)}
                  placeholder="e.g. Fast Mess Tiffin QR & Pass System"
                  className="w-full px-3 py-2.5 rounded-xl border-2 border-slate-900 text-sm font-semibold"
                />
              </div>
              <div>
                <label className="block text-xs font-extrabold uppercase text-slate-700 mb-1">
                  Target Shop Category
                </label>
                <select
                  value={category}
                  onChange={(e) => setCategory(e.target.value)}
                  className="w-full px-3 py-2.5 rounded-xl border-2 border-slate-900 text-sm font-semibold bg-white"
                >
                  <option>Food & Tiffin</option>
                  <option>Stationery & Print</option>
                  <option>Tailoring & Apparel</option>
                  <option>Repair & EV</option>
                  <option>Grocery & Kirana</option>
                </select>
              </div>
            </div>

            <div>
              <label className="block text-xs font-extrabold uppercase text-slate-700 mb-1">
                Caption (Shown to Vendors on Feed)
              </label>
              <textarea
                rows={3}
                value={caption}
                onChange={(e) => setCaption(e.target.value)}
                placeholder="Explain what your system solves and how vendors can adopt & customize it..."
                className="w-full px-3 py-2 rounded-xl border-2 border-slate-900 text-sm"
              />
            </div>

            <div>
              <label className="block text-xs font-extrabold uppercase text-slate-700 mb-1">
                Linked Live Demo Storefront Slug
              </label>
              <input
                type="text"
                value={demoSlug}
                onChange={(e) => setDemoSlug(e.target.value)}
                className="w-full px-3 py-2 rounded-xl border-2 border-slate-900 text-sm font-mono"
              />
            </div>

            <div>
              <label className="block text-xs font-extrabold uppercase text-slate-700 mb-1">
                Attached reqd.md Architecture Notes
              </label>
              <textarea
                rows={4}
                value={reqdMd}
                onChange={(e) => setReqdMd(e.target.value)}
                className="w-full px-3 py-2 rounded-xl border-2 border-slate-900 text-xs font-mono"
              />
            </div>

            {error && (
              <div className="p-3 rounded-xl bg-red-50 border-2 border-red-600 text-xs font-bold text-red-800 flex items-center gap-2">
                <AlertCircle className="w-4 h-4 shrink-0" />
                <span>{error}</span>
              </div>
            )}

            <button
              type="submit"
              disabled={busy}
              className="street-btn w-full bg-violet-700 hover:bg-violet-800 text-white py-3.5 text-sm"
            >
              <Sparkles className="w-4 h-4" />
              {busy ? 'Publishing System...' : 'Publish Reusable Student System to Feed'}
            </button>
          </>
        )}
      </form>
    </div>
  );
}
