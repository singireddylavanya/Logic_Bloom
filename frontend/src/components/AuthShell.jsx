import React, { useState } from 'react';
import { NavLink } from 'react-router-dom';
import {
  BarChart3,
  Code2,
  FileEdit,
  HelpCircle,
  Moon,
  Play,
  Target,
  User,
  UserPlus,
  X,
} from 'lucide-react';
import { LogicBloomLogo } from './BrandLogo';

function LoginIllustration() {
  return (
    <svg viewBox="0 0 360 230" className="w-full max-w-[330px] mx-auto" fill="none">
      {/* Soft lavender backdrop */}
      <ellipse cx="180" cy="128" rx="135" ry="86" fill="#EDE9FE" opacity="0.85" />
      <ellipse cx="180" cy="194" rx="120" ry="12" fill="#DDD6FE" opacity="0.7" />

      {/* Floating badges */}
      <rect x="64" y="28" width="44" height="32" rx="9" fill="#C4B5FD" />
      <text x="86" y="49" textAnchor="middle" fill="#FFFFFF" fontSize="14" fontWeight="700" fontFamily="monospace">{'{ }'}</text>

      <rect x="160" y="18" width="38" height="28" rx="8" fill="#A855F7" />
      <polygon points="175,26 175,38 186,32" fill="#FFFFFF" />

      <rect x="266" y="34" width="54" height="36" rx="10" fill="#8B5CF6" />
      <text x="293" y="57" textAnchor="middle" fill="#FFFFFF" fontSize="14" fontWeight="700" fontFamily="monospace">{'</>'}</text>

      {/* Laptop body */}
      <rect x="95" y="64" width="170" height="110" rx="12" fill="#1F1235" />
      <rect x="103" y="72" width="154" height="92" rx="7" fill="#2E1065" />
      {/* Code lines on laptop */}
      <rect x="114" y="86" width="46" height="5" rx="2.5" fill="#A78BFA" />
      <rect x="114" y="97" width="62" height="5" rx="2.5" fill="#C4B5FD" />
      <rect x="122" y="108" width="48" height="5" rx="2.5" fill="#F0ABFC" />
      <rect x="122" y="119" width="56" height="5" rx="2.5" fill="#A78BFA" />
      <rect x="114" y="130" width="38" height="5" rx="2.5" fill="#DDD6FE" />

      {/* Python mark on screen */}
      <circle cx="218" cy="116" r="24" fill="#3B0764" stroke="#A855F7" strokeWidth="2" />
      <path d="M218 99c-8 0-8 4-8 4v5h8v2h-11s-6-1-6 8 5 8 5 8h3v-4s0-4 4-4h8s5 0 5-5v-9s0-5-10-5zm-4 3c1 0 2 1 2 2s-1 2-2 2-2-1-2-2 1-2 2-2z" fill="#A855F7" />
      <path d="M218 133c8 0 8-4 8-4v-5h-8v-2h11s6 1 6-8-5-8-5-8h-3v4s0 4-4 4h-8s-5 0-5 5v9s0 5 10 5zm4-3c-1 0-2-1-2-2s1-2 2-2 2 1 2 2-1 2-2 2z" fill="#FBBF24" />

      {/* Laptop base */}
      <path d="M74 174h212l10 12H64l10-12z" fill="#6D28D9" />
      <rect x="155" y="177" width="50" height="4" rx="2" fill="#C4B5FD" />

      {/* Stacked books left */}
      <rect x="40" y="166" width="66" height="16" rx="4" fill="#6D28D9" />
      <rect x="44" y="152" width="62" height="14" rx="4" fill="#9333EA" />
      <rect x="48" y="139" width="56" height="13" rx="4" fill="#C084FC" />

      {/* Mug with </> right */}
      <rect x="276" y="142" width="34" height="40" rx="6" fill="#FFFFFF" stroke="#DDD6FE" strokeWidth="2" />
      <path d="M310 151c7 0 9 5 9 10s-2 10-9 10" stroke="#DDD6FE" strokeWidth="3" fill="none" />
      <text x="293" y="166" textAnchor="middle" fill="#6D28D9" fontSize="11" fontWeight="700" fontFamily="monospace">{'</>'}</text>
      {/* Plant leaves */}
      <path d="M292 142c-6-16-14-24-12-30 4 4 12 14 13 30z" fill="#9333EA" />
      <path d="M295 142c5-18 14-26 16-24 0 8-8 16-14 24z" fill="#A855F7" />
    </svg>
  );
}

function SignUpIllustration() {
  return (
    <svg viewBox="0 0 360 230" className="w-full max-w-[330px] mx-auto" fill="none">
      <ellipse cx="180" cy="128" rx="135" ry="86" fill="#EDE9FE" opacity="0.85" />
      <ellipse cx="180" cy="194" rx="120" ry="12" fill="#DDD6FE" opacity="0.7" />

      {/* Floating badge */}
      <rect x="256" y="42" width="56" height="38" rx="10" fill="#A855F7" />
      <text x="284" y="66" textAnchor="middle" fill="#FFFFFF" fontSize="15" fontWeight="700" fontFamily="monospace">{'</>'}</text>

      {/* Friendly Python learner character */}
      <circle cx="152" cy="70" r="24" fill="#3B0764" />
      <circle cx="180" cy="54" r="14" fill="#4C1D95" />
      <circle cx="152" cy="74" r="18" fill="#FDE6D8" />
      <path d="M135 69c5-10 26-12 34-2-4-11-28-14-34 2z" fill="#3B0764" />
      <circle cx="146" cy="75" r="2" fill="#1F1235" />
      <circle cx="158" cy="75" r="2" fill="#1F1235" />
      <path d="M148 82c3 3 7 3 10 0" stroke="#9D174D" strokeWidth="2" strokeLinecap="round" />

      {/* Purple hoodie */}
      <path d="M112 162c4-34 18-56 40-56s36 22 40 56H112z" fill="#7C3AED" />
      <path d="M138 110c8 10 20 10 28 0" stroke="#DDD6FE" strokeWidth="3" strokeLinecap="round" />

      {/* Laptop in front */}
      <path d="M156 120h88l-14 58h-88l14-58z" fill="#2E1065" />
      <circle cx="198" cy="148" r="15" fill="#4C1D95" />
      <path d="M198 136c-5 0-5 3-5 3v3h5v2h-7s-4-1-4 5 3 5 3 5h2v-3s0-3 3-3h5s3 0 3-3v-6s0-3-6-3z" fill="#A855F7" />
      <path d="M198 160c5 0 5-3 5-3v-3h-5v-2h7s4 1 4-5-3-5-3-5h-2v3s0 3-3 3h-5s-3 0-3 3v6s0 3 6 3z" fill="#FBBF24" />
      <rect x="118" y="176" width="124" height="10" rx="4" fill="#6D28D9" />

      {/* Stacked books left */}
      <rect x="44" y="166" width="66" height="16" rx="4" fill="#6D28D9" />
      <rect x="48" y="152" width="60" height="14" rx="4" fill="#9333EA" />
      <rect x="52" y="139" width="54" height="13" rx="4" fill="#C084FC" />

      {/* Plant right */}
      <path d="M276 182c-5-14-12-22-10-28 4 4 11 12 12 28z" fill="#9333EA" />
      <path d="M280 182c5-16 14-24 16-22 0 7-8 15-14 22z" fill="#C084FC" />
    </svg>
  );
}

export default function AuthShell({ mode = 'login', children }) {
  const [showHelp, setShowHelp] = useState(false);

  const isLogin = mode === 'login';
  const featureCards = isLogin
    ? [
        { icon: Code2, label: 'Learn Concepts' },
        { icon: Target, label: 'Practice Coding' },
        { icon: BarChart3, label: 'Track Progress' },
      ]
    : [
        { icon: Play, label: 'Structured Learning' },
        { icon: FileEdit, label: 'Hands-on Practice' },
        { icon: BarChart3, label: 'Track Your Growth' },
      ];

  return (
    <div className="min-h-screen bg-gradient-to-br from-[#FAF5FF] via-[#F3E8FF] to-[#FCE7F3]/50 flex items-center justify-center p-3 sm:p-6">
      <div className="w-full max-w-5xl bg-white rounded-3xl border border-[#E9D5FF] shadow-card overflow-hidden flex flex-col md:flex-row min-h-[580px]">
        {/* Left Deep Purple Sidebar */}
        <aside className="md:w-52 shrink-0 lb-gradient-sidebar text-white p-5 flex flex-row md:flex-col items-center md:items-stretch justify-between gap-4">
          <div className="flex flex-row md:flex-col items-center md:items-stretch gap-6 w-full">
            <div className="md:pb-4 md:border-b md:border-white/10">
              <LogicBloomLogo size={32} />
            </div>

            <nav className="flex md:flex-col gap-2">
              <NavLink
                to="/login"
                className={({ isActive }) =>
                  `flex items-center gap-2.5 px-3.5 py-2.5 rounded-xl text-sm font-semibold transition ${
                    isActive
                      ? 'bg-gradient-to-r from-[#7C3AED] to-[#A855F7] text-white shadow-glow'
                      : 'text-purple-100/80 hover:text-white hover:bg-white/10'
                  }`
                }
              >
                <User className="w-4 h-4 shrink-0" />
                <span>Login</span>
              </NavLink>

              <NavLink
                to="/signup"
                className={({ isActive }) =>
                  `flex items-center gap-2.5 px-3.5 py-2.5 rounded-xl text-sm font-semibold transition ${
                    isActive
                      ? 'bg-gradient-to-r from-[#7C3AED] to-[#A855F7] text-white shadow-glow'
                      : 'text-purple-100/80 hover:text-white hover:bg-white/10'
                  }`
                }
              >
                <UserPlus className="w-4 h-4 shrink-0" />
                <span>Sign Up</span>
              </NavLink>

              <button
                type="button"
                onClick={() => setShowHelp(true)}
                className="flex items-center gap-2.5 px-3.5 py-2.5 rounded-xl text-sm font-semibold text-purple-100/80 hover:text-white hover:bg-white/10 transition text-left"
              >
                <HelpCircle className="w-4 h-4 shrink-0" />
                <span>Help</span>
              </button>
            </nav>
          </div>

          <div className="hidden md:flex items-center justify-center pt-4">
            <div className="inline-flex items-center gap-2 px-2.5 py-1.5 rounded-full bg-white/15 border border-white/15">
              <span className="w-4 h-4 rounded-full bg-white shadow-sm" />
              <Moon className="w-3.5 h-3.5 text-purple-100" />
            </div>
          </div>
        </aside>

        {/* Center-Left Coding Illustration Panel */}
        <div className="hidden lg:flex flex-1 flex-col items-center justify-center p-8 bg-gradient-to-b from-[#FAF5FF]/70 to-white border-r border-[#E9D5FF]/70 text-center">
          <div className="w-full mb-4">
            {isLogin ? <LoginIllustration /> : <SignUpIllustration />}
          </div>

          <h2 className="text-xl font-extrabold text-[#1F1235] tracking-tight">
            {isLogin ? 'Learn • Practice • Build Logic' : 'Start Your Python Journey with LogicBloom'}
          </h2>
          <p className="text-xs text-[#756681] mt-2 max-w-xs leading-relaxed">
            {isLogin
              ? 'A step-by-step Python learning platform to build strong programming and problem-solving skills.'
              : 'Create your free account and build strong programming and problem-solving skills step by step.'}
          </p>

          <div className="grid grid-cols-3 gap-2.5 mt-6 w-full max-w-sm">
            {featureCards.map(({ icon: Icon, label }) => (
              <div
                key={label}
                className="p-2.5 rounded-xl bg-[#FAF5FF] border border-[#E9D5FF] flex flex-col items-center gap-1.5 shadow-xs"
              >
                <span className="w-7 h-7 rounded-lg bg-[#EDE9FE] text-[#6D28D9] flex items-center justify-center">
                  <Icon className="w-3.5 h-3.5" />
                </span>
                <span className="text-[11px] font-semibold text-[#1F1235] leading-tight">
                  {label}
                </span>
              </div>
            ))}
          </div>
        </div>

        {/* Right Form Panel */}
        <div className="flex-1 flex flex-col justify-center p-6 sm:p-9 bg-white">
          <div className="w-full max-w-sm mx-auto space-y-5">
            <div className="flex justify-center">
              <LogicBloomLogo size={34} darkText />
            </div>
            {children}
          </div>
        </div>
      </div>

      {/* Help Modal */}
      {showHelp && (
        <div className="fixed inset-0 z-50 bg-[#1F1235]/50 backdrop-blur-xs flex items-center justify-center p-4">
          <div className="lb-card max-w-md w-full p-6 space-y-4 bg-white">
            <div className="flex items-center justify-between">
              <h3 className="text-base font-extrabold text-[#1F1235]">LogicBloom Account Help</h3>
              <button
                onClick={() => setShowHelp(false)}
                className="p-1 rounded-lg text-[#756681] hover:bg-[#EDE9FE]"
              >
                <X className="w-4 h-4" />
              </button>
            </div>
            <div className="space-y-2.5 text-xs text-[#756681] leading-relaxed">
              <p>
                <strong className="text-[#1F1235]">New Learner?</strong> Click{' '}
                <span className="text-[#6D28D9] font-semibold">Sign Up</span> to create your personal LogicBloom profile. All theory progress, practice submissions, and AI Mentor hints are tracked privately to your account.
              </p>
              <p>
                <strong className="text-[#1F1235]">Existing Account / Legacy Profile?</strong> Use{' '}
                <span className="text-[#6D28D9] font-semibold">Forgot Password?</span> on the Login page to generate a local reset code and set a new password.
              </p>
              <p>
                <strong className="text-[#1F1235]">Remember Me:</strong> Keeps your session signed in across browser restarts; leave unchecked to expire when the tab/session closes.
              </p>
            </div>
            <button
              onClick={() => setShowHelp(false)}
              className="w-full py-2 rounded-xl lb-gradient-primary text-white text-xs font-semibold"
            >
              Got It
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
