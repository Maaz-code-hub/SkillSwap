import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { X, Sparkles, CheckCircle2, ExternalLink, MessageCircle } from 'lucide-react';
import { api } from '../api/client';

export default function AdoptSystemModal({ systemPost, currentUser, onAdopted, onClose }) {
  const [vendorName, setVendorName] = useState(
    currentUser?.role === 'vendor' ? currentUser.display_name : ''
  );
  const [landmark, setLandmark] = useState('Near KLS GIT Gate, Udyambag');
  const [phone, setPhone] = useState('919845099887');
  const [notes, setNotes] = useState('');
  const [voiceTranscript, setVoiceTranscript] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [adoptedResult, setAdoptedResult] = useState(null);

  if (!systemPost) return null;

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!vendorName.trim()) {
      setError('Enter your shop name to customize this system.');
      return;
    }
    try {
      setBusy(true);
      setError('');
      const res = await api.adoptSystem(systemPost.id, {
        vendor_handle: currentUser?.role === 'vendor' ? currentUser.handle : null,
        vendor_name: vendorName.trim(),
        landmark,
        phone,
        customization_notes: notes,
        voice_transcript: voiceTranscript,
      });
      setAdoptedResult(res);
      onAdopted?.(systemPost.id, res.adoptions_count);
    } catch (err) {
      setError(err.message || 'Could not adopt system');
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 bg-slate-950/75 backdrop-blur-sm flex items-center justify-center p-4 overflow-y-auto">
      <div className="street-card max-w-lg w-full overflow-hidden my-auto">
        <div className="flex items-center justify-between px-5 py-3.5 bg-slate-950 text-white">
          <div className="font-display font-bold flex items-center gap-2 text-sm sm:text-base">
            <Sparkles className="w-5 h-5 text-[#FF8C42]" />
            <span>Adopt & Customize System</span>
          </div>
          <button onClick={onClose} className="p-1 text-slate-300 hover:text-white">
            <X className="w-5 h-5" />
          </button>
        </div>

        <div className="p-5 space-y-4">
          {!adoptedResult ? (
            <>
              <div className="p-3 rounded-xl bg-violet-50 border-2 border-slate-900">
                <div className="text-[11px] font-extrabold uppercase text-violet-800">
                  Cloning Template by @{systemPost.author_handle}
                </div>
                <div className="font-display font-bold text-slate-950">{systemPost.title}</div>
              </div>

              <form onSubmit={handleSubmit} className="space-y-3">
                <div>
                  <label className="block text-xs font-extrabold uppercase text-slate-700 mb-1">
                    Your Shop / Business Name
                  </label>
                  <input
                    type="text"
                    value={vendorName}
                    onChange={(e) => setVendorName(e.target.value)}
                    placeholder="e.g. Basava Tea & Snacks"
                    className="w-full px-3 py-2.5 rounded-xl border-2 border-slate-900 text-sm font-semibold"
                  />
                </div>

                <div className="grid sm:grid-cols-2 gap-3">
                  <div>
                    <label className="block text-xs font-extrabold uppercase text-slate-700 mb-1">
                      Landmark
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
                      WhatsApp Number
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
                  <label className="block text-xs font-extrabold uppercase text-slate-700 mb-1">
                    Menu / Prices / Customization Notes (EN / ಕನ್ನಡ / हिंदी)
                  </label>
                  <textarea
                    rows={3}
                    value={voiceTranscript}
                    onChange={(e) => setVoiceTranscript(e.target.value)}
                    placeholder="e.g. Masala Chai - ₹15, Kanda Poha - ₹25. Need Kannada labels & UPI QR!"
                    className="w-full px-3 py-2 rounded-xl border-2 border-slate-900 text-sm"
                  />
                </div>

                <div>
                  <label className="block text-xs font-extrabold uppercase text-slate-700 mb-1">
                    Special Request for @{systemPost.author_handle}
                  </label>
                  <input
                    type="text"
                    value={notes}
                    onChange={(e) => setNotes(e.target.value)}
                    placeholder="Add 10% student discount banner & counter poster"
                    className="w-full px-3 py-2 rounded-xl border-2 border-slate-900 text-sm"
                  />
                </div>

                {error && <p className="text-xs font-bold text-red-700">{error}</p>}

                <button
                  type="submit"
                  disabled={busy}
                  className="street-btn w-full bg-[#FF5500] hover:bg-[#e64d00] text-white py-3 text-sm"
                >
                  <Sparkles className="w-4 h-4" />
                  {busy ? 'Cloning & Customizing...' : 'Clone System & Launch 48h Customization'}
                </button>
              </form>
            </>
          ) : (
            <div className="space-y-4 text-center py-2">
              <div className="w-12 h-12 rounded-2xl bg-emerald-200 border-2 border-slate-900 mx-auto flex items-center justify-center">
                <CheckCircle2 className="w-7 h-7 text-emerald-800" />
              </div>
              <div>
                <h3 className="font-display text-xl font-extrabold text-slate-950">
                  System Cloned & Customized!
                </h3>
                <p className="text-xs text-slate-600 mt-1">
                  Your live storefront is ready and @{adoptedResult.student_handle} has been assigned
                  to your 48-hour customization sprint.
                </p>
              </div>

              <div className="flex flex-col sm:flex-row gap-2.5">
                <Link
                  to={`/shop/${adoptedResult.generated_shop_slug}`}
                  className="street-btn flex-1 bg-[#FF5500] text-white px-4 py-3 text-xs sm:text-sm"
                >
                  <ExternalLink className="w-4 h-4" />
                  Preview Your Live Shop
                </Link>
                <a
                  href={`https://wa.me/${adoptedResult.student_contact_phone}?text=${encodeURIComponent(
                    `Hi @${adoptedResult.student_handle}! I adopted your system on SkillSwap Street for ${vendorName}. Storefront: ${window.location.origin}/shop/${adoptedResult.generated_shop_slug}`
                  )}`}
                  target="_blank"
                  rel="noreferrer"
                  className="street-btn flex-1 bg-[#25D366] text-slate-950 px-4 py-3 text-xs sm:text-sm"
                >
                  <MessageCircle className="w-4 h-4" />
                  WhatsApp @{adoptedResult.student_handle}
                </a>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
