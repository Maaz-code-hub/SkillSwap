import React, { useEffect, useState } from 'react';
import {
  X,
  Store,
  GraduationCap,
  ShieldCheck,
  ArrowRight,
  Smartphone,
  LogOut,
  CheckCircle2,
  KeyRound,
} from 'lucide-react';
import { api } from '../api/client';

export default function AuthModal({ currentUser, onAuthSession, onClose }) {
  const [profiles, setProfiles] = useState([]);
  const [tab, setTab] = useState('otp'); // 'otp' | 'quick'
  const [role, setRole] = useState('student');
  const [phone, setPhone] = useState('9845000001');
  const [otpSentMsg, setOtpSentMsg] = useState('');
  const [otp, setOtp] = useState('');
  const [displayName, setDisplayName] = useState('');
  const [neighborhood, setNeighborhood] = useState('KLS GIT, Udyambag, Belagavi');
  const [bio, setBio] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    api.listProfiles().then(setProfiles).catch(() => {});
  }, []);

  const handleSendOtp = async () => {
    setError('');
    try {
      setBusy(true);
      const res = await api.sendOtp(phone);
      setOtpSentMsg(res.message);
    } catch (err) {
      setError(err.message || 'Enter a valid 10-digit mobile number.');
    } finally {
      setBusy(false);
    }
  };

  const handleVerifyOtp = async (e) => {
    e.preventDefault();
    setError('');
    try {
      setBusy(true);
      const session = await api.verifyOtp({
        phone,
        otp: otp.trim(),
        role,
        display_name: displayName.trim() || null,
        neighborhood,
        bio,
      });
      onAuthSession(session);
      onClose();
    } catch (err) {
      setError(err.message || 'Verification failed');
    } finally {
      setBusy(false);
    }
  };

  const handleQuickDemoLogin = async (prof) => {
    try {
      setBusy(true);
      setError('');
      const session = await api.verifyOtp({
        phone: prof.phone_masked?.slice(-3) ? `9845000${prof.phone_masked.slice(-3)}` : '9845000001',
        otp: '1234',
        role: prof.role,
        handle: prof.handle,
        display_name: prof.display_name,
      });
      onAuthSession(session);
      onClose();
    } catch (err) {
      setError(err.message || 'Quick switch failed');
    } finally {
      setBusy(false);
    }
  };

  const students = profiles.filter((p) => p.role === 'student');
  const vendors = profiles.filter((p) => p.role === 'vendor');

  return (
    <div className="fixed inset-0 z-50 bg-slate-950/75 backdrop-blur-sm flex items-center justify-center p-4 overflow-y-auto">
      <div className="street-card max-w-lg w-full overflow-hidden my-auto">
        <div className="flex items-center justify-between px-5 py-3.5 bg-slate-950 text-white">
          <div className="font-display font-bold flex items-center gap-2">
            <ShieldCheck className="w-5 h-5 text-[#FF5500]" />
            <span>SkillSwap Street · Mobile OTP Login</span>
          </div>
          <div className="flex items-center gap-2">
            {currentUser && (
              <button
                type="button"
                onClick={async () => {
                  await api.logout().catch(() => {});
                  onAuthSession(null);
                  onClose();
                }}
                className="px-2.5 py-1 rounded-lg bg-slate-800 hover:bg-slate-700 text-xs font-bold flex items-center gap-1 text-slate-200"
              >
                <LogOut className="w-3.5 h-3.5" />
                Logout
              </button>
            )}
            <button onClick={onClose} className="p-1 text-slate-300 hover:text-white">
              <X className="w-5 h-5" />
            </button>
          </div>
        </div>

        <div className="flex border-b-2 border-slate-900 bg-slate-100">
          <button
            onClick={() => setTab('otp')}
            className={`flex-1 py-2.5 text-xs sm:text-sm font-extrabold flex items-center justify-center gap-1.5 ${
              tab === 'otp' ? 'bg-white text-slate-950 border-r-2 border-slate-900' : 'text-slate-600'
            }`}
          >
            <Smartphone className="w-4 h-4 text-[#FF5500]" />
            Mobile + OTP (1234)
          </button>
          <button
            onClick={() => setTab('quick')}
            className={`flex-1 py-2.5 text-xs sm:text-sm font-extrabold ${
              tab === 'quick' ? 'bg-white text-slate-950 border-l-2 border-slate-900' : 'text-slate-600'
            }`}
          >
            Quick Demo Accounts ({profiles.length})
          </button>
        </div>

        <div className="p-5 space-y-4 max-h-[75vh] overflow-y-auto">
          {tab === 'otp' ? (
            <form onSubmit={handleVerifyOtp} className="space-y-3.5">
              <div className="p-3 rounded-xl bg-amber-100 border-2 border-slate-900 flex items-center justify-between gap-2 text-xs font-bold text-slate-950">
                <span>
                  Demo OTP is <strong className="font-mono text-sm">1234</strong> (enter existing
                  mobile or register new!)
                </span>
                <button
                  type="button"
                  onClick={() => {
                    setOtp('1234');
                    if (!otpSentMsg) setOtpSentMsg('Demo OTP 1234 filled!');
                  }}
                  className="px-2.5 py-1 rounded-lg bg-slate-950 text-white text-[11px] font-extrabold shrink-0"
                >
                  Fill 1234
                </button>
              </div>

              <div className="grid grid-cols-2 gap-2">
                <button
                  type="button"
                  onClick={() => setRole('student')}
                  className={`p-2.5 rounded-xl border-2 text-xs font-extrabold flex items-center justify-center gap-1.5 ${
                    role === 'student'
                      ? 'border-slate-950 bg-sky-100 text-slate-950 shadow-street-sm'
                      : 'border-slate-300 bg-white text-slate-600'
                  }`}
                >
                  <GraduationCap className="w-4 h-4 text-sky-700" />
                  Student Builder
                </button>
                <button
                  type="button"
                  onClick={() => setRole('vendor')}
                  className={`p-2.5 rounded-xl border-2 text-xs font-extrabold flex items-center justify-center gap-1.5 ${
                    role === 'vendor'
                      ? 'border-slate-950 bg-orange-100 text-slate-950 shadow-street-sm'
                      : 'border-slate-300 bg-white text-slate-600'
                  }`}
                >
                  <Store className="w-4 h-4 text-[#FF5500]" />
                  Local Vendor
                </button>
              </div>

              <div>
                <label className="block text-xs font-extrabold uppercase text-slate-700 mb-1">
                  10-Digit Mobile Number
                </label>
                <div className="flex gap-2">
                  <input
                    type="text"
                    value={phone}
                    onChange={(e) => setPhone(e.target.value)}
                    placeholder="9845000001"
                    className="flex-1 px-3 py-2.5 rounded-xl border-2 border-slate-900 text-sm font-mono font-bold"
                  />
                  <button
                    type="button"
                    onClick={handleSendOtp}
                    disabled={busy}
                    className="street-btn bg-slate-950 text-white px-3.5 py-2 text-xs"
                  >
                    Send OTP
                  </button>
                </div>
                {otpSentMsg && (
                  <p className="text-[11px] font-bold text-emerald-700 flex items-center gap-1 mt-1">
                    <CheckCircle2 className="w-3.5 h-3.5" /> {otpSentMsg}
                  </p>
                )}
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs font-extrabold uppercase text-slate-700 mb-1">
                    Demo OTP
                  </label>
                  <div className="relative">
                    <KeyRound className="w-4 h-4 text-slate-500 absolute left-3 top-1/2 -translate-y-1/2" />
                    <input
                      type="text"
                      value={otp}
                      onChange={(e) => setOtp(e.target.value)}
                      placeholder="1234"
                      className="w-full pl-9 pr-3 py-2.5 rounded-xl border-2 border-slate-900 text-sm font-mono font-extrabold"
                    />
                  </div>
                </div>
                <div>
                  <label className="block text-xs font-extrabold uppercase text-slate-700 mb-1">
                    {role === 'vendor' ? 'Shop Name (New)' : 'Your Name (New)'}
                  </label>
                  <input
                    type="text"
                    value={displayName}
                    onChange={(e) => setDisplayName(e.target.value)}
                    placeholder="Optional if existing"
                    className="w-full px-3 py-2.5 rounded-xl border-2 border-slate-900 text-sm font-semibold"
                  />
                </div>
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs font-extrabold uppercase text-slate-700 mb-1">
                    Location / Landmark
                  </label>
                  <input
                    type="text"
                    value={neighborhood}
                    onChange={(e) => setNeighborhood(e.target.value)}
                    className="w-full px-3 py-2 rounded-xl border-2 border-slate-900 text-xs"
                  />
                </div>
                <div>
                  <label className="block text-xs font-extrabold uppercase text-slate-700 mb-1">
                    Bio (Optional)
                  </label>
                  <input
                    type="text"
                    value={bio}
                    onChange={(e) => setBio(e.target.value)}
                    placeholder="Skills or shop specialty"
                    className="w-full px-3 py-2 rounded-xl border-2 border-slate-900 text-xs"
                  />
                </div>
              </div>

              {error && <p className="text-xs font-bold text-red-700">{error}</p>}

              <button
                type="submit"
                disabled={busy}
                className="street-btn w-full bg-[#FF5500] hover:bg-[#e64d00] text-white py-3 text-sm"
              >
                {busy ? 'Verifying OTP...' : 'Verify OTP & Sign In'}
              </button>
            </form>
          ) : (
            <div className="space-y-4">
              <div>
                <h3 className="text-xs font-extrabold uppercase tracking-wider text-sky-700 mb-2 flex items-center gap-1.5">
                  <GraduationCap className="w-4 h-4" />
                  Seeded Student Builders ({students.length})
                </h3>
                <div className="space-y-2">
                  {students.map((s) => (
                    <button
                      key={s.handle}
                      onClick={() => handleQuickDemoLogin(s)}
                      className={`w-full text-left p-2.5 rounded-xl border-2 flex items-center justify-between transition ${
                        currentUser?.handle === s.handle
                          ? 'border-slate-950 bg-sky-50 shadow-street-sm'
                          : 'border-slate-200 hover:border-slate-900 bg-white'
                      }`}
                    >
                      <div className="flex items-center gap-3">
                        <div
                          className="w-9 h-9 rounded-full border-2 border-slate-900 text-white font-display font-bold text-xs flex items-center justify-center"
                          style={{ backgroundColor: s.avatar_color }}
                        >
                          {s.squad_code || 'ST'}
                        </div>
                        <div>
                          <div className="font-bold text-sm text-slate-950">
                            {s.display_name}{' '}
                            <span className="text-xs text-slate-500">@{s.handle}</span>
                          </div>
                          <div className="text-[11px] text-slate-600 line-clamp-1">{s.bio}</div>
                        </div>
                      </div>
                      <ArrowRight className="w-4 h-4 text-slate-400 shrink-0" />
                    </button>
                  ))}
                </div>
              </div>

              <div>
                <h3 className="text-xs font-extrabold uppercase tracking-wider text-[#FF5500] mb-2 flex items-center gap-1.5">
                  <Store className="w-4 h-4" />
                  Seeded Neighborhood Vendors ({vendors.length})
                </h3>
                <div className="space-y-2">
                  {vendors.map((v) => (
                    <button
                      key={v.handle}
                      onClick={() => handleQuickDemoLogin(v)}
                      className={`w-full text-left p-2.5 rounded-xl border-2 flex items-center justify-between transition ${
                        currentUser?.handle === v.handle
                          ? 'border-slate-950 bg-orange-50 shadow-street-sm'
                          : 'border-slate-200 hover:border-slate-900 bg-white'
                      }`}
                    >
                      <div className="flex items-center gap-3">
                        <div className="w-9 h-9 rounded-full border-2 border-slate-900 bg-[#FF5500] text-white font-display font-bold text-xs flex items-center justify-center">
                          {v.display_name.slice(0, 2).toUpperCase()}
                        </div>
                        <div>
                          <div className="font-bold text-sm text-slate-950">
                            {v.display_name}{' '}
                            <span className="text-xs text-slate-500">@{v.handle}</span>
                          </div>
                          <div className="text-[11px] text-slate-600 line-clamp-1">{v.bio}</div>
                        </div>
                      </div>
                      <ArrowRight className="w-4 h-4 text-slate-400 shrink-0" />
                    </button>
                  ))}
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
