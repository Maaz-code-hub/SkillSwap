import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  Trophy,
  Award,
  MousePointerClick,
  Store,
  GraduationCap,
  ExternalLink,
  ShieldCheck,
} from 'lucide-react';
import { api } from '../api/client';

export default function SquadLeaderboard() {
  const [squads, setSquads] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    (async () => {
      try {
        setLoading(true);
        const data = await api.listSquads();
        setSquads(data);
      } catch (err) {
        setError(err.message || 'Failed to load squad leaderboard');
      } finally {
        setLoading(false);
      }
    })();
  }, []);

  const totalBusinesses = squads.reduce((s, q) => s + q.businesses_digitized, 0);
  const totalClicks = squads.reduce((s, q) => s + q.live_customer_clicks, 0);
  const totalCredits = squads.reduce((s, q) => s + q.experiential_credits, 0);

  return (
    <div className="max-w-6xl mx-auto px-4 sm:px-6 pt-6 pb-24 md:pb-12 space-y-6">
      <section className="street-card bg-slate-950 text-white p-6 sm:p-8 flex flex-col md:flex-row md:items-center justify-between gap-6">
        <div className="space-y-2 max-w-xl">
          <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-emerald-400 text-slate-950 text-xs font-extrabold uppercase">
            <ShieldCheck className="w-4 h-4" />
            Verified Campus Impact Ledger
          </div>
          <h1 className="font-display text-3xl font-extrabold">
            Student Rescue Squad Portfolio & Leaderboard
          </h1>
          <p className="text-sm text-slate-300">
            Every launched 48-hour shop rescue mints a Verified Campus Impact Badge, tracks live
            customer QR/WhatsApp engagement, and awards experiential college credits at KLS GIT.
          </p>
        </div>

        <div className="grid grid-cols-3 gap-3 shrink-0">
          <div className="bg-slate-900 border-2 border-slate-700 rounded-xl p-3 text-center">
            <Store className="w-5 h-5 text-[#FF8C42] mx-auto" />
            <div className="font-display text-2xl font-extrabold mt-1">{totalBusinesses}</div>
            <div className="text-[11px] font-bold text-slate-400">Digitizations</div>
          </div>
          <div className="bg-slate-900 border-2 border-slate-700 rounded-xl p-3 text-center">
            <MousePointerClick className="w-5 h-5 text-sky-400 mx-auto" />
            <div className="font-display text-2xl font-extrabold mt-1">{totalClicks}</div>
            <div className="text-[11px] font-bold text-slate-400">Customer Clicks</div>
          </div>
          <div className="bg-slate-900 border-2 border-slate-700 rounded-xl p-3 text-center">
            <GraduationCap className="w-5 h-5 text-emerald-400 mx-auto" />
            <div className="font-display text-2xl font-extrabold mt-1">{totalCredits}</div>
            <div className="text-[11px] font-bold text-slate-400">AICTE/GIT Credits</div>
          </div>
        </div>
      </section>

      {error && (
        <div className="street-card bg-red-50 p-4 text-sm font-bold text-red-800">{error}</div>
      )}

      {loading ? (
        <div className="grid md:grid-cols-3 gap-5">
          {[1, 2, 3].map((i) => (
            <div key={i} className="street-card h-80 animate-pulse bg-slate-100" />
          ))}
        </div>
      ) : (
        <div className="grid md:grid-cols-3 gap-5">
          {squads.map((student, idx) => (
            <article key={student.code} className="street-card p-5 flex flex-col justify-between gap-4">
              <div className="space-y-4">
                <div className="flex items-start justify-between gap-3">
                  <div className="flex items-center gap-3">
                    <div
                      className="w-12 h-12 rounded-2xl border-2 border-slate-900 shadow-street-sm flex items-center justify-center font-display font-extrabold text-white text-lg"
                      style={{ backgroundColor: student.avatar_color || '#FF5500' }}
                    >
                      {student.code}
                    </div>
                    <div>
                      <h2 className="font-display text-lg font-extrabold text-slate-950">
                        {student.name}
                      </h2>
                      <p className="text-xs font-bold text-slate-600">{student.role}</p>
                      <p className="text-[11px] font-semibold text-slate-500">
                        {student.department}
                      </p>
                    </div>
                  </div>
                  <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full bg-amber-200 border-2 border-slate-900 text-xs font-extrabold">
                    <Trophy className="w-3.5 h-3.5 text-amber-800" />#{idx + 1}
                  </span>
                </div>

                {/* Metrics */}
                <div className="grid grid-cols-3 gap-2 text-center">
                  <div className="p-2.5 rounded-xl bg-[#FAF8F5] border border-slate-300">
                    <div className="font-display text-xl font-extrabold text-slate-950">
                      {student.businesses_digitized}
                    </div>
                    <div className="text-[10px] font-bold text-slate-600 uppercase">Shops</div>
                  </div>
                  <div className="p-2.5 rounded-xl bg-[#FAF8F5] border border-slate-300">
                    <div className="font-display text-xl font-extrabold text-sky-700">
                      {student.live_customer_clicks}
                    </div>
                    <div className="text-[10px] font-bold text-slate-600 uppercase">Clicks</div>
                  </div>
                  <div className="p-2.5 rounded-xl bg-emerald-50 border border-emerald-500">
                    <div className="font-display text-xl font-extrabold text-emerald-800">
                      {student.experiential_credits}
                    </div>
                    <div className="text-[10px] font-bold text-emerald-800 uppercase">Credits</div>
                  </div>
                </div>

                {/* Skills */}
                <div className="flex flex-wrap gap-1.5">
                  {(student.skills || []).map((skill) => (
                    <span
                      key={skill}
                      className="px-2 py-0.5 rounded-md bg-slate-100 border border-slate-300 text-[11px] font-bold text-slate-700"
                    >
                      {skill}
                    </span>
                  ))}
                </div>

                {/* Verified Campus Impact Badges */}
                <div className="space-y-2">
                  <h3 className="text-xs font-extrabold uppercase tracking-wide text-slate-700 flex items-center gap-1">
                    <Award className="w-3.5 h-3.5 text-[#FF5500]" />
                    Verified Campus Impact Badges
                  </h3>
                  <div className="space-y-2">
                    {(student.badges || []).map((b, i) => (
                      <div
                        key={`${b.badge_id}-${i}`}
                        className="p-2.5 rounded-xl bg-amber-50 border-2 border-slate-900 flex items-center justify-between gap-2"
                      >
                        <div>
                          <div className="text-[10px] font-mono font-extrabold text-[#FF5500]">
                            {b.badge_id} · {b.awarded_at}
                          </div>
                          <div className="text-xs font-extrabold text-slate-950">{b.vendor_name}</div>
                          <div className="text-[11px] font-medium text-slate-600">{b.title}</div>
                          {b.initial_score != null && b.final_score != null && (
                            <div className="text-[11px] font-extrabold text-emerald-700 mt-0.5">
                              Visibility: {b.initial_score} → {b.final_score} (+
                              {b.final_score - b.initial_score} pts)
                            </div>
                          )}
                        </div>
                        {b.vendor_slug && (
                          <Link
                            to={`/shop/${b.vendor_slug}`}
                            className="p-1.5 rounded-lg bg-white border border-slate-900 hover:bg-slate-100"
                            title="Inspect Live Storefront"
                          >
                            <ExternalLink className="w-3.5 h-3.5 text-slate-950" />
                          </Link>
                        )}
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            </article>
          ))}
        </div>
      )}
    </div>
  );
}
