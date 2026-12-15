import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  CheckCircle2,
  ClipboardCheck,
  Clock,
  Percent,
  XCircle,
  ArrowRight,
} from 'lucide-react';
import { api } from '../services/api';
import {
  DifficultyBadge,
  ErrorState,
  LoadingState,
  VerdictBadge,
} from '../components/StatusBadges';

export default function ResultsPage() {
  const [results, setResults] = useState(null);
  const [verdictFilter, setVerdictFilter] = useState('All');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const load = async () => {
    setLoading(true);
    setError('');
    try {
      const data = await api.getResults();
      setResults(data);
    } catch (err) {
      setError(err.message || 'Failed to load results.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  if (loading) return <LoadingState message="Loading results & submission history..." />;
  if (error) return <ErrorState message={error} onRetry={load} />;

  const filteredSubmissions = (results?.recent_submissions || []).filter((s) =>
    verdictFilter === 'All' ? true : s.verdict === verdictFilter
  );

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-extrabold text-[#1F1235] flex items-center gap-2">
            <ClipboardCheck className="w-6 h-6 text-[#6D28D9]" />
            Results & Submission History
          </h1>
          <p className="text-sm text-[#756681] mt-0.5">
            Real database metrics from your Python problem submissions.
          </p>
        </div>
        <div className="px-4 py-2 rounded-xl bg-white border border-[#E9D5FF] text-xs font-bold text-[#6D28D9]">
          Learning Progress: {results.learning_progress_percentage}%
        </div>
      </div>

      {/* Summary Metric Cards */}
      <div className="grid grid-cols-2 lg:grid-cols-5 gap-4">
        <div className="lb-card p-4">
          <div className="text-xs font-semibold text-[#756681]">Attempted</div>
          <div className="text-2xl font-extrabold text-[#1F1235] mt-1">
            {results.total_attempted}
          </div>
          <div className="text-[11px] text-[#756681] mt-0.5">
            of {results.total_questions} questions
          </div>
        </div>

        <div className="lb-card p-4">
          <div className="text-xs font-semibold text-[#15803D] flex items-center gap-1">
            <CheckCircle2 className="w-3.5 h-3.5" /> Solved
          </div>
          <div className="text-2xl font-extrabold text-[#15803D] mt-1">
            {results.solved_questions}
          </div>
          <div className="text-[11px] text-[#756681] mt-0.5">Unique problems passed</div>
        </div>

        <div className="lb-card p-4">
          <div className="text-xs font-semibold text-[#6D28D9]">Accepted Runs</div>
          <div className="text-2xl font-extrabold text-[#6D28D9] mt-1">
            {results.accepted_submissions}
          </div>
          <div className="text-[11px] text-[#756681] mt-0.5">
            of {results.total_submissions} total runs
          </div>
        </div>

        <div className="lb-card p-4">
          <div className="text-xs font-semibold text-[#DC2626] flex items-center gap-1">
            <XCircle className="w-3.5 h-3.5" /> Wrong Answers
          </div>
          <div className="text-2xl font-extrabold text-[#DC2626] mt-1">
            {results.wrong_answers}
          </div>
          <div className="text-[11px] text-[#756681] mt-0.5">
            Other errors: {results.other_errors}
          </div>
        </div>

        <div className="lb-card p-4 col-span-2 lg:col-span-1">
          <div className="text-xs font-semibold text-[#756681] flex items-center gap-1">
            <Percent className="w-3.5 h-3.5 text-[#D946EF]" /> Accuracy
          </div>
          <div className="text-2xl font-extrabold text-[#1F1235] mt-1">
            {results.accuracy_percentage}%
          </div>
          <div className="text-[11px] text-[#756681] mt-0.5">Accepted / Total</div>
        </div>
      </div>

      {/* Topic-wise & Difficulty-wise Performance */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
        <div className="lg:col-span-2 lb-card p-5 space-y-3">
          <h2 className="text-base font-bold text-[#1F1235]">Topic-wise Performance</h2>
          <div className="space-y-2.5">
            {results.topic_performance.map((t) => (
              <div key={t.topic_id} className="space-y-1">
                <div className="flex items-center justify-between text-xs">
                  <span className="font-semibold text-[#1F1235]">{t.topic_title}</span>
                  <span className="text-[#756681] font-medium">
                    {t.solved}/{t.total} solved ({t.percentage}%)
                  </span>
                </div>
                <div className="h-2 rounded-full bg-[#EDE9FE] overflow-hidden">
                  <div
                    className="h-full lb-gradient-bar rounded-full"
                    style={{ width: `${t.percentage}%` }}
                  />
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="lb-card p-5 space-y-4">
          <h2 className="text-base font-bold text-[#1F1235]">Difficulty Breakdown</h2>
          <div className="space-y-3">
            {results.difficulty_performance.map((d) => (
              <div
                key={d.difficulty}
                className="p-3.5 rounded-xl bg-[#FAF5FF] border border-[#E9D5FF] space-y-2"
              >
                <div className="flex items-center justify-between">
                  <DifficultyBadge difficulty={d.difficulty} />
                  <span className="text-xs font-bold text-[#1F1235]">
                    {d.solved} / {d.total} ({d.percentage}%)
                  </span>
                </div>
                <div className="h-2 rounded-full bg-[#EDE9FE] overflow-hidden">
                  <div
                    className="h-full lb-gradient-bar rounded-full"
                    style={{ width: `${d.percentage}%` }}
                  />
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Recent Submissions & Question History */}
      <div className="lb-card p-5 space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <h2 className="text-base font-bold text-[#1F1235] flex items-center gap-2">
            <Clock className="w-4 h-4 text-[#6D28D9]" />
            Recent Submissions
          </h2>
          <div className="flex flex-wrap gap-1.5">
            {['All', 'Accepted', 'Wrong Answer', 'Runtime Error', 'Compilation Error', 'Time Limit Exceeded'].map((v) => (
              <button
                key={v}
                onClick={() => setVerdictFilter(v)}
                className={`px-3 py-1 rounded-xl text-xs font-semibold transition ${
                  verdictFilter === v
                    ? 'lb-gradient-primary text-white'
                    : 'bg-[#FAF5FF] border border-[#E9D5FF] text-[#756681]'
                }`}
              >
                {v}
              </button>
            ))}
          </div>
        </div>

        {filteredSubmissions.length === 0 ? (
          <div className="py-10 text-center space-y-2">
            <p className="text-sm font-bold text-[#1F1235]">No submissions recorded yet</p>
            <p className="text-xs text-[#756681]">
              Submit a Python solution in the Coding Workspace to track verdicts and test case scores.
            </p>
            <Link
              to="/practice/python-fundamentals"
              className="inline-flex items-center gap-1 mt-2 px-4 py-2 rounded-xl lb-gradient-primary text-white text-xs font-semibold"
            >
              Start Practicing <ArrowRight className="w-3.5 h-3.5" />
            </Link>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse text-xs">
              <thead>
                <tr className="border-b border-[#E9D5FF] text-[#756681] uppercase">
                  <th className="py-2.5 px-3">Problem</th>
                  <th className="py-2.5 px-3">Topic</th>
                  <th className="py-2.5 px-3">Difficulty</th>
                  <th className="py-2.5 px-3">Verdict</th>
                  <th className="py-2.5 px-3">Cases</th>
                  <th className="py-2.5 px-3">Submitted</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#E9D5FF]/60">
                {filteredSubmissions.map((s) => (
                  <tr key={s.id} className="hover:bg-[#FAF5FF]">
                    <td className="py-2.5 px-3 font-bold">
                      <Link
                        to={`/workspace/${s.problem_id}`}
                        className="text-[#6D28D9] hover:underline"
                      >
                        {s.question_code} — {s.problem_title}
                      </Link>
                    </td>
                    <td className="py-2.5 px-3 text-[#756681]">{s.topic_title}</td>
                    <td className="py-2.5 px-3">
                      <DifficultyBadge difficulty={s.difficulty} />
                    </td>
                    <td className="py-2.5 px-3">
                      <VerdictBadge verdict={s.verdict} />
                    </td>
                    <td className="py-2.5 px-3 font-mono">
                      {s.passed_cases}/{s.total_cases}
                    </td>
                    <td className="py-2.5 px-3 text-[#756681]">
                      {new Date(s.created_at).toLocaleString()}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
