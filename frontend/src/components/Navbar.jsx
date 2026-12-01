import React from 'react';
import { NavLink, Link } from 'react-router-dom';
import {
  Flame,
  MessageSquare,
  FolderKanban,
  Trophy,
  Store,
  PlusSquare,
  UserCircle2,
  LogIn,
} from 'lucide-react';

export default function Navbar({ aiMode, currentUser, onOpenAuth }) {
  const navItems = [
    { to: '/', label: 'Feed', icon: Flame },
    { to: '/messages', label: 'DMs', icon: MessageSquare },
    { to: '/projects', label: 'Projects', icon: FolderKanban },
    { to: '/squads', label: 'Impact', icon: Trophy },
  ];

  return (
    <header className="no-print sticky top-0 z-40 bg-[#FAF8F5]/95 backdrop-blur border-b-2 border-slate-900">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between gap-2">
        <Link to="/" className="flex items-center gap-2.5 group shrink-0">
          <div className="w-10 h-10 rounded-xl bg-[#FF5500] border-2 border-slate-900 shadow-street-sm flex items-center justify-center text-white group-hover:rotate-3 transition-transform">
            <Store className="w-5 h-5" />
          </div>
          <div>
            <div className="font-display font-bold text-lg leading-none tracking-tight text-slate-950">
              SkillSwap <span className="text-[#FF5500]">Street</span>
            </div>
            <div className="text-[11px] font-semibold text-slate-600 mt-0.5 hidden sm:block">
              Udyambag · KLS GIT Neighborhood Rescue
            </div>
          </div>
        </Link>

        <nav className="hidden md:flex items-center gap-1.5">
          {navItems.map(({ to, label, icon: Icon }) => (
            <NavLink
              key={to}
              to={to}
              end={to === '/'}
              className={({ isActive }) =>
                `px-3 py-2 rounded-xl text-xs lg:text-sm font-bold border-2 transition-all flex items-center gap-1.5 ${
                  isActive
                    ? 'bg-slate-950 text-white border-slate-950 shadow-street-sm'
                    : 'bg-white text-slate-800 border-transparent hover:border-slate-900'
                }`
              }
            >
              <Icon className="w-4 h-4" />
              {label}
            </NavLink>
          ))}
        </nav>

        <div className="flex items-center gap-2">
          <span
            className={`hidden xl:inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-[11px] font-bold border-2 border-slate-900 ${
              aiMode === 'groq_live' ? 'bg-emerald-300' : 'bg-amber-200'
            }`}
          >
            <span className="w-1.5 h-1.5 rounded-full bg-slate-950 animate-pulse" />
            {aiMode === 'groq_live' ? 'Groq AI Live' : 'AI Demo Ready'}
          </span>

          <Link
            to="/create"
            className="street-btn bg-[#FF5500] hover:bg-[#e64d00] text-white px-3 py-2 text-xs"
          >
            <PlusSquare className="w-4 h-4" />
            <span className="hidden sm:inline">Post</span>
          </Link>

          <button
            type="button"
            onClick={onOpenAuth}
            className="street-btn bg-white hover:bg-slate-100 text-slate-950 px-2.5 py-1.5 text-xs"
          >
            {currentUser ? (
              <>
                <UserCircle2 className="w-4 h-4 text-[#FF5500]" />
                <span className="max-w-[96px] truncate">@{currentUser.handle}</span>
              </>
            ) : (
              <>
                <LogIn className="w-4 h-4 text-[#FF5500]" />
                <span>OTP Login</span>
              </>
            )}
          </button>
        </div>
      </div>

      {/* Mobile bottom IG-style nav bar */}
      <div className="md:hidden fixed bottom-0 left-0 right-0 z-50 bg-white border-t-2 border-slate-900 px-1 py-1.5 flex justify-around">
        {navItems.map(({ to, label, icon: Icon }) => (
          <NavLink
            key={to}
            to={to}
            end={to === '/'}
            className={({ isActive }) =>
              `flex flex-col items-center gap-0.5 px-2 py-1 rounded-lg text-[10px] font-bold ${
                isActive ? 'text-[#FF5500] bg-orange-50' : 'text-slate-600'
              }`
            }
          >
            <Icon className="w-4 h-4" />
            <span>{label}</span>
          </NavLink>
        ))}
        <NavLink
          to="/create"
          className={({ isActive }) =>
            `flex flex-col items-center gap-0.5 px-2 py-1 rounded-lg text-[10px] font-bold ${
              isActive ? 'text-[#FF5500] bg-orange-50' : 'text-slate-600'
            }`
          }
        >
          <PlusSquare className="w-4 h-4" />
          <span>Post</span>
        </NavLink>
      </div>
    </header>
  );
}
