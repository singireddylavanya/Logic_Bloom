import React, { useEffect, useState } from 'react';
import { NavLink, Outlet, useLocation, useNavigate } from 'react-router-dom';
import {
  Home,
  BookOpen,
  Code2,
  ClipboardCheck,
  TrendingUp,
  User,
  Menu,
  X,
  Bell,
  ShieldAlert,
  Sparkles,
  LogOut,
} from 'lucide-react';
import { LogicBloomLogo } from '../components/BrandLogo';
import { useAuth } from '../context/AuthContext';
import { api } from '../services/api';

const NAV_ITEMS = [
  { to: '/', label: 'Home', icon: Home, end: true },
  { to: '/learning-path', label: 'Learning Path', icon: BookOpen },
  { to: '/practice', label: 'Practice', icon: Code2 },
  { to: '/results', label: 'Results', icon: ClipboardCheck },
  { to: '/progress', label: 'Progress', icon: TrendingUp },
  { to: '/profile', label: 'Profile', icon: User },
];

export default function AppLayout() {
  const [mobileOpen, setMobileOpen] = useState(false);
  const [profile, setProfile] = useState(null);
  const [health, setHealth] = useState(null);
  const location = useLocation();
  const navigate = useNavigate();
  const { user, logout } = useAuth();

  const isWorkspace = location.pathname.startsWith('/workspace/');

  useEffect(() => {
    let mounted = true;
    Promise.all([api.getProfile().catch(() => null), api.getHealth().catch(() => null)]).then(
      ([prof, h]) => {
        if (!mounted) return;
        if (prof) setProfile(prof);
        if (h) setHealth(h);
      }
    );
    return () => {
      mounted = false;
    };
  }, [location.pathname]);

  useEffect(() => {
    setMobileOpen(false);
  }, [location.pathname]);

  const handleLogout = async () => {
    await logout();
    navigate('/login', { replace: true });
  };

  const studentName = profile?.name || user?.name || 'Learner';
  const initial = studentName.charAt(0).toUpperCase();

  const SidebarContent = (
    <div className="flex flex-col h-full justify-between py-5 px-3.5 lb-gradient-sidebar text-white">
      <div>
        <div className="px-2 pb-6 mb-3 border-b border-white/10">
          <LogicBloomLogo size={34} />
        </div>

        <nav className="space-y-1.5">
          {NAV_ITEMS.map(({ to, label, icon: Icon, end }) => (
            <NavLink
              key={to}
              to={to}
              end={end}
              className={({ isActive }) =>
                `flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-sm font-medium transition-all ${
                  isActive
                    ? 'bg-gradient-to-r from-[#6D28D9] to-[#A855F7] text-white shadow-glow'
                    : 'text-purple-100/80 hover:text-white hover:bg-white/10'
                }`
              }
            >
              <Icon className="w-4 h-4 shrink-0" />
              <span>{label}</span>
            </NavLink>
          ))}
        </nav>
      </div>

      {/* Real backend readiness summary */}
      <div className="mt-6 rounded-xl bg-white/10 border border-white/10 p-3 text-xs space-y-2">
        <div className="flex items-center justify-between text-purple-100">
          <span className="flex items-center gap-1.5 font-medium">
            <Sparkles className="w-3.5 h-3.5 text-[#F0ABFC]" />
            AI Mentor
          </span>
          <span
            className={`px-2 py-0.5 rounded-full text-[10px] font-semibold ${
              health?.ai_configured
                ? 'bg-emerald-500/25 text-emerald-200'
                : 'bg-pink-500/25 text-pink-200'
            }`}
          >
            {health?.ai_configured ? 'Ready' : 'Key Needed'}
          </span>
        </div>
        <div className="flex items-center justify-between text-purple-100">
          <span className="flex items-center gap-1.5 font-medium">
            <ShieldAlert className="w-3.5 h-3.5 text-[#F0ABFC]" />
            Sandbox
          </span>
          <span
            className={`px-2 py-0.5 rounded-full text-[10px] font-semibold ${
              health?.sandbox_configured
                ? 'bg-emerald-500/25 text-emerald-200'
                : 'bg-amber-500/25 text-amber-200'
            }`}
          >
            {health?.sandbox_configured ? 'Docker' : 'Disabled'}
          </span>
        </div>

        <button
          onClick={handleLogout}
          className="w-full mt-2 flex items-center justify-center gap-2 py-2 px-3 rounded-lg bg-white/10 hover:bg-white/20 text-white text-xs font-semibold transition"
        >
          <LogOut className="w-3.5 h-3.5" />
          Log Out
        </button>
      </div>
    </div>
  );

  return (
    <div className="min-h-screen flex bg-[#FAF5FF] text-[#1F1235]">
      {/* Desktop Sidebar */}
      <aside className="hidden md:block w-56 shrink-0 sticky top-0 h-screen shadow-lg z-20">
        {SidebarContent}
      </aside>

      {/* Mobile Drawer */}
      {mobileOpen && (
        <div className="fixed inset-0 z-50 md:hidden flex">
          <div
            className="fixed inset-0 bg-[#1F1235]/50 backdrop-blur-xs"
            onClick={() => setMobileOpen(false)}
          />
          <div className="relative w-64 max-w-[80vw] h-full z-10 shadow-2xl">
            <button
              onClick={() => setMobileOpen(false)}
              className="absolute top-4 right-3 text-white/80 hover:text-white p-1"
              aria-label="Close navigation"
            >
              <X className="w-5 h-5" />
            </button>
            {SidebarContent}
          </div>
        </div>
      )}

      {/* Main Content Shell */}
      <div className="flex-1 flex flex-col min-w-0">
        {/* Top Bar */}
        <header className="sticky top-0 z-10 h-16 bg-white/90 backdrop-blur border-b border-[#E9D5FF] px-4 sm:px-6 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <button
              onClick={() => setMobileOpen(true)}
              className="md:hidden p-2 rounded-xl border border-[#E9D5FF] text-[#6D28D9] hover:bg-[#EDE9FE]"
              aria-label="Open menu"
            >
              <Menu className="w-5 h-5" />
            </button>
            <div className="md:hidden">
              <LogicBloomLogo size={28} darkText />
            </div>
            <div className="hidden md:flex items-center gap-2 text-sm text-[#756681]">
              <span className="font-semibold text-[#3B0764]">LogicBloom</span>
              <span>•</span>
              <span>Python Logic & Coding Platform</span>
            </div>
          </div>

          <div className="flex items-center gap-3">
            {health && (
              <span className="hidden sm:inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-medium bg-[#EDE9FE] text-[#6D28D9] border border-[#E9D5FF]">
                {health.problems_count} Questions Ready
              </span>
            )}
            <NavLink
              to="/results"
              className="p-2 rounded-xl text-[#756681] hover:text-[#6D28D9] hover:bg-[#EDE9FE] transition"
              title="Recent Results"
            >
              <Bell className="w-4 h-4" />
            </NavLink>
            <NavLink
              to="/profile"
              className="flex items-center gap-2 pl-1.5 pr-3 py-1 rounded-full bg-[#FAF5FF] border border-[#E9D5FF] hover:border-[#6D28D9]/40 transition"
            >
              <span className="w-7 h-7 rounded-full lb-gradient-primary text-white text-xs font-bold flex items-center justify-center">
                {initial}
              </span>
              <span className="text-sm font-semibold text-[#1F1235]">{studentName}</span>
            </NavLink>
          </div>
        </header>

        <main className={isWorkspace ? 'flex-1 p-3 sm:p-4' : 'flex-1 p-4 sm:p-6 lg:p-8 max-w-7xl w-full mx-auto'}>
          <Outlet context={{ profile, setProfile, health }} />
        </main>
      </div>
    </div>
  );
}
