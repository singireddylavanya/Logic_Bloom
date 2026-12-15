import React, { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { Link, useNavigate, useOutletContext, useParams } from 'react-router-dom';
import Editor from '@monaco-editor/react';
import { useAuth } from '../context/AuthContext';
import {
  ArrowLeft,
  ChevronLeft,
  ChevronRight,
  CheckCircle2,
  Flame,
  Minus,
  Play,
  Plus,
  RotateCcw,
  ShieldCheck,
  ShieldAlert,
  Terminal,
  FileText,
  Bot,
  Code2,
} from 'lucide-react';
import { api } from '../services/api';
import AIMentorPanel from '../components/AIMentorPanel';
import {
  DifficultyBadge,
  ErrorState,
  LoadingState,
  VerdictBadge,
} from '../components/StatusBadges';

export default function WorkspacePage() {
  const { problemId } = useParams();
  const navigate = useNavigate();
  const { profile } = useOutletContext() || {};
  const { user } = useAuth();

  const [problem, setProblem] = useState(null);
  const [initialCode, setInitialCode] = useState('');
  const [code, setCode] = useState('');
  const [fontSize, setFontSize] = useState(profile?.preferred_editor_font_size || 14);
  const [fontSynced, setFontSynced] = useState(false);
  const [customInput, setCustomInput] = useState('');
  const [consoleTab, setConsoleTab] = useState('input'); // input | output | tests
  const [mobilePanel, setMobilePanel] = useState('editor'); // problem | editor | mentor

  const [sandboxStatus, setSandboxStatus] = useState(null);
  const [runningAction, setRunningAction] = useState(''); // execute | run-tests | submit
  const [execOutput, setExecOutput] = useState(null);
  const [evalResult, setEvalResult] = useState(null);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const editorRef = useRef(null);
  const codeRef = useRef('');

  const getDraftKey = useCallback(
    (pid) => `lb_code_${user?.id || 'guest'}_${pid}`,
    [user?.id]
  );

  useEffect(() => {
    if (!fontSynced && profile?.preferred_editor_font_size) {
      setFontSize(profile.preferred_editor_font_size);
      setFontSynced(true);
    }
  }, [profile?.preferred_editor_font_size, fontSynced]);

  const loadProblem = async () => {
    setLoading(true);
    setError('');
    try {
      const [prob, sb] = await Promise.all([
        api.getProblem(problemId),
        api.getSandboxStatus().catch(() => null),
      ]);
      setProblem(prob);
      setSandboxStatus(sb);
      const saved = localStorage.getItem(getDraftKey(prob.id));
      const nextCode = saved !== null ? saved : prob.starter_code;
      codeRef.current = nextCode;
      setInitialCode(nextCode);
      setCode(nextCode);
      setCustomInput(prob.sample_input || '');
      setExecOutput(null);
      setEvalResult(null);
      setConsoleTab('input');
    } catch (err) {
      setError(err.message || 'Could not load problem workspace.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadProblem();
  }, [problemId]);

  const handleEditorMount = useCallback((editor) => {
    editorRef.current = editor;
    editor.focus();
  }, []);

  const handleCodeChange = useCallback(
    (val) => {
      const next = val ?? '';
      codeRef.current = next;
      setCode(next);
      if (problem?.id) {
        localStorage.setItem(getDraftKey(problem.id), next);
      }
    },
    [problem?.id, getDraftKey]
  );

  const handleResetCode = useCallback(() => {
    if (!problem) return;
    const starter = problem.starter_code;
    codeRef.current = starter;
    setCode(starter);
    setInitialCode(starter);
    localStorage.removeItem(getDraftKey(problem.id));
    if (editorRef.current) {
      editorRef.current.setValue(starter);
      editorRef.current.focus();
    }
  }, [problem, getDraftKey]);

  const editorOptions = useMemo(
    () => ({
      fontSize,
      minimap: { enabled: false },
      scrollBeyondLastLine: false,
      automaticLayout: true,
      lineNumbers: 'on',
      padding: { top: 12, bottom: 12 },
      fontFamily: "'JetBrains Mono', Consolas, monospace",
      tabSize: 4,
      insertSpaces: true,
      detectIndentation: false,
      autoIndent: 'full',
      quickSuggestions: false,
      wordBasedSuggestions: 'off',
      suggestOnTriggerCharacters: false,
      acceptSuggestionOnEnter: 'off',
      snippetSuggestions: 'none',
      inlineSuggest: { enabled: false },
      editContext: false, // Force classic hidden <textarea class="inputarea"> instead of experimental EditContext API
      readOnly: false,
    }),
    [fontSize]
  );

  const getCurrentCode = () =>
    editorRef.current ? editorRef.current.getValue() : codeRef.current;

  const handleRunCustom = async () => {
    const activeCode = getCurrentCode();
    if (!activeCode || !activeCode.trim()) {
      setConsoleTab('output');
      setExecOutput({
        sandbox_configured: true,
        status: 'Compilation Error',
        stdout: '',
        stderr: 'Editor is empty. Write Python code before running.',
        execution_time_ms: 0,
      });
      return;
    }
    setRunningAction('execute');
    setConsoleTab('output');
    try {
      const res = await api.executeCustom({
        problem_id: problem.id,
        code: activeCode,
        custom_input: customInput,
      });
      setExecOutput(res);
    } catch (err) {
      setExecOutput({
        sandbox_configured: false,
        status: err.payload?.detail?.status || 'Execution Error',
        stdout: '',
        stderr: err.message,
        message: err.message,
      });
    } finally {
      setRunningAction('');
    }
  };

  const handleRunTests = async () => {
    const activeCode = getCurrentCode();
    if (!activeCode || !activeCode.trim()) {
      setConsoleTab('tests');
      setEvalResult({
        sandbox_configured: true,
        verdict: 'Compilation Error',
        passed_cases: 0,
        total_cases: problem.public_test_cases.length,
        results: [],
        message: 'Editor is empty. Write Python code before running tests.',
      });
      return;
    }
    setRunningAction('run-tests');
    setConsoleTab('tests');
    try {
      const res = await api.runTests({ problem_id: problem.id, code: activeCode });
      setEvalResult(res);
    } catch (err) {
      setEvalResult({
        sandbox_configured: false,
        verdict: err.payload?.detail?.verdict || 'Sandbox Not Configured',
        passed_cases: 0,
        total_cases: problem.public_test_cases.length,
        results: [],
        message: err.message,
      });
    } finally {
      setRunningAction('');
    }
  };

  const handleSubmit = async () => {
    const activeCode = getCurrentCode();
    if (!activeCode || !activeCode.trim()) {
      setConsoleTab('tests');
      setEvalResult({
        sandbox_configured: true,
        verdict: 'Compilation Error',
        passed_cases: 0,
        total_cases: problem.public_test_cases.length + problem.hidden_test_count,
        results: [],
        message: 'Editor is empty. Write Python code before submitting.',
      });
      return;
    }
    setRunningAction('submit');
    setConsoleTab('tests');
    try {
      const res = await api.submitProgram({ problem_id: problem.id, code: activeCode });
      setEvalResult(res);
      if (res.verdict === 'Accepted') {
        setProblem((prev) => (prev ? { ...prev, solved: true } : prev));
      }
    } catch (err) {
      setEvalResult({
        sandbox_configured: false,
        verdict: err.payload?.detail?.verdict || 'Sandbox Not Configured',
        passed_cases: 0,
        total_cases: problem.public_test_cases.length + problem.hidden_test_count,
        results: [],
        message: err.message,
      });
    } finally {
      setRunningAction('');
    }
  };

  if (loading) return <LoadingState message="Opening coding workspace..." />;
  if (error) return <ErrorState message={error} onRetry={loadProblem} />;

  const lastErrorOutput =
    execOutput?.stderr ||
    evalResult?.results?.find((r) => r.error)?.error ||
    '';
  const lastFailedSummary = evalResult
    ? `Verdict: ${evalResult.verdict}, Passed ${evalResult.passed_cases}/${evalResult.total_cases}`
    : '';

  const sandboxReady = sandboxStatus?.sandbox_configured;

  return (
    <div className="flex flex-col gap-3 h-[calc(100vh-5.75rem)] min-h-[640px]">
      {/* Top Problem Bar */}
      <div className="lb-card px-4 py-2.5 flex flex-wrap items-center justify-between gap-3 shrink-0">
        <div className="flex items-center gap-3">
          <Link
            to={`/practice/${problem.topic_slug}`}
            className="inline-flex items-center gap-1.5 text-xs font-semibold text-[#6D28D9] hover:underline"
          >
            <ArrowLeft className="w-4 h-4" />
            Back to Problems
          </Link>
          <span className="text-[#E9D5FF]">|</span>
          <span className="text-xs font-mono font-bold text-[#6D28D9]">
            {problem.question_code}
          </span>
          <span className="hidden sm:inline text-xs text-[#756681]">{problem.topic_title}</span>
        </div>

        {/* Mobile/Tablet Panel Switcher */}
        <div className="flex lg:hidden items-center gap-1 bg-[#FAF5FF] p-1 rounded-xl border border-[#E9D5FF]">
          {[
            { id: 'problem', label: 'Problem', icon: FileText },
            { id: 'editor', label: 'Code', icon: Code2 },
            { id: 'mentor', label: 'AI Mentor', icon: Bot },
          ].map(({ id, label, icon: Icon }) => (
            <button
              key={id}
              onClick={() => setMobilePanel(id)}
              className={`px-2.5 py-1 rounded-lg text-xs font-semibold flex items-center gap-1 ${
                mobilePanel === id
                  ? 'bg-[#6D28D9] text-white'
                  : 'text-[#756681]'
              }`}
            >
              <Icon className="w-3.5 h-3.5" />
              {label}
            </button>
          ))}
        </div>

        <div className="flex items-center gap-2.5">
          <span className="px-2.5 py-1 rounded-lg bg-[#FAF5FF] border border-[#E9D5FF] text-xs font-semibold text-[#1F1235]">
            Python 3
          </span>
          <span className="text-xs font-semibold text-[#756681]">
            {problem.order_in_topic} of {problem.total_in_topic}
          </span>
          <div className="flex items-center gap-1">
            <button
              disabled={!problem.prev_problem_id}
              onClick={() => navigate(`/workspace/${problem.prev_problem_id}`)}
              className="p-1.5 rounded-lg border border-[#E9D5FF] text-[#6D28D9] hover:bg-[#EDE9FE] disabled:opacity-40"
              title="Previous Problem"
            >
              <ChevronLeft className="w-4 h-4" />
            </button>
            <button
              disabled={!problem.next_problem_id}
              onClick={() => navigate(`/workspace/${problem.next_problem_id}`)}
              className="p-1.5 rounded-lg border border-[#E9D5FF] text-[#6D28D9] hover:bg-[#EDE9FE] disabled:opacity-40"
              title="Next Problem"
            >
              <ChevronRight className="w-4 h-4" />
            </button>
          </div>
        </div>
      </div>

      {/* Main 3-Column Split Workspace */}
      <div className="flex-1 min-h-0 grid grid-cols-1 lg:grid-cols-12 gap-3">
        {/* LEFT PANEL: Problem Details */}
        <section
          className={`lg:col-span-4 lb-card p-5 overflow-y-auto space-y-4 ${
            mobilePanel === 'problem' ? 'block' : 'hidden lg:block'
          }`}
        >
          <div className="space-y-2">
            <div className="flex items-center justify-between gap-2">
              <h1 className="text-lg font-extrabold text-[#1F1235] leading-snug">
                Problem: {problem.title}
              </h1>
              {problem.solved && (
                <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-emerald-50 text-[#15803D] text-[11px] font-bold shrink-0">
                  <CheckCircle2 className="w-3.5 h-3.5" /> Solved
                </span>
              )}
            </div>
            <div className="flex flex-wrap items-center gap-2">
              <DifficultyBadge difficulty={problem.difficulty} />
              <span className="px-2.5 py-0.5 rounded-full text-xs font-semibold bg-[#FAF5FF] border border-[#E9D5FF] text-[#6D28D9]">
                {problem.topic_title}
              </span>
            </div>
          </div>

          <p className="text-sm text-[#1F1235] leading-relaxed">{problem.description}</p>

          <div className="space-y-1">
            <h2 className="text-xs font-bold uppercase tracking-wider text-[#6D28D9]">
              Input Format
            </h2>
            <p className="text-xs text-[#756681] leading-relaxed">{problem.input_format}</p>
          </div>

          <div className="space-y-1">
            <h2 className="text-xs font-bold uppercase tracking-wider text-[#6D28D9]">
              Output Format
            </h2>
            <p className="text-xs text-[#756681] leading-relaxed">{problem.output_format}</p>
          </div>

          <div className="space-y-1">
            <h2 className="text-xs font-bold uppercase tracking-wider text-[#6D28D9]">
              Constraints
            </h2>
            <p className="text-xs font-mono text-[#1F1235] bg-[#FAF5FF] border border-[#E9D5FF] px-3 py-2 rounded-xl">
              {problem.constraints}
            </p>
          </div>

          <div className="space-y-2">
            <div>
              <h2 className="text-xs font-bold uppercase tracking-wider text-[#6D28D9] mb-1">
                Sample Input
              </h2>
              <pre className="p-3 rounded-xl bg-[#FAF5FF] border border-[#E9D5FF] font-mono text-xs text-[#1F1235] whitespace-pre-wrap">
                {problem.sample_input}
              </pre>
            </div>
            <div>
              <h2 className="text-xs font-bold uppercase tracking-wider text-[#6D28D9] mb-1">
                Sample Output
              </h2>
              <pre className="p-3 rounded-xl bg-[#FAF5FF] border border-[#E9D5FF] font-mono text-xs text-[#1F1235] whitespace-pre-wrap">
                {problem.sample_output}
              </pre>
            </div>
            <div>
              <h2 className="text-xs font-bold uppercase tracking-wider text-[#6D28D9] mb-1">
                Explanation
              </h2>
              <p className="text-xs text-[#756681] leading-relaxed">
                {problem.sample_explanation}
              </p>
            </div>
          </div>

          {problem.related_concepts?.length > 0 && (
            <div className="pt-2 border-t border-[#E9D5FF]">
              <div className="text-xs font-bold text-[#756681] mb-1.5">Related Concepts</div>
              <div className="flex flex-wrap gap-1.5">
                {problem.related_concepts.map((c, idx) => (
                  <span
                    key={idx}
                    className="px-2 py-0.5 rounded-md bg-[#EDE9FE] text-[#6D28D9] text-[11px] font-semibold"
                  >
                    {c}
                  </span>
                ))}
              </div>
            </div>
          )}

          <div className="pt-2 border-t border-[#E9D5FF] flex items-center justify-between gap-2">
            <button
              disabled={!problem.prev_problem_id}
              onClick={() => navigate(`/workspace/${problem.prev_problem_id}`)}
              className="px-3 py-1.5 rounded-xl border border-[#E9D5FF] text-xs font-semibold text-[#6D28D9] disabled:opacity-40 hover:bg-[#EDE9FE]"
            >
              ← Previous Problem
            </button>
            <button
              disabled={!problem.next_problem_id}
              onClick={() => navigate(`/workspace/${problem.next_problem_id}`)}
              className="px-3 py-1.5 rounded-xl border border-[#E9D5FF] text-xs font-semibold text-[#6D28D9] disabled:opacity-40 hover:bg-[#EDE9FE]"
            >
              Next Problem →
            </button>
          </div>
        </section>

        {/* CENTER PANEL: Monaco Editor + Action Bar + Output Console */}
        <section
          className={`lg:col-span-5 flex flex-col gap-3 min-h-0 ${
            mobilePanel === 'editor' ? 'flex' : 'hidden lg:flex'
          }`}
        >
          {/* Monaco Card */}
          <div className="lb-card flex flex-col flex-1 min-h-[280px] overflow-hidden">
            <div className="px-4 py-2 bg-[#18181B] text-zinc-200 flex items-center justify-between border-b border-zinc-800">
              <div className="flex items-center gap-2">
                <span className="w-2.5 h-2.5 rounded-full bg-[#D946EF]" />
                <span className="text-xs font-mono font-semibold">main.py</span>
              </div>

              <div className="flex items-center gap-2">
                <div className="flex items-center gap-1 bg-zinc-800 rounded-lg px-1.5 py-0.5 text-[11px]">
                  <button
                    onClick={() => setFontSize((s) => Math.max(11, s - 1))}
                    className="p-0.5 hover:text-white"
                    title="Decrease font size"
                  >
                    <Minus className="w-3 h-3" />
                  </button>
                  <span className="px-1 font-mono">{fontSize}px</span>
                  <button
                    onClick={() => setFontSize((s) => Math.min(22, s + 1))}
                    className="p-0.5 hover:text-white"
                    title="Increase font size"
                  >
                    <Plus className="w-3 h-3" />
                  </button>
                </div>

                <button
                  onClick={handleResetCode}
                  className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg bg-zinc-800 hover:bg-zinc-700 text-xs font-medium text-zinc-200 transition"
                >
                  <RotateCcw className="w-3 h-3" />
                  Reset
                </button>
              </div>
            </div>

            <div className="flex-1 min-h-0 bg-[#18181B]">
              <Editor
                key={problem.id}
                height="100%"
                path={`logicbloom-problem-${problem.id}.py`}
                defaultLanguage="python"
                language="python"
                theme="vs-dark"
                defaultValue={initialCode}
                onMount={handleEditorMount}
                onChange={handleCodeChange}
                options={editorOptions}
              />
            </div>

            {/* Sandbox Notice if unconfigured */}
            {sandboxStatus && !sandboxReady && (
              <div className="px-3.5 py-2 bg-[#FCE7F3] border-t border-pink-200 flex items-center gap-2 text-[11px] text-[#9D174D]">
                <ShieldAlert className="w-4 h-4 shrink-0" />
                <span>
                  <strong>Secure Sandbox Disabled:</strong> {sandboxStatus.message}
                </span>
              </div>
            )}

            {/* Execution Action Buttons */}
            <div className="p-3 bg-white border-t border-[#E9D5FF] flex flex-wrap items-center gap-2">
              <button
                onClick={handleRunCustom}
                disabled={!!runningAction}
                className="px-3.5 py-2 rounded-xl border border-[#E9D5FF] bg-white text-[#1F1235] text-xs font-semibold hover:bg-[#FAF5FF] transition inline-flex items-center gap-1.5 disabled:opacity-50"
              >
                <Play className="w-3.5 h-3.5 text-[#6D28D9]" />
                {runningAction === 'execute' ? 'Running...' : 'Run with My Input'}
              </button>

              <button
                onClick={handleRunTests}
                disabled={!!runningAction}
                className="px-3.5 py-2 rounded-xl bg-[#EDE9FE] text-[#6D28D9] text-xs font-semibold hover:bg-[#DDD6FE] transition inline-flex items-center gap-1.5 disabled:opacity-50"
              >
                <ShieldCheck className="w-3.5 h-3.5" />
                {runningAction === 'run-tests' ? 'Testing...' : 'Run Test Cases'}
              </button>

              <button
                onClick={handleSubmit}
                disabled={!!runningAction}
                className="ml-auto px-4 py-2 rounded-xl lb-gradient-primary text-white text-xs font-bold shadow-soft hover:opacity-95 transition inline-flex items-center gap-1.5 disabled:opacity-50"
              >
                <Flame className="w-3.5 h-3.5" />
                {runningAction === 'submit' ? 'Evaluating...' : 'Submit Program'}
              </button>
            </div>
          </div>

          {/* Output & Custom Input Console */}
          <div className="lb-card h-56 flex flex-col overflow-hidden shrink-0">
            <div className="px-3 py-1.5 border-b border-[#E9D5FF] bg-[#FAF5FF] flex items-center gap-2">
              {[
                { id: 'input', label: 'Custom Input' },
                { id: 'output', label: 'Output' },
                { id: 'tests', label: 'Test Cases' },
              ].map((t) => (
                <button
                  key={t.id}
                  onClick={() => setConsoleTab(t.id)}
                  className={`px-3 py-1 rounded-lg text-xs font-semibold transition ${
                    consoleTab === t.id
                      ? 'bg-white text-[#6D28D9] shadow-xs border border-[#E9D5FF]'
                      : 'text-[#756681] hover:text-[#1F1235]'
                  }`}
                >
                  {t.label}
                </button>
              ))}
              {evalResult && consoleTab === 'tests' && (
                <div className="ml-auto flex items-center gap-2">
                  <VerdictBadge verdict={evalResult.verdict} />
                  <span className="text-[11px] font-semibold text-[#756681]">
                    {evalResult.passed_cases}/{evalResult.total_cases}
                  </span>
                </div>
              )}
            </div>

            <div className="flex-1 overflow-y-auto p-3 text-xs">
              {consoleTab === 'input' && (
                <textarea
                  value={customInput}
                  onChange={(e) => setCustomInput(e.target.value)}
                  placeholder="Enter custom stdin input for Run with My Input..."
                  className="w-full h-full resize-none rounded-xl border border-[#E9D5FF] bg-[#FAF5FF] p-2.5 font-mono text-xs focus:outline-none focus:ring-2 focus:ring-[#6D28D9]/30"
                />
              )}

              {consoleTab === 'output' && (
                <div className="space-y-2">
                  {!execOutput ? (
                    <div className="text-[#756681] flex items-center gap-2 py-4">
                      <Terminal className="w-4 h-4" />
                      Your output will appear here after running with custom input.
                    </div>
                  ) : (
                    <>
                      <div className="flex items-center justify-between">
                        <VerdictBadge verdict={execOutput.status} />
                        {execOutput.execution_time_ms > 0 && (
                          <span className="text-[11px] text-[#756681]">
                            {execOutput.execution_time_ms} ms
                          </span>
                        )}
                      </div>
                      {execOutput.message && (
                        <p className="text-[#9D174D] bg-[#FCE7F3] p-2.5 rounded-xl">
                          {execOutput.message}
                        </p>
                      )}
                      {execOutput.stdout && (
                        <pre className="p-2.5 rounded-xl bg-[#FAF5FF] border border-[#E9D5FF] font-mono whitespace-pre-wrap">
                          {execOutput.stdout}
                        </pre>
                      )}
                      {execOutput.stderr && (
                        <pre className="p-2.5 rounded-xl bg-red-50 border border-red-200 text-[#DC2626] font-mono whitespace-pre-wrap">
                          {execOutput.stderr}
                        </pre>
                      )}
                    </>
                  )}
                </div>
              )}

              {consoleTab === 'tests' && (
                <div className="space-y-2">
                  {!evalResult ? (
                    <div className="space-y-2">
                      <p className="text-[#756681]">
                        Public test cases ({problem.public_test_cases.length}) + Private hidden test cases ({problem.hidden_test_count}).
                      </p>
                      {problem.public_test_cases.map((tc, idx) => (
                        <div
                          key={tc.id}
                          className="p-2.5 rounded-xl bg-[#FAF5FF] border border-[#E9D5FF] flex items-center justify-between gap-3"
                        >
                          <span className="font-semibold text-[#1F1235]">Case {idx + 1} (Public)</span>
                          <span className="font-mono text-[11px] text-[#756681] truncate">
                            In: {tc.input_data.replace(/\n/g, ' ↵ ')} → Out: {tc.expected_output.replace(/\n/g, ' ↵ ')}
                          </span>
                        </div>
                      ))}
                    </div>
                  ) : !evalResult.sandbox_configured ? (
                    <div className="p-3 rounded-xl bg-[#FCE7F3] border border-pink-200 text-[#9D174D] space-y-1">
                      <div className="font-bold">Execution Blocked — Sandbox Not Configured</div>
                      <p>{evalResult.message}</p>
                    </div>
                  ) : (
                    <div className="space-y-2">
                      {evalResult.results.map((r) => (
                        <div
                          key={r.case_number}
                          className={`p-2.5 rounded-xl border ${
                            r.passed
                              ? 'bg-emerald-50/70 border-emerald-200'
                              : 'bg-red-50/70 border-red-200'
                          }`}
                        >
                          <div className="flex items-center justify-between">
                            <span className="font-bold">
                              Case {r.case_number} {r.is_hidden ? '(Hidden)' : '(Public)'}
                            </span>
                            <VerdictBadge verdict={r.status} />
                          </div>
                          {!r.is_hidden && (
                            <div className="mt-1 font-mono text-[11px] text-[#1F1235] space-y-0.5">
                              <div>Input: {r.input_data}</div>
                              <div>Expected: {r.expected_output}</div>
                              <div>Actual: {r.actual_output}</div>
                            </div>
                          )}
                          {r.error && (
                            <div className="mt-1 font-mono text-[11px] text-[#DC2626]">{r.error}</div>
                          )}
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              )}
            </div>
          </div>
        </section>

        {/* RIGHT PANEL: AI Mentor */}
        <section
          className={`lg:col-span-3 min-h-0 ${
            mobilePanel === 'mentor' ? 'block h-full' : 'hidden lg:block'
          }`}
        >
          <AIMentorPanel
            problemId={problem.id}
            studentName={profile?.name || 'Learner'}
            code={code}
            lastErrorOutput={lastErrorOutput}
            lastFailedSummary={lastFailedSummary}
          />
        </section>
      </div>
    </div>
  );
}
