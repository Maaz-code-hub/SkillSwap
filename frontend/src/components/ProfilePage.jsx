import React, { useEffect, useState } from 'react';
import { useParams, Link, useNavigate } from 'react-router-dom';
import {
  ShieldCheck,
  MapPin,
  Lock,
  Grid3X3,
  PlusSquare,
  ExternalLink,
  ArrowLeft,
} from 'lucide-react';
import { api } from '../api/client';
import SocialPostCard from './SocialPostCard';
import AdoptSystemModal from './AdoptSystemModal';
import QrPosterModal from './QrPosterModal';

export default function ProfilePage({ currentUser, onOpenAuth }) {
  const { handle } = useParams();
  const navigate = useNavigate();
  const [profile, setProfile] = useState(null);
  const [posts, setPosts] = useState([]);
  const [viewMode, setViewMode] = useState('grid'); // 'grid' | 'feed'
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [adoptTarget, setAdoptTarget] = useState(null);
  const [posterShop, setPosterShop] = useState(null);

  useEffect(() => {
    (async () => {
      try {
        setLoading(true);
        const [prof, userPosts] = await Promise.all([
          api.getProfile(handle, currentUser?.handle),
          api.listPosts({ authorHandle: handle, viewerHandle: currentUser?.handle }),
        ]);
        setProfile(prof);
        setPosts(userPosts);
        setError('');
      } catch (err) {
        setError(err.message || 'Profile not found');
      } finally {
        setLoading(false);
      }
    })();
  }, [handle, currentUser?.handle]);

  const handleLike = async (postId) => {
    const res = await api.likePost(postId);
    setPosts((prev) =>
      prev.map((p) => (p.id === postId ? { ...p, likes_count: res.likes_count } : p))
    );
  };

  const handleCommentAdded = (postId, comment) => {
    setPosts((prev) =>
      prev.map((p) =>
        p.id === postId ? { ...p, comments: [...(p.comments || []), comment] } : p
      )
    );
  };

  if (loading) {
    return (
      <div className="max-w-4xl mx-auto px-4 py-10">
        <div className="street-card h-64 animate-pulse bg-slate-100" />
      </div>
    );
  }

  if (error || !profile) {
    return (
      <div className="max-w-xl mx-auto px-4 py-10 text-center street-card p-8 mt-6 space-y-3">
        <p className="font-display font-bold text-lg">{error || 'Profile not found'}</p>
        <Link to="/" className="street-btn bg-[#FF5500] text-white px-4 py-2 text-xs">
          Back to Feed
        </Link>
      </div>
    );
  }

  const totalLikes = posts.reduce((s, p) => s + p.likes_count, 0);
  const totalAdoptions = posts.reduce((s, p) => s + p.adoptions_count, 0);

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 pt-5 pb-24 md:pb-12 space-y-6">
      <Link
        to="/"
        className="inline-flex items-center gap-1.5 text-xs font-extrabold text-slate-700 hover:text-slate-950"
      >
        <ArrowLeft className="w-4 h-4" />
        Back to Social Feed
      </Link>

      {/* IG Profile Header Card */}
      <section className="street-card p-6 flex flex-col sm:flex-row items-start sm:items-center gap-6">
        <div
          className={`w-24 h-24 rounded-full p-1 shrink-0 ${
            profile.role === 'vendor'
              ? 'bg-gradient-to-tr from-[#FF5500] to-amber-400'
              : 'bg-gradient-to-tr from-violet-600 to-sky-400'
          }`}
        >
          <div
            className="w-full h-full rounded-full border-4 border-white flex items-center justify-center text-white font-display font-extrabold text-2xl"
            style={{ backgroundColor: profile.avatar_color || '#FF5500' }}
          >
            {profile.squad_code || profile.display_name.slice(0, 2).toUpperCase()}
          </div>
        </div>

        <div className="flex-1 space-y-2.5">
          <div className="flex flex-wrap items-center gap-2">
            <h1 className="font-display text-2xl font-extrabold text-slate-950">
              {profile.display_name}
            </h1>
            {profile.verified && <ShieldCheck className="w-5 h-5 text-sky-600" />}
            <span
              className={`px-2.5 py-0.5 rounded-full text-[11px] font-extrabold border-2 border-slate-900 uppercase ${
                profile.role === 'vendor' ? 'bg-orange-200' : 'bg-sky-200'
              }`}
            >
              {profile.role}
            </span>
            <span className="text-xs font-bold text-slate-500">@{profile.handle}</span>
          </div>

          <p className="text-sm font-medium text-slate-700">{profile.bio}</p>

          <div className="flex flex-wrap items-center gap-4 text-xs font-bold text-slate-600">
            <span className="inline-flex items-center gap-1">
              <MapPin className="w-3.5 h-3.5 text-[#FF5500]" />
              {profile.neighborhood}
            </span>
            <span className="inline-flex items-center gap-1">
              <Lock className="w-3.5 h-3.5" />
              {profile.phone_raw ? `+${profile.phone_raw} (Owner View)` : profile.phone_masked}
            </span>
          </div>

          <div className="flex flex-wrap gap-6 pt-1 text-sm">
            <span>
              <strong>{posts.length}</strong> <span className="text-slate-600">posts</span>
            </span>
            <span>
              <strong>{totalLikes}</strong> <span className="text-slate-600">likes</span>
            </span>
            {profile.role === 'student' ? (
              <>
                <span>
                  <strong>{profile.stats?.businesses_digitized ?? 0}</strong>{' '}
                  <span className="text-slate-600">rescues</span>
                </span>
                <span>
                  <strong>{profile.stats?.experiential_credits ?? 0}</strong>{' '}
                  <span className="text-slate-600">credits</span>
                </span>
                <span>
                  <strong>{totalAdoptions}</strong>{' '}
                  <span className="text-slate-600">adoptions</span>
                </span>
              </>
            ) : (
              profile.stats?.initial_visibility_score != null && (
                <span>
                  <strong>
                    {profile.stats.initial_visibility_score} →{' '}
                    {profile.stats.current_visibility_score}/100
                  </strong>{' '}
                  <span className="text-slate-600">visibility score</span>
                </span>
              )
            )}
          </div>

          {(profile.badges || []).length > 0 && (
            <div className="flex flex-wrap gap-2 pt-1">
              {profile.badges.map((b, i) => (
                <Link
                  key={`${b.badge_id}-${i}`}
                  to={b.vendor_slug ? `/shop/${b.vendor_slug}` : '#'}
                  className="px-2.5 py-1 rounded-xl bg-amber-100 border-2 border-slate-900 text-[11px] font-extrabold text-slate-950 hover:bg-amber-200"
                >
                  🏅 {b.badge_id} · {b.vendor_name}
                  {b.initial_score != null && b.final_score != null && (
                    <span className="text-emerald-800 ml-1">
                      ({b.initial_score} → {b.final_score})
                    </span>
                  )}
                </Link>
              ))}
            </div>
          )}
        </div>

        {currentUser?.handle === profile.handle && (
          <Link to="/create" className="street-btn bg-[#FF5500] text-white px-4 py-2.5 text-xs">
            <PlusSquare className="w-4 h-4" />
            New Post
          </Link>
        )}
      </section>

      {/* Grid / Feed Switcher */}
      <div className="flex items-center justify-between border-b-2 border-slate-900 pb-2">
        <div className="flex gap-2">
          <button
            onClick={() => setViewMode('grid')}
            className={`px-3 py-1.5 rounded-xl text-xs font-extrabold border-2 border-slate-900 flex items-center gap-1.5 ${
              viewMode === 'grid' ? 'bg-slate-950 text-white' : 'bg-white text-slate-800'
            }`}
          >
            <Grid3X3 className="w-3.5 h-3.5" />
            IG Grid ({posts.length})
          </button>
          <button
            onClick={() => setViewMode('feed')}
            className={`px-3 py-1.5 rounded-xl text-xs font-extrabold border-2 border-slate-900 ${
              viewMode === 'feed' ? 'bg-slate-950 text-white' : 'bg-white text-slate-800'
            }`}
          >
            Full Cards + reqd.md
          </button>
        </div>
      </div>

      {posts.length === 0 ? (
        <div className="street-card p-8 text-center text-sm font-bold text-slate-600">
          No posts published yet.
        </div>
      ) : viewMode === 'grid' ? (
        <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
          {posts.map((p) => (
            <div
              key={p.id}
              onClick={() => setViewMode('feed')}
              className="street-card overflow-hidden cursor-pointer group hover:-translate-y-0.5 transition-transform"
            >
              <div className="aspect-[4/3] bg-[#FAF8F5] relative">
                <img
                  src={p.images?.[0] || '/uploads/demo/annapurna-mess-tiffin-1.svg'}
                  alt={p.title}
                  className="w-full h-full object-contain"
                />
                <span className="absolute bottom-2 right-2 px-2 py-0.5 rounded-full bg-slate-950/85 text-white text-[10px] font-bold">
                  {p.images?.length || 1} slides
                </span>
              </div>
              <div className="p-2.5 flex items-center justify-between gap-2 border-t border-slate-200">
                <div className="text-xs font-extrabold truncate">{p.title}</div>
                {p.demo_slug && (
                  <Link
                    to={`/shop/${p.demo_slug}`}
                    onClick={(e) => e.stopPropagation()}
                    className="text-[#FF5500] shrink-0"
                    title="Open Live Shop"
                  >
                    <ExternalLink className="w-3.5 h-3.5" />
                  </Link>
                )}
              </div>
            </div>
          ))}
        </div>
      ) : (
        <div className="space-y-6 max-w-2xl mx-auto">
          {posts.map((post) => (
            <SocialPostCard
              key={post.id}
              post={post}
              currentUser={currentUser}
              onLike={handleLike}
              onToggleSave={async (postId) => {
                if (!currentUser) {
                  onOpenAuth?.();
                  return;
                }
                const res = await api.toggleSavePost(postId, currentUser.handle);
                setPosts((prev) =>
                  prev.map((p) => (p.id === postId ? { ...p, is_saved: res.saved } : p))
                );
              }}
              onShowInterest={async (p) => {
                if (!currentUser) {
                  onOpenAuth?.();
                  return;
                }
                const res = await api.showInterest(p.id, currentUser.handle);
                navigate(`/messages/${res.thread_id}`);
              }}
              onCommentAdded={handleCommentAdded}
              onOpenAdopt={(p) => setAdoptTarget(p)}
              onOpenQrPoster={async (slug) => setPosterShop(await api.getStorefront(slug))}
              onOpenAuth={onOpenAuth}
            />
          ))}
        </div>
      )}

      {adoptTarget && (
        <AdoptSystemModal
          systemPost={adoptTarget}
          currentUser={currentUser}
          onClose={() => setAdoptTarget(null)}
        />
      )}

      {posterShop && (
        <QrPosterModal shop={posterShop} initialTab="poster" onClose={() => setPosterShop(null)} />
      )}
    </div>
  );
}
