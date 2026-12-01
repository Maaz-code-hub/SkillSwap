import React, { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import {
  FolderKanban,
  CheckCircle2,
  Circle,
  ExternalLink,
  FileSignature,
  MessageSquare,
  Rocket,
  IndianRupee,
  Clock,
} from 'lucide-react';
import { api } from '../api/client';

export default function ProjectsPage({ currentUser }) {
  const { id } = useParams();
  const [projects, setProjects] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [summaryMap, setSummaryMap] = useState({});
  const [urlMap, setUrlMap] = useState({});
  const [busyId, setBusyId] = useState(null);

  const loadProjects = async () => {
    try {
      setLoading(true);
      const data = await api.listProjects({});
      setProjects(data);
      setError('');
    } catch (err) {
      setError(err.message || 'Failed to load projects');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadProjects();
  }, [id, currentUser?.handle]);

  const handleToggleMilestone = async (projectId, itemId, done) => {
    try {
      const updated = await api.toggleProjectChecklist(projectId, itemId, !done);
      setProjects((prev) => prev.map((p) => (p.id === projectId ? updated : p)));
    } catch (err) {
      setError(err.message);
    }
  };

  const handleCompleteProject = async (project) => {
    try {
      setBusyId(project.id);
      const updated = await api.completeProject(project.id, {
        completion_summary:
          summaryMap[project.id] ||
          `Delivered & verified ${project.title} live with vendor.`,
        deliverable_url:
          urlMap[project.id] ||
          project.deliverable_url ||
          (project.storefront_slug ? `/shop/${project.storefront_slug}` : null),
      });
      setProjects((prev) => prev.map((p) => (p.id === project.id ? updated : p)));
    } catch (err) {
      setError(err.message);
    } finally {
      setBusyId(null);
    }
  };

  const ordered = id
    ? [
        ...projects.filter((p) => String(p.id) === String(id)),
        ...projects.filter((p) => String(p.id) !== String(id)),
      ]
    : projects;

  return (
    <div className="max-w-5xl mx-auto px-4 sm:px-6 pt-6 pb-24 md:pb-12 space-y-6">
      <section className="street-card bg-slate-950 text-white p-6 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <div className="inline-flex items-center gap-1.5 text-xs font-extrabold uppercase text-[#FF8C42]">
            <FolderKanban className="w-4 h-4" />
            Active & Completed Project Workspaces
          </div>
          <h1 className="font-display text-3xl font-extrabold mt-1">
            Project Handover & Delivery Tracker
          </h1>
          <p className="text-xs sm:text-sm text-slate-300 mt-1">
            Every dual-signed agreement automatically assigns an Active Project here. Marking a
            project completed automatically updates the original IG Feed Post to{' '}
            <strong className="text-emerald-400">COMPLETED</strong>.
          </p>
        </div>
        <Link to="/" className="street-btn bg-white text-slate-950 px-4 py-2.5 text-xs shrink-0">
          Back to IG Feed
        </Link>
      </section>

      {error && (
        <div className="street-card bg-red-50 p-3.5 text-xs font-bold text-red-800">{error}</div>
      )}

      {loading ? (
        <div className="space-y-4">
          {[1, 2].map((n) => (
            <div key={n} className="street-card h-56 animate-pulse bg-slate-100" />
          ))}
        </div>
      ) : ordered.length === 0 ? (
        <div className="street-card p-8 text-center space-y-3">
          <p className="font-display font-bold text-lg">No active projects yet.</p>
          <p className="text-xs text-slate-600">
            Accept an offer in DM and sign the AI Legal Agreement with both parties to launch a
            project!
          </p>
        </div>
      ) : (
        <div className="space-y-5">
          {ordered.map((proj) => {
            const doneCount = (proj.checklist || []).filter((c) => c.done).length;
            const totalCount = (proj.checklist || []).length || 1;
            const isHighlighted = id && String(proj.id) === String(id);
            return (
              <article
                key={proj.id}
                className={`street-card p-5 space-y-4 ${
                  isHighlighted ? 'ring-4 ring-[#FF5500]/40' : ''
                }`}
              >
                <div className="flex flex-wrap items-start justify-between gap-3">
                  <div>
                    <div className="flex items-center gap-2 flex-wrap">
                      <span
                        className={`px-2.5 py-0.5 rounded-full border-2 border-slate-900 text-[11px] font-extrabold uppercase ${
                          proj.status === 'completed'
                            ? 'bg-emerald-300 text-slate-950'
                            : 'bg-violet-300 text-slate-950'
                        }`}
                      >
                        {proj.status === 'completed' ? 'PROJECT COMPLETED' : 'ACTIVE WORKSPACE'}
                      </span>
                      <span className="px-2.5 py-0.5 rounded-full bg-slate-100 border border-slate-300 text-[11px] font-bold">
                        Feed Post: {proj.post_status.toUpperCase()}
                      </span>
                    </div>
                    <h2 className="font-display text-xl font-extrabold text-slate-950 mt-2">
                      {proj.title}
                    </h2>
                    <div className="text-xs font-bold text-slate-600 mt-0.5">
                      Vendor: {proj.vendor_name} (@{proj.vendor_handle}) · Assigned Student:{' '}
                      {proj.student_name} (@{proj.student_handle})
                    </div>
                  </div>

                  <div className="flex items-center gap-3 text-xs font-extrabold">
                    <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg bg-emerald-50 border border-emerald-600 text-emerald-900">
                      <IndianRupee className="w-3.5 h-3.5" />
                      {proj.agreed_cost_inr.toLocaleString('en-IN')}
                    </span>
                    <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg bg-sky-50 border border-sky-600 text-sky-900">
                      <Clock className="w-3.5 h-3.5" />
                      {proj.timeline_text}
                    </span>
                  </div>
                </div>

                {/* Milestone Checklist */}
                <div className="p-3.5 rounded-2xl bg-[#FAF8F5] border-2 border-slate-900/15 space-y-2">
                  <div className="flex justify-between text-xs font-extrabold text-slate-700">
                    <span>Deliverable Milestones</span>
                    <span>
                      {doneCount}/{totalCount} Completed
                    </span>
                  </div>
                  <div className="w-full h-2 rounded-full bg-slate-200 overflow-hidden">
                    <div
                      className="h-full bg-[#FF5500] transition-all"
                      style={{ width: `${Math.round((doneCount / totalCount) * 100)}%` }}
                    />
                  </div>
                  <div className="space-y-1.5 pt-1">
                    {(proj.checklist || []).map((item) => (
                      <button
                        key={item.id}
                        type="button"
                        onClick={() => handleToggleMilestone(proj.id, item.id, item.done)}
                        className="w-full text-left flex items-center gap-2 text-xs py-1 px-1.5 rounded-lg hover:bg-white"
                      >
                        {item.done ? (
                          <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
                        ) : (
                          <Circle className="w-4 h-4 text-slate-400 shrink-0" />
                        )}
                        <span className={item.done ? 'line-through text-slate-500' : 'font-semibold'}>
                          {item.title}
                        </span>
                      </button>
                    ))}
                  </div>
                </div>

                {/* Links + Completion Form */}
                <div className="flex flex-wrap items-center justify-between gap-2 pt-1 border-t border-slate-200">
                  <div className="flex flex-wrap gap-2">
                    <Link
                      to={`/agreements/${proj.agreement_id}`}
                      className="street-btn bg-white text-slate-950 px-3 py-1.5 text-xs"
                    >
                      <FileSignature className="w-3.5 h-3.5 text-[#FF5500]" />
                      Signed Agreement
                    </Link>
                    {proj.thread_id && (
                      <Link
                        to={`/messages/${proj.thread_id}`}
                        className="street-btn bg-white text-slate-950 px-3 py-1.5 text-xs"
                      >
                        <MessageSquare className="w-3.5 h-3.5 text-sky-600" />
                        DM Chat
                      </Link>
                    )}
                    {proj.storefront_slug && (
                      <Link
                        to={`/shop/${proj.storefront_slug}`}
                        className="street-btn bg-amber-100 text-slate-950 px-3 py-1.5 text-xs"
                      >
                        <ExternalLink className="w-3.5 h-3.5" />
                        Live Storefront
                      </Link>
                    )}
                  </div>

                  {proj.status === 'completed' ? (
                    <div className="text-xs font-extrabold text-emerald-800">
                      ✓ {proj.completion_summary}
                    </div>
                  ) : (
                    <div className="flex flex-wrap items-center gap-2 w-full sm:w-auto pt-2 sm:pt-0">
                      <input
                        type="text"
                        value={summaryMap[proj.id] || ''}
                        onChange={(e) =>
                          setSummaryMap((m) => ({ ...m, [proj.id]: e.target.value }))
                        }
                        placeholder="Completion summary note..."
                        className="px-3 py-1.5 rounded-xl border-2 border-slate-900 text-xs flex-1 sm:w-52"
                      />
                      <button
                        type="button"
                        disabled={busyId === proj.id}
                        onClick={() => handleCompleteProject(proj)}
                        className="street-btn bg-emerald-500 hover:bg-emerald-600 text-white px-3.5 py-2 text-xs"
                      >
                        <Rocket className="w-3.5 h-3.5" />
                        {busyId === proj.id ? 'Completing...' : 'Mark Project Completed'}
                      </button>
                    </div>
                  )}
                </div>
              </article>
            );
          })}
        </div>
      )}
    </div>
  );
}
