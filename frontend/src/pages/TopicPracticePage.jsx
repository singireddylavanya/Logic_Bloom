import React, { useEffect, useState } from 'react';
import { Link, useNavigate, useParams, useSearchParams } from 'react-router-dom';
import {
  ArrowLeft,
  ArrowRight,
  BookOpen,
  CheckCircle2,
  Circle,
  Search,
} from 'lucide-react';
import { api } from '../services/api';
import {
  DifficultyBadge,
  ErrorState,
  LoadingState,
  TopicIcon,
  VerdictBadge,
} from '../components/StatusBadges';

const DIFFICULTIES = ['All', 'Basic', 'Intermediate', 'Advanced'];

export default function TopicPracticePage() {
  const { topicSlug } = useParams();
  const [searchParams, setSearchParams] = useSearchParams();
  const navigate = useNavigate();

  const difficulty = searchParams.get('difficulty') || 'All';
  const searchQuery = searchParams.get('q') || '';

  const [topic, setTopic] = useState(null);
  const [problems, setProblems] = useState([]);
  const [searchInput, setSearchInput] = useState(searchQuery);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const loadTopicAndProblems = async () => {
    setLoading(true);
    setError('');
    try {
      const [topicData, probList] = await Promise.all([
        api.getTopic(topicSlug),
        api.getTopicProblems(topicSlug, { difficulty, search: searchQuery }),
      ]);
      setTopic(topicData);
      setProblems(probList);
    } catch (err) {
      setError(err.message || 'Failed to load topic problems.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadTopicAndProblems();
  }, [topicSlug, difficulty, searchQuery]);

  const setDifficulty = (diff) => {
    const next = new URLSearchParams(searchParams);
    if (diff === 'All') next.delete('difficulty');
    else next.set('difficulty', diff);
    setSearchParams(next);
  };

  const handleSearchSubmit = (e) => {
    e.preventDefault();
    const next = new URLSearchParams(searchParams);
    if (!searchInput.trim()) next.delete('q');
    else next.set('q', searchInput.trim());
    setSearchParams(next);
  };

  if (loading && !topic) return <LoadingState message="Loading topic questions..." />;
  if (error) return <ErrorState message={error} onRetry={loadTopicAndProblems} />;

  const total = topic?.total_problems || 0;
  const solved = topic?.solved_problems || 0;
  const remaining = Math.max(0, total - solved);

  const firstUnsolved = problems.find((p) => !p.solved) || problems[0];

  return (
    <div className="space-y-5">
      <div className="flex items-center justify-between flex-wrap gap-3">
        <Link
          to="/practice"
          className="inline-flex items-center gap-1.5 text-sm font-semibold text-[#6D28D9] hover:underline"
        >
          <ArrowLeft className="w-4 h-4" />
          All Practice Topics
        </Link>
        <Link
          to={`/learning-path/${topicSlug}`}
          className="inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-xl bg-white border border-[#E9D5FF] text-xs font-semibold text-[#6D28D9] hover:bg-[#EDE9FE]"
        >
          <BookOpen className="w-3.5 h-3.5" />
          Review {topic?.short_title} Theory
        </Link>
      </div>

      {/* Topic Header & Stats */}
      <div className="lb-card p-6 bg-gradient-to-r from-[#EDE9FE]/60 via-white to-[#FCE7F3]/40">
        <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-5">
          <div className="flex items-start gap-4">
            <div className="w-12 h-12 rounded-2xl bg-[#6D28D9] text-white flex items-center justify-center shrink-0">
              <TopicIcon name={topic?.icon_name} className="w-6 h-6" />
            </div>
            <div>
              <h1 className="text-2xl font-extrabold text-[#1F1235]">{topic?.title}</h1>
              <p className="text-sm text-[#756681] mt-1">{topic?.description}</p>
            </div>
          </div>

          <div className="grid grid-cols-3 gap-3 shrink-0">
            <div className="px-4 py-2.5 rounded-xl bg-white border border-[#E9D5FF] text-center">
              <div className="text-lg font-extrabold text-[#1F1235]">{total}</div>
              <div className="text-[11px] font-semibold text-[#756681]">Total</div>
            </div>
            <div className="px-4 py-2.5 rounded-xl bg-emerald-50 border border-emerald-200 text-center">
              <div className="text-lg font-extrabold text-[#15803D]">{solved}</div>
              <div className="text-[11px] font-semibold text-[#15803D]">Solved</div>
            </div>
            <div className="px-4 py-2.5 rounded-xl bg-[#EDE9FE] border border-[#E9D5FF] text-center">
              <div className="text-lg font-extrabold text-[#6D28D9]">{remaining}</div>
              <div className="text-[11px] font-semibold text-[#6D28D9]">Remaining</div>
            </div>
          </div>
        </div>
      </div>

      {/* Filters & Search */}
      <div className="lb-card p-4 flex flex-col sm:flex-row items-stretch sm:items-center justify-between gap-3">
        <div className="flex flex-wrap items-center gap-2">
          {DIFFICULTIES.map((d) => {
            const count =
              d === 'All'
                ? total
                : topic?.difficulty_counts?.[d] ?? 0;
            return (
              <button
                key={d}
                onClick={() => setDifficulty(d)}
                className={`px-3.5 py-1.5 rounded-xl text-xs font-semibold transition ${
                  difficulty === d
                    ? 'lb-gradient-primary text-white shadow-soft'
                    : 'bg-[#FAF5FF] border border-[#E9D5FF] text-[#756681] hover:text-[#6D28D9]'
                }`}
              >
                {d} ({count})
              </button>
            );
          })}
        </div>

        <form onSubmit={handleSearchSubmit} className="flex items-center gap-2">
          <div className="relative flex-1 sm:w-64">
            <Search className="w-4 h-4 text-[#756681] absolute left-3 top-1/2 -translate-y-1/2" />
            <input
              type="text"
              value={searchInput}
              onChange={(e) => setSearchInput(e.target.value)}
              placeholder="Search question title or ID..."
              className="w-full pl-9 pr-3 py-2 rounded-xl border border-[#E9D5FF] bg-[#FAF5FF] text-xs focus:outline-none focus:ring-2 focus:ring-[#6D28D9]/30"
            />
          </div>
          <button
            type="submit"
            className="px-3.5 py-2 rounded-xl bg-[#EDE9FE] text-[#6D28D9] text-xs font-semibold hover:bg-[#DDD6FE]"
          >
            Search
          </button>
          {firstUnsolved && (
            <button
              type="button"
              onClick={() => navigate(`/workspace/${firstUnsolved.id}`)}
              className="px-4 py-2 rounded-xl lb-gradient-primary text-white text-xs font-semibold shadow-soft inline-flex items-center gap-1"
            >
              Start Practice <ArrowRight className="w-3.5 h-3.5" />
            </button>
          )}
        </form>
      </div>

      {/* Topic-Specific Question List */}
      <div className="lb-card overflow-hidden">
        {loading ? (
          <LoadingState message="Filtering questions..." />
        ) : problems.length === 0 ? (
          <div className="p-10 text-center space-y-2">
            <p className="text-sm font-bold text-[#1F1235]">No matching questions found</p>
            <p className="text-xs text-[#756681]">
              Try clearing your search filter or switching difficulty tabs.
            </p>
            <button
              onClick={() => {
                setSearchInput('');
                setSearchParams({});
              }}
              className="mt-2 px-4 py-1.5 rounded-xl bg-[#EDE9FE] text-[#6D28D9] text-xs font-semibold"
            >
              Reset Filters
            </button>
          </div>
        ) : (
          <div className="divide-y divide-[#E9D5FF]">
            {problems.map((p) => (
              <div
                key={p.id}
                className="p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-3 hover:bg-[#FAF5FF] transition"
              >
                <div className="flex items-start sm:items-center gap-3 min-w-0">
                  {p.solved ? (
                    <CheckCircle2 className="w-5 h-5 text-[#15803D] shrink-0" />
                  ) : (
                    <Circle className="w-5 h-5 text-[#D8B4FE] shrink-0" />
                  )}
                  <div className="min-w-0">
                    <div className="flex items-center gap-2 flex-wrap">
                      <span className="text-xs font-mono font-semibold text-[#6D28D9]">
                        {p.question_code}
                      </span>
                      <Link
                        to={`/workspace/${p.id}`}
                        className="text-sm font-bold text-[#1F1235] hover:text-[#6D28D9] transition truncate"
                      >
                        {p.title}
                      </Link>
                    </div>
                    <div className="flex flex-wrap items-center gap-1.5 mt-1">
                      {(p.related_concepts || []).map((c, idx) => (
                        <span
                          key={idx}
                          className="text-[11px] px-2 py-0.5 rounded-md bg-[#FAF5FF] border border-[#E9D5FF] text-[#756681]"
                        >
                          {c}
                        </span>
                      ))}
                    </div>
                  </div>
                </div>

                <div className="flex items-center gap-3 shrink-0 pl-8 sm:pl-0">
                  {p.last_verdict && <VerdictBadge verdict={p.last_verdict} />}
                  <DifficultyBadge difficulty={p.difficulty} />
                  <Link
                    to={`/workspace/${p.id}`}
                    className="px-3.5 py-1.5 rounded-xl bg-[#EDE9FE] text-[#6D28D9] text-xs font-semibold hover:bg-[#6D28D9] hover:text-white transition inline-flex items-center gap-1"
                  >
                    Start Practice <ArrowRight className="w-3.5 h-3.5" />
                  </Link>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
