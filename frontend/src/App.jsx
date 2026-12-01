import React, { useEffect, useState } from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import Navbar from './components/Navbar';
import FeedPage from './components/FeedPage';
import SprintBoard from './components/SprintBoard';
import AuditPage from './components/AuditPage';
import StorefrontPage from './components/StorefrontPage';
import SquadLeaderboard from './components/SquadLeaderboard';
import CreatePostPage from './components/CreatePostPage';
import ProfilePage from './components/ProfilePage';
import MessagesPage from './components/MessagesPage';
import AgreementPage from './components/AgreementPage';
import ProjectsPage from './components/ProjectsPage';
import AuthModal from './components/AuthModal';
import { api } from './api/client';

export default function App() {
  const [aiMode, setAiMode] = useState('smart_fallback');
  const [currentUser, setCurrentUser] = useState(() => {
    try {
      const saved = localStorage.getItem('skillswap_session');
      return saved ? JSON.parse(saved)?.user || null : null;
    } catch {
      return null;
    }
  });
  const [authOpen, setAuthOpen] = useState(false);

  useEffect(() => {
    api
      .health()
      .then((h) => {
        if (h?.ai_mode) setAiMode(h.ai_mode);
      })
      .catch(() => {});

    // Validate persisted session token with backend /api/auth/me
    const raw = localStorage.getItem('skillswap_session');
    if (raw) {
      api
        .getMe()
        .then((user) => {
          setCurrentUser(user);
        })
        .catch(() => {
          setCurrentUser(null);
          localStorage.removeItem('skillswap_session');
        });
    }
  }, []);

  const handleAuthSession = (session) => {
    if (session?.token && session?.user) {
      localStorage.setItem('skillswap_session', JSON.stringify(session));
      setCurrentUser(session.user);
    } else {
      localStorage.removeItem('skillswap_session');
      setCurrentUser(null);
    }
  };

  return (
    <BrowserRouter>
      <div className="min-h-screen flex flex-col bg-[#FAF8F5]">
        <Navbar
          aiMode={aiMode}
          currentUser={currentUser}
          onOpenAuth={() => setAuthOpen(true)}
        />
        <main className="flex-1">
          <Routes>
            <Route
              path="/"
              element={
                <FeedPage
                  currentUser={currentUser}
                  onOpenAuth={() => setAuthOpen(true)}
                />
              }
            />
            <Route
              path="/messages"
              element={
                <MessagesPage
                  currentUser={currentUser}
                  onOpenAuth={() => setAuthOpen(true)}
                />
              }
            />
            <Route
              path="/messages/:threadId"
              element={
                <MessagesPage
                  currentUser={currentUser}
                  onOpenAuth={() => setAuthOpen(true)}
                />
              }
            />
            <Route
              path="/agreements/:id"
              element={
                <AgreementPage
                  currentUser={currentUser}
                  onOpenAuth={() => setAuthOpen(true)}
                />
              }
            />
            <Route
              path="/projects"
              element={<ProjectsPage currentUser={currentUser} />}
            />
            <Route
              path="/projects/:id"
              element={<ProjectsPage currentUser={currentUser} />}
            />
            <Route
              path="/sprints"
              element={<SprintBoard currentUser={currentUser} />}
            />
            <Route
              path="/audit"
              element={
                <AuditPage
                  currentUser={currentUser}
                  onOpenAuth={() => setAuthOpen(true)}
                />
              }
            />
            <Route
              path="/create"
              element={
                <CreatePostPage
                  currentUser={currentUser}
                  onOpenAuth={() => setAuthOpen(true)}
                />
              }
            />
            <Route
              path="/profile/:handle"
              element={
                <ProfilePage
                  currentUser={currentUser}
                  onOpenAuth={() => setAuthOpen(true)}
                />
              }
            />
            <Route path="/shop/:slug" element={<StorefrontPage />} />
            <Route path="/squads" element={<SquadLeaderboard />} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </main>
        {authOpen && (
          <AuthModal
            currentUser={currentUser}
            onAuthSession={handleAuthSession}
            onClose={() => setAuthOpen(false)}
          />
        )}
      </div>
    </BrowserRouter>
  );
}
