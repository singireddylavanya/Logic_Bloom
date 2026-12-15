import React from 'react';

export function LogicBloomLogo({ size = 34, darkText = false }) {
  return (
    <div className="flex items-center gap-2.5 select-none">
      <svg
        width={size}
        height={size}
        viewBox="0 0 48 48"
        fill="none"
        xmlns="http://www.w3.org/2000/svg"
        className="shrink-0"
      >
        <defs>
          <linearGradient id="lbPetal" x1="8" y1="6" x2="40" y2="42" gradientUnits="userSpaceOnUse">
            <stop offset="0%" stopColor="#D946EF" />
            <stop offset="100%" stopColor="#7C3AED" />
          </linearGradient>
          <linearGradient id="lbPetalSoft" x1="10" y1="12" x2="38" y2="40" gradientUnits="userSpaceOnUse">
            <stop offset="0%" stopColor="#F0ABFC" />
            <stop offset="100%" stopColor="#A855F7" />
          </linearGradient>
        </defs>
        <path
          d="M24 6C28.5 13 30 20 24 31C18 20 19.5 13 24 6Z"
          fill="url(#lbPetal)"
        />
        <path
          d="M11 16C18 16 23 22 24 32C15 30 11 24 11 16Z"
          fill="url(#lbPetalSoft)"
          opacity="0.92"
        />
        <path
          d="M37 16C30 16 25 22 24 32C33 30 37 24 37 16Z"
          fill="url(#lbPetalSoft)"
          opacity="0.92"
        />
        <path
          d="M7 27C14 25 20 28 24 35C15 37 9 34 7 27Z"
          fill="#C084FC"
          opacity="0.8"
        />
        <path
          d="M41 27C34 25 28 28 24 35C33 37 39 34 41 27Z"
          fill="#C084FC"
          opacity="0.8"
        />
        <ellipse cx="24" cy="39" rx="10" ry="2.5" fill="#E879F9" opacity="0.55" />
      </svg>
      <div className="leading-tight">
        <div
          className={`text-lg font-extrabold tracking-tight ${
            darkText ? 'text-[#1F1235]' : 'text-white'
          }`}
        >
          LogicBloom
        </div>
        <div
          className={`text-[10px] font-medium tracking-wide ${
            darkText ? 'text-[#756681]' : 'text-purple-200/80'
          }`}
        >
          Think. Code. Grow.
        </div>
      </div>
    </div>
  );
}

export function PythonEmblem({ className = 'w-24 h-24' }) {
  return (
    <svg viewBox="0 0 110 110" className={className} fill="none" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <linearGradient id="pyTop" x1="15" y1="10" x2="70" y2="70" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stopColor="#6D28D9" />
          <stop offset="100%" stopColor="#9333EA" />
        </linearGradient>
        <linearGradient id="pyBot" x1="35" y1="40" x2="95" y2="98" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stopColor="#D946EF" />
          <stop offset="100%" stopColor="#F59E0B" />
        </linearGradient>
      </defs>
      <path
        d="M54.5 14C34 14 35.5 22.8 35.5 22.8V32H55V35H28.5C28.5 35 16 33.6 16 54.5C16 75.4 26.8 74.6 26.8 74.6H33.5V65C33.5 65 33 54 44.3 54H64C64 54 74.5 54.2 74.5 43.8V24.5C74.5 24.5 76 14 54.5 14ZM44.5 20.5C46.4 20.5 48 22.1 48 24C48 25.9 46.4 27.5 44.5 27.5C42.6 27.5 41 25.9 41 24C41 22.1 42.6 20.5 44.5 20.5Z"
        fill="url(#pyTop)"
      />
      <path
        d="M55.5 96C76 96 74.5 87.2 74.5 87.2V78H55V75H81.5C81.5 75 94 76.4 94 55.5C94 34.6 83.2 35.4 83.2 35.4H76.5V45C76.5 45 77 56 65.7 56H46C46 56 35.5 55.8 35.5 66.2V85.5C35.5 85.5 34 96 55.5 96ZM65.5 89.5C63.6 89.5 62 87.9 62 86C62 84.1 63.6 82.5 65.5 82.5C67.4 82.5 69 84.1 69 86C69 87.9 67.4 89.5 65.5 89.5Z"
        fill="url(#pyBot)"
      />
    </svg>
  );
}
