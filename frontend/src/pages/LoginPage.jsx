import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { ArrowRight, Eye, EyeOff, Lock, Mail, X } from 'lucide-react';
import AuthShell from '../components/AuthShell';
import { useAuth } from '../context/AuthContext';
import { api } from '../services/api';

export default function LoginPage() {
  const { login } = useAuth();
  const navigate = useNavigate();

  const [identifier, setIdentifier] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [rememberMe, setRememberMe] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');

  // Forgot password modal state
  const [showForgot, setShowForgot] = useState(false);
  const [resetIdentifier, setResetIdentifier] = useState('');
  const [resetCode, setResetCode] = useState('');
  const [issuedCode, setIssuedCode] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [confirmNewPassword, setConfirmNewPassword] = useState('');
  const [resetStatus, setResetStatus] = useState('');
  const [resetError, setResetError] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    if (!identifier.trim() || !password) {
      setError('Please enter your email or username and password.');
      return;
    }
    setSubmitting(true);
    try {
      await login({ identifier: identifier.trim(), password, rememberMe });
      navigate('/', { replace: true });
    } catch (err) {
      setError(err.message || 'Login failed. Check your credentials.');
    } finally {
      setSubmitting(false);
    }
  };

  const handleRequestReset = async (e) => {
    e.preventDefault();
    setResetError('');
    setResetStatus('');
    try {
      const res = await api.forgotPassword(resetIdentifier.trim());
      setResetStatus(res.message);
      if (res.local_reset_code) setIssuedCode(res.local_reset_code);
    } catch (err) {
      setResetError(err.message || 'Could not generate reset code.');
    }
  };

  const handleConfirmReset = async (e) => {
    e.preventDefault();
    setResetError('');
    setResetStatus('');
    try {
      const res = await api.resetPassword({
        identifier: resetIdentifier.trim(),
        reset_token: resetCode.trim(),
        new_password: newPassword,
        confirm_password: confirmNewPassword,
      });
      setResetStatus(res.message);
      setTimeout(() => {
        setShowForgot(false);
        setIdentifier(resetIdentifier.trim());
      }, 1000);
    } catch (err) {
      setResetError(err.message || 'Reset failed.');
    }
  };

  return (
    <AuthShell mode="login">
      <div className="text-center space-y-1">
        <h1 className="text-2xl font-extrabold text-[#1F1235] tracking-tight">
          Welcome Back, Learner! 👋
        </h1>
        <p className="text-xs text-[#756681]">
          Log in to continue your Python learning journey.
        </p>
      </div>

      {error && (
        <div className="p-3 rounded-xl bg-red-50 border border-red-200 text-xs font-medium text-[#DC2626]">
          {error}
        </div>
      )}

      <form onSubmit={handleSubmit} className="space-y-3.5">
        <div className="relative">
          <Mail className="w-4 h-4 text-[#756681] absolute left-3.5 top-1/2 -translate-y-1/2" />
          <input
            type="text"
            value={identifier}
            onChange={(e) => setIdentifier(e.target.value)}
            placeholder="Email or Username"
            autoComplete="username"
            required
            className="w-full pl-10 pr-3.5 py-2.5 rounded-xl border border-[#E9D5FF] bg-[#FAF5FF]/60 text-sm text-[#1F1235] placeholder:text-[#756681] focus:outline-none focus:ring-2 focus:ring-[#6D28D9]/30 focus:bg-white transition"
          />
        </div>

        <div className="relative">
          <Lock className="w-4 h-4 text-[#756681] absolute left-3.5 top-1/2 -translate-y-1/2" />
          <input
            type={showPassword ? 'text' : 'password'}
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            placeholder="Password"
            autoComplete="current-password"
            required
            className="w-full pl-10 pr-10 py-2.5 rounded-xl border border-[#E9D5FF] bg-[#FAF5FF]/60 text-sm text-[#1F1235] placeholder:text-[#756681] focus:outline-none focus:ring-2 focus:ring-[#6D28D9]/30 focus:bg-white transition"
          />
          <button
            type="button"
            onClick={() => setShowPassword((s) => !s)}
            className="absolute right-3 top-1/2 -translate-y-1/2 text-[#756681] hover:text-[#6D28D9]"
            aria-label={showPassword ? 'Hide password' : 'Show password'}
          >
            {showPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
          </button>
        </div>

        <div className="flex items-center justify-between text-xs pt-0.5">
          <label className="inline-flex items-center gap-2 cursor-pointer text-[#1F1235] font-medium select-none">
            <input
              type="checkbox"
              checked={rememberMe}
              onChange={(e) => setRememberMe(e.target.checked)}
              className="w-4 h-4 rounded border-[#E9D5FF] accent-[#6D28D9]"
            />
            <span>Remember me</span>
          </label>

          <button
            type="button"
            onClick={() => {
              setResetIdentifier(identifier);
              setResetError('');
              setResetStatus('');
              setIssuedCode('');
              setShowForgot(true);
            }}
            className="font-semibold text-[#6D28D9] hover:underline"
          >
            Forgot Password?
          </button>
        </div>

        <button
          type="submit"
          disabled={submitting}
          className="w-full py-2.5 px-4 rounded-xl lb-gradient-primary text-white text-sm font-bold shadow-glow hover:opacity-95 transition flex items-center justify-center gap-2 disabled:opacity-60"
        >
          <span>{submitting ? 'Logging In...' : 'Log In'}</span>
          <ArrowRight className="w-4 h-4" />
        </button>
      </form>

      <div className="text-center text-xs text-[#756681] pt-1">
        New to LogicBloom?{' '}
        <Link to="/signup" className="font-bold text-[#6D28D9] hover:underline">
          Create an Account
        </Link>
      </div>

      {/* Forgot Password Modal */}
      {showForgot && (
        <div className="fixed inset-0 z-50 bg-[#1F1235]/50 backdrop-blur-xs flex items-center justify-center p-4">
          <div className="lb-card max-w-md w-full p-6 space-y-4 bg-white">
            <div className="flex items-center justify-between">
              <h3 className="text-base font-extrabold text-[#1F1235]">Reset Password</h3>
              <button
                onClick={() => setShowForgot(false)}
                className="p-1 rounded-lg text-[#756681] hover:bg-[#EDE9FE]"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            {resetError && (
              <div className="p-2.5 rounded-xl bg-red-50 border border-red-200 text-xs text-[#DC2626]">
                {resetError}
              </div>
            )}
            {resetStatus && (
              <div className="p-2.5 rounded-xl bg-[#EDE9FE] border border-[#C4B5FD] text-xs text-[#3B0764] space-y-1">
                <div>{resetStatus}</div>
                {issuedCode && (
                  <div className="font-mono font-bold">
                    Reset Code: <span className="text-[#6D28D9]">{issuedCode}</span>
                  </div>
                )}
              </div>
            )}

            <form onSubmit={handleRequestReset} className="space-y-2.5">
              <label className="block text-xs font-semibold text-[#1F1235]">
                Step 1: Enter your Email or Username
              </label>
              <div className="flex gap-2">
                <input
                  type="text"
                  required
                  value={resetIdentifier}
                  onChange={(e) => setResetIdentifier(e.target.value)}
                  placeholder="Email or Username"
                  className="flex-1 px-3 py-2 rounded-xl border border-[#E9D5FF] bg-[#FAF5FF] text-xs"
                />
                <button
                  type="submit"
                  className="px-3 py-2 rounded-xl bg-[#EDE9FE] text-[#6D28D9] text-xs font-bold"
                >
                  Get Code
                </button>
              </div>
            </form>

            <form onSubmit={handleConfirmReset} className="space-y-2.5 pt-2 border-t border-[#E9D5FF]">
              <label className="block text-xs font-semibold text-[#1F1235]">
                Step 2: Enter Reset Code & New Password
              </label>
              <input
                type="text"
                required
                value={resetCode}
                onChange={(e) => setResetCode(e.target.value)}
                placeholder="Reset Code"
                className="w-full px-3 py-2 rounded-xl border border-[#E9D5FF] bg-[#FAF5FF] text-xs font-mono"
              />
              <input
                type="password"
                required
                minLength={6}
                value={newPassword}
                onChange={(e) => setNewPassword(e.target.value)}
                placeholder="New Password (min 6 chars)"
                className="w-full px-3 py-2 rounded-xl border border-[#E9D5FF] bg-[#FAF5FF] text-xs"
              />
              <input
                type="password"
                required
                minLength={6}
                value={confirmNewPassword}
                onChange={(e) => setConfirmNewPassword(e.target.value)}
                placeholder="Confirm New Password"
                className="w-full px-3 py-2 rounded-xl border border-[#E9D5FF] bg-[#FAF5FF] text-xs"
              />
              <button
                type="submit"
                className="w-full py-2 rounded-xl lb-gradient-primary text-white text-xs font-bold"
              >
                Update Password
              </button>
            </form>
          </div>
        </div>
      )}
    </AuthShell>
  );
}
