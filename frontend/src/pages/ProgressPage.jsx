import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  BookCheck,
  CheckCircle2,
  Clock,
  TrendingUp,
  Target,
  ArrowRight,
} from 'lucide-react';
import { api } from '../services/api';
import { ErrorState, LoadingState } from '../components/StatusBadges';
import ActivityHeatmap from '../components/ActivityHeatmap';

const BAR_COLORS = [
  'bg-[#6D28D9]',
  'bg-[#8B5CF6]',
  'bg-[#D946EF]',
  'bg-[#EC4899]',
  'bg-[#7C3AED]',
];

export default function ProgressPage() {
  const [progress, setProgress] = useState(null);
  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const load = async () => {
    setLoading(true);
    setError('');
    try {
      const [prog, res] = await Promise.all([api.getProgress(), api.getResults()]);
      setProgress(prog);
      setResults(res);
    } catch (err) {
      setError(err.message || 'Could not load progress.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  if (loading) return <LoadingState message="Loading your learning progress..." />;
  if (error) return <ErrorState message={error} onRetry={load} />;

  const currentTopic = progress?.current_topic;
  const topics = progress?.topics || [];
  const weekly = progress?.weekly_activity || [];

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-extrabold text-[#1F1235] flex items-center gap-2">
            <TrendingUp className="w-6 h-6 text-[#6D28D9]" />
            Your Progress
          </h1>
          <p className="text-sm text-[#756681] mt-0.5">
            Track completed lessons, solved questions, and weekly consistency.
          </p>
        </div>
        {currentTopic && (
          <Link
            to={`/practice/${currentTopic.slug}`}
            className="px-4 py-2 rounded-xl lb-gradient-primary text-white text-xs font-semibold shadow-soft inline-flex items-center gap-1.5 self-start"
          >
            Current Topic: {currentTopic.title} <ArrowRight className="w-3.5 h-3.5" />
          </Link>
        )}
      </div>

      {/* 4 Top Summary Cards (Matches Reference Bottom-Right) */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="lb-card p-5 flex items-center gap-4">
          <div className="w-11 h-11 rounded-full bg-[#EDE9FE] text-[#6D28D9] flex items-center justify-center shrink-0">
            <Target className="w-5 h-5" />
          </div>
          <div>
            <div className="text-2xl font-extrabold text-[#1F1235]">
              {progress.total_questions}
            </div>
            <div className="text-xs font-medium text-[#756681]">Total Questions</div>
          </div>
        </div>

        <div className="lb-card p-5 flex items-center gap-4">
          <div className="w-11 h-11 rounded-full bg-emerald-50 text-[#15803D] flex items-center justify-center shrink-0">
            <CheckCircle2 className="w-5 h-5" />
          </div>
          <div>
            <div className="text-2xl font-extrabold text-[#15803D]">
              {progress.solved_questions}
            </div>
            <div className="text-xs font-medium text-[#756681]">Solved Questions</div>
          </div>
        </div>

        <div className="lb-card p-5 flex items-center gap-4">
          <div className="w-11 h-11 rounded-full bg-amber-50 text-amber-600 flex items-center justify-center shrink-0">
            <Clock className="w-5 h-5" />
          </div>
          <div>
            <div className="text-2xl font-extrabold text-[#1F1235]">
              {progress.pending_questions}
            </div>
            <div className="text-xs font-medium text-[#756681]">Pending Questions</div>
          </div>
        </div>

        <div className="lb-card p-5 flex items-center gap-4">
          <div className="w-11 h-11 rounded-full bg-[#FCE7F3] text-[#D946EF] flex items-center justify-center shrink-0">
            <BookCheck className="w-5 h-5" />
          </div>
          <div>
            <div className="text-2xl font-extrabold text-[#6D28D9]">
              {progress.completed_lessons} / {progress.total_lessons}
            </div>
            <div className="text-xs font-medium text-[#756681]">Completed Lessons</div>
          </div>
        </div>
      </div>

      {/* Topic-wise Progress & Recent Learning Activity */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        <div className="lb-card p-6 space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="text-base font-bold text-[#1F1235]">Topic-wise Progress</h2>
            <span className="text-xs font-bold text-[#6D28D9]">
              Overall: {progress.overall_percentage}%
            </span>
          </div>

          <div className="space-y-3">
            {topics.map((t, idx) => {
              const pct =
                t.total_problems > 0
                  ? Math.round((t.solved_problems / t.total_problems) * 100)
                  : 0;
              return (
                <div key={t.id} className="grid grid-cols-12 items-center gap-3">
                  <Link
                    to={`/practice/${t.slug}`}
                    className="col-span-5 text-xs font-semibold text-[#1F1235] hover:text-[#6D28D9] truncate"
                  >
                    {t.title}
                  </Link>
                  <div className="col-span-5 h-2.5 rounded-full bg-[#EDE9FE] overflow-hidden">
                    <div
                      className={`h-full rounded-full ${BAR_COLORS[idx % BAR_COLORS.length]}`}
                      style={{ width: `${pct}%` }}
                    />
                  </div>
                  <span className="col-span-2 text-right text-xs font-bold text-[#1F1235]">
                    {pct}%
                  </span>
                </div>
              );
            })}
          </div>
        </div>

        <div className="lb-card p-6 space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="text-base font-bold text-[#1F1235]">Recent Learning Activity</h2>
            <Link to="/results" className="text-xs font-semibold text-[#6D28D9] hover:underline">
              View Results →
            </Link>
          </div>

          {progress.recent_activities.length === 0 ? (
            <div className="py-8 text-center text-xs text-[#756681]">
              No activity recorded yet. Complete a lesson or submit code to populate your timeline.
            </div>
          ) : (
            <div className="space-y-2.5">
              {progress.recent_activities.slice(0, 6).map((act) => (
                <div
                  key={act.id}
                  className="p-3 rounded-xl bg-[#FAF5FF] border border-[#E9D5FF] flex items-center justify-between gap-3"
                >
                  <div className="min-w-0">
                    <div className="text-xs font-bold text-[#1F1235] truncate">{act.title}</div>
                    <div className="text-[11px] text-[#756681]">
                      {new Date(act.created_at).toLocaleString()}
                    </div>
                  </div>
                  {act.status && (
                    <span className="px-2.5 py-0.5 rounded-full text-[11px] font-semibold bg-white border border-[#E9D5FF] text-[#6D28D9] shrink-0">
                      {act.status}
                    </span>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* Weekly Summary & Daily Coding Activity Heatmap */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
        <div className="lb-card p-6 space-y-3">
          <h2 className="text-base font-bold text-[#1F1235]">Weekly Activity (Last 7 Days)</h2>
          <div className="grid grid-cols-7 gap-2 pt-2">
            {weekly.map((d) => (
              <div key={d.date} className="flex flex-col items-center gap-1.5">
                <div className="w-full h-20 rounded-xl bg-[#FAF5FF] border border-[#E9D5FF] flex items-end p-1">
                  <div
                    className="w-full rounded-lg lb-gradient-bar transition-all"
                    style={{ height: `${Math.min(100, (d.count || 0) * 25)}%` }}
                  />
                </div>
                <span className="text-[10px] font-semibold text-[#756681]">{d.weekday}</span>
              </div>
            ))}
          </div>
          <div className="text-xs text-[#756681] pt-1">
            Accuracy so far:{' '}
            <span className="font-bold text-[#6D28D9]">{results?.accuracy_percentage || 0}%</span>
          </div>
        </div>

        <div className="lg:col-span-2 lb-card p-6 space-y-3">
          <h2 className="text-base font-bold text-[#1F1235]">Daily Coding Activity</h2>
          <ActivityHeatmap days={progress?.daily_activity || []} />
        </div>
      </div>
    </div>
  );
}
