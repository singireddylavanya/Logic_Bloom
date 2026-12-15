import React from 'react';
import {
  Terminal,
  GitBranch,
  Repeat,
  Type,
  Layers,
  BookKey,
  Cpu,
  Sparkles,
  ArrowUpDown,
  Network,
  Code2,
} from 'lucide-react';

const ICON_MAP = {
  terminal: Terminal,
  'git-branch': GitBranch,
  repeat: Repeat,
  type: Type,
  layers: Layers,
  'book-key': BookKey,
  cpu: Cpu,
  sparkles: Sparkles,
  'arrow-up-down': ArrowUpDown,
  network: Network,
};

export function TopicIcon({ name, className = 'w-5 h-5' }) {
  const Icon = ICON_MAP[name] || Code2;
  return <Icon className={className} />;
}

export function DifficultyBadge({ difficulty }) {
  const styles = {
    Basic: 'bg-emerald-50 text-[#15803D] border-emerald-200',
    Intermediate: 'bg-[#EDE9FE] text-[#6D28D9] border-[#E9D5FF]',
    Advanced: 'bg-[#FCE7F3] text-[#BE185D] border-pink-200',
  };
  return (
    <span
      className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold border ${
        styles[difficulty] || 'bg-gray-100 text-gray-700 border-gray-200'
      }`}
    >
      {difficulty}
    </span>
  );
}

export function VerdictBadge({ verdict }) {
  const map = {
    Accepted: 'bg-emerald-50 text-[#15803D] border-emerald-200',
    Passed: 'bg-emerald-50 text-[#15803D] border-emerald-200',
    'Wrong Answer': 'bg-red-50 text-[#DC2626] border-red-200',
    'Runtime Error': 'bg-red-50 text-[#DC2626] border-red-200',
    'Compilation Error': 'bg-orange-50 text-orange-700 border-orange-200',
    'Time Limit Exceeded': 'bg-amber-50 text-amber-700 border-amber-200',
    'Sandbox Not Configured': 'bg-[#FCE7F3] text-[#9D174D] border-pink-200',
  };
  return (
    <span
      className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold border ${
        map[verdict] || 'bg-[#EDE9FE] text-[#6D28D9] border-[#E9D5FF]'
      }`}
    >
      {verdict}
    </span>
  );
}

export function LoadingState({ message = 'Loading LogicBloom...' }) {
  return (
    <div className="flex flex-col items-center justify-center py-16 text-center">
      <div className="w-10 h-10 rounded-full border-4 border-[#EDE9FE] border-t-[#6D28D9] animate-spin mb-3" />
      <p className="text-sm font-medium text-[#756681]">{message}</p>
    </div>
  );
}

export function ErrorState({ message, onRetry }) {
  return (
    <div className="lb-card p-6 border-red-200 bg-red-50/50 text-center max-w-lg mx-auto my-8">
      <p className="text-sm font-semibold text-[#DC2626] mb-2">Unable to load data</p>
      <p className="text-sm text-[#756681] mb-4">{message}</p>
      {onRetry && (
        <button
          onClick={onRetry}
          className="px-4 py-2 rounded-xl bg-[#6D28D9] text-white text-sm font-semibold hover:bg-[#5B21B6] transition"
        >
          Retry
        </button>
      )}
    </div>
  );
}
