import React, { useEffect, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import {
  ArrowLeft,
  ArrowRight,
  BookOpen,
  CheckCircle2,
  Code2,
  Cpu,
  HelpCircle,
  Info,
  Layers,
  Lightbulb,
  MessageSquareText,
  PlayCircle,
  Table,
  AlertTriangle,
  Globe,
  Bug,
} from 'lucide-react';
import { api } from '../services/api';
import { DifficultyBadge, ErrorState, LoadingState } from '../components/StatusBadges';

const TABS = [
  { id: 'theory', label: 'Theory', icon: BookOpen },
  { id: 'examples', label: 'Examples', icon: PlayCircle },
  { id: 'dryrun', label: 'Dry Run', icon: Table },
  { id: 'mistakes', label: 'Common Mistakes', icon: Info },
  { id: 'check', label: 'Knowledge Check', icon: HelpCircle },
  { id: 'practice', label: 'Practice Questions', icon: Code2 },
];

function InlineCodeText({ text }) {
  if (!text) return null;
  const parts = String(text).split(/(`[^`]+`)/g);
  return (
    <>
      {parts.map((part, idx) =>
        part.startsWith('`') && part.endsWith('`') && part.length >= 2 ? (
          <code
            key={idx}
            className="px-1.5 py-0.5 mx-0.5 rounded bg-[#EDE9FE] text-[#5B21B6] font-mono text-[0.88em]"
          >
            {part.slice(1, -1)}
          </code>
        ) : (
          <React.Fragment key={idx}>{part}</React.Fragment>
        )
      )}
    </>
  );
}

export default function TheoryPage() {
  const { topicSlug } = useParams();
  const navigate = useNavigate();

  const [topic, setTopic] = useState(null);
  const [lessons, setLessons] = useState([]);
  const [topicProblems, setTopicProblems] = useState([]);
  const [lessonIdx, setLessonIdx] = useState(0);
  const [activeTab, setActiveTab] = useState('theory');
  const [answers, setAnswers] = useState({});
  const [submittedQuiz, setSubmittedQuiz] = useState(false);
  const [savingComplete, setSavingComplete] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const loadTopicTheory = async () => {
    setLoading(true);
    setError('');
    try {
      const [topicData, lessonData, problemData] = await Promise.all([
        api.getTopic(topicSlug),
        api.getTopicLessons(topicSlug),
        api.getTopicProblems(topicSlug),
      ]);
      setTopic(topicData);
      setLessons(lessonData);
      setTopicProblems(problemData || []);
      setLessonIdx(0);
      setActiveTab('theory');
      setAnswers({});
      setSubmittedQuiz(false);
    } catch (err) {
      setError(err.message || 'Unable to load theory lesson.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadTopicTheory();
  }, [topicSlug]);

  if (loading) return <LoadingState message="Loading theory lesson..." />;
  if (error) return <ErrorState message={error} onRetry={loadTopicTheory} />;
  if (!lessons.length) {
    return (
      <div className="lb-card p-8 text-center space-y-3">
        <p className="text-base font-bold text-[#1F1235]">No lessons found for this topic.</p>
        <Link to="/learning-path" className="text-sm font-semibold text-[#6D28D9] underline">
          Back to Roadmap
        </Link>
      </div>
    );
  }

  const lesson = lessons[lessonIdx];

  const handleMarkComplete = async (score = null) => {
    setSavingComplete(true);
    try {
      await api.completeLesson(lesson.id, score);
      setLessons((prev) =>
        prev.map((l, idx) =>
          idx === lessonIdx ? { ...l, is_completed: true, quiz_score: score ?? l.quiz_score } : l
        )
      );
    } finally {
      setSavingComplete(false);
    }
  };

  const handleQuizSubmit = async () => {
    const questions = lesson.knowledge_check || [];
    if (!questions.length) return;
    let correct = 0;
    questions.forEach((q, idx) => {
      if (answers[idx] === q.correct_index) correct += 1;
    });
    const score = Math.round((correct / questions.length) * 100);
    setSubmittedQuiz(true);
    await handleMarkComplete(score);
  };

  return (
    <div className="space-y-5">
      {/* Top Breadcrumb */}
      <div className="flex items-center justify-between flex-wrap gap-3">
        <Link
          to="/learning-path"
          className="inline-flex items-center gap-1.5 text-sm font-semibold text-[#6D28D9] hover:underline"
        >
          <ArrowLeft className="w-4 h-4" />
          Back to Roadmap
        </Link>

        {lessons.length > 1 && (
          <div className="flex items-center gap-2">
            {lessons.map((l, idx) => (
              <button
                key={l.id}
                onClick={() => {
                  setLessonIdx(idx);
                  setAnswers({});
                  setSubmittedQuiz(false);
                }}
                className={`px-3 py-1 rounded-full text-xs font-semibold border transition ${
                  idx === lessonIdx
                    ? 'bg-[#6D28D9] text-white border-[#6D28D9]'
                    : 'bg-white text-[#756681] border-[#E9D5FF] hover:bg-[#EDE9FE]'
                }`}
              >
                Lesson {idx + 1}
                {l.is_completed ? ' ✓' : ''}
              </button>
            ))}
          </div>
        )}
      </div>

      {/* Topic Header Banner (Matches Reference Top-Right) */}
      <div className="lb-card p-6 bg-gradient-to-r from-[#EDE9FE]/70 via-white to-[#FCE7F3]/50 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div className="flex items-start gap-4">
          <div className="w-12 h-12 rounded-2xl bg-[#6D28D9] text-white flex items-center justify-center shrink-0 shadow-soft">
            <BookOpen className="w-6 h-6" />
          </div>
          <div>
            <div className="text-xs font-bold uppercase tracking-wider text-[#6D28D9]">
              {topic?.title} • Lesson {lessonIdx + 1} of {lessons.length}
            </div>
            <h1 className="text-2xl font-extrabold text-[#1F1235] mt-0.5">
              {lesson.title}
            </h1>
            <p className="text-sm text-[#756681] mt-0.5">{lesson.subtitle}</p>
          </div>
        </div>

        <div className="flex items-center gap-3 shrink-0">
          <span className="px-3 py-1.5 rounded-xl bg-amber-50 border border-amber-200 text-amber-800 text-xs font-bold">
            Level: {lesson.level}
          </span>
          <button
            onClick={() => navigate(`/practice/${topicSlug}`)}
            className="px-4 py-2 rounded-xl lb-gradient-primary text-white text-xs font-semibold shadow-glow hover:opacity-95 transition flex items-center gap-1.5"
          >
            <Code2 className="w-4 h-4" />
            Practice ({topic?.total_problems || 0})
          </button>
        </div>
      </div>

      {/* Pill Tab Navigation */}
      <div className="lb-card p-2 flex flex-wrap items-center gap-2">
        {TABS.map(({ id, label, icon: Icon }) => (
          <button
            key={id}
            onClick={() => setActiveTab(id)}
            className={`flex items-center gap-2 px-4 py-2 rounded-xl text-sm font-semibold transition ${
              activeTab === id
                ? 'lb-gradient-primary text-white shadow-soft'
                : 'text-[#756681] hover:bg-[#FAF5FF] hover:text-[#6D28D9]'
            }`}
          >
            <Icon className="w-4 h-4" />
            <span>{label}</span>
          </button>
        ))}

        <button
          onClick={() => navigate(`/practice/${topicSlug}`)}
          className="ml-auto flex items-center gap-1.5 px-4 py-2 rounded-xl bg-[#FCE7F3] text-[#BE185D] text-sm font-semibold hover:bg-pink-200/70 transition"
        >
          <Code2 className="w-4 h-4" />
          Go to Practice Questions
        </button>
      </div>

      {/* Tab Content */}
      {activeTab === 'theory' && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
          {/* Left Column: Introduction, Definition, Why, Where, Syntax */}
          <div className="lb-card p-6 space-y-5">
            <div>
              <h2 className="text-lg font-bold text-[#1F1235] flex items-center gap-2">
                <Lightbulb className="w-5 h-5 text-[#6D28D9]" />
                Introduction & Definition
              </h2>
              <p className="text-sm text-[#756681] mt-2 leading-relaxed">
                <InlineCodeText text={lesson.introduction} />
              </p>
              <div className="mt-3 p-3.5 rounded-xl bg-[#FAF5FF] border border-[#E9D5FF] text-sm text-[#1F1235] leading-relaxed">
                <InlineCodeText text={lesson.definition} />
              </div>
            </div>

            <div>
              <h3 className="text-sm font-bold text-[#1F1235] mb-2">Why do we use it?</h3>
              <ul className="space-y-2">
                {lesson.why_used.map((item, i) => (
                  <li key={i} className="flex items-start gap-2 text-sm text-[#1F1235]">
                    <CheckCircle2 className="w-4 h-4 text-[#15803D] shrink-0 mt-0.5" />
                    <span><InlineCodeText text={item} /></span>
                  </li>
                ))}
              </ul>
            </div>

            <div>
              <h3 className="text-sm font-bold text-[#1F1235] mb-2">Where is it used?</h3>
              <ul className="space-y-1.5 list-disc list-inside text-sm text-[#756681]">
                {lesson.where_used.map((item, i) => (
                  <li key={i}><InlineCodeText text={item} /></li>
                ))}
              </ul>
            </div>

            {lesson.how_it_works && (
              <div>
                <h3 className="text-sm font-bold text-[#1F1235] mb-2 flex items-center gap-1.5">
                  <Cpu className="w-4 h-4 text-[#6D28D9]" />
                  How It Works Internally
                </h3>
                <p className="text-xs text-[#756681] leading-relaxed p-3.5 rounded-xl bg-[#FAF5FF] border border-[#E9D5FF]">
                  <InlineCodeText text={lesson.how_it_works} />
                </p>
              </div>
            )}

            {lesson.subtopics?.length > 0 && (
              <div>
                <h3 className="text-sm font-bold text-[#1F1235] mb-2 flex items-center gap-1.5">
                  <Layers className="w-4 h-4 text-[#D946EF]" />
                  Subtopic Explanations
                </h3>
                <div className="space-y-2.5">
                  {lesson.subtopics.map((sub, i) => (
                    <div key={i} className="p-3.5 rounded-xl bg-[#FAF5FF] border border-[#E9D5FF] space-y-1.5">
                      <div className="text-xs font-bold text-[#6D28D9]">{sub.title}</div>
                      <p className="text-xs text-[#756681]"><InlineCodeText text={sub.summary} /></p>
                      {sub.code && (
                        <pre className="p-2.5 rounded-lg bg-[#18181B] text-purple-100 font-mono text-[11px] overflow-x-auto">
                          <code>{sub.code}</code>
                        </pre>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            )}

            {lesson.types_classifications?.length > 0 && (
              <div>
                <h3 className="text-sm font-bold text-[#1F1235] mb-2">Types & Classifications</h3>
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
                  {lesson.types_classifications.map((tc, i) => (
                    <div key={i} className="p-3 rounded-xl bg-white border border-[#E9D5FF] text-xs space-y-1">
                      <div className="font-bold text-[#6D28D9]">{tc.type}</div>
                      <div className="text-[#756681]"><InlineCodeText text={tc.description} /></div>
                      <code className="block font-mono text-[11px] text-[#1F1235] bg-[#FAF5FF] px-2 py-1 rounded">
                        {tc.example}
                      </code>
                    </div>
                  ))}
                </div>
              </div>
            )}

            <div>
              <h3 className="text-sm font-bold text-[#1F1235] mb-2">Syntax</h3>
              <pre className="p-4 rounded-xl bg-[#18181B] text-purple-100 font-mono text-xs sm:text-sm overflow-x-auto leading-relaxed">
                <code>{lesson.syntax}</code>
              </pre>
            </div>

            {lesson.line_by_line?.length > 0 && (
              <div>
                <h3 className="text-sm font-bold text-[#1F1235] mb-2">Line-by-Line Code Explanation</h3>
                <div className="space-y-1.5">
                  {lesson.line_by_line.map((row, i) => (
                    <div key={i} className="p-2.5 rounded-xl bg-[#FAF5FF] border border-[#E9D5FF] text-xs space-y-0.5">
                      <code className="font-mono font-semibold text-[#6D28D9]">{row.line}</code>
                      <p className="text-[#756681]"><InlineCodeText text={row.explanation} /></p>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>

          {/* Right Column: Featured Example, Expected Output, Comparisons, Real-World Apps */}
          <div className="space-y-5">
            {lesson.examples?.[0] && (
              <div className="lb-card p-6 space-y-4">
                <div>
                  <h2 className="text-lg font-bold text-[#1F1235]">
                    Example: {lesson.examples[0].title}
                  </h2>
                  <p className="text-xs text-[#756681] mt-1">
                    <InlineCodeText text={lesson.examples[0].explanation} />
                  </p>
                </div>

                <pre className="p-4 rounded-xl bg-[#18181B] text-emerald-300 font-mono text-xs sm:text-sm overflow-x-auto leading-relaxed">
                  <code>{lesson.examples[0].code}</code>
                </pre>

                <div>
                  <div className="text-xs font-bold uppercase tracking-wider text-[#756681] mb-1.5">
                    Expected Output:
                  </div>
                  <pre className="p-3.5 rounded-xl bg-[#FAF5FF] border border-[#E9D5FF] font-mono text-xs sm:text-sm text-[#1F1235] whitespace-pre-wrap">
                    {lesson.examples[0].output || lesson.expected_output}
                  </pre>
                </div>
              </div>
            )}

            {/* Comparison & Real-world Applications */}
            <div className="lb-card p-6 space-y-4">
              {lesson.comparisons?.length > 0 && (
                <div>
                  <h3 className="text-sm font-bold text-[#1F1235] mb-2">
                    Comparison With Related Concepts
                  </h3>
                  <div className="space-y-2">
                    {lesson.comparisons.map((c, idx) => (
                      <div
                        key={idx}
                        className="p-3 rounded-xl bg-[#FAF5FF] border border-[#E9D5FF] text-xs space-y-1"
                      >
                        <div className="font-bold text-[#6D28D9]">
                          {c.concept_a} vs {c.concept_b}
                        </div>
                        <div className="text-[#1F1235]">{c.difference}</div>
                        <div className="text-[#756681]">When to use: {c.when_to_use}</div>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {lesson.real_world_apps?.length > 0 && (
                <div>
                  <h3 className="text-sm font-bold text-[#1F1235] mb-2 flex items-center gap-1.5">
                    <Globe className="w-4 h-4 text-[#D946EF]" />
                    Real-World Applications
                  </h3>
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
                    {lesson.real_world_apps.map((app, idx) => (
                      <div
                        key={idx}
                        className="p-3 rounded-xl bg-[#FCE7F3]/50 border border-pink-200 text-xs"
                      >
                        <div className="font-bold text-[#9D174D]">{app.domain}</div>
                        <div className="text-[#1F1235] mt-0.5">{app.use_case}</div>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {lesson.interview_questions?.length > 0 && (
                <div>
                  <h3 className="text-sm font-bold text-[#1F1235] mb-2 flex items-center gap-1.5">
                    <MessageSquareText className="w-4 h-4 text-[#6D28D9]" />
                    Interview Questions
                  </h3>
                  <div className="space-y-2">
                    {lesson.interview_questions.map((iq, idx) => (
                      <div
                        key={idx}
                        className="p-3 rounded-xl bg-[#FAF5FF] border border-[#E9D5FF] text-xs space-y-1"
                      >
                        <div className="font-bold text-[#1F1235]">Q: <InlineCodeText text={iq.question} /></div>
                        <div className="text-[#756681]"><InlineCodeText text={iq.answer} /></div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>
      )}

      {activeTab === 'examples' && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
          <div className="lb-card p-6 space-y-4">
            <h2 className="text-lg font-bold text-[#1F1235]">Step-by-Step Execution</h2>
            <div className="space-y-3">
              {lesson.step_by_step.map((st, idx) => (
                <div
                  key={idx}
                  className="flex items-start gap-3 p-3.5 rounded-xl bg-[#FAF5FF] border border-[#E9D5FF]"
                >
                  <span className="w-7 h-7 rounded-full lb-gradient-primary text-white text-xs font-bold flex items-center justify-center shrink-0">
                    {st.step}
                  </span>
                  <div>
                    <div className="text-sm font-bold text-[#1F1235]">{st.title}</div>
                    <p className="text-xs text-[#756681] mt-0.5">{st.detail}</p>
                  </div>
                </div>
              ))}
            </div>
          </div>

          <div className="space-y-4">
            <h2 className="text-lg font-bold text-[#1F1235]">Basic, Intermediate & Advanced Examples</h2>
            {lesson.examples.map((ex, idx) => (
              <div key={`b-${idx}`} className="lb-card p-6 space-y-3">
                <div className="flex items-center justify-between gap-2">
                  <h3 className="text-base font-bold text-[#1F1235]">{ex.title}</h3>
                  <DifficultyBadge difficulty="Basic" />
                </div>
                <p className="text-xs text-[#756681]"><InlineCodeText text={ex.explanation} /></p>
                <pre className="p-4 rounded-xl bg-[#18181B] text-purple-100 font-mono text-xs overflow-x-auto">
                  <code>{ex.code}</code>
                </pre>
                <div className="p-3 rounded-xl bg-[#FAF5FF] border border-[#E9D5FF] font-mono text-xs text-[#1F1235] whitespace-pre-wrap">
                  Output: {ex.output}
                </div>
              </div>
            ))}
            {(lesson.intermediate_examples || []).map((ex, idx) => (
              <div key={`i-${idx}`} className="lb-card p-6 space-y-3">
                <div className="flex items-center justify-between gap-2">
                  <h3 className="text-base font-bold text-[#1F1235]">{ex.title}</h3>
                  <DifficultyBadge difficulty="Intermediate" />
                </div>
                <p className="text-xs text-[#756681]"><InlineCodeText text={ex.explanation} /></p>
                <pre className="p-4 rounded-xl bg-[#18181B] text-purple-100 font-mono text-xs overflow-x-auto">
                  <code>{ex.code}</code>
                </pre>
                <div className="p-3 rounded-xl bg-[#FAF5FF] border border-[#E9D5FF] font-mono text-xs text-[#1F1235] whitespace-pre-wrap">
                  Output: {ex.output}
                </div>
              </div>
            ))}
            {(lesson.advanced_examples || []).map((ex, idx) => (
              <div key={`a-${idx}`} className="lb-card p-6 space-y-3">
                <div className="flex items-center justify-between gap-2">
                  <h3 className="text-base font-bold text-[#1F1235]">{ex.title}</h3>
                  <DifficultyBadge difficulty="Advanced" />
                </div>
                <p className="text-xs text-[#756681]"><InlineCodeText text={ex.explanation} /></p>
                <pre className="p-4 rounded-xl bg-[#18181B] text-purple-100 font-mono text-xs overflow-x-auto">
                  <code>{ex.code}</code>
                </pre>
                <div className="p-3 rounded-xl bg-[#FAF5FF] border border-[#E9D5FF] font-mono text-xs text-[#1F1235] whitespace-pre-wrap">
                  Output: {ex.output}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {activeTab === 'dryrun' && (
        <div className="lb-card p-6 space-y-4">
          <h2 className="text-lg font-bold text-[#1F1235]">Interactive Dry Run Trace</h2>
          <p className="text-sm text-[#756681]">
            Follow how variables and conditions evolve line-by-line before running code.
          </p>
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse text-sm">
              <thead>
                <tr className="border-b border-[#E9D5FF] text-xs uppercase text-[#756681]">
                  <th className="py-2.5 px-3">Step</th>
                  <th className="py-2.5 px-3">Variables</th>
                  <th className="py-2.5 px-3">Condition / Expression</th>
                  <th className="py-2.5 px-3">Output</th>
                  <th className="py-2.5 px-3">Explanation</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#E9D5FF]/60">
                {lesson.dry_run.map((row, idx) => (
                  <tr key={idx} className="hover:bg-[#FAF5FF]">
                    <td className="py-2.5 px-3 font-bold text-[#6D28D9]">{row.step}</td>
                    <td className="py-2.5 px-3 font-mono text-xs">{row.variables}</td>
                    <td className="py-2.5 px-3 font-mono text-xs">{row.condition}</td>
                    <td className="py-2.5 px-3 font-mono text-xs text-[#15803D]">{row.output}</td>
                    <td className="py-2.5 px-3 text-xs text-[#756681]">{row.note}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {activeTab === 'mistakes' && (
        <div className="space-y-5">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
            {lesson.common_mistakes.map((m, idx) => (
              <div key={idx} className="lb-card p-6 space-y-3">
                <div className="flex items-center gap-2 text-[#DC2626] font-bold text-sm">
                  <AlertTriangle className="w-4 h-4 shrink-0" />
                  <span>{m.mistake}</span>
                </div>
                <p className="text-xs text-[#756681]">{m.reason}</p>
                <div>
                  <div className="text-[11px] font-bold text-[#DC2626] mb-1">Avoid:</div>
                  <pre className="p-3 rounded-xl bg-red-50 border border-red-200 font-mono text-xs text-[#991B1B] overflow-x-auto">
                    {m.wrong_code}
                  </pre>
                </div>
                <div>
                  <div className="text-[11px] font-bold text-[#15803D] mb-1">Correct Way:</div>
                  <pre className="p-3 rounded-xl bg-emerald-50 border border-emerald-200 font-mono text-xs text-[#166534] overflow-x-auto">
                    {m.fix_code}
                  </pre>
                </div>
              </div>
            ))}
          </div>

          {lesson.syntax_runtime_errors?.length > 0 && (
            <div className="lb-card p-6 space-y-3">
              <h2 className="text-base font-bold text-[#1F1235] flex items-center gap-2">
                <Bug className="w-4 h-4 text-[#D946EF]" />
                Common Syntax & Runtime Errors
              </h2>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                {lesson.syntax_runtime_errors.map((err, idx) => (
                  <div key={idx} className="p-4 rounded-xl bg-[#FAF5FF] border border-[#E9D5FF] text-xs space-y-1.5">
                    <div className="font-bold text-[#DC2626]">{err.error_type}</div>
                    <div><span className="font-semibold">Trigger:</span> <code className="font-mono">{err.trigger}</code></div>
                    <div className="text-[#756681]"><span className="font-semibold text-[#1F1235]">Message:</span> {err.message}</div>
                    <div className="text-[#15803D]"><span className="font-semibold">Fix:</span> {err.fix}</div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}

      {activeTab === 'practice' && (
        <div className="lb-card p-6 space-y-4">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
            <div>
              <h2 className="text-lg font-bold text-[#1F1235]">
                {topic?.title} Practice Questions ({topicProblems.length})
              </h2>
              <p className="text-xs text-[#756681]">
                Apply what you learned directly in the coding workspace.
              </p>
            </div>
            <button
              onClick={() => navigate(`/practice/${topicSlug}`)}
              className="px-4 py-2 rounded-xl lb-gradient-primary text-white text-xs font-semibold inline-flex items-center gap-1.5 self-start"
            >
              Open Full Practice Page <ArrowRight className="w-3.5 h-3.5" />
            </button>
          </div>

          <div className="divide-y divide-[#E9D5FF] border border-[#E9D5FF] rounded-xl overflow-hidden">
            {topicProblems.slice(0, 12).map((p) => (
              <div key={p.id} className="p-3.5 flex items-center justify-between gap-3 bg-white hover:bg-[#FAF5FF]">
                <div className="flex items-center gap-2.5 min-w-0">
                  <span className="text-xs font-mono font-bold text-[#6D28D9] shrink-0">
                    {p.question_code}
                  </span>
                  <span className="text-sm font-semibold text-[#1F1235] truncate">
                    {p.title}
                  </span>
                </div>
                <div className="flex items-center gap-2.5 shrink-0">
                  <DifficultyBadge difficulty={p.difficulty} />
                  <Link
                    to={`/workspace/${p.id}`}
                    className="px-3 py-1 rounded-lg bg-[#EDE9FE] text-[#6D28D9] text-xs font-semibold hover:bg-[#6D28D9] hover:text-white transition"
                  >
                    Solve
                  </Link>
                </div>
              </div>
            ))}
          </div>
          {topicProblems.length > 12 && (
            <div className="text-center pt-1">
              <Link to={`/practice/${topicSlug}`} className="text-xs font-bold text-[#6D28D9] hover:underline">
                View all {topicProblems.length} {topic?.title} questions →
              </Link>
            </div>
          )}
        </div>
      )}

      {activeTab === 'check' && (
        <div className="lb-card p-6 space-y-5 max-w-3xl">
          <div>
            <h2 className="text-lg font-bold text-[#1F1235]">Knowledge Check</h2>
            <p className="text-sm text-[#756681]">
              Test your understanding before jumping into coding practice.
            </p>
          </div>

          <div className="space-y-4">
            {lesson.knowledge_check.map((q, qIdx) => (
              <div key={qIdx} className="p-4 rounded-xl bg-[#FAF5FF] border border-[#E9D5FF] space-y-2.5">
                <p className="text-sm font-bold text-[#1F1235]">
                  {qIdx + 1}. {q.question}
                </p>
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
                  {q.options.map((opt, oIdx) => {
                    const selected = answers[qIdx] === oIdx;
                    const isCorrect = oIdx === q.correct_index;
                    let cls = 'bg-white border-[#E9D5FF] text-[#1F1235] hover:bg-[#EDE9FE]';
                    if (submittedQuiz) {
                      if (isCorrect) cls = 'bg-emerald-50 border-emerald-400 text-[#15803D]';
                      else if (selected) cls = 'bg-red-50 border-red-400 text-[#DC2626]';
                    } else if (selected) {
                      cls = 'bg-[#6D28D9] border-[#6D28D9] text-white';
                    }
                    return (
                      <button
                        key={oIdx}
                        disabled={submittedQuiz}
                        onClick={() => setAnswers((a) => ({ ...a, [qIdx]: oIdx }))}
                        className={`text-left px-3 py-2 rounded-xl border text-xs font-semibold transition ${cls}`}
                      >
                        {opt}
                      </button>
                    );
                  })}
                </div>
                {submittedQuiz && (
                  <p className="text-xs text-[#6D28D9] font-medium pt-1">
                    Explanation: {q.explanation}
                  </p>
                )}
              </div>
            ))}
          </div>

          <div className="flex items-center gap-3">
            <button
              onClick={handleQuizSubmit}
              disabled={submittedQuiz || savingComplete}
              className="px-5 py-2.5 rounded-xl lb-gradient-primary text-white text-sm font-semibold disabled:opacity-60"
            >
              {submittedQuiz ? 'Quiz Checked ✓' : 'Check Answers & Complete Lesson'}
            </button>
          </div>
        </div>
      )}

      {/* Bottom Footer Navigation (Matches Reference Screenshot) */}
      <div className="flex items-center justify-between pt-2">
        <button
          disabled={lessonIdx === 0}
          onClick={() => {
            setLessonIdx((i) => Math.max(0, i - 1));
            setAnswers({});
            setSubmittedQuiz(false);
          }}
          className="px-4 py-2 rounded-xl bg-white border border-[#E9D5FF] text-sm font-semibold text-[#6D28D9] disabled:opacity-40 hover:bg-[#EDE9FE] transition inline-flex items-center gap-1.5"
        >
          <ArrowLeft className="w-4 h-4" />
          Previous
        </button>

        <div className="flex items-center gap-3">
          {!lesson.is_completed && (
            <button
              onClick={() => handleMarkComplete()}
              disabled={savingComplete}
              className="px-4 py-2 rounded-xl bg-emerald-50 border border-emerald-200 text-[#15803D] text-sm font-semibold hover:bg-emerald-100 transition inline-flex items-center gap-1.5"
            >
              <CheckCircle2 className="w-4 h-4" />
              {savingComplete ? 'Saving...' : 'Mark Lesson Complete'}
            </button>
          )}
          {lessonIdx < lessons.length - 1 ? (
            <button
              onClick={() => {
                setLessonIdx((i) => i + 1);
                setAnswers({});
                setSubmittedQuiz(false);
              }}
              className="px-5 py-2 rounded-xl lb-gradient-primary text-white text-sm font-semibold shadow-soft inline-flex items-center gap-1.5"
            >
              Next
              <ArrowRight className="w-4 h-4" />
            </button>
          ) : (
            <button
              onClick={() => navigate(`/practice/${topicSlug}`)}
              className="px-5 py-2 rounded-xl lb-gradient-primary text-white text-sm font-semibold shadow-soft inline-flex items-center gap-1.5"
            >
              Practice {topic?.short_title}
              <ArrowRight className="w-4 h-4" />
            </button>
          )}
        </div>
      </div>
    </div>
  );
}
