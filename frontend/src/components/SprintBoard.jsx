import React, { useEffect, useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  Clock,
  CheckCircle2,
  Circle,
  ExternalLink,
  Sparkles,
  TrendingUp,
  Users,
  Rocket,
  QrCode,
  MapPin,
  Search,
  Award,
  ArrowRight,
  AlertTriangle,
  ShieldCheck,
  Edit3,
  X,
  Camera,
} from 'lucide-react';
import { api } from '../api/client';
import QrPosterModal from './QrPosterModal';

const SQUAD_PRESETS = [
  { label: 'MK + RJ (Maaz & Rashmi)', members: ['MK', 'RJ'] },
  { label: 'AK + MK (Arsh & Maaz)', members: ['AK', 'MK'] },
  { label: 'RJ + AK (Rashmi & Arsh)', members: ['RJ', 'AK'] },
];

function CountdownBadge({ deadlineAt }) {
  const [now, setNow] = useState(Date.now());

  useEffect(() => {
    const id = setInterval(() => setNow(Date.now()), 1000);
    return () => clearInterval(id);
  }, []);

  if (!deadlineAt) return null;
  const target = new Date(deadlineAt.endsWith('Z') ? deadlineAt : `${deadlineAt}Z`).getTime();
  const diff = Math.max(0, target - now);
  const hrs = Math.floor(diff / 3600000);
  const mins = Math.floor((diff % 3600000) / 60000);
  const secs = Math.floor((diff % 60000) / 1000);
  const pad = (n) => String(n).padStart(2, '0');

  return (
    <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg bg-sky-100 border-2 border-slate-900 text-xs font-extrabold font-mono text-slate-950">
      <Clock className="w-3.5 h-3.5 text-sky-600 animate-pulse" />
      {pad(hrs)}h:{pad(mins)}m:{pad(secs)}s left
    </span>
  );
}

export default function SprintBoard({ currentUser }) {
  const [sprints, setSprints] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [statusFilter, setStatusFilter] = useState('all');
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedSquad, setSelectedSquad] = useState({});
  const [expandedId, setExpandedId] = useState(null);
  const [busyId, setBusyId] = useState(null);
  const [posterShop, setPosterShop] = useState(null);

  // Completion proof modal state
  const [proofModalSprint, setProofModalSprint] = useState(null);
  const [proofNote, setProofNote] = useState(
    'QR poster laminated at shop counter & WhatsApp order flow tested with proprietor.'
  );
  const [proofPhotoUrl, setProofPhotoUrl] = useState('');
  const [selfVerified, setSelfVerified] = useState(false);

  // Storefront quick-editor modal state
  const [editShop, setEditShop] = useState(null);
  const [editHours, setEditHours] = useState('');
  const [editPromo, setEditPromo] = useState('');
  const [editItems, setEditItems] = useState([]);

  const loadSprints = async () => {
    try {
      setLoading(true);
      const data = await api.listSprints();
      setSprints(data);
      setError('');
    } catch (err) {
      setError(err.message || 'Failed to load sprints');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadSprints();
  }, []);

  const stats = useMemo(() => {
    const openCount = sprints.filter((s) => s.status === 'open').length;
    const activeCount = sprints.filter((s) => s.status === 'in_progress').length;
    const pendingCount = sprints.filter((s) => s.status === 'pending_verification').length;
    const launchedCount = sprints.filter((s) => s.status === 'launched').length;
    const totalUplift = sprints.reduce(
      (sum, s) => sum + (s.vendor?.estimated_weekly_uplift_inr || 0),
      0
    );
    return { openCount, activeCount, pendingCount, launchedCount, totalUplift };
  }, [sprints]);

  const filtered = useMemo(() => {
    return sprints.filter((s) => {
      if (statusFilter !== 'all' && s.status !== statusFilter) return false;
      if (searchQuery.trim()) {
        const q = searchQuery.toLowerCase();
        const hay = `${s.title} ${s.vendor?.name} ${s.vendor?.category} ${s.vendor?.landmark} ${
          s.tags?.join(' ') || ''
        }`.toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });
  }, [sprints, statusFilter, searchQuery]);

  const handleClaim = async (sprintId) => {
    try {
      setBusyId(sprintId);
      const defaultMembers = currentUser?.squad_code
        ? [currentUser.squad_code]
        : ['MK', 'RJ'];
      const members = selectedSquad[sprintId] || defaultMembers;
      const updated = await api.claimSprint(sprintId, members);
      setSprints((prev) => prev.map((s) => (s.id === sprintId ? updated : s)));
      setExpandedId(sprintId);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusyId(null);
    }
  };

  const handleToggleChecklist = async (sprintId, itemId, currentDone) => {
    try {
      const updated = await api.toggleChecklist(sprintId, itemId, !currentDone);
      setSprints((prev) => prev.map((s) => (s.id === sprintId ? updated : s)));
    } catch (err) {
      setError(err.message);
    }
  };

  const handleUploadProofPhoto = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    try {
      const res = await api.uploadMedia(file, file.name);
      setProofPhotoUrl(res.url);
    } catch (err) {
      setError(err.message);
    }
  };

  const handleSubmitCompletion = async (e) => {
    e.preventDefault();
    if (!proofModalSprint) return;
    try {
      setBusyId(proofModalSprint.id);
      const updated = await api.completeSprint(proofModalSprint.id, {
        proof_note: proofNote,
        proof_photo_url: proofPhotoUrl || null,
        self_verified: selfVerified,
      });
      setSprints((prev) => prev.map((s) => (s.id === proofModalSprint.id ? updated : s)));
      setProofModalSprint(null);
      setProofPhotoUrl('');
    } catch (err) {
      setError(err.message);
    } finally {
      setBusyId(null);
    }
  };

  const handleVerifySignOff = async (sprintId) => {
    try {
      setBusyId(sprintId);
      const updated = await api.verifySprint(sprintId, {
        verifier_handle: currentUser?.handle || 'vendor_owner',
        approved: true,
      });
      setSprints((prev) => prev.map((s) => (s.id === sprintId ? updated : s)));
    } catch (err) {
      setError(err.message);
    } finally {
      setBusyId(null);
    }
  };

  const openQrPoster = async (slug) => {
    try {
      const shop = await api.getStorefront(slug);
      setPosterShop(shop);
    } catch (err) {
      setError(err.message);
    }
  };

  const openStorefrontEditor = async (slug) => {
    try {
      const shop = await api.getStorefront(slug);
      setEditShop(shop);
      setEditHours(shop.open_hours || '');
      setEditPromo(shop.promo_banner_en || '');
      setEditItems(shop.items || []);
    } catch (err) {
      setError(err.message);
    }
  };

  const handleSaveStorefront = async (e) => {
    e.preventDefault();
    if (!editShop) return;
    try {
      await api.updateStorefront(editShop.slug, {
        open_hours: editHours,
        promo_banner_en: editPromo,
        items: editItems,
      });
      setEditShop(null);
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 pt-6 pb-24 md:pb-12 space-y-6">
      {/* Hero Banner */}
      <section className="street-card bg-slate-950 text-white p-6 sm:p-8 relative overflow-hidden">
        <div className="absolute -right-12 -top-12 w-56 h-56 rounded-full bg-[#FF5500]/25 blur-2xl pointer-events-none" />
        <div className="relative flex flex-col lg:flex-row lg:items-center justify-between gap-6">
          <div className="max-w-2xl space-y-3">
            <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-[#FF5500] text-white text-xs font-extrabold uppercase tracking-wider border border-white/20">
              <Sparkles className="w-3.5 h-3.5" />
              48-Hour Campus Rescue Sprint Pipeline
            </div>
            <h1 className="font-display text-3xl sm:text-4xl font-extrabold leading-tight">
              Open → In Progress → Pending Sign-Off →{' '}
              <span className="text-[#FF8C42]">Launched & Verified</span>.
            </h1>
            <p className="text-slate-300 text-sm sm:text-base leading-relaxed">
              Claim open bounties, edit live storefront items during your 48-hour build, submit
              completion proof, and receive vendor approval to mint{' '}
              <strong className="text-white">GIT-RESCUE</strong> campus badges.
            </p>
            <div className="flex flex-wrap gap-3 pt-1">
              <Link
                to="/audit"
                className="street-btn bg-[#FF5500] hover:bg-[#e64d00] text-white px-5 py-3 text-sm"
              >
                <Sparkles className="w-4 h-4" />
                Start 30-Second Shop Rescue
                <ArrowRight className="w-4 h-4" />
              </Link>
              <Link
                to="/squads"
                className="street-btn bg-white text-slate-950 hover:bg-slate-100 px-5 py-3 text-sm"
              >
                <Award className="w-4 h-4 text-[#FF5500]" />
                Impact Leaderboard
              </Link>
            </div>
          </div>

          <div className="grid grid-cols-2 gap-3 lg:w-80 shrink-0">
            <div className="bg-slate-900 border-2 border-slate-700 rounded-xl p-3.5">
              <div className="text-xs font-bold text-slate-400">Open Bounties</div>
              <div className="font-display text-2xl font-extrabold text-amber-300 mt-1">
                {stats.openCount}
              </div>
            </div>
            <div className="bg-slate-900 border-2 border-slate-700 rounded-xl p-3.5">
              <div className="text-xs font-bold text-slate-400">Active 48h</div>
              <div className="font-display text-2xl font-extrabold text-sky-400 mt-1">
                {stats.activeCount}
              </div>
            </div>
            <div className="bg-slate-900 border-2 border-slate-700 rounded-xl p-3.5">
              <div className="text-xs font-bold text-slate-400">Pending Sign-Off</div>
              <div className="font-display text-2xl font-extrabold text-violet-300 mt-1">
                {stats.pendingCount}
              </div>
            </div>
            <div className="bg-slate-900 border-2 border-slate-700 rounded-xl p-3.5">
              <div className="text-xs font-bold text-slate-400">Launched Live</div>
              <div className="font-display text-2xl font-extrabold text-emerald-400 mt-1">
                {stats.launchedCount}
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Filter & Search Bar */}
      <section className="flex flex-col md:flex-row gap-3 items-stretch md:items-center justify-between">
        <div className="flex flex-wrap gap-2">
          {[
            { key: 'all', label: `All (${sprints.length})` },
            { key: 'open', label: `Open (${stats.openCount})` },
            { key: 'in_progress', label: `48h Active (${stats.activeCount})` },
            { key: 'pending_verification', label: `Pending Sign-Off (${stats.pendingCount})` },
            { key: 'launched', label: `Launched (${stats.launchedCount})` },
          ].map((tab) => (
            <button
              key={tab.key}
              onClick={() => setStatusFilter(tab.key)}
              className={`px-3.5 py-2 rounded-xl text-xs sm:text-sm font-bold border-2 border-slate-900 transition-all ${
                statusFilter === tab.key
                  ? 'bg-slate-950 text-white shadow-street-sm'
                  : 'bg-white text-slate-800 hover:bg-slate-100'
              }`}
            >
              {tab.label}
            </button>
          ))}
        </div>

        <div className="relative w-full md:w-72">
          <Search className="w-4 h-4 text-slate-500 absolute left-3.5 top-1/2 -translate-y-1/2" />
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Search shop, tag, or Udyambag..."
            className="w-full pl-9 pr-4 py-2 bg-white border-2 border-slate-900 rounded-xl text-sm font-medium focus:outline-none focus:ring-2 focus:ring-[#FF5500]"
          />
        </div>
      </section>

      {error && (
        <div className="street-card bg-red-50 border-red-600 p-4 text-sm font-bold text-red-800 flex items-center gap-2">
          <AlertTriangle className="w-4 h-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {/* Sprint Cards Grid */}
      {loading ? (
        <div className="grid md:grid-cols-2 gap-5">
          {[1, 2, 3, 4].map((n) => (
            <div key={n} className="street-card p-6 animate-pulse h-64 bg-slate-100" />
          ))}
        </div>
      ) : filtered.length === 0 ? (
        <div className="street-card p-10 text-center space-y-3">
          <p className="font-display font-bold text-lg">No rescue sprints match this filter.</p>
          <Link to="/audit" className="street-btn bg-[#FF5500] text-white px-4 py-2 text-sm">
            Audit a New Shop
          </Link>
        </div>
      ) : (
        <div className="grid md:grid-cols-2 gap-5">
          {filtered.map((sprint) => {
            const vendor = sprint.vendor;
            const completedTasks = (sprint.checklist || []).filter((c) => c.done).length;
            const totalTasks = (sprint.checklist || []).length || 1;
            const isExpanded = expandedId === sprint.id;
            const initialScore = vendor?.initial_visibility_score ?? vendor?.visibility_score ?? 28;
            const currentScore = vendor?.visibility_score ?? 28;
            const delta = currentScore - initialScore;

            const statusBadge =
              sprint.status === 'launched'
                ? { label: 'LAUNCHED LIVE', cls: 'bg-emerald-300 text-slate-950' }
                : sprint.status === 'pending_verification'
                ? { label: 'PENDING VENDOR SIGN-OFF', cls: 'bg-violet-300 text-slate-950' }
                : sprint.status === 'in_progress'
                ? { label: '48H SPRINT ACTIVE', cls: 'bg-sky-300 text-slate-950' }
                : { label: 'OPEN BOUNTY', cls: 'bg-amber-300 text-slate-950' };

            return (
              <article key={sprint.id} className="street-card p-5 flex flex-col justify-between gap-4">
                <div className="space-y-3">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div className="flex items-center gap-2 flex-wrap">
                      <span
                        className={`px-2.5 py-0.5 rounded-full text-[11px] font-extrabold border-2 border-slate-900 ${statusBadge.cls}`}
                      >
                        {statusBadge.label}
                      </span>
                      <span className="px-2.5 py-0.5 rounded-full text-[11px] font-bold bg-slate-100 border border-slate-300 text-slate-700">
                        {vendor?.category}
                      </span>
                    </div>

                    <div className="flex items-center gap-2">
                      {sprint.status === 'in_progress' && (
                        <CountdownBadge deadlineAt={sprint.deadline_at} />
                      )}
                      <span
                        className={`px-2.5 py-0.5 rounded-lg text-xs font-extrabold border-2 border-slate-900 ${
                          currentScore >= 70
                            ? 'bg-emerald-100 text-emerald-900'
                            : 'bg-orange-100 text-orange-950'
                        }`}
                      >
                        {delta > 0
                          ? `Score: ${initialScore} → ${currentScore} (+${delta})`
                          : `Score: ${currentScore}/100`}
                      </span>
                    </div>
                  </div>

                  <div>
                    <h2 className="font-display text-xl font-extrabold text-slate-950">
                      {vendor?.name}
                    </h2>
                    <p className="text-xs font-semibold text-slate-600 flex items-center gap-1 mt-0.5">
                      <MapPin className="w-3.5 h-3.5 text-[#FF5500]" />
                      {vendor?.landmark} · {vendor?.neighborhood}
                    </p>
                    <p className="text-sm font-bold text-slate-800 mt-2">{sprint.title}</p>
                    <p className="text-xs text-slate-600 mt-1 line-clamp-2">{sprint.description}</p>
                  </div>

                  {sprint.proof_note && (
                    <div className="p-2.5 rounded-xl bg-violet-50 border border-violet-300 text-xs font-semibold text-violet-950">
                      <strong>Completion Proof:</strong> {sprint.proof_note}
                    </div>
                  )}

                  <div className="flex flex-wrap items-center gap-1.5">
                    <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg bg-emerald-50 border border-emerald-600 text-emerald-900 text-xs font-extrabold">
                      <TrendingUp className="w-3.5 h-3.5" />+₹
                      {vendor?.estimated_weekly_uplift_inr?.toLocaleString('en-IN')}/wk est.
                    </span>
                    {(sprint.tags || []).map((tag) => (
                      <span
                        key={tag}
                        className="px-2 py-1 rounded-lg bg-[#FAF8F5] border border-slate-300 text-[11px] font-bold text-slate-700"
                      >
                        {tag}
                      </span>
                    ))}
                  </div>

                  {/* Checklist */}
                  <div className="bg-[#FAF8F5] border-2 border-slate-900/15 rounded-xl p-3 space-y-2">
                    <div className="flex items-center justify-between text-xs font-bold">
                      <span className="flex items-center gap-1.5 text-slate-800">
                        <Users className="w-4 h-4 text-[#FF5500]" />
                        {sprint.squad_name
                          ? `Squad: ${sprint.squad_name}`
                          : 'Awaiting Student Rescue Squad'}
                      </span>
                      <button
                        onClick={() => setExpandedId(isExpanded ? null : sprint.id)}
                        className="text-[#FF5500] hover:underline font-extrabold"
                      >
                        Checklist {completedTasks}/{totalTasks} {isExpanded ? '▲' : '▼'}
                      </button>
                    </div>

                    <div className="w-full h-2 rounded-full bg-slate-200 overflow-hidden">
                      <div
                        className="h-full bg-[#FF5500] transition-all"
                        style={{ width: `${Math.round((completedTasks / totalTasks) * 100)}%` }}
                      />
                    </div>

                    {isExpanded && (
                      <div className="pt-2 space-y-1.5 border-t border-slate-200">
                        {(sprint.checklist || []).map((item) => (
                          <button
                            key={item.id}
                            onClick={() => handleToggleChecklist(sprint.id, item.id, item.done)}
                            className="w-full text-left flex items-start gap-2 text-xs py-1 hover:bg-white px-1.5 rounded-lg transition"
                          >
                            {item.done ? (
                              <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0 mt-0.5" />
                            ) : (
                              <Circle className="w-4 h-4 text-slate-400 shrink-0 mt-0.5" />
                            )}
                            <span
                              className={
                                item.done ? 'line-through text-slate-500 font-medium' : 'text-slate-800 font-semibold'
                              }
                            >
                              {item.title}
                            </span>
                          </button>
                        ))}
                      </div>
                    )}
                  </div>
                </div>

                {/* Action Footer */}
                <div className="pt-2 border-t border-slate-200 flex flex-wrap items-center justify-between gap-2">
                  <div className="flex flex-wrap gap-1.5">
                    <Link
                      to={`/shop/${vendor?.slug}`}
                      className="street-btn bg-white hover:bg-slate-100 text-slate-950 px-3 py-2 text-xs"
                    >
                      <ExternalLink className="w-3.5 h-3.5 text-[#FF5500]" />
                      Storefront
                    </Link>
                    <button
                      onClick={() => openQrPoster(vendor?.slug)}
                      className="street-btn bg-amber-100 hover:bg-amber-200 text-slate-950 px-2.5 py-2 text-xs"
                      title="QR Poster"
                    >
                      <QrCode className="w-3.5 h-3.5" />
                      QR
                    </button>
                    {sprint.status === 'in_progress' && (
                      <button
                        onClick={() => openStorefrontEditor(vendor?.slug)}
                        className="street-btn bg-sky-100 hover:bg-sky-200 text-slate-950 px-2.5 py-2 text-xs"
                      >
                        <Edit3 className="w-3.5 h-3.5" />
                        Edit Menu
                      </button>
                    )}
                  </div>

                  {sprint.status === 'open' && (
                    <div className="flex items-center gap-1.5">
                      <select
                        value={(
                          selectedSquad[sprint.id] ||
                          (currentUser?.squad_code ? [currentUser.squad_code] : ['MK', 'RJ'])
                        ).join('+')}
                        onChange={(e) =>
                          setSelectedSquad((prev) => ({
                            ...prev,
                            [sprint.id]: e.target.value.split('+'),
                          }))
                        }
                        className="px-2 py-2 rounded-xl border-2 border-slate-900 bg-white text-xs font-bold"
                      >
                        {currentUser?.squad_code && (
                          <option value={currentUser.squad_code}>
                            Me ({currentUser.squad_code})
                          </option>
                        )}
                        {SQUAD_PRESETS.map((sq) => (
                          <option key={sq.label} value={sq.members.join('+')}>
                            {sq.members.join(' + ')}
                          </option>
                        ))}
                      </select>
                      <button
                        onClick={() => handleClaim(sprint.id)}
                        disabled={busyId === sprint.id}
                        className="street-btn bg-[#FF5500] hover:bg-[#e64d00] text-white px-3.5 py-2 text-xs disabled:opacity-60"
                      >
                        {busyId === sprint.id ? 'Claiming...' : 'Claim 48h Sprint'}
                      </button>
                    </div>
                  )}

                  {sprint.status === 'in_progress' && (
                    <button
                      onClick={() => setProofModalSprint(sprint)}
                      disabled={busyId === sprint.id}
                      className="street-btn bg-emerald-500 hover:bg-emerald-600 text-white px-3.5 py-2 text-xs disabled:opacity-60"
                    >
                      <Rocket className="w-3.5 h-3.5" />
                      Submit Completion
                    </button>
                  )}

                  {sprint.status === 'pending_verification' && (
                    <button
                      onClick={() => handleVerifySignOff(sprint.id)}
                      disabled={busyId === sprint.id}
                      className="street-btn bg-violet-600 hover:bg-violet-700 text-white px-3.5 py-2 text-xs disabled:opacity-60"
                    >
                      <ShieldCheck className="w-3.5 h-3.5" />
                      {busyId === sprint.id ? 'Minting...' : 'Vendor Sign-Off & Launch'}
                    </button>
                  )}

                  {sprint.status === 'launched' && (
                    <span className="inline-flex items-center gap-1 text-xs font-extrabold text-emerald-700">
                      <Award className="w-4 h-4" />
                      {sprint.badge_code} · {sprint.impact_clicks} clicks
                    </span>
                  )}
                </div>
              </article>
            );
          })}
        </div>
      )}

      {/* Completion Proof Submission Modal */}
      {proofModalSprint && (
        <div className="fixed inset-0 z-50 bg-slate-950/75 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="street-card max-w-md w-full overflow-hidden">
            <div className="flex items-center justify-between px-5 py-3.5 bg-slate-950 text-white">
              <span className="font-display font-bold text-sm">
                Submit Sprint Proof — {proofModalSprint.vendor?.name}
              </span>
              <button onClick={() => setProofModalSprint(null)} className="text-slate-300 hover:text-white">
                <X className="w-5 h-5" />
              </button>
            </div>
            <form onSubmit={handleSubmitCompletion} className="p-5 space-y-3.5">
              <div>
                <label className="block text-xs font-extrabold uppercase text-slate-700 mb-1">
                  Completion Summary
                </label>
                <textarea
                  rows={3}
                  value={proofNote}
                  onChange={(e) => setProofNote(e.target.value)}
                  className="w-full px-3 py-2 rounded-xl border-2 border-slate-900 text-sm"
                />
              </div>

              <div>
                <label className="block text-xs font-extrabold uppercase text-slate-700 mb-1">
                  After-Launch / Counter QR Photo (Optional)
                </label>
                <label className="flex items-center gap-2 p-2.5 rounded-xl border-2 border-dashed border-slate-900 bg-[#FAF8F5] cursor-pointer text-xs font-bold">
                  <Camera className="w-4 h-4 text-[#FF5500]" />
                  <span>{proofPhotoUrl ? 'Photo uploaded!' : 'Upload proof photo'}</span>
                  <input type="file" accept="image/*" onChange={handleUploadProofPhoto} className="hidden" />
                </label>
              </div>

              <label className="flex items-center gap-2 text-xs font-bold text-slate-800 cursor-pointer">
                <input
                  type="checkbox"
                  checked={selfVerified}
                  onChange={(e) => setSelfVerified(e.target.checked)}
                />
                <span>Proprietor approved on-site (Self-verify & launch immediately)</span>
              </label>

              <button
                type="submit"
                disabled={busyId === proofModalSprint.id}
                className="street-btn w-full bg-emerald-500 hover:bg-emerald-600 text-white py-3 text-sm"
              >
                <Rocket className="w-4 h-4" />
                {selfVerified ? 'Submit & Launch Immediately' : 'Submit for Vendor Sign-Off'}
              </button>
            </form>
          </div>
        </div>
      )}

      {/* Storefront Quick Editor Modal */}
      {editShop && (
        <div className="fixed inset-0 z-50 bg-slate-950/75 backdrop-blur-sm flex items-center justify-center p-4 overflow-y-auto">
          <div className="street-card max-w-lg w-full overflow-hidden my-auto">
            <div className="flex items-center justify-between px-5 py-3.5 bg-slate-950 text-white">
              <span className="font-display font-bold text-sm">
                Edit Storefront — {editShop.vendor_name}
              </span>
              <button onClick={() => setEditShop(null)} className="text-slate-300 hover:text-white">
                <X className="w-5 h-5" />
              </button>
            </div>
            <form onSubmit={handleSaveStorefront} className="p-5 space-y-3 max-h-[75vh] overflow-y-auto">
              <div>
                <label className="block text-xs font-extrabold uppercase text-slate-700 mb-1">
                  Opening Hours
                </label>
                <input
                  type="text"
                  value={editHours}
                  onChange={(e) => setEditHours(e.target.value)}
                  className="w-full px-3 py-2 rounded-xl border-2 border-slate-900 text-sm"
                />
              </div>
              <div>
                <label className="block text-xs font-extrabold uppercase text-slate-700 mb-1">
                  Promo Banner (English)
                </label>
                <input
                  type="text"
                  value={editPromo}
                  onChange={(e) => setEditPromo(e.target.value)}
                  className="w-full px-3 py-2 rounded-xl border-2 border-slate-900 text-sm"
                />
              </div>
              <div className="space-y-2">
                <label className="block text-xs font-extrabold uppercase text-slate-700">
                  Menu / Service Item Prices (₹)
                </label>
                {editItems.map((it, idx) => (
                  <div key={it.id} className="flex items-center gap-2">
                    <input
                      type="text"
                      value={it.name_en}
                      onChange={(e) =>
                        setEditItems((prev) =>
                          prev.map((row, i) => (i === idx ? { ...row, name_en: e.target.value } : row))
                        )
                      }
                      className="flex-1 px-2.5 py-1.5 rounded-lg border border-slate-900 text-xs font-semibold"
                    />
                    <input
                      type="number"
                      value={it.price_inr}
                      onChange={(e) =>
                        setEditItems((prev) =>
                          prev.map((row, i) =>
                            i === idx ? { ...row, price_inr: Number(e.target.value) || 0 } : row
                          )
                        )
                      }
                      className="w-20 px-2.5 py-1.5 rounded-lg border border-slate-900 text-xs font-bold"
                    />
                  </div>
                ))}
              </div>
              <button
                type="submit"
                className="street-btn w-full bg-[#FF5500] text-white py-2.5 text-sm"
              >
                Save Live Storefront Changes
              </button>
            </form>
          </div>
        </div>
      )}

      {posterShop && (
        <QrPosterModal shop={posterShop} initialTab="poster" onClose={() => setPosterShop(null)} />
      )}
    </div>
  );
}
