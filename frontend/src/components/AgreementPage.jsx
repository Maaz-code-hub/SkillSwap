import React, { useEffect, useRef, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import {
  FileSignature,
  ShieldCheck,
  CheckCircle2,
  Eraser,
  FolderKanban,
  ArrowLeft,
  Sparkles,
  Hash,
} from 'lucide-react';
import { api } from '../api/client';

export default function AgreementPage({ currentUser, onOpenAuth }) {
  const { id } = useParams();
  const [agreement, setAgreement] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [typedName, setTypedName] = useState(currentUser?.display_name || '');
  const [hasDrawn, setHasDrawn] = useState(false);
  const [signing, setSigning] = useState(false);

  const canvasRef = useRef(null);
  const drawingRef = useRef(false);

  const loadAgreement = async () => {
    try {
      setLoading(true);
      const data = await api.getAgreement(id);
      setAgreement(data);
      setError('');
    } catch (err) {
      setError(err.message || 'Agreement not found');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadAgreement();
  }, [id]);

  useEffect(() => {
    if (currentUser?.display_name && !typedName) {
      setTypedName(currentUser.display_name);
    }
  }, [currentUser?.display_name]);

  const getCoords = (e) => {
    const canvas = canvasRef.current;
    const rect = canvas.getBoundingClientRect();
    const clientX = e.touches ? e.touches[0].clientX : e.clientX;
    const clientY = e.touches ? e.touches[0].clientY : e.clientY;
    return {
      x: ((clientX - rect.left) / rect.width) * canvas.width,
      y: ((clientY - rect.top) / rect.height) * canvas.height,
    };
  };

  const startDraw = (e) => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    const { x, y } = getCoords(e);
    ctx.strokeStyle = '#0F172A';
    ctx.lineWidth = 2.6;
    ctx.lineCap = 'round';
    ctx.beginPath();
    ctx.moveTo(x, y);
    drawingRef.current = true;
    setHasDrawn(true);
  };

  const draw = (e) => {
    if (!drawingRef.current) return;
    if (e.touches) e.preventDefault();
    const canvas = canvasRef.current;
    const ctx = canvas.getContext('2d');
    const { x, y } = getCoords(e);
    ctx.lineTo(x, y);
    ctx.stroke();
  };

  const endDraw = () => {
    drawingRef.current = false;
  };

  const clearCanvas = () => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    setHasDrawn(false);
  };

  const handleSign = async (e) => {
    e.preventDefault();
    if (!currentUser) {
      onOpenAuth?.();
      return;
    }
    if (!typedName.trim()) {
      setError('Enter your full name to confirm signature.');
      return;
    }
    if (!hasDrawn) {
      setError('Please draw your signature on the canvas pad.');
      return;
    }
    try {
      setSigning(true);
      setError('');
      const dataUrl = canvasRef.current.toDataURL('image/png');
      const updated = await api.signAgreement(agreement.id, {
        signer_handle: currentUser.handle,
        typed_name: typedName.trim(),
        signature_data_url: dataUrl,
      });
      setAgreement(updated);
      clearCanvas();
    } catch (err) {
      setError(err.message || 'Could not sign agreement');
    } finally {
      setSigning(false);
    }
  };

  if (loading) {
    return (
      <div className="max-w-4xl mx-auto px-4 py-10">
        <div className="street-card h-96 animate-pulse bg-slate-100" />
      </div>
    );
  }

  if (!agreement) {
    return (
      <div className="max-w-xl mx-auto px-4 py-10 street-card p-8 mt-6 text-center space-y-3">
        <p className="font-display font-bold text-lg">{error || 'Agreement not found'}</p>
        <Link to="/messages" className="street-btn bg-[#FF5500] text-white px-4 py-2 text-xs">
          Back to DMs
        </Link>
      </div>
    );
  }

  const isParty =
    currentUser &&
    (currentUser.handle === agreement.vendor_handle ||
      currentUser.handle === agreement.student_handle);

  const alreadySignedByMe =
    currentUser &&
    ((currentUser.handle === agreement.vendor_handle && agreement.vendor_signature) ||
      (currentUser.handle === agreement.student_handle && agreement.student_signature));

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 pt-5 pb-24 md:pb-12 space-y-5">
      <div className="flex items-center justify-between gap-2">
        <Link
          to={`/messages/${agreement.thread_id}`}
          className="inline-flex items-center gap-1.5 text-xs font-extrabold text-slate-700 hover:text-slate-950"
        >
          <ArrowLeft className="w-4 h-4" />
          Back to DM Thread
        </Link>

        <span
          className={`px-3 py-1 rounded-full border-2 border-slate-900 text-xs font-extrabold uppercase ${
            agreement.status === 'fully_signed'
              ? 'bg-emerald-300 text-slate-950'
              : 'bg-amber-200 text-slate-950'
          }`}
        >
          Status: {agreement.status.replace(/_/g, ' ')}
        </span>
      </div>

      {/* Agreement Document */}
      <section className="street-card overflow-hidden">
        <div className="p-5 sm:p-6 bg-slate-950 text-white flex flex-wrap items-center justify-between gap-3">
          <div>
            <div className="inline-flex items-center gap-1.5 text-xs font-extrabold text-[#FF8C42] uppercase">
              <Sparkles className="w-3.5 h-3.5" />
              AI Legal & Scope Agreement · {agreement.ai_mode}
            </div>
            <h1 className="font-display text-2xl font-extrabold mt-1">{agreement.title}</h1>
            <div className="text-[11px] font-mono text-slate-400 flex items-center gap-1 mt-1">
              <Hash className="w-3 h-3" />
              SHA-256: {agreement.agreement_hash}
            </div>
          </div>

          {agreement.project_id && (
            <Link
              to={`/projects/${agreement.project_id}`}
              className="street-btn bg-emerald-400 text-slate-950 px-4 py-2.5 text-xs sm:text-sm"
            >
              <FolderKanban className="w-4 h-4" />
              Open Active Project Workspace →
            </Link>
          )}
        </div>

        <div className="p-5 sm:p-6 space-y-5">
          <pre className="p-4 rounded-2xl bg-[#FAF8F5] border-2 border-slate-900 text-xs sm:text-sm font-sans whitespace-pre-wrap leading-relaxed text-slate-900">
            {agreement.agreement_markdown}
          </pre>

          {/* Dual Signature Status Cards */}
          <div className="grid sm:grid-cols-2 gap-4">
            {[
              {
                label: 'Vendor Signature',
                handle: agreement.vendor_handle,
                sig: agreement.vendor_signature,
              },
              {
                label: 'Student Builder Signature',
                handle: agreement.student_handle,
                sig: agreement.student_signature,
              },
            ].map((slot) => (
              <div
                key={slot.label}
                className={`p-4 rounded-2xl border-2 border-slate-900 ${
                  slot.sig ? 'bg-emerald-50' : 'bg-slate-50'
                }`}
              >
                <div className="flex items-center justify-between text-xs font-extrabold">
                  <span>{slot.label}</span>
                  <span className="text-slate-600">@{slot.handle}</span>
                </div>

                {slot.sig ? (
                  <div className="mt-3 space-y-1.5">
                    {slot.sig.signature_data_url && (
                      <img
                        src={slot.sig.signature_data_url}
                        alt={`${slot.handle} signature`}
                        className="h-16 bg-white border border-slate-300 rounded-lg px-2"
                      />
                    )}
                    <div className="text-xs font-extrabold text-emerald-900 flex items-center gap-1">
                      <CheckCircle2 className="w-4 h-4" />
                      Signed by {slot.sig.typed_name}
                    </div>
                    <div className="text-[10px] font-mono text-slate-500">
                      {slot.sig.signed_at}
                    </div>
                  </div>
                ) : (
                  <div className="mt-4 text-xs font-bold text-slate-500 italic">
                    Awaiting digital signature...
                  </div>
                )}
              </div>
            ))}
          </div>

          {error && (
            <div className="p-3 rounded-xl bg-red-50 border-2 border-red-600 text-xs font-bold text-red-800">
              {error}
            </div>
          )}

          {/* Interactive HTML5 Canvas Signature Pad */}
          {agreement.status !== 'fully_signed' && (
            <form
              onSubmit={handleSign}
              className="p-5 rounded-2xl border-2 border-slate-900 bg-orange-50 space-y-3.5"
            >
              <div className="flex items-center justify-between">
                <h2 className="font-display font-extrabold text-base flex items-center gap-2">
                  <FileSignature className="w-5 h-5 text-[#FF5500]" />
                  Digital Signature Pad
                </h2>
                {!currentUser && (
                  <button
                    type="button"
                    onClick={onOpenAuth}
                    className="text-xs font-extrabold text-[#FF5500] underline"
                  >
                    Login as Vendor or Student to Sign
                  </button>
                )}
              </div>

              {currentUser && !isParty && (
                <p className="text-xs font-bold text-red-700">
                  Signed in as @{currentUser.handle}. Switch to @{agreement.vendor_handle} or @
                  {agreement.student_handle} via Login to sign this agreement.
                </p>
              )}

              {alreadySignedByMe ? (
                <p className="text-xs font-extrabold text-emerald-800 flex items-center gap-1.5">
                  <ShieldCheck className="w-4 h-4" />
                  You have signed! Waiting for the other party to sign and activate the project.
                </p>
              ) : (
                <>
                  <div>
                    <div className="flex items-center justify-between mb-1">
                      <label className="text-xs font-extrabold uppercase text-slate-700">
                        Draw Signature Below
                      </label>
                      <button
                        type="button"
                        onClick={clearCanvas}
                        className="text-xs font-bold text-slate-700 hover:text-slate-950 flex items-center gap-1"
                      >
                        <Eraser className="w-3.5 h-3.5" />
                        Clear
                      </button>
                    </div>
                    <canvas
                      ref={canvasRef}
                      width={520}
                      height={140}
                      onMouseDown={startDraw}
                      onMouseMove={draw}
                      onMouseUp={endDraw}
                      onMouseLeave={endDraw}
                      onTouchStart={startDraw}
                      onTouchMove={draw}
                      onTouchEnd={endDraw}
                      className="w-full h-36 bg-white border-2 border-slate-900 rounded-xl cursor-crosshair touch-none"
                    />
                  </div>

                  <div className="grid sm:grid-cols-2 gap-3 items-end">
                    <div>
                      <label className="block text-xs font-extrabold uppercase text-slate-700 mb-1">
                        Typed Full Name
                      </label>
                      <input
                        type="text"
                        value={typedName}
                        onChange={(e) => setTypedName(e.target.value)}
                        placeholder="Enter legal full name"
                        className="w-full px-3 py-2.5 rounded-xl border-2 border-slate-900 text-sm font-semibold bg-white"
                      />
                    </div>
                    <button
                      type="submit"
                      disabled={signing || (currentUser && !isParty)}
                      className="street-btn bg-[#FF5500] hover:bg-[#e64d00] text-white py-2.5 px-4 text-sm disabled:opacity-50"
                    >
                      <FileSignature className="w-4 h-4" />
                      {signing ? 'Signing & Hashing...' : 'Sign & Lock Agreement'}
                    </button>
                  </div>
                </>
              )}
            </form>
          )}
        </div>
      </section>
    </div>
  );
}
