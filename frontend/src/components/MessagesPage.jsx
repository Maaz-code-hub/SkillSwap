import React, { useEffect, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import {
  MessageSquare,
  Send,
  IndianRupee,
  Clock,
  CheckCircle2,
  XCircle,
  FileSignature,
  FolderKanban,
  Sparkles,
  Plus,
} from 'lucide-react';
import { api } from '../api/client';

export default function MessagesPage({ currentUser, onOpenAuth }) {
  const { threadId } = useParams();
  const navigate = useNavigate();
  const [threads, setThreads] = useState([]);
  const [activeThread, setActiveThread] = useState(null);
  const [messages, setMessages] = useState([]);
  const [msgText, setMsgText] = useState('');
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');

  // Propose Terms form
  const [showProposalForm, setShowProposalForm] = useState(false);
  const [costInr, setCostInr] = useState(1500);
  const [timelineText, setTimelineText] = useState('48 Hours');
  const [scopeSummary, setScopeSummary] = useState('');
  const [modText, setModText] = useState('');
  const [rejectReasons, setRejectReasons] = useState({});

  const loadThreads = async () => {
    if (!currentUser?.handle) {
      setLoading(false);
      return;
    }
    try {
      const list = await api.listDMThreads(currentUser.handle);
      setThreads(list);
      const selected =
        (threadId ? list.find((t) => String(t.id) === String(threadId)) : null) || list[0] || null;
      setActiveThread(selected);
      setError('');
    } catch (err) {
      setError(err.message || 'Failed to load messages');
    } finally {
      setLoading(false);
    }
  };

  const loadMessages = async (tid) => {
    if (!tid) return;
    try {
      const msgs = await api.getDMMessages(tid);
      setMessages(msgs);
    } catch {
      // ignore polling error
    }
  };

  useEffect(() => {
    loadThreads();
  }, [currentUser?.handle, threadId]);

  useEffect(() => {
    if (!activeThread?.id) return;
    loadMessages(activeThread.id);
    const timer = setInterval(() => {
      loadMessages(activeThread.id);
    }, 4000);
    return () => clearInterval(timer);
  }, [activeThread?.id]);

  const handleSendText = async (e) => {
    e.preventDefault();
    if (!msgText.trim() || !activeThread || !currentUser) return;
    try {
      const created = await api.sendDMMessage(
        activeThread.id,
        currentUser.handle,
        msgText.trim()
      );
      setMessages((prev) => [...prev, created]);
      setMsgText('');
      loadThreads();
    } catch (err) {
      setError(err.message);
    }
  };

  const handleProposeTerms = async (e) => {
    e.preventDefault();
    if (!activeThread || !currentUser) return;
    try {
      setBusy(true);
      const mods = modText
        .split(',')
        .map((s) => s.trim())
        .filter(Boolean);
      await api.proposeOffer({
        post_id: activeThread.post_id,
        thread_id: activeThread.id,
        proposer_handle: currentUser.handle,
        proposed_cost_inr: Number(costInr) || 0,
        timeline_text: timelineText,
        scope_summary: scopeSummary || `Deliver ${activeThread.post_title}`,
        modifications: mods,
      });
      setShowProposalForm(false);
      setScopeSummary('');
      setModText('');
      await loadThreads();
      await loadMessages(activeThread.id);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  };

  const handleRespondOffer = async (offerId, action) => {
    if (!currentUser) return;
    try {
      setBusy(true);
      await api.respondOffer(offerId, {
        responder_handle: currentUser.handle,
        action,
        reason: rejectReasons[offerId] || undefined,
      });
      await loadThreads();
      await loadMessages(activeThread.id);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  };

  const handleGenerateAgreement = async (offerId) => {
    if (!activeThread) return;
    try {
      setBusy(true);
      const ag = await api.generateAgreement({
        offer_id: offerId || undefined,
        thread_id: activeThread.id,
        post_id: activeThread.post_id,
      });
      navigate(`/agreements/${ag.id}`);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  };

  if (!currentUser) {
    return (
      <div className="max-w-xl mx-auto px-4 py-12">
        <div className="street-card p-8 text-center space-y-4">
          <MessageSquare className="w-10 h-10 text-[#FF5500] mx-auto" />
          <h1 className="font-display text-2xl font-extrabold">1-on-1 Personal DMs</h1>
          <p className="text-sm text-slate-600">
            Login with your Mobile Number & Demo OTP (1234) to negotiate offers, request custom
            modifications, and draft AI Legal Agreements.
          </p>
          <button onClick={onOpenAuth} className="street-btn bg-[#FF5500] text-white px-5 py-2.5 text-sm">
            Login / Sign Up (OTP 1234)
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 pt-5 pb-24 md:pb-10">
      <div className="grid lg:grid-cols-12 gap-5 min-h-[74vh]">
        {/* Threads Sidebar */}
        <aside className="lg:col-span-4 street-card overflow-hidden flex flex-col">
          <div className="px-4 py-3.5 bg-slate-950 text-white flex items-center justify-between">
            <span className="font-display font-bold flex items-center gap-2 text-sm">
              <MessageSquare className="w-4 h-4 text-[#FF8C42]" />
              Inbox (@{currentUser.handle})
            </span>
            <span className="text-xs font-bold text-slate-400">{threads.length} threads</span>
          </div>

          <div className="divide-y divide-slate-200 flex-1 overflow-y-auto">
            {loading ? (
              <div className="p-6 text-xs font-bold text-slate-500">Loading threads...</div>
            ) : threads.length === 0 ? (
              <div className="p-6 text-center space-y-3">
                <p className="text-xs font-bold text-slate-600">
                  No DM threads yet. Tap &ldquo;Show Interest / DM&rdquo; on any feed post!
                </p>
                <Link to="/" className="street-btn bg-[#FF5500] text-white px-3.5 py-2 text-xs">
                  Browse IG Feed
                </Link>
              </div>
            ) : (
              threads.map((t) => {
                const counterpart =
                  currentUser.handle === t.vendor_handle
                    ? `${t.student_name} (@${t.student_handle})`
                    : `${t.vendor_name} (@${t.vendor_handle})`;
                const selected = activeThread?.id === t.id;
                return (
                  <button
                    key={t.id}
                    onClick={() => {
                      setActiveThread(t);
                      navigate(`/messages/${t.id}`);
                    }}
                    className={`w-full text-left p-3.5 transition hover:bg-orange-50 ${
                      selected ? 'bg-orange-50 border-l-4 border-[#FF5500]' : 'bg-white'
                    }`}
                  >
                    <div className="flex items-center justify-between gap-2">
                      <span className="font-display font-extrabold text-xs text-slate-950 truncate">
                        {counterpart}
                      </span>
                      <span className="px-2 py-0.5 rounded-full bg-slate-100 border border-slate-300 text-[10px] font-extrabold uppercase shrink-0">
                        {t.post_status}
                      </span>
                    </div>
                    <div className="text-xs font-bold text-[#FF5500] truncate mt-0.5">
                      {t.post_title}
                    </div>
                    <div className="text-[11px] text-slate-600 truncate mt-1">
                      {t.last_message_preview}
                    </div>
                  </button>
                );
              })
            )}
          </div>
        </aside>

        {/* Active Conversation & Negotiation Pane */}
        <section className="lg:col-span-8 street-card overflow-hidden flex flex-col">
          {!activeThread ? (
            <div className="flex-1 flex items-center justify-center p-10 text-sm font-bold text-slate-500">
              Select a DM thread to negotiate terms and generate an AI agreement.
            </div>
          ) : (
            <>
              {/* Thread Header */}
              <div className="px-4 py-3 bg-[#FAF8F5] border-b-2 border-slate-900 flex flex-wrap items-center justify-between gap-2">
                <div>
                  <div className="flex items-center gap-2 flex-wrap">
                    <h2 className="font-display font-extrabold text-base text-slate-950">
                      {activeThread.post_title}
                    </h2>
                    <span className="px-2 py-0.5 rounded-full bg-amber-200 border border-slate-900 text-[10px] font-extrabold uppercase">
                      {activeThread.post_type === 'student_system'
                        ? 'Case 2: Modification'
                        : 'Case 1: Vendor Request'}
                    </span>
                  </div>
                  <div className="text-xs font-bold text-slate-600">
                    Vendor: @{activeThread.vendor_handle} · Student: @{activeThread.student_handle}
                  </div>
                </div>

                <div className="flex items-center gap-2 flex-wrap">
                  {activeThread.project_id ? (
                    <Link
                      to={`/projects/${activeThread.project_id}`}
                      className="street-btn bg-violet-600 text-white px-3 py-1.5 text-xs"
                    >
                      <FolderKanban className="w-3.5 h-3.5" />
                      Open Project Workspace
                    </Link>
                  ) : activeThread.agreement ? (
                    <Link
                      to={`/agreements/${activeThread.agreement.id}`}
                      className="street-btn bg-emerald-500 text-white px-3 py-1.5 text-xs"
                    >
                      <FileSignature className="w-3.5 h-3.5" />
                      View / Sign Agreement ({activeThread.agreement.status})
                    </Link>
                  ) : (
                    <button
                      type="button"
                      onClick={() => setShowProposalForm((s) => !s)}
                      className="street-btn bg-slate-950 text-white px-3 py-1.5 text-xs"
                    >
                      <Plus className="w-3.5 h-3.5 text-[#FF8C42]" />
                      Propose Terms
                    </button>
                  )}
                </div>
              </div>

              {error && (
                <div className="px-4 py-2 bg-red-50 text-xs font-bold text-red-700 border-b border-red-200">
                  {error}
                </div>
              )}

              {/* Offer / Modification Proposal Drawer */}
              {showProposalForm && (
                <form
                  onSubmit={handleProposeTerms}
                  className="p-4 bg-orange-50 border-b-2 border-slate-900 space-y-2.5"
                >
                  <div className="text-xs font-extrabold uppercase text-slate-800">
                    Propose Terms / Modifications
                  </div>
                  <div className="grid sm:grid-cols-2 gap-2.5">
                    <div>
                      <label className="block text-[11px] font-bold text-slate-600 mb-0.5">
                        Proposed Cost (₹)
                      </label>
                      <input
                        type="number"
                        value={costInr}
                        onChange={(e) => setCostInr(e.target.value)}
                        className="w-full px-3 py-1.5 rounded-xl border-2 border-slate-900 text-xs font-bold bg-white"
                      />
                    </div>
                    <div>
                      <label className="block text-[11px] font-bold text-slate-600 mb-0.5">
                        Delivery Timeline
                      </label>
                      <input
                        type="text"
                        value={timelineText}
                        onChange={(e) => setTimelineText(e.target.value)}
                        placeholder="e.g. 48 Hours / 3 Days"
                        className="w-full px-3 py-1.5 rounded-xl border-2 border-slate-900 text-xs font-bold bg-white"
                      />
                    </div>
                  </div>
                  <input
                    type="text"
                    value={scopeSummary}
                    onChange={(e) => setScopeSummary(e.target.value)}
                    placeholder="Scope summary (e.g. Bilingual QR menu + WhatsApp pre-order + UPI QR)"
                    className="w-full px-3 py-1.5 rounded-xl border-2 border-slate-900 text-xs bg-white"
                  />
                  <input
                    type="text"
                    value={modText}
                    onChange={(e) => setModText(e.target.value)}
                    placeholder="Custom modifications (comma-separated, e.g. Kannada labels, Student discount)"
                    className="w-full px-3 py-1.5 rounded-xl border-2 border-slate-900 text-xs bg-white"
                  />
                  <div className="flex gap-2">
                    <button
                      type="submit"
                      disabled={busy}
                      className="street-btn bg-[#FF5500] text-white px-4 py-2 text-xs"
                    >
                      Send Terms Card
                    </button>
                    <button
                      type="button"
                      onClick={() => setShowProposalForm(false)}
                      className="px-3 py-2 text-xs font-bold text-slate-600"
                    >
                      Cancel
                    </button>
                  </div>
                </form>
              )}

              {/* Active Offers Summary Banner */}
              {(activeThread.offers || []).length > 0 && (
                <div className="px-4 py-2.5 bg-sky-50 border-b border-slate-200 space-y-2">
                  {activeThread.offers.slice(0, 2).map((off) => (
                    <div
                      key={off.id}
                      className="p-2.5 rounded-xl bg-white border-2 border-slate-900 flex flex-wrap items-center justify-between gap-2 text-xs"
                    >
                      <div>
                        <span className="font-extrabold text-slate-950">
                          Offer #{off.id} by @{off.proposer_handle}:
                        </span>{' '}
                        <span className="inline-flex items-center font-extrabold text-[#FF5500]">
                          <IndianRupee className="w-3 h-3" />
                          {off.proposed_cost_inr.toLocaleString('en-IN')}
                        </span>{' '}
                        ·{' '}
                        <span className="inline-flex items-center gap-0.5 font-bold">
                          <Clock className="w-3 h-3" /> {off.timeline_text}
                        </span>
                        <div className="text-[11px] text-slate-600">{off.scope_summary}</div>
                      </div>

                      <div className="flex items-center gap-1.5 flex-wrap">
                        {off.status === 'pending' && off.proposer_handle !== currentUser.handle && (
                          <>
                            <input
                              type="text"
                              value={rejectReasons[off.id] || ''}
                              onChange={(e) =>
                                setRejectReasons((p) => ({ ...p, [off.id]: e.target.value }))
                              }
                              placeholder="Reject reason (opt)"
                              className="px-2 py-1 rounded-lg border border-slate-300 text-[11px] w-32"
                            />
                            <button
                              onClick={() => handleRespondOffer(off.id, 'accept')}
                              disabled={busy}
                              className="px-2.5 py-1 rounded-lg bg-emerald-500 text-white font-extrabold flex items-center gap-1"
                            >
                              <CheckCircle2 className="w-3.5 h-3.5" />
                              Accept
                            </button>
                            <button
                              onClick={() => handleRespondOffer(off.id, 'reject')}
                              disabled={busy}
                              className="px-2.5 py-1 rounded-lg bg-red-500 text-white font-extrabold flex items-center gap-1"
                            >
                              <XCircle className="w-3.5 h-3.5" />
                              Reject
                            </button>
                          </>
                        )}

                        {off.status === 'accepted' && !activeThread.agreement && (
                          <button
                            onClick={() => handleGenerateAgreement(off.id)}
                            disabled={busy}
                            className="street-btn bg-[#FF5500] text-white px-3 py-1.5 text-xs"
                          >
                            <Sparkles className="w-3.5 h-3.5" />
                            Generate AI Legal Agreement
                          </button>
                        )}

                        {off.status !== 'pending' && (
                          <span
                            className={`px-2 py-0.5 rounded-full text-[10px] font-extrabold uppercase ${
                              off.status === 'accepted'
                                ? 'bg-emerald-200 text-emerald-950'
                                : 'bg-red-200 text-red-950'
                            }`}
                          >
                            {off.status}
                          </span>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              )}

              {/* Messages Feed */}
              <div className="flex-1 p-4 space-y-3 overflow-y-auto max-h-[45vh] bg-[#FAF8F5]">
                {messages.map((m) => {
                  const mine = m.sender_handle === currentUser.handle;
                  if (m.message_type === 'system') {
                    return (
                      <div
                        key={m.id}
                        className="mx-auto max-w-md text-center px-3 py-1.5 rounded-xl bg-amber-100 border border-slate-900 text-[11px] font-bold text-slate-900"
                      >
                        {m.body}
                      </div>
                    );
                  }
                  return (
                    <div key={m.id} className={`flex ${mine ? 'justify-end' : 'justify-start'}`}>
                      <div
                        className={`max-w-[80%] rounded-2xl px-3.5 py-2.5 border-2 border-slate-900 text-xs ${
                          m.message_type === 'proposal'
                            ? 'bg-sky-100 text-slate-950 shadow-street-sm'
                            : mine
                            ? 'bg-slate-950 text-white'
                            : 'bg-white text-slate-950'
                        }`}
                      >
                        <div className="text-[10px] font-extrabold opacity-70 mb-0.5">
                          @{m.sender_handle}
                        </div>
                        <div className="font-medium whitespace-pre-wrap">{m.body}</div>
                        {m.proposal_data?.modifications?.length > 0 && (
                          <div className="mt-1.5 pt-1.5 border-t border-slate-900/20 text-[11px] font-bold">
                            Mods: {m.proposal_data.modifications.join(' · ')}
                          </div>
                        )}
                      </div>
                    </div>
                  );
                })}
              </div>

              {/* Message Composer */}
              <form
                onSubmit={handleSendText}
                className="p-3 bg-white border-t-2 border-slate-900 flex items-center gap-2"
              >
                <input
                  type="text"
                  value={msgText}
                  onChange={(e) => setMsgText(e.target.value)}
                  placeholder="Write a message or click 'Propose Terms' above..."
                  className="flex-1 px-3.5 py-2.5 rounded-xl border-2 border-slate-900 text-xs sm:text-sm font-medium"
                />
                <button
                  type="submit"
                  disabled={!msgText.trim()}
                  className="street-btn bg-[#FF5500] text-white px-4 py-2.5 text-xs sm:text-sm disabled:opacity-50"
                >
                  <Send className="w-4 h-4" />
                  Send
                </button>
              </form>
            </>
          )}
        </section>
      </div>
    </div>
  );
}
