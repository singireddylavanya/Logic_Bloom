import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { BookOpen, Clock, Code2, CheckCircle2, ArrowRight } from 'lucide-react';
import { api } from '../services/api';
import { ErrorState, LoadingState, TopicIcon } from '../components/StatusBadges';

export default function LearningPathPage() {
  const [topics, setTopics] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const loadTopics = async () => {
    setLoading(true);
    setError('');
    try {
      const data = await api.getTopics();
      setTopics(data);
    } catch (err) {
      setError(err.message || 'Failed to load curriculum.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadTopics();
  }, []);

  if (loading) return <LoadingState message="Loading Python Learning Path..." />;
  if (error) return <ErrorState message={error} onRetry={loadTopics} />;

  return (
    <div className="space-y-6">
      <div className="lb-card p-6 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-extrabold text-[#1F1235]">
            Python Learning Path
          </h1>
          <p className="text-sm text-[#756681] mt-1">
            Master 10 structured topics from Python Fundamentals to DSA Problem Solving — understand concepts first, then practice.
          </p>
        </div>
        <div className="px-4 py-2 rounded-xl bg-[#EDE9FE] text-[#6D28D9] text-xs font-bold shrink-0">
          {topics.length} Topics • {topics.reduce((sum, t) => sum + (t.total_problems || 0), 0)} Problems
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
        {topics.map((topic) => {
          const pct =
            topic.total_problems > 0
              ? Math.round((topic.solved_problems / topic.total_problems) * 100)
              : 0;

          return (
            <div
              key={topic.id}
              className={`lb-card p-5 flex flex-col justify-between transition hover:shadow-md ${
                topic.is_current ? 'ring-2 ring-[#6D28D9]' : ''
              }`}
            >
              <div>
                <div className="flex items-start justify-between gap-3">
                  <div className="flex items-center gap-3">
                    <div className="w-11 h-11 rounded-xl bg-[#EDE9FE] text-[#6D28D9] flex items-center justify-center shrink-0">
                      <TopicIcon name={topic.icon_name} className="w-5 h-5" />
                    </div>
                    <div>
                      <div className="flex items-center gap-2">
                        <span className="text-xs font-bold text-[#6D28D9]">
                          Topic {topic.order_index}
                        </span>
                        {topic.is_current && (
                          <span className="px-2 py-0.5 rounded-full text-[10px] font-bold bg-[#6D28D9] text-white">
                            Current
                          </span>
                        )}
                        {topic.is_completed && (
                          <CheckCircle2 className="w-4 h-4 text-[#15803D]" />
                        )}
                      </div>
                      <h2 className="text-lg font-bold text-[#1F1235]">{topic.title}</h2>
                    </div>
                  </div>
                  <span className="px-2.5 py-1 rounded-full text-xs font-semibold bg-[#FAF5FF] border border-[#E9D5FF] text-[#756681]">
                    {topic.level}
                  </span>
                </div>

                <p className="text-sm text-[#756681] mt-3">{topic.description}</p>

                <div className="flex flex-wrap items-center gap-2 mt-3 text-xs">
                  <span className="px-2 py-0.5 rounded-md bg-emerald-50 text-[#15803D] font-medium">
                    Basic: {topic.difficulty_counts?.Basic || 0}
                  </span>
                  <span className="px-2 py-0.5 rounded-md bg-[#EDE9FE] text-[#6D28D9] font-medium">
                    Intermediate: {topic.difficulty_counts?.Intermediate || 0}
                  </span>
                  <span className="px-2 py-0.5 rounded-md bg-[#FCE7F3] text-[#BE185D] font-medium">
                    Advanced: {topic.difficulty_counts?.Advanced || 0}
                  </span>
                  <span className="ml-auto flex items-center gap-1 text-[#756681]">
                    <Clock className="w-3.5 h-3.5" />~{topic.estimated_hours}h
                  </span>
                </div>

                <div className="mt-4 space-y-1">
                  <div className="flex justify-between text-xs font-medium text-[#756681]">
                    <span>
                      Theory: {topic.completed_lessons}/{topic.total_lessons} • Solved:{' '}
                      {topic.solved_problems}/{topic.total_problems}
                    </span>
                    <span className="text-[#6D28D9] font-bold">{pct}%</span>
                  </div>
                  <div className="h-2 rounded-full bg-[#EDE9FE] overflow-hidden">
                    <div
                      className="h-full lb-gradient-bar rounded-full"
                      style={{ width: `${pct}%` }}
                    />
                  </div>
                </div>
              </div>

              <div className="mt-5 pt-4 border-t border-[#E9D5FF] flex items-center gap-3">
                <Link
                  to={`/learning-path/${topic.slug}`}
                  className="flex-1 py-2 px-3 rounded-xl border border-[#E9D5FF] bg-white text-[#6D28D9] text-xs font-semibold hover:bg-[#EDE9FE] transition flex items-center justify-center gap-1.5"
                >
                  <BookOpen className="w-3.5 h-3.5" />
                  Read Theory
                </Link>
                <Link
                  to={`/practice/${topic.slug}`}
                  className="flex-1 py-2 px-3 rounded-xl lb-gradient-primary text-white text-xs font-semibold hover:opacity-95 transition flex items-center justify-center gap-1.5"
                >
                  <Code2 className="w-3.5 h-3.5" />
                  Practice ({topic.total_problems})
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
