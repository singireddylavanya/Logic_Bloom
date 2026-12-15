import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { ArrowRight, Eye, EyeOff, Lock, Mail, User } from 'lucide-react';
import AuthShell from '../components/AuthShell';
import { useAuth } from '../context/AuthContext';

export default function SignUpPage() {
  const { signup } = useAuth();
  const navigate = useNavigate();

  const [fullName, setFullName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [showConfirm, setShowConfirm] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');

    if (fullName.trim().length < 2) {
      setError('Full Name must be at least 2 characters.');
      return;
    }
    if (!email.includes('@')) {
      setError('Please enter a valid email address.');
      return;
    }
    if (password.length < 6) {
      setError('Password must be at least 6 characters.');
      return;
    }
    if (password !== confirmPassword) {
      setError('Password and Confirm Password do not match.');
      return;
    }

    setSubmitting(true);
    try {
      await signup({
        fullName: fullName.trim(),
        email: email.trim(),
        password,
        confirmPassword,
      });
      navigate('/', { replace: true });
    } catch (err) {
      setError(err.message || 'Sign up failed. Please try again.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <AuthShell mode="signup">
      <div className="text-center space-y-1">
        <h1 className="text-2xl font-extrabold text-[#1F1235] tracking-tight">
          Create Your Account 🚀
        </h1>
        <p className="text-xs text-[#756681]">
          Join LogicBloom and start learning Python today.
        </p>
      </div>

      {error && (
        <div className="p-3 rounded-xl bg-red-50 border border-red-200 text-xs font-medium text-[#DC2626]">
          {error}
        </div>
      )}

      <form onSubmit={handleSubmit} className="space-y-3">
        <div className="relative">
          <User className="w-4 h-4 text-[#756681] absolute left-3.5 top-1/2 -translate-y-1/2" />
          <input
            type="text"
            value={fullName}
            onChange={(e) => setFullName(e.target.value)}
            placeholder="Full Name"
            autoComplete="name"
            required
            className="w-full pl-10 pr-3.5 py-2.5 rounded-xl border border-[#E9D5FF] bg-[#FAF5FF]/60 text-sm text-[#1F1235] placeholder:text-[#756681] focus:outline-none focus:ring-2 focus:ring-[#6D28D9]/30 focus:bg-white transition"
          />
        </div>

        <div className="relative">
          <Mail className="w-4 h-4 text-[#756681] absolute left-3.5 top-1/2 -translate-y-1/2" />
          <input
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            placeholder="Email Address"
            autoComplete="email"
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
            autoComplete="new-password"
            minLength={6}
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

        <div className="relative">
          <Lock className="w-4 h-4 text-[#756681] absolute left-3.5 top-1/2 -translate-y-1/2" />
          <input
            type={showConfirm ? 'text' : 'password'}
            value={confirmPassword}
            onChange={(e) => setConfirmPassword(e.target.value)}
            placeholder="Confirm Password"
            autoComplete="new-password"
            minLength={6}
            required
            className="w-full pl-10 pr-10 py-2.5 rounded-xl border border-[#E9D5FF] bg-[#FAF5FF]/60 text-sm text-[#1F1235] placeholder:text-[#756681] focus:outline-none focus:ring-2 focus:ring-[#6D28D9]/30 focus:bg-white transition"
          />
          <button
            type="button"
            onClick={() => setShowConfirm((s) => !s)}
            className="absolute right-3 top-1/2 -translate-y-1/2 text-[#756681] hover:text-[#6D28D9]"
            aria-label={showConfirm ? 'Hide confirm password' : 'Show confirm password'}
          >
            {showConfirm ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
          </button>
        </div>

        <button
          type="submit"
          disabled={submitting}
          className="w-full py-2.5 px-4 rounded-xl lb-gradient-primary text-white text-sm font-bold shadow-glow hover:opacity-95 transition flex items-center justify-center gap-2 disabled:opacity-60"
        >
          <span>{submitting ? 'Creating Account...' : 'Create Account'}</span>
          <ArrowRight className="w-4 h-4" />
        </button>
      </form>

      <div className="text-center text-xs text-[#756681] pt-1">
        Already have an account?{' '}
        <Link to="/login" className="font-bold text-[#6D28D9] hover:underline">
          Log In
        </Link>
      </div>
    </AuthShell>
  );
}
