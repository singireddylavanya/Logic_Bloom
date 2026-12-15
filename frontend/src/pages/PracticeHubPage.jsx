import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { ArrowRight, CheckCircle2, Code2, BookOpen } from 'lucide-react';
import { api } from '../services/api';
import { ErrorState, LoadingState, TopicIcon } from '../components/StatusBadges';

export default function PracticeHubPage() {
  const [topics, setTopics] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const load = async () => {
    setLoading(true);
    setError('');
    try {
      const data = await api.getTopics();
      setTopics(data);
    } catch (err) {
      setError(err.message || 'Could not load practice topics.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  if (loading) return <LoadingState message="Loading practice topics..." />;
  if (error) return <ErrorState message={error} onRetry={load} />;

  return (
    <div className="space-y-6">
      <div className="lb-card p-6 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-extrabold text-[#1F1235]">Topic-Specific Practice</h1>
          <p className="text-sm text-[#756681] mt-1">
            Select a topic to practice focused coding problems from Basic to Advanced without distractions.
          </p>
        </div>
        <div className="px-4 py-2 rounded-xl bg-[#EDE9FE] text-[#6D28D9] text-xs font-bold">
          {topics.reduce((sum, t) => sum + (t.total_problems || 0), 0)} Curated Problems
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
        {topics.map((t) => {
          const remaining = Math.max(0, t.total_problems - t.solved_problems);
          const pct = t.total_problems > 0 ? Math.round((t.solved_problems / t.total_problems) * 100) : 0;

          return (
            <div key={t.id} className="lb-card p-5 flex flex-col justify-between hover:shadow-md transition">
              <div>
                <div className="flex items-center justify-between gap-2">
                  <div className="w-10 h-10 rounded-xl bg-[#EDE9FE] text-[#6D28D9] flex items-center justify-center">
                    <TopicIcon name={t.icon_name} className="w-5 h-5" />
                  </div>
                  {t.is_completed ? (
                    <span className="inline-flex items-center gap-1 text-xs font-bold text-[#15803D] bg-emerald-50 px-2.5 py-1 rounded-full">
                      <CheckCircle2 className="w-3.5 h-3.5" /> Completed
                    </span>
                  ) : (
                    <span className="text-xs font-semibold text-[#756681] bg-[#FAF5FF] border border-[#E9D5FF] px-2.5 py-1 rounded-full">
                      {remaining} remaining
                    </span>
                  )}
                </div>

                <h2 className="text-lg font-bold text-[#1F1235] mt-3">{t.title}</h2>
                <p className="text-xs text-[#756681] mt-1 line-clamp-2">{t.description}</p>

                <div className="flex flex-wrap gap-1.5 mt-3 text-[11px]">
                  <span className="px-2 py-0.5 rounded-md bg-emerald-50 text-[#15803D] font-semibold">
                    Basic {t.difficulty_counts?.Basic || 0}
                  </span>
                  <span className="px-2 py-0.5 rounded-md bg-[#EDE9FE] text-[#6D28D9] font-semibold">
                    Intermediate {t.difficulty_counts?.Intermediate || 0}
                  </span>
                  <span className="px-2 py-0.5 rounded-md bg-[#FCE7F3] text-[#BE185D] font-semibold">
                    Advanced {t.difficulty_counts?.Advanced || 0}
                  </span>
                </div>

                <div className="mt-4 space-y-1">
                  <div className="flex justify-between text-xs font-semibold text-[#756681]">
                    <span>
                      {t.solved_problems} / {t.total_problems} Solved
                    </span>
                    <span className="text-[#6D28D9]">{pct}%</span>
                  </div>
                  <div className="h-2 rounded-full bg-[#EDE9FE] overflow-hidden">
                    <div className="h-full lb-gradient-bar rounded-full" style={{ width: `${pct}%` }} />
                  </div>
                </div>
              </div>

              <div className="mt-5 pt-4 border-t border-[#E9D5FF] flex items-center gap-2">
                <Link
                  to={`/learning-path/${t.slug}`}
                  className="px-3 py-2 rounded-xl border border-[#E9D5FF] text-[#6D28D9] text-xs font-semibold hover:bg-[#EDE9FE] transition inline-flex items-center gap-1"
                >
                  <BookOpen className="w-3.5 h-3.5" />
                  Theory
                </Link>
                <Link
                  to={`/practice/${t.slug}`}
                  className="flex-1 py-2 px-3 rounded-xl lb-gradient-primary text-white text-xs font-semibold hover:opacity-95 transition inline-flex items-center justify-center gap-1.5"
                >
                  <Code2 className="w-3.5 h-3.5" />
                  Practice Questions
                  <ArrowRight className="w-3.5 h-3.5" />
                </Link>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
