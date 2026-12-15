import React, { useEffect, useState } from 'react';
import { useOutletContext } from 'react-router-dom';
import { CheckCircle2, Save, User } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { api } from '../services/api';
import { ErrorState, LoadingState } from '../components/StatusBadges';

export default function ProfilePage() {
  const { setProfile: setLayoutProfile } = useOutletContext() || {};
  const { refreshUser } = useAuth();
  const [profile, setProfile] = useState(null);
  const [topics, setTopics] = useState([]);
  const [form, setForm] = useState({
    name: '',
    email: '',
    bio: '',
    goal_title: '',
    goal_target_date: '',
    daily_target_problems: 3,
    preferred_editor_font_size: 14,
    preferred_difficulty: 'Basic',
    current_topic_id: '',
  });
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [savedNotice, setSavedNotice] = useState(false);
  const [error, setError] = useState('');

  const load = async () => {
    setLoading(true);
    setError('');
    try {
      const [prof, topicList] = await Promise.all([api.getProfile(), api.getTopics()]);
      setProfile(prof);
      setTopics(topicList);
      setForm({
        name: prof.name || '',
        email: prof.email || '',
        bio: prof.bio || '',
        goal_title: prof.goal_title || '',
        goal_target_date: prof.goal_target_date || '',
        daily_target_problems: prof.daily_target_problems || 3,
        preferred_editor_font_size: prof.preferred_editor_font_size || 14,
        preferred_difficulty: prof.preferred_difficulty || 'Basic',
        current_topic_id: prof.current_topic_id || (topicList[0]?.id ?? ''),
      });
    } catch (err) {
      setError(err.message || 'Could not load profile.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const handleSave = async (e) => {
    e.preventDefault();
    if (!form.name.trim()) {
      setError('Student name cannot be empty.');
      return;
    }
    setSaving(true);
    setError('');
    setSavedNotice(false);
    try {
      const updated = await api.updateProfile({
        name: form.name.trim(),
        email: form.email.trim() || null,
        bio: form.bio.trim(),
        goal_title: form.goal_title.trim(),
        goal_target_date: form.goal_target_date,
        daily_target_problems: Number(form.daily_target_problems),
        preferred_editor_font_size: Number(form.preferred_editor_font_size),
        preferred_difficulty: form.preferred_difficulty,
        current_topic_id: form.current_topic_id ? Number(form.current_topic_id) : null,
      });
      setProfile(updated);
      if (setLayoutProfile) setLayoutProfile(updated);
      refreshUser();
      setSavedNotice(true);
      setTimeout(() => setSavedNotice(false), 3000);
    } catch (err) {
      setError(err.message || 'Failed to save profile.');
    } finally {
      setSaving(false);
    }
  };

  if (loading) return <LoadingState message="Loading profile..." />;
  if (error && !profile) return <ErrorState message={error} onRetry={load} />;

  const stats = profile?.stats || {};

  return (
    <div className="space-y-6 max-w-4xl">
      <div className="lb-card p-6 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div className="flex items-center gap-4">
          <div className="w-16 h-16 rounded-2xl lb-gradient-primary text-white text-2xl font-extrabold flex items-center justify-center shadow-glow">
            {(form.name || 'L').charAt(0).toUpperCase()}
          </div>
          <div>
            <h1 className="text-2xl font-extrabold text-[#1F1235]">{profile?.name}</h1>
            <p className="text-sm text-[#756681]">
              {profile?.email || 'Local Student Profile'} • Current Topic:{' '}
              <span className="font-semibold text-[#6D28D9]">
                {profile?.current_topic_title}
              </span>
            </p>
          </div>
        </div>

        <div className="grid grid-cols-3 gap-3 text-center">
          <div className="px-3 py-2 rounded-xl bg-[#FAF5FF] border border-[#E9D5FF]">
            <div className="text-base font-extrabold text-[#6D28D9]">
              {stats.overall_percentage ?? 0}%
            </div>
            <div className="text-[11px] text-[#756681]">Progress</div>
          </div>
          <div className="px-3 py-2 rounded-xl bg-[#FAF5FF] border border-[#E9D5FF]">
            <div className="text-base font-extrabold text-[#15803D]">
              {stats.solved_questions ?? 0}
            </div>
            <div className="text-[11px] text-[#756681]">Solved</div>
          </div>
          <div className="px-3 py-2 rounded-xl bg-[#FAF5FF] border border-[#E9D5FF]">
            <div className="text-base font-extrabold text-[#1F1235]">
              {stats.completed_lessons ?? 0}/{stats.total_lessons ?? 0}
            </div>
            <div className="text-[11px] text-[#756681]">Lessons</div>
          </div>
        </div>
      </div>

      <form onSubmit={handleSave} className="lb-card p-6 space-y-5">
        <div className="flex items-center justify-between border-b border-[#E9D5FF] pb-3">
          <h2 className="text-base font-bold text-[#1F1235] flex items-center gap-2">
            <User className="w-4 h-4 text-[#6D28D9]" />
            Profile & Learning Preferences
          </h2>
          {savedNotice && (
            <span className="inline-flex items-center gap-1 text-xs font-bold text-[#15803D]">
              <CheckCircle2 className="w-4 h-4" /> Saved to database
            </span>
          )}
        </div>

        {error && (
          <div className="p-3 rounded-xl bg-red-50 border border-red-200 text-xs text-[#DC2626]">
            {error}
          </div>
        )}

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <label className="space-y-1 text-xs">
            <span className="font-semibold text-[#1F1235]">Student Name *</span>
            <input
              type="text"
              required
              value={form.name}
              onChange={(e) => setForm({ ...form, name: e.target.value })}
              className="w-full px-3 py-2 rounded-xl border border-[#E9D5FF] bg-[#FAF5FF] text-sm focus:outline-none focus:ring-2 focus:ring-[#6D28D9]/30"
            />
          </label>

          <label className="space-y-1 text-xs">
            <span className="font-semibold text-[#1F1235]">Email (Optional)</span>
            <input
              type="email"
              value={form.email}
              onChange={(e) => setForm({ ...form, email: e.target.value })}
              placeholder="student@example.com"
              className="w-full px-3 py-2 rounded-xl border border-[#E9D5FF] bg-[#FAF5FF] text-sm focus:outline-none focus:ring-2 focus:ring-[#6D28D9]/30"
            />
          </label>

          <label className="space-y-1 text-xs sm:col-span-2">
            <span className="font-semibold text-[#1F1235]">Learning Bio</span>
            <input
              type="text"
              value={form.bio}
              onChange={(e) => setForm({ ...form, bio: e.target.value })}
              className="w-full px-3 py-2 rounded-xl border border-[#E9D5FF] bg-[#FAF5FF] text-sm focus:outline-none focus:ring-2 focus:ring-[#6D28D9]/30"
            />
          </label>

          <label className="space-y-1 text-xs">
            <span className="font-semibold text-[#1F1235]">Active Learning Goal</span>
            <input
              type="text"
              required
              value={form.goal_title}
              onChange={(e) => setForm({ ...form, goal_title: e.target.value })}
              className="w-full px-3 py-2 rounded-xl border border-[#E9D5FF] bg-[#FAF5FF] text-sm focus:outline-none focus:ring-2 focus:ring-[#6D28D9]/30"
            />
          </label>

          <label className="space-y-1 text-xs">
            <span className="font-semibold text-[#1F1235]">Target Completion Date</span>
            <input
              type="date"
              value={form.goal_target_date}
              onChange={(e) => setForm({ ...form, goal_target_date: e.target.value })}
              className="w-full px-3 py-2 rounded-xl border border-[#E9D5FF] bg-[#FAF5FF] text-sm focus:outline-none focus:ring-2 focus:ring-[#6D28D9]/30"
            />
          </label>

          <label className="space-y-1 text-xs">
            <span className="font-semibold text-[#1F1235]">Current Focus Topic</span>
            <select
              value={form.current_topic_id}
              onChange={(e) => setForm({ ...form, current_topic_id: e.target.value })}
              className="w-full px-3 py-2 rounded-xl border border-[#E9D5FF] bg-[#FAF5FF] text-sm focus:outline-none focus:ring-2 focus:ring-[#6D28D9]/30"
            >
              {topics.map((t) => (
                <option key={t.id} value={t.id}>
                  {t.order_index}. {t.title}
                </option>
              ))}
            </select>
          </label>

          <label className="space-y-1 text-xs">
            <span className="font-semibold text-[#1F1235]">Daily Problem Goal</span>
            <input
              type="number"
              min={1}
              max={50}
              value={form.daily_target_problems}
              onChange={(e) => setForm({ ...form, daily_target_problems: e.target.value })}
              className="w-full px-3 py-2 rounded-xl border border-[#E9D5FF] bg-[#FAF5FF] text-sm focus:outline-none focus:ring-2 focus:ring-[#6D28D9]/30"
            />
          </label>

          <label className="space-y-1 text-xs">
            <span className="font-semibold text-[#1F1235]">Preferred Practice Difficulty</span>
            <select
              value={form.preferred_difficulty}
              onChange={(e) => setForm({ ...form, preferred_difficulty: e.target.value })}
              className="w-full px-3 py-2 rounded-xl border border-[#E9D5FF] bg-[#FAF5FF] text-sm focus:outline-none focus:ring-2 focus:ring-[#6D28D9]/30"
            >
              <option value="Basic">Basic</option>
              <option value="Intermediate">Intermediate</option>
              <option value="Advanced">Advanced</option>
            </select>
          </label>

          <label className="space-y-1 text-xs">
            <span className="font-semibold text-[#1F1235]">Editor Font Size (px)</span>
            <input
              type="number"
              min={11}
              max={24}
              value={form.preferred_editor_font_size}
              onChange={(e) =>
                setForm({ ...form, preferred_editor_font_size: e.target.value })
              }
              className="w-full px-3 py-2 rounded-xl border border-[#E9D5FF] bg-[#FAF5FF] text-sm focus:outline-none focus:ring-2 focus:ring-[#6D28D9]/30"
            />
          </label>
        </div>

        <div className="pt-2">
          <button
            type="submit"
            disabled={saving}
            className="px-5 py-2.5 rounded-xl lb-gradient-primary text-white text-sm font-semibold shadow-soft hover:opacity-95 transition inline-flex items-center gap-2 disabled:opacity-50"
          >
            <Save className="w-4 h-4" />
            {saving ? 'Saving...' : 'Save Settings'}
          </button>
        </div>
      </form>
    </div>
  );
}
