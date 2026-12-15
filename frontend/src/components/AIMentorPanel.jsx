import React, { useEffect, useRef, useState } from 'react';
import {
  AlertCircle,
  Bot,
  BookOpen,
  Bug,
  Compass,
  Eye,
  FileSearch,
  Lightbulb,
  Lock,
  MessageSquare,
  RotateCcw,
  Send,
  Sparkles,
  Wrench,
} from 'lucide-react';
import { api } from '../services/api';

export default function AIMentorPanel({
  problemId,
  studentName = 'Lavanya',
  code,
  lastErrorOutput,
  lastFailedSummary,
}) {
  const [history, setHistory] = useState(null);
  const [aiStatus, setAiStatus] = useState(null);
  const [loadingAction, setLoadingAction] = useState('');
  const [question, setQuestion] = useState('');
  const [errorMsg, setErrorMsg] = useState('');
  const feedRef = useRef(null);

  const loadHistory = async () => {
    setErrorMsg('');
    try {
      const [data, statusData] = await Promise.all([
        api.getAiHistory(problemId),
        api.getAiStatus().catch(() => null),
      ]);
      setHistory(data);
      if (statusData) setAiStatus(statusData);
    } catch (err) {
      setErrorMsg(err.message || 'Could not load AI Mentor state.');
    }
  };

  useEffect(() => {
    if (problemId) loadHistory();
  }, [problemId]);

  useEffect(() => {
    if (feedRef.current) {
      feedRef.current.scrollTop = feedRef.current.scrollHeight;
    }
  }, [history?.chat_messages?.length, loadingAction]);

  const triggerAction = async (action, extra = {}) => {
    setLoadingAction(action);
    setErrorMsg('');
    try {
      await api.callAiAction(action, {
        problem_id: Number(problemId),
        code: code || '',
        error_output: lastErrorOutput || '',
        failed_cases_summary: lastFailedSummary || '',
        question: extra.question || '',
      });
      await loadHistory();
      if (action === 'chat') setQuestion('');
    } catch (err) {
      setErrorMsg(err.message || 'AI Mentor request failed.');
    } finally {
      setLoadingAction('');
    }
  };

  const handleReset = async () => {
    setLoadingAction('reset');
    setErrorMsg('');
    try {
      const data = await api.resetAiHistory(problemId);
      setHistory(data);
    } catch (err) {
      setErrorMsg(err.message);
    } finally {
      setLoadingAction('');
    }
  };

  const hintsUsed = history?.hints_used ?? 0;
  const aiConfigured = history?.ai_configured ?? false;
  const statusState = aiStatus?.status || (aiConfigured ? 'configured_untested' : 'not_configured');
  const statusBadgeLabel =
    statusState === 'connected'
      ? 'Connected'
      : statusState === 'configured_untested'
      ? 'Configured'
      : statusState === 'rate_limited'
      ? 'Rate Limited'
      : statusState === 'disabled'
      ? 'Disabled'
      : statusState === 'unavailable'
      ? 'Unavailable'
      : 'Setup Needed';
  const solutionUnlocked = history?.solution_unlocked ?? false;
  const canUnlockSolution = hintsUsed >= 3;
  const messages = history?.chat_messages || [];

  const actions = [
    { id: 'understand', label: 'Understand Problem', icon: Compass },
    { id: 'theory', label: 'Explain Theory', icon: BookOpen },
    {
      id: 'hint',
      label: `Get Hint (${hintsUsed} / 3)`,
      icon: Lightbulb,
      highlight: true,
      disabled: hintsUsed >= 3,
    },
    { id: 'build-logic', label: 'Build Logic', icon: Wrench },
    { id: 'explain-code', label: 'Explain My Code', icon: MessageSquare },
    { id: 'debug', label: 'Debug My Code', icon: Bug },
    { id: 'analyze-failures', label: 'Analyze Failed Test Cases', icon: FileSearch },
  ];

  return (
    <div className="lb-card flex flex-col h-full overflow-hidden">
      {/* Header */}
      <div className="px-4 py-3 border-b border-[#E9D5FF] bg-gradient-to-r from-[#FAF5FF] to-white flex items-center justify-between gap-2">
        <div className="flex items-center gap-2 min-w-0">
          <span className="w-7 h-7 rounded-lg lb-gradient-primary text-white flex items-center justify-center shrink-0">
            <Bot className="w-4 h-4" />
          </span>
          <div className="min-w-0">
            <div className="text-sm font-bold text-[#1F1235] truncate">
              LogicBloom AI Mentor
            </div>
          </div>
        </div>
        <div className="flex items-center gap-1.5 shrink-0">
          <span
            className={`inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-bold border ${
              statusState === 'connected' || statusState === 'configured_untested'
                ? 'bg-emerald-50 text-[#15803D] border-emerald-200'
                : 'bg-[#FCE7F3] text-[#9D174D] border-pink-200'
            }`}
          >
            <span
              className={`w-1.5 h-1.5 rounded-full ${
                statusState === 'connected' || statusState === 'configured_untested'
                  ? 'bg-[#15803D]'
                  : 'bg-[#D946EF]'
              }`}
            />
            {statusBadgeLabel}
          </span>
          <button
            onClick={handleReset}
            disabled={!!loadingAction}
            title="Restart hints for this problem"
            className="p-1.5 rounded-lg text-[#756681] hover:text-[#6D28D9] hover:bg-[#EDE9FE] transition"
          >
            <RotateCcw className="w-3.5 h-3.5" />
          </button>
        </div>
      </div>

      {/* Mentor Feed */}
      <div ref={feedRef} className="flex-1 overflow-y-auto p-3.5 space-y-3 bg-[#FAF5FF]/50">
        {!aiConfigured && (
          <div className="p-3 rounded-xl bg-[#FCE7F3]/70 border border-pink-200 text-xs text-[#9D174D] space-y-1">
            <div className="font-bold flex items-center gap-1.5">
              <AlertCircle className="w-3.5 h-3.5 shrink-0" />
              {statusState === 'disabled' ? 'AI Mentor Disabled' : 'AI Mentor Not Configured'}
            </div>
            <p className="leading-relaxed">
              {aiStatus?.message ||
                'AI Mentor is not configured yet. Add an eligible free-tier AI API key in the backend environment settings to activate AI features.'}
            </p>
          </div>
        )}

        {/* Greeting bubble */}
        <div className="p-3 rounded-xl bg-white border border-[#E9D5FF] shadow-xs text-xs space-y-1">
          <div className="font-bold text-[#1F1235]">Hi {studentName}! 👋</div>
          <p className="text-[#756681]">
            How can I help you think through this problem? Use the guided actions below — hints unlock step-by-step (3 max) before the full solution unlocks.
          </p>
        </div>

        {/* Action Buttons Stack (Matches Reference Bottom-Left AI Panel) */}
        <div className="space-y-1.5">
          {actions.map(({ id, label, icon: Icon, highlight, disabled }) => (
            <button
              key={id}
              disabled={!aiConfigured || !!loadingAction || disabled}
              onClick={() => triggerAction(id)}
              className={`w-full flex items-center gap-2.5 px-3 py-2 rounded-xl border text-xs font-semibold text-left transition ${
                highlight
                  ? 'bg-[#EDE9FE]/80 border-[#C4B5FD] text-[#5B21B6] hover:bg-[#DDD6FE]'
                  : 'bg-white border-[#E9D5FF] text-[#1F1235] hover:border-[#6D28D9]/50 hover:bg-[#FAF5FF]'
              } disabled:opacity-50 disabled:cursor-not-allowed`}
            >
              <Icon className="w-4 h-4 text-[#6D28D9] shrink-0" />
              <span className="flex-1">{label}</span>
              {loadingAction === id && (
                <span className="w-3.5 h-3.5 border-2 border-[#6D28D9] border-t-transparent rounded-full animate-spin" />
              )}
            </button>
          ))}

          {/* Separate Explicit "Show Complete Solution" Button (Locked until Hint 3) */}
          <button
            disabled={!aiConfigured || !canUnlockSolution || !!loadingAction}
            onClick={() => triggerAction('solution')}
            className={`w-full flex items-center gap-2.5 px-3 py-2.5 rounded-xl border text-xs font-bold text-left transition ${
              canUnlockSolution
                ? 'lb-gradient-primary text-white border-transparent shadow-soft hover:opacity-95'
                : 'bg-gray-50 border-[#E9D5FF] text-[#756681]'
            } disabled:opacity-60 disabled:cursor-not-allowed`}
          >
            {canUnlockSolution ? (
              <Eye className="w-4 h-4 shrink-0" />
            ) : (
              <Lock className="w-4 h-4 shrink-0" />
            )}
            <span className="flex-1">
              {solutionUnlocked
                ? 'View Complete Solution'
                : canUnlockSolution
                ? 'Show Complete Solution'
                : `Show Complete Solution (Use 3 Hints: ${hintsUsed}/3)`}
            </span>
            {loadingAction === 'solution' && (
              <span className="w-3.5 h-3.5 border-2 border-white border-t-transparent rounded-full animate-spin" />
            )}
          </button>
        </div>

        {errorMsg && (
          <div className="p-2.5 rounded-xl bg-red-50 border border-red-200 text-xs text-[#DC2626]">
            {errorMsg}
          </div>
        )}

        {/* Conversation History */}
        {messages.length > 0 && (
          <div className="space-y-2.5 pt-2 border-t border-[#E9D5FF]">
            {messages.map((m, idx) => (
              <div
                key={idx}
                className={`p-3 rounded-xl text-xs leading-relaxed ${
                  m.role === 'student'
                    ? 'bg-[#EDE9FE] text-[#3B0764] font-medium ml-4'
                    : 'bg-white border border-[#E9D5FF] text-[#1F1235] mr-2'
                }`}
              >
                {m.role === 'mentor' && (
                  <div className="flex items-center gap-1.5 text-[10px] font-bold uppercase tracking-wider text-[#6D28D9] mb-1">
                    <Sparkles className="w-3 h-3" />
                    {m.action === 'hint' && m.structured?.hint_number
                      ? `Hint ${m.structured.hint_number} / 3`
                      : m.action}
                  </div>
                )}

                {m.action === 'solution' && m.structured?.complete_python_code ? (
                  <div className="space-y-2">
                    <p className="font-bold text-[#15803D]">Complete Solution Unlocked</p>
                    <div>
                      <span className="font-bold">Understanding:</span>{' '}
                      {m.structured.problem_understanding}
                    </div>
                    <div>
                      <span className="font-bold">Approach:</span> {m.structured.approach}
                    </div>
                    {m.structured.step_by_step_logic?.length > 0 && (
                      <div>
                        <span className="font-bold">Step-by-step Logic:</span>
                        <ol className="list-decimal list-inside mt-0.5 space-y-0.5">
                          {m.structured.step_by_step_logic.map((s, i) => (
                            <li key={i}>{s}</li>
                          ))}
                        </ol>
                      </div>
                    )}
                    {m.structured.pseudocode && (
                      <div>
                        <span className="font-bold">Pseudocode:</span>
                        <pre className="mt-1 p-2 rounded-lg bg-[#FAF5FF] border border-[#E9D5FF] font-mono text-[11px] whitespace-pre-wrap">
                          {m.structured.pseudocode}
                        </pre>
                      </div>
                    )}
                    <div>
                      <span className="font-bold">Complete Python Code:</span>
                      <pre className="mt-1 p-2.5 rounded-lg bg-[#18181B] text-emerald-300 font-mono text-[11px] overflow-x-auto">
                        {m.structured.complete_python_code}
                      </pre>
                    </div>
                    {m.structured.line_by_line_explanation?.length > 0 && (
                      <div>
                        <span className="font-bold">Line-by-line Explanation:</span>
                        <ul className="list-disc list-inside mt-0.5 space-y-0.5">
                          {m.structured.line_by_line_explanation.map((l, i) => (
                            <li key={i}>{l}</li>
                          ))}
                        </ul>
                      </div>
                    )}
                    {m.structured.sample_execution && (
                      <div>
                        <span className="font-bold">Sample Execution:</span>{' '}
                        {m.structured.sample_execution}
                      </div>
                    )}
                    {m.structured.complexity && (
                      <div className="text-[11px] text-[#6D28D9] font-semibold">
                        Time: {m.structured.complexity.time} • Space: {m.structured.complexity.space}
                      </div>
                    )}
                  </div>
                ) : (
                  <div className="whitespace-pre-wrap">{m.content}</div>
                )}
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Bottom Ask Input */}
      <form
        onSubmit={(e) => {
          e.preventDefault();
          if (!question.trim() || !aiConfigured || loadingAction) return;
          triggerAction('chat', { question: question.trim() });
        }}
        className="p-3 border-t border-[#E9D5FF] bg-white flex items-center gap-2"
      >
        <input
          type="text"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder={aiConfigured ? 'Ask something...' : 'Configure AI_API_KEY to chat'}
          disabled={!aiConfigured || !!loadingAction}
          className="flex-1 px-3 py-2 rounded-xl border border-[#E9D5FF] bg-[#FAF5FF] text-xs focus:outline-none focus:ring-2 focus:ring-[#6D28D9]/30 disabled:opacity-60"
        />
        <button
          type="submit"
          disabled={!aiConfigured || !question.trim() || !!loadingAction}
          className="p-2 rounded-xl lb-gradient-primary text-white disabled:opacity-50 transition"
          aria-label="Send question"
        >
          <Send className="w-4 h-4" />
        </button>
      </form>
    </div>
  );
}
