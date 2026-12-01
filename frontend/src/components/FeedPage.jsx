import React, { useEffect, useMemo, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import {
  Store,
  Sparkles,
  PlusSquare,
  Zap,
  Filter,
  Users,
  CheckCircle2,
  UserPlus,
  Bookmark,
  FolderKanban,
  MessageSquare,
} from 'lucide-react';
import { api } from '../api/client';
import SocialPostCard from './SocialPostCard';
import AdoptSystemModal from './AdoptSystemModal';
import QrPosterModal from './QrPosterModal';

const CATEGORIES = [
  'All',
  'Food & Tiffin',
  'Stationery & Print',
  'Tailoring & Apparel',
  'Repair & EV',
  'Grocery & Kirana',
];

const FEED_TABS = [
  { key: 'all', label: 'All Posts', icon: Sparkles },
  { key: 'vendor_request', label: 'Vendor Requests [Case 1]', icon: Store },
  { key: 'student_system', label: 'Student Solutions [Case 2]', icon: Zap },
  { key: 'saved', label: 'Saved', icon: Bookmark },
  { key: 'my_projects', label: 'My Projects', icon: FolderKanban },
];

export default function FeedPage({ currentUser, onOpenAuth }) {
  const navigate = useNavigate();
  const [activeTab, setActiveTab] = useState('all');
  const [category, setCategory] = useState('All');
  const [posts, setPosts] = useState([]);
  const [profiles, setProfiles] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [adoptTarget, setAdoptTarget] = useState(null);
  const [posterShop, setPosterShop] = useState(null);
  const [toast, setToast] = useState('');

  const loadFeed = async () => {
    try {
      setLoading(true);
      const queryOpts = {
        category,
        viewerHandle: currentUser?.handle,
      };
      if (activeTab === 'vendor_request' || activeTab === 'student_system') {
        queryOpts.postType = activeTab;
      } else if (activeTab === 'saved') {
        queryOpts.savedOnly = true;
      } else if (activeTab === 'my_projects') {
        queryOpts.myProjectsOnly = true;
      }

      const [postData, profData] = await Promise.all([
        (activeTab === 'saved' || activeTab === 'my_projects') && !currentUser
          ? Promise.resolve([])
          : api.listPosts(queryOpts),
        api.listProfiles(),
      ]);
      setPosts(postData);
      setProfiles(profData);
      setError('');
    } catch (err) {
      setError(err.message || 'Failed to load feed');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadFeed();
  }, [activeTab, category, currentUser?.handle]);

  const storyProfiles = useMemo(() => profiles.slice(0, 12), [profiles]);

  const showToast = (msg) => {
    setToast(msg);
    setTimeout(() => setToast(''), 3200);
  };

  const handleLike = async (postId) => {
    try {
      const res = await api.likePost(postId);
      setPosts((prev) =>
        prev.map((p) => (p.id === postId ? { ...p, likes_count: res.likes_count } : p))
      );
    } catch {
      // ignore
    }
  };

  const handleToggleSave = async (postId) => {
    if (!currentUser) {
      onOpenAuth();
      return;
    }
    try {
      const res = await api.toggleSavePost(postId, currentUser.handle);
      setPosts((prev) =>
        prev.map((p) => (p.id === postId ? { ...p, is_saved: res.saved } : p))
      );
      showToast(res.saved ? 'Post saved to your bookmarks!' : 'Removed from Saved posts.');
      if (activeTab === 'saved' && !res.saved) {
        setPosts((prev) => prev.filter((p) => p.id !== postId));
      }
    } catch (err) {
      setError(err.message);
    }
  };

  const handleShowInterest = async (post) => {
    if (!currentUser) {
      onOpenAuth();
      return;
    }
    if (currentUser.handle === post.author_handle) {
      navigate('/messages');
      return;
    }
    try {
      const res = await api.showInterest(post.id, currentUser.handle);
      navigate(`/messages/${res.thread_id}`);
    } catch (err) {
      setError(err.message || 'Could not start DM thread');
    }
  };

  const handleCommentAdded = (postId, comment) => {
    setPosts((prev) =>
      prev.map((p) =>
        p.id === postId ? { ...p, comments: [...(p.comments || []), comment] } : p
      )
    );
  };

  const openQrPoster = async (slug) => {
    try {
      const shop = await api.getStorefront(slug);
      setPosterShop(shop);
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <div className="max-w-5xl mx-auto px-4 sm:px-6 pt-5 pb-24 md:pb-12 grid lg:grid-cols-12 gap-6 items-start">
      <div className="lg:col-span-8 space-y-5">
        {/* Stories Strip */}
        <section className="street-card p-3.5 overflow-x-auto">
          <div className="flex items-center gap-4 min-w-max">
            <button
              type="button"
              onClick={onOpenAuth}
              className="flex flex-col items-center gap-1 group"
            >
              <div className="w-14 h-14 rounded-full border-2 border-dashed border-slate-900 bg-sky-50 flex items-center justify-center group-hover:bg-sky-600 group-hover:text-white transition">
                <UserPlus className="w-6 h-6 text-sky-700 group-hover:text-white" />
              </div>
              <span className="text-[11px] font-extrabold text-slate-800">
                {currentUser ? 'Switch' : 'OTP Login'}
              </span>
            </button>

            <Link to="/create" className="flex flex-col items-center gap-1 group">
              <div className="w-14 h-14 rounded-full border-2 border-dashed border-slate-900 bg-orange-50 flex items-center justify-center group-hover:bg-[#FF5500] group-hover:text-white transition">
                <PlusSquare className="w-6 h-6 text-[#FF5500] group-hover:text-white" />
              </div>
              <span className="text-[11px] font-extrabold text-slate-800">New Post</span>
            </Link>

            {storyProfiles.map((prof) => (
              <Link
                key={prof.handle}
                to={`/profile/${prof.handle}`}
                className="flex flex-col items-center gap-1 w-16 group"
              >
                <div
                  className={`w-14 h-14 rounded-full p-[2.5px] ${
                    prof.role === 'vendor'
                      ? 'bg-gradient-to-tr from-[#FF5500] to-amber-400'
                      : 'bg-gradient-to-tr from-violet-600 to-sky-400'
                  }`}
                >
                  <div
                    className="w-full h-full rounded-full border-2 border-white flex items-center justify-center text-white font-display font-extrabold text-sm group-hover:scale-95 transition-transform"
                    style={{ backgroundColor: prof.avatar_color || '#FF5500' }}
                  >
                    {prof.squad_code || prof.display_name.slice(0, 2).toUpperCase()}
                  </div>
                </div>
                <span className="text-[11px] font-bold text-slate-700 truncate w-full text-center">
                  @{prof.handle.slice(0, 9)}
                </span>
              </Link>
            ))}
          </div>
        </section>

        {/* IG Feed Filter Tabs */}
        <section className="space-y-3">
          <div className="flex items-center gap-2 overflow-x-auto pb-1">
            {FEED_TABS.map(({ key, label, icon: Icon }) => (
              <button
                key={key}
                type="button"
                onClick={() => setActiveTab(key)}
                className={`px-3.5 py-2 rounded-xl border-2 border-slate-900 text-xs font-extrabold flex items-center gap-1.5 shrink-0 transition ${
                  activeTab === key
                    ? 'bg-slate-950 text-white shadow-street-sm'
                    : 'bg-white text-slate-800 hover:bg-slate-100'
                }`}
              >
                <Icon className="w-3.5 h-3.5 text-[#FF5500]" />
                {label}
              </button>
            ))}
          </div>

          <div className="flex items-center gap-1.5 overflow-x-auto pb-1">
            <Filter className="w-3.5 h-3.5 text-slate-500 shrink-0 mr-1" />
            {CATEGORIES.map((cat) => (
              <button
                key={cat}
                type="button"
                onClick={() => setCategory(cat)}
                className={`px-3 py-1 rounded-full text-xs font-extrabold border-2 border-slate-900 shrink-0 transition ${
                  category === cat
                    ? 'bg-[#FF5500] text-white'
                    : 'bg-white text-slate-800 hover:bg-slate-100'
                }`}
              >
                {cat}
              </button>
            ))}
          </div>
        </section>

        {toast && (
          <div className="street-card bg-emerald-100 p-3.5 text-xs font-extrabold text-emerald-950 flex items-center gap-2">
            <CheckCircle2 className="w-4 h-4 text-emerald-700 shrink-0" />
            <span>{toast}</span>
          </div>
        )}

        {error && (
          <div className="street-card bg-red-50 p-3.5 text-xs font-bold text-red-800">{error}</div>
        )}

        {/* Posts */}
        {loading ? (
          <div className="space-y-4">
            {[1, 2].map((n) => (
              <div key={n} className="street-card h-96 animate-pulse bg-slate-100" />
            ))}
          </div>
        ) : posts.length === 0 ? (
          <div className="street-card p-8 text-center space-y-3">
            <p className="font-display font-bold text-lg">
              {(activeTab === 'saved' || activeTab === 'my_projects') && !currentUser
                ? 'Login with Mobile + Demo OTP (1234) to view your saved posts & projects.'
                : 'No posts match this filter yet.'}
            </p>
            <div className="flex justify-center gap-2">
              {!currentUser && (
                <button
                  onClick={onOpenAuth}
                  className="street-btn bg-[#FF5500] text-white px-4 py-2 text-xs"
                >
                  Login / Sign Up
                </button>
              )}
              <Link to="/projects" className="street-btn bg-slate-950 text-white px-4 py-2 text-xs">
                Open All Projects
              </Link>
            </div>
          </div>
        ) : (
          <div className="space-y-6">
            {posts.map((post) => (
              <SocialPostCard
                key={post.id}
                post={post}
                currentUser={currentUser}
                onLike={handleLike}
                onToggleSave={handleToggleSave}
                onShowInterest={handleShowInterest}
                onCommentAdded={handleCommentAdded}
                onOpenAdopt={(p) => setAdoptTarget(p)}
                onOpenQrPoster={openQrPoster}
                onOpenAuth={onOpenAuth}
              />
            ))}
          </div>
        )}
      </div>

      {/* Right Sidebar */}
      <aside className="hidden lg:block lg:col-span-4 space-y-4 sticky top-20">
        {currentUser ? (
          <div className="street-card p-4 space-y-3">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2.5">
                <div
                  className="w-11 h-11 rounded-full border-2 border-slate-900 text-white font-display font-extrabold text-sm flex items-center justify-center"
                  style={{ backgroundColor: currentUser.avatar_color || '#FF5500' }}
                >
                  {currentUser.squad_code || currentUser.display_name.slice(0, 2).toUpperCase()}
                </div>
                <div>
                  <div className="font-display font-extrabold text-sm text-slate-950">
                    {currentUser.display_name}
                  </div>
                  <div className="text-xs font-bold text-slate-500">
                    @{currentUser.handle} ·{' '}
                    <span className="uppercase text-[#FF5500]">{currentUser.role}</span>
                  </div>
                </div>
              </div>
              <button
                onClick={onOpenAuth}
                className="text-xs font-extrabold text-sky-700 hover:underline"
              >
                Switch
              </button>
            </div>

            <div className="grid grid-cols-2 gap-2 pt-1">
              <Link
                to={`/profile/${currentUser.handle}`}
                className="street-btn bg-white hover:bg-slate-100 text-slate-950 py-2 text-xs"
              >
                <Users className="w-3.5 h-3.5" />
                Profile
              </Link>
              <Link
                to="/messages"
                className="street-btn bg-slate-950 hover:bg-slate-800 text-white py-2 text-xs"
              >
                <MessageSquare className="w-3.5 h-3.5 text-[#FF8C42]" />
                Messages
              </Link>
            </div>
          </div>
        ) : (
          <div className="street-card p-5 space-y-3 bg-sky-50">
            <div className="font-display font-extrabold text-base text-slate-950">
              Mobile + Demo OTP (1234) Login
            </div>
            <p className="text-xs text-slate-700 leading-relaxed">
              Sign in as a Student or Vendor to bookmark posts, start 1-on-1 DM negotiations, sign
              AI legal agreements, and deliver live projects.
            </p>
            <button
              onClick={onOpenAuth}
              className="street-btn w-full bg-[#FF5500] hover:bg-[#e64d00] text-white py-2.5 text-xs"
            >
              <UserPlus className="w-4 h-4" />
              Login / Sign Up (OTP 1234)
            </button>
          </div>
        )}

        <div className="street-card bg-slate-950 text-white p-5 space-y-3">
          <div className="text-xs font-extrabold uppercase tracking-wider text-[#FF8C42]">
            2-Sided Closed-Loop Workflow
          </div>
          <ol className="space-y-1.5 text-xs text-slate-300 leading-relaxed list-decimal list-inside">
            <li>Save posts & click <strong className="text-white">Show Interest / DM</strong></li>
            <li>Negotiate ₹ cost, timeline & modifications in 1-on-1 DM</li>
            <li>Accept terms → <strong className="text-white">AI drafts Legal Agreement</strong></li>
            <li>Both parties draw <strong className="text-white">Digital Signatures</strong></li>
            <li>Student delivers in Project Workspace → Post marked <strong className="text-emerald-400">Completed</strong></li>
          </ol>
          <Link
            to="/projects"
            className="street-btn w-full bg-white text-slate-950 py-2.5 text-xs hover:bg-slate-100"
          >
            <FolderKanban className="w-4 h-4 text-[#FF5500]" />
            Open Project Workspaces
          </Link>
        </div>
      </aside>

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
