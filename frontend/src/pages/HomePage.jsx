import React, { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import {
  ArrowRight,
  Calendar,
  CheckCircle2,
  Clock,
  RefreshCw,
  Rocket,
  Target,
  BookOpen,
  Code2,
} from 'lucide-react';
import { api } from '../services/api';
import { PythonEmblem } from '../components/BrandLogo';
import { ErrorState, LoadingState, TopicIcon } from '../components/StatusBadges';
import ActivityHeatmap from '../components/ActivityHeatmap';

export default function HomePage() {
  const [profile, setProfile] = useState(null);
  const [progress, setProgress] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const navigate = useNavigate();

  const loadData = async () => {
    setLoading(true);
    setError('');
    try {
      const [prof, prog] = await Promise.all([api.getProfile(), api.getProgress()]);
      setProfile(prof);
      setProgress(prog);
    } catch (err) {
      setError(err.message || 'Could not load dashboard data.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  if (loading) return <LoadingState message="Loading your dashboard..." />;
  if (error) return <ErrorState message={error} onRetry={loadData} />;

  const currentTopic = progress?.current_topic;
  const topics = progress?.topics || [];
  const recent = progress?.recent_activities || [];
  const isNewLearner = (progress?.completed_steps || 0) === 0;

  return (
    <div className="space-y-6">
      {/* Top Hero Row (Matches Reference Screenshot Top-Left) */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
        {/* Welcome & Overall Progress Card */}
        <div className="lg:col-span-2 lb-card p-6 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-6">
          <div className="flex-1 w-full space-y-3">
            <div>
              <h1 className="text-2xl sm:text-3xl font-extrabold text-[#1F1235] tracking-tight">
                Welcome back, {profile?.name || 'Learner'}! 👋
              </h1>
              <p className="text-sm text-[#756681] mt-1">
                {isNewLearner
                  ? "Ready to start? Learn Python concepts step by step and build real logic."
                  : "Keep going! Let's build your Python skills step by step."}
              </p>
            </div>

            <div className="pt-2 space-y-2">
              <div className="flex items-baseline justify-between">
                <span className="text-sm font-semibold text-[#1F1235]">
                  Your Python Learning Progress
                </span>
                <span className="text-xs font-medium text-[#756681]">
                  {progress.solved_questions} / {progress.total_questions} solved •{' '}
                  {progress.completed_topics} / {progress.total_topics} topics
                </span>
              </div>

              <div className="flex items-center gap-4">
                <span className="text-3xl font-extrabold text-[#6D28D9]">
                  {progress.overall_percentage}%
                </span>
                <div className="flex-1 h-3 rounded-full bg-[#EDE9FE] overflow-hidden">
                  <div
                    className="h-full rounded-full lb-gradient-bar transition-all duration-500"
                    style={{ width: `${Math.min(100, progress.overall_percentage)}%` }}
                  />
                </div>
              </div>

              <p className="text-xs text-[#756681]">
                {progress.completed_steps} of {progress.total_steps} steps completed (lessons & coding questions)
              </p>
            </div>
          </div>

          <div className="hidden sm:flex items-center justify-center shrink-0 pr-2">
            <PythonEmblem className="w-24 h-24 drop-shadow-sm" />
          </div>
        </div>

        {/* Current Topic Card */}
        <div className="lb-card p-6 flex flex-col justify-between">
          <div>
            <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-[#EDE9FE] text-[#6D28D9] text-xs font-semibold mb-3">
              <RefreshCw className="w-3.5 h-3.5" />
              Current Topic
            </div>
            <h2 className="text-xl font-bold text-[#1F1235]">
              {currentTopic?.title || 'Python Fundamentals'}
            </h2>
            <p className="text-sm text-[#756681] mt-1.5">
              {currentTopic
                ? `Solve ${Math.max(
                    0,
                    currentTopic.total_problems - currentTopic.solved_problems
                  )} more problems to complete this topic.`
                : 'Begin with Topic 1 theory and beginner coding challenges.'}
            </p>
          </div>

          <div className="mt-5 flex flex-col gap-2">
            <button
              onClick={() =>
                navigate(
                  currentTopic
                    ? `/learning-path/${currentTopic.slug}`
                    : '/learning-path'
                )
              }
              className="w-full py-2.5 px-4 rounded-xl lb-gradient-primary text-white text-sm font-semibold shadow-glow hover:opacity-95 transition flex items-center justify-center gap-2"
            >
              <span>{isNewLearner ? 'Start Learning' : 'Continue Learning'}</span>
              <ArrowRight className="w-4 h-4" />
            </button>
            {currentTopic && (
              <Link
                to={`/practice/${currentTopic.slug}`}
                className="w-full py-2 px-4 rounded-xl bg-[#FAF5FF] border border-[#E9D5FF] text-[#6D28D9] text-xs font-semibold hover:bg-[#EDE9FE] transition text-center"
              >
                Jump to {currentTopic.short_title} Practice ({currentTopic.solved_problems}/
                {currentTopic.total_problems})
              </Link>
            )}
          </div>
        </div>
      </div>

      {/* Python Learning Roadmap */}
      <section className="space-y-3">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <span className="p-1.5 rounded-lg bg-[#FCE7F3] text-[#D946EF]">
              <Rocket className="w-4 h-4" />
            </span>
            <h2 className="text-lg font-bold text-[#1F1235]">Python Learning Roadmap</h2>
          </div>
          <Link
            to="/learning-path"
            className="text-xs font-semibold text-[#6D28D9] hover:underline flex items-center gap-1"
          >
            View All 10 Topics <ArrowRight className="w-3.5 h-3.5" />
          </Link>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4">
          {topics.map((topic) => {
            const isCurrent = topic.is_current;
            return (
              <div
                key={topic.id}
                className={`lb-card p-4 flex flex-col justify-between relative transition-all hover:-translate-y-0.5 ${
                  isCurrent
                    ? 'ring-2 ring-[#6D28D9] bg-gradient-to-b from-[#FAF5FF] to-white'
                    : ''
                }`}
              >
                {isCurrent && (
                  <span className="absolute -top-2.5 left-1/2 -translate-x-1/2 px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-[#6D28D9] text-white shadow-sm">
                    Current
                  </span>
                )}

                <div className="text-center space-y-2 pt-1">
                  <div
                    className={`w-10 h-10 mx-auto rounded-xl flex items-center justify-center ${
                      topic.is_completed
                        ? 'bg-emerald-50 text-[#15803D]'
                        : isCurrent
                        ? 'bg-[#6D28D9] text-white'
                        : 'bg-[#EDE9FE] text-[#6D28D9]'
                    }`}
                  >
                    <TopicIcon name={topic.icon_name} className="w-5 h-5" />
                  </div>
                  <h3 className="text-sm font-bold text-[#1F1235] leading-snug min-h-[2.4rem] flex items-center justify-center">
                    {topic.title}
                  </h3>
                  <div className="flex items-center justify-center gap-1.5 text-xs font-semibold text-[#756681]">
                    <span>
                      {topic.solved_problems} / {topic.total_problems}
                    </span>
                    {topic.is_completed && (
                      <CheckCircle2 className="w-3.5 h-3.5 text-[#15803D]" />
                    )}
                  </div>
                </div>

                <div className="mt-4 grid grid-cols-2 gap-2">
                  <Link
                    to={`/learning-path/${topic.slug}`}
                    className="py-1.5 px-2 rounded-lg border border-[#E9D5FF] bg-white text-[#6D28D9] text-xs font-semibold hover:bg-[#EDE9FE] transition flex items-center justify-center gap-1"
                  >
                    <BookOpen className="w-3 h-3" />
                    Theory
                  </Link>
                  <Link
                    to={`/practice/${topic.slug}`}
                    className={`py-1.5 px-2 rounded-lg text-xs font-semibold transition flex items-center justify-center gap-1 ${
                      isCurrent
                        ? 'lb-gradient-primary text-white shadow-sm'
                        : 'bg-[#EDE9FE] text-[#6D28D9] hover:bg-[#DDD6FE]'
                    }`}
                  >
                    <Code2 className="w-3 h-3" />
                    Practice
                  </Link>
                </div>
              </div>
            );
          })}
        </div>
      </section>

      {/* Bottom 3 Cards: Recent Activity, Daily Activity, Goal Plan */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
        {/* Recent Activity */}
        <div className="lb-card p-5 flex flex-col justify-between">
          <div>
            <div className="flex items-center gap-2 mb-3">
              <span className="p-1.5 rounded-lg bg-[#EDE9FE] text-[#6D28D9]">
                <Clock className="w-4 h-4" />
              </span>
              <h3 className="text-sm font-bold text-[#1F1235]">Recent Activity</h3>
            </div>

            {recent.length === 0 ? (
              <div className="py-6 text-center space-y-2">
                <p className="text-sm font-medium text-[#1F1235]">No activity yet</p>
                <p className="text-xs text-[#756681]">
                  Complete a theory lesson or submit your first Python solution to see real progress here.
                </p>
                <Link
                  to="/learning-path/python-fundamentals"
                  className="inline-flex items-center gap-1 text-xs font-semibold text-[#6D28D9] hover:underline pt-1"
                >
                  Open Python Fundamentals <ArrowRight className="w-3 h-3" />
                </Link>
              </div>
            ) : (
              <ul className="space-y-2.5">
                {recent.slice(0, 4).map((act) => (
                  <li
                    key={act.id}
                    className="flex items-start gap-2.5 p-2 rounded-xl bg-[#FAF5FF] border border-[#E9D5FF]/60"
                  >
                    <CheckCircle2
                      className={`w-4 h-4 mt-0.5 shrink-0 ${
                        act.status === 'Accepted' || act.status === 'Completed'
                          ? 'text-[#15803D]'
                          : 'text-[#D946EF]'
                      }`}
                    />
                    <div className="min-w-0 flex-1">
                      <p className="text-xs font-semibold text-[#1F1235] truncate">
                        {act.title}
                      </p>
                      <p className="text-[11px] text-[#756681]">
                        {new Date(act.created_at).toLocaleString()}
                      </p>
                    </div>
                  </li>
                ))}
              </ul>
            )}
          </div>
        </div>

        {/* Daily Activity Heatmap */}
        <div className="lb-card p-5">
          <div className="flex items-center gap-2 mb-3">
            <span className="p-1.5 rounded-lg bg-[#EDE9FE] text-[#6D28D9]">
              <Calendar className="w-4 h-4" />
            </span>
            <h3 className="text-sm font-bold text-[#1F1235]">Daily Activity</h3>
          </div>
          <ActivityHeatmap days={progress?.daily_activity || []} />
        </div>

        {/* Goal Plan */}
        <div className="lb-card p-5 flex flex-col justify-between">
          <div>
            <div className="flex items-center gap-2 mb-3">
              <span className="p-1.5 rounded-lg bg-[#FCE7F3] text-[#D946EF]">
                <Target className="w-4 h-4" />
              </span>
              <h3 className="text-sm font-bold text-[#1F1235]">Goal Plan</h3>
            </div>
            <p className="text-base font-bold text-[#1F1235]">
              {profile?.goal_title || 'Complete Python Fundamentals'}
            </p>
            <p className="text-xs text-[#756681] mt-1">
              Target Date: <span className="font-semibold text-[#6D28D9]">{profile?.goal_target_date}</span>
            </p>
            <p className="text-xs text-[#756681] mt-1">
              Daily Goal: <span className="font-semibold">{profile?.daily_target_problems}</span> problems/day
            </p>
          </div>

          <div className="mt-4 pt-3 border-t border-[#E9D5FF] flex items-center justify-between">
            <span className="text-xs text-[#756681]">
              {progress.total_questions - progress.solved_questions} questions remaining
            </span>
            <Link
              to="/profile"
              className="px-3 py-1.5 rounded-lg bg-[#EDE9FE] text-[#6D28D9] text-xs font-semibold hover:bg-[#DDD6FE] transition"
            >
              Update Goal
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
}
