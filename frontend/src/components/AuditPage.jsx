import React, { useRef, useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import {
  Camera,
  Mic,
  MicOff,
  Sparkles,
  Upload,
  CheckCircle2,
  AlertCircle,
  TrendingUp,
  Zap,
  Send,
  Code2,
} from 'lucide-react';
import { api } from '../api/client';

const SAMPLE_PRESETS = [
  {
    label: 'Kannada Tiffin Shop',
    vendor_name: 'Siddharoodha Rotti Mane',
    owner_name: 'Mallikarjun Patil',
    landmark: 'Near GIT Back Gate Cross, Udyambag',
    phone: '919845334455',
    language: 'kn',
    transcript:
      'ನಮ್ಮಲ್ಲಿ ಬಿಸಿ ಜೋಳದ ರೊಟ್ಟಿ ಊಟ - 75 ರೂ, ಎಣ್ಣೆಗಾಯಿ ಪಲ್ಯ - 50 ರೂ, ಮಜ್ಜಿಗೆ - 15 ರೂ ಸಿಗುತ್ತದೆ. ಇನ್ನೂ ಆನ್‌ಲೈನ್ ಮೆನು ಇಲ್ಲ.',
  },
  {
    label: 'Hindi Chai & Snacks',
    vendor_name: 'Shree Sai Bun Maska & Chai',
    owner_name: 'Suresh Verma',
    landmark: 'Udyambag Bus Stop, Khanapur Road',
    phone: '919845667788',
    language: 'hi',
    transcript:
      'Special Adrak Chai - ₹15, Cheese Bun Maska - ₹35, Belagavi Kanda Poha - ₹25, Bread Pakora - ₹20. Students come in big groups.',
  },
  {
    label: 'Marathi Xerox & Print',
    vendor_name: 'Dnyaneshwar Quick Print & Binding',
    owner_name: 'Ajay Kulkarni',
    landmark: 'Opposite KLS GIT Mechanical Block Gate',
    phone: '919845119900',
    language: 'mr',
    transcript:
      'B&W Print per page - ₹2, Spiral Binding - ₹35, Hardbound Project Thesis - ₹220, Color Certificate Print - ₹15. Exam rush gets crazy.',
  },
];

export default function AuditPage({ currentUser, onOpenAuth }) {
  const navigate = useNavigate();
  const [vendorName, setVendorName] = useState('');
  const [ownerName, setOwnerName] = useState('');
  const [category, setCategory] = useState('');
  const [landmark, setLandmark] = useState('Near KLS GIT Gate, Udyambag');
  const [phone, setPhone] = useState('919845011223');
  const [upiId, setUpiId] = useState('');
  const [language, setLanguage] = useState('auto');
  const [transcript, setTranscript] = useState('');
  const [imageBase64, setImageBase64] = useState(null);
  const [imagePreviewName, setImagePreviewName] = useState('');
  const [listening, setListening] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');
  const [preview, setPreview] = useState(null);
  const [showRawJson, setShowRawJson] = useState(false);

  const recognitionRef = useRef(null);

  const applySample = (preset) => {
    setVendorName(preset.vendor_name);
    setOwnerName(preset.owner_name);
    setLandmark(preset.landmark);
    setPhone(preset.phone);
    setLanguage(preset.language);
    setTranscript(preset.transcript);
    setPreview(null);
    setError('');
  };

  const handleImageUpload = (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setImagePreviewName(file.name);
    const reader = new FileReader();
    reader.onload = () => {
      setImageBase64(typeof reader.result === 'string' ? reader.result : null);
    };
    reader.readAsDataURL(file);
  };

  const toggleVoiceRecording = () => {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
      setError('Browser speech recognition is unavailable here — paste or pick a preset below!');
      return;
    }
    if (listening && recognitionRef.current) {
      recognitionRef.current.stop();
      setListening(false);
      return;
    }
    const recognition = new SpeechRecognition();
    recognition.lang =
      language === 'kn' ? 'kn-IN' : language === 'hi' ? 'hi-IN' : language === 'mr' ? 'mr-IN' : 'en-IN';
    recognition.interimResults = false;
    recognition.onresult = (event) => {
      const spoken = event.results?.[0]?.[0]?.transcript || '';
      setTranscript((prev) => (prev ? `${prev} ${spoken}` : spoken));
    };
    recognition.onerror = () => setListening(false);
    recognition.onend = () => setListening(false);
    recognitionRef.current = recognition;
    setError('');
    setListening(true);
    recognition.start();
  };

  const handlePreviewAudit = async (e) => {
    e.preventDefault();
    if (!transcript.trim() && !imageBase64 && !vendorName.trim()) {
      setError('Enter a shop name, upload a menu/shop photo, or paste/record a voice transcript.');
      return;
    }
    try {
      setSubmitting(true);
      setError('');
      const res = await api.createAudit({
        vendor_name: vendorName || null,
        owner_name: ownerName || null,
        category: category || null,
        neighborhood: 'Udyambag, Belagavi',
        landmark,
        phone,
        upi_id: upiId || null,
        language,
        transcript,
        image_base64: imageBase64,
        preview_only: true,
      });
      setPreview(res);
    } catch (err) {
      setError(err.message || 'Audit preview failed');
    } finally {
      setSubmitting(false);
    }
  };

  const handleDispatch = async (claimImmediately) => {
    try {
      setSubmitting(true);
      setError('');
      if (claimImmediately && !currentUser) {
        onOpenAuth?.();
        setSubmitting(false);
        return;
      }
      const authorHandle = currentUser?.handle || 'scout_audit';
      const squadMembers =
        claimImmediately && currentUser?.squad_code ? [currentUser.squad_code] : [];

      await api.createVendorPost({
        author_handle: authorHandle,
        posted_by_scout: currentUser?.role === 'student' ? currentUser.handle : null,
        vendor_name: preview?.vendor_name || vendorName || 'Neighborhood Shop',
        owner_name: ownerName || null,
        category: preview?.category || category || null,
        landmark,
        phone,
        upi_id: upiId || null,
        caption: `30-Second AI Shop Rescue audit for ${preview?.vendor_name || vendorName}.`,
        voice_transcript: transcript,
        voice_language: preview?.language_detected || language,
        claim_immediately: claimImmediately,
        claiming_squad_members: squadMembers,
      });
      navigate(claimImmediately ? '/sprints' : '/');
    } catch (err) {
      setError(err.message || 'Dispatch failed');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="max-w-6xl mx-auto px-4 sm:px-6 pt-6 pb-24 md:pb-12 space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4">
        <div>
          <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-orange-100 border-2 border-slate-900 text-xs font-extrabold text-slate-950">
            <Sparkles className="w-3.5 h-3.5 text-[#FF5500]" />
            30-Second Shop Rescue Engine
          </span>
          <h1 className="font-display text-3xl font-extrabold text-slate-950 mt-2">
            Vendor Intake & AI Digital Blind-Spot Audit
          </h1>
          <p className="text-sm text-slate-600 mt-1">
            Preview the AI Blind-Spot Audit packet first, then publish as an open Shop Request or
            Claim Immediately for your 48-hour build.
          </p>
        </div>

        <div className="flex flex-wrap gap-1.5">
          {SAMPLE_PRESETS.map((preset) => (
            <button
              key={preset.label}
              type="button"
              onClick={() => applySample(preset)}
              className="px-3 py-1.5 rounded-xl bg-white border-2 border-slate-900 text-xs font-bold hover:bg-amber-100 transition shadow-street-sm"
            >
              Try: {preset.label}
            </button>
          ))}
        </div>
      </div>

      <div className="grid lg:grid-cols-12 gap-6 items-start">
        <form onSubmit={handlePreviewAudit} className="lg:col-span-7 street-card p-5 sm:p-6 space-y-4">
          <div className="grid sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-extrabold uppercase tracking-wide text-slate-700 mb-1">
                Shop / Vendor Name
              </label>
              <input
                type="text"
                value={vendorName}
                onChange={(e) => setVendorName(e.target.value)}
                placeholder="e.g. Siddharoodha Rotti Mane"
                className="w-full px-3.5 py-2.5 rounded-xl border-2 border-slate-900 text-sm font-semibold"
              />
            </div>
            <div>
              <label className="block text-xs font-extrabold uppercase tracking-wide text-slate-700 mb-1">
                Category (AI Auto-Detects)
              </label>
              <select
                value={category}
                onChange={(e) => setCategory(e.target.value)}
                className="w-full px-3.5 py-2.5 rounded-xl border-2 border-slate-900 text-sm font-semibold bg-white"
              >
                <option value="">Auto-Detect via AI</option>
                <option value="Food & Tiffin">Food & Tiffin</option>
                <option value="Stationery & Print">Stationery & Print</option>
                <option value="Tailoring & Apparel">Tailoring & Apparel</option>
                <option value="Repair & EV">Repair & EV</option>
                <option value="Grocery & Kirana">Grocery & Kirana</option>
              </select>
            </div>
          </div>

          <div className="grid sm:grid-cols-3 gap-4">
            <div>
              <label className="block text-xs font-extrabold uppercase tracking-wide text-slate-700 mb-1">
                Owner Name
              </label>
              <input
                type="text"
                value={ownerName}
                onChange={(e) => setOwnerName(e.target.value)}
                placeholder="Proprietor name"
                className="w-full px-3.5 py-2 rounded-xl border-2 border-slate-900 text-sm font-medium"
              />
            </div>
            <div>
              <label className="block text-xs font-extrabold uppercase tracking-wide text-slate-700 mb-1">
                WhatsApp Number
              </label>
              <input
                type="text"
                value={phone}
                onChange={(e) => setPhone(e.target.value)}
                className="w-full px-3.5 py-2 rounded-xl border-2 border-slate-900 text-sm font-medium"
              />
            </div>
            <div>
              <label className="block text-xs font-extrabold uppercase tracking-wide text-slate-700 mb-1">
                UPI ID (Optional)
              </label>
              <input
                type="text"
                value={upiId}
                onChange={(e) => setUpiId(e.target.value)}
                placeholder="shop@okicici"
                className="w-full px-3.5 py-2 rounded-xl border-2 border-slate-900 text-sm font-medium"
              />
            </div>
          </div>

          <div>
            <label className="block text-xs font-extrabold uppercase tracking-wide text-slate-700 mb-1">
              Udyambag / Belagavi Landmark
            </label>
            <input
              type="text"
              value={landmark}
              onChange={(e) => setLandmark(e.target.value)}
              className="w-full px-3.5 py-2 rounded-xl border-2 border-slate-900 text-sm font-medium"
            />
          </div>

          <div>
            <label className="block text-xs font-extrabold uppercase tracking-wide text-slate-700 mb-1">
              Shopfront or Handwritten Menu Photo (Groq Vision Ready)
            </label>
            <label className="flex items-center justify-between gap-3 p-3.5 rounded-xl border-2 border-dashed border-slate-900 bg-[#FAF8F5] hover:bg-orange-50 cursor-pointer transition">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-xl bg-white border-2 border-slate-900 flex items-center justify-center">
                  <Camera className="w-5 h-5 text-[#FF5500]" />
                </div>
                <div>
                  <div className="text-sm font-bold text-slate-900">
                    {imagePreviewName || 'Upload handwritten menu / storefront snapshot'}
                  </div>
                  <div className="text-xs text-slate-500">
                    Analyzed by llama-3.2-11b-vision-preview + Smart Fallback
                  </div>
                </div>
              </div>
              <span className="px-3 py-1.5 rounded-lg bg-slate-950 text-white text-xs font-bold flex items-center gap-1">
                <Upload className="w-3.5 h-3.5" /> Choose
              </span>
              <input type="file" accept="image/*" onChange={handleImageUpload} className="hidden" />
            </label>
            {imageBase64 && (
              <img
                src={imageBase64}
                alt="Uploaded shop preview"
                className="mt-2.5 max-h-40 rounded-xl border-2 border-slate-900 object-cover"
              />
            )}
          </div>

          <div>
            <div className="flex flex-wrap items-center justify-between gap-2 mb-1">
              <label className="text-xs font-extrabold uppercase tracking-wide text-slate-700">
                Multilingual Voice / Menu Transcript (KN · HI · MR · EN)
              </label>
              <div className="flex items-center gap-2">
                <select
                  value={language}
                  onChange={(e) => setLanguage(e.target.value)}
                  className="px-2 py-1 rounded-lg border border-slate-900 text-xs font-bold bg-white"
                >
                  <option value="auto">Auto-Detect</option>
                  <option value="kn">ಕನ್ನಡ (Kannada)</option>
                  <option value="hi">हिंदी (Hindi)</option>
                  <option value="mr">मराठी (Marathi)</option>
                  <option value="en">English</option>
                </select>
                <button
                  type="button"
                  onClick={toggleVoiceRecording}
                  className={`px-3 py-1 rounded-lg border-2 border-slate-900 text-xs font-extrabold flex items-center gap-1 ${
                    listening ? 'bg-red-500 text-white animate-pulse' : 'bg-amber-200 text-slate-950'
                  }`}
                >
                  {listening ? <MicOff className="w-3.5 h-3.5" /> : <Mic className="w-3.5 h-3.5" />}
                  {listening ? 'Stop Mic' : 'Record Voice'}
                </button>
              </div>
            </div>
            <textarea
              rows={4}
              value={transcript}
              onChange={(e) => setTranscript(e.target.value)}
              placeholder="Speak or paste shop details & prices..."
              className="w-full px-3.5 py-2.5 rounded-xl border-2 border-slate-900 text-sm font-medium"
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
            disabled={submitting}
            className="street-btn w-full bg-[#FF5500] hover:bg-[#e64d00] text-white py-3.5 text-base disabled:opacity-60"
          >
            <Sparkles className="w-5 h-5" />
            {submitting ? 'Running AI Audit...' : 'Generate Preview Audit Packet'}
          </button>
        </form>

        {/* Preview Audit Packet + Dual-Path Dispatch */}
        <div className="lg:col-span-5 space-y-4">
          {!preview ? (
            <div className="street-card p-6 bg-slate-950 text-white space-y-4">
              <h2 className="font-display text-xl font-bold text-[#FF8C42]">
                Closed-Loop Preview Before Publishing:
              </h2>
              <ul className="space-y-3 text-sm text-slate-200">
                <li className="flex items-start gap-2.5">
                  <CheckCircle2 className="w-5 h-5 text-emerald-400 shrink-0 mt-0.5" />
                  <span>
                    <strong>1. Preview Audit Packet:</strong> Inspect score (/100), weekly ₹ uplift,
                    EN/KN/HI menu items, 4-step checklist, and auto-compiled <code>reqd.md</code>.
                  </span>
                </li>
                <li className="flex items-start gap-2.5">
                  <CheckCircle2 className="w-5 h-5 text-emerald-400 shrink-0 mt-0.5" />
                  <span>
                    <strong>2. Choose Dispatch Path:</strong> Publish as an open Shop Request on the
                    IG feed, or Publish & Claim Immediately for your squad.
                  </span>
                </li>
              </ul>
            </div>
          ) : (
            <div className="street-card p-5 sm:p-6 space-y-4 bg-white">
              <div className="flex items-center justify-between gap-2">
                <span className="px-3 py-1 rounded-full bg-emerald-200 border-2 border-slate-900 text-xs font-extrabold uppercase">
                  Preview Ready · {preview.ai_mode}
                </span>
                <button
                  type="button"
                  onClick={() => setShowRawJson((v) => !v)}
                  className="text-xs font-bold text-slate-600 hover:text-slate-950 flex items-center gap-1"
                >
                  <Code2 className="w-3.5 h-3.5" />
                  {showRawJson ? 'Hide JSON' : 'View JSON'}
                </button>
              </div>

              <div>
                <h2 className="font-display text-2xl font-extrabold text-slate-950">
                  {preview.vendor_name}
                </h2>
                <p className="text-xs font-bold text-slate-600 mt-0.5">
                  {preview.category} · Language: {preview.language_detected.toUpperCase()}
                </p>
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div className="p-3.5 rounded-xl bg-orange-50 border-2 border-slate-900">
                  <div className="text-xs font-bold text-slate-600">Visibility Score</div>
                  <div className="font-display text-3xl font-extrabold text-[#FF5500]">
                    {preview.visibility_score}
                    <span className="text-base text-slate-600">/100</span>
                  </div>
                </div>
                <div className="p-3.5 rounded-xl bg-emerald-50 border-2 border-slate-900">
                  <div className="text-xs font-bold text-slate-600">Weekly Uplift Est.</div>
                  <div className="font-display text-2xl font-extrabold text-emerald-700 flex items-center gap-1 mt-1">
                    <TrendingUp className="w-5 h-5" />₹
                    {preview.estimated_weekly_uplift_inr.toLocaleString('en-IN')}
                  </div>
                </div>
              </div>

              <div>
                <h3 className="text-xs font-extrabold uppercase tracking-wide text-slate-700 mb-2">
                  Digital Blind Spots ({preview.missing_assets.length})
                </h3>
                <ul className="space-y-1.5">
                  {preview.missing_assets.map((asset, idx) => (
                    <li
                      key={idx}
                      className="text-xs font-semibold text-slate-800 bg-[#FAF8F5] border border-slate-300 rounded-lg px-3 py-2"
                    >
                      • {asset}
                    </li>
                  ))}
                </ul>
              </div>

              {showRawJson ? (
                <pre className="p-3 rounded-xl bg-slate-950 text-emerald-300 text-[11px] overflow-x-auto max-h-60">
                  {JSON.stringify(preview, null, 2)}
                </pre>
              ) : (
                <pre className="p-3 rounded-xl bg-slate-950 text-emerald-300 text-[11px] font-mono whitespace-pre-wrap max-h-44 overflow-y-auto">
                  {preview.reqd_md}
                </pre>
              )}

              <div className="pt-2 flex flex-col sm:flex-row gap-2.5">
                <button
                  type="button"
                  disabled={submitting}
                  onClick={() => handleDispatch(false)}
                  className="street-btn flex-1 bg-[#FF5500] hover:bg-[#e64d00] text-white px-4 py-3 text-xs sm:text-sm"
                >
                  <Send className="w-4 h-4" />
                  Publish as Shop Request
                </button>
                <button
                  type="button"
                  disabled={submitting}
                  onClick={() => handleDispatch(true)}
                  className="street-btn flex-1 bg-emerald-500 hover:bg-emerald-600 text-white px-4 py-3 text-xs sm:text-sm"
                >
                  <Zap className="w-4 h-4" />
                  Publish & Claim Immediately
                </button>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
