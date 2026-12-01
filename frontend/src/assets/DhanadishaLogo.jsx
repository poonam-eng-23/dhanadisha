import React from "react";

export default function DhanadishaLogo({ size = 40, showText = false }) {
  return (
    <div className="inline-flex items-center gap-2.5 select-none">
      <svg
        width={size}
        height={size}
        viewBox="0 0 120 120"
        fill="none"
        xmlns="http://www.w3.org/2000/svg"
        aria-label="DHANADISHA Logo"
      >
        <circle cx="60" cy="60" r="56" fill="#145A43" stroke="#E9A23B" strokeWidth="5" />
        <circle cx="60" cy="60" r="46" fill="#E9F5EF" />
        <path
          d="M26 78 L46 62 L62 70 L90 40"
          stroke="#218C68"
          strokeWidth="6"
          strokeLinecap="round"
          strokeLinejoin="round"
        />
        <path
          d="M78 40 H90 V52"
          stroke="#218C68"
          strokeWidth="6"
          strokeLinecap="round"
          strokeLinejoin="round"
        />
        <path d="M58 84 V48" stroke="#145A43" strokeWidth="5" strokeLinecap="round" />
        <path d="M58 64 C44 64 38 52 44 42 C53 42 58 51 58 64 Z" fill="#218C68" />
        <path d="M58 55 C72 55 78 43 72 33 C63 33 58 42 58 55 Z" fill="#145A43" />
        <circle cx="58" cy="30" r="7" fill="#E9A23B" />
      </svg>
      {showText && (
        <div className="leading-tight">
          <div className="font-extrabold tracking-wide text-lg text-[#145A43]">DHANADISHA</div>
          <div className="text-[11px] font-medium text-[#218C68]">Smart Financial Learning</div>
        </div>
      )}
    </div>
  );
}
