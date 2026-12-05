import React from 'react';
import { ActionType, BuildingType, EventSymbol, ResourceType } from '../game/types';

interface IconProps {
  className?: string;
}

export const ActionPictogram: React.FC<{ action: ActionType; className?: string }> = ({
  action,
  className = 'w-6 h-6',
}) => {
  switch (action) {
    case 'move':
      return (
        <svg viewBox="0 0 32 32" fill="none" className={className}>
          <circle cx="18" cy="6.5" r="3" fill="currentColor" />
          <path
            d="M11 28l3.5-8.5 3.5 3.5V28h3v-6.5l-3.5-3.5 1-4.5 3.5 2.5 2-2.2-5.2-4.3a2.5 2.5 0 0 0-3.7.7L11 16.5l-4 1.5 1 2.8 3.2-1.2L8 28h3z"
            fill="currentColor"
          />
        </svg>
      );
    case 'build':
      return (
        <svg viewBox="0 0 32 32" fill="none" className={className}>
          <path
            d="M4 26h24v2H4v-2zm3-2V10l9-5 9 5v14h-4v-9H11v9H7zm7-6h4v6h-4v-6z"
            fill="currentColor"
          />
          <rect x="14" y="9" width="4" height="3" fill="#F59E0B" />
        </svg>
      );
    case 'heist':
      return (
        <svg viewBox="0 0 32 32" fill="none" className={className}>
          <path d="M16 4L4 10v2h24v-2L16 4z" fill="currentColor" />
          <path d="M7 14h3v9H7v-9zm7.5 0h3v9h-3v-9zM22 14h3v9h-3v-9z" fill="currentColor" />
          <path d="M4 25h24v3H4v-3z" fill="#F59E0B" />
        </svg>
      );
    case 'casino':
      return (
        <svg viewBox="0 0 32 32" fill="none" className={className}>
          <path
            d="M16 4C12 10 6 14 6 19a5.5 5.5 0 0 0 8.5 4.6L13 28h6l-1.5-4.4A5.5 5.5 0 0 0 26 19c0-5-6-9-10-15z"
            fill="currentColor"
          />
          <circle cx="16" cy="17.5" r="2.2" fill="#F59E0B" />
        </svg>
      );
    case 'produce':
      return (
        <svg viewBox="0 0 32 32" fill="none" className={className}>
          <path d="M4 27V13l8 5v-5l8 5V7h5v20H4z" fill="currentColor" />
          <rect x="8" y="21" width="3" height="3" fill="#F59E0B" />
          <rect x="14" y="21" width="3" height="3" fill="#F59E0B" />
          <rect x="20" y="21" width="3" height="3" fill="#F59E0B" />
        </svg>
      );
    case 'sell':
      return (
        <svg viewBox="0 0 32 32" fill="none" className={className}>
          <rect x="4" y="8" width="24" height="16" rx="2.5" stroke="currentColor" strokeWidth="2.4" />
          <circle cx="16" cy="16" r="4" fill="#F59E0B" />
          <path d="M8 12h2m12 8h2" stroke="currentColor" strokeWidth="2.4" strokeLinecap="round" />
        </svg>
      );
    case 'kidnap':
      return (
        <svg viewBox="0 0 32 32" fill="none" className={className}>
          <circle cx="11" cy="9" r="3.5" fill="currentColor" />
          <path d="M5 25c0-4 2.5-7 6-7s6 3 6 7H5z" fill="currentColor" />
          <rect x="20" y="13" width="8" height="10" rx="1.5" stroke="#F59E0B" strokeWidth="2.2" />
          <path d="M22 13v-2a2 2 0 1 1 4 0v2" stroke="#F59E0B" strokeWidth="2.2" />
        </svg>
      );
  }
};

export const SymbolPictogram: React.FC<{ symbol: EventSymbol; className?: string }> = ({
  symbol,
  className = 'w-5 h-5',
}) => {
  switch (symbol) {
    case 'dynamite':
      return (
        <svg viewBox="0 0 32 32" fill="none" className={className}>
          <rect x="7" y="11" width="5" height="16" rx="1.5" fill="#EF4444" />
          <rect x="13.5" y="11" width="5" height="16" rx="1.5" fill="#DC2626" />
          <rect x="20" y="11" width="5" height="16" rx="1.5" fill="#EF4444" />
          <rect x="6" y="16" width="20" height="3" fill="#1E293B" />
          <path d="M16 11c0-4 3-5 6-5" stroke="#F59E0B" strokeWidth="2.2" strokeLinecap="round" />
          <circle cx="24" cy="6" r="2.5" fill="#FCD34D" />
        </svg>
      );
    case 'vehicle':
      return (
        <svg viewBox="0 0 32 32" fill="none" className={className}>
          <path d="M4 19l2-7h14l4 4h4v5H4v-2z" fill="currentColor" />
          <rect x="10" y="8" width="7" height="3" rx="1" fill="#F59E0B" />
          <rect x="15" y="14" width="5" height="3" rx="0.6" fill="#93C5FD" />
          <circle cx="9.5" cy="22.5" r="3" fill="#0F172A" stroke="#F59E0B" strokeWidth="2" />
          <circle cx="22.5" cy="22.5" r="3" fill="#0F172A" stroke="#F59E0B" strokeWidth="2" />
        </svg>
      );
    case 'war':
      return (
        <svg viewBox="0 0 32 32" fill="none" className={className}>
          <path
            d="M6 24L24 6M26 24L8 6"
            stroke="#FB7185"
            strokeWidth="3"
            strokeLinecap="round"
          />
          <circle cx="16" cy="15" r="3.5" fill="#F59E0B" />
        </svg>
      );
    case 'elections':
      return (
        <svg viewBox="0 0 32 32" fill="none" className={className}>
          <rect x="5" y="13" width="22" height="14" rx="2" fill="currentColor" />
          <rect x="10" y="16" width="12" height="2" fill="#0F172A" />
          <path d="M12 16l4-10 6 2.5-3 7.5H12z" fill="#F59E0B" />
        </svg>
      );
    case 'reroll':
      return (
        <svg viewBox="0 0 32 32" fill="none" className={className}>
          <path
            d="M25 14A9 9 0 0 0 8.5 10M7 18a9 9 0 0 0 16.5 4"
            stroke="#38BDF8"
            strokeWidth="2.8"
            strokeLinecap="round"
          />
          <path d="M25 8v6h-6M7 24v-6h6" stroke="#F59E0B" strokeWidth="2.6" strokeLinecap="round" strokeLinejoin="round" />
        </svg>
      );
  }
};

export const BuildingPictogram: React.FC<{ type: BuildingType; className?: string }> = ({
  type,
  className = 'w-4 h-4',
}) => {
  if (type === 'warehouse') {
    return (
      <svg viewBox="0 0 24 24" fill="none" className={className}>
        <path d="M2 9l10-5 10 5v11H2V9z" stroke="currentColor" strokeWidth="2" />
        <path d="M7 20v-7h10v7" stroke="currentColor" strokeWidth="1.8" />
      </svg>
    );
  }
  if (type === 'drug_lab') {
    return (
      <svg viewBox="0 0 24 24" fill="none" className={className}>
        <path
          d="M9 3h6m-5 0v5.5L5.2 18.2A2 2 0 0 0 7 21h10a2 2 0 0 0 1.8-2.8L14 8.5V3"
          stroke="currentColor"
          strokeWidth="2"
          strokeLinecap="round"
        />
        <path d="M7.5 16h9" stroke="#38BDF8" strokeWidth="2" />
      </svg>
    );
  }
  return (
    <svg viewBox="0 0 24 24" fill="none" className={className}>
      <path d="M3 20V10l6 4v-4l6 4V5h5v15H3z" stroke="currentColor" strokeWidth="2" />
    </svg>
  );
};

export const ResourceDot: React.FC<{ type: ResourceType; size?: 'sm' | 'md' }> = ({
  type,
  size = 'sm',
}) => {
  const cls = size === 'sm' ? 'w-2.5 h-2.5' : 'w-3.5 h-3.5';
  const color =
    type === 'drug'
      ? 'bg-sky-400 ring-sky-300/60'
      : type === 'weapon'
      ? 'bg-rose-500 ring-rose-300/60'
      : 'bg-amber-400 ring-amber-200/70';
  return <span className={`inline-block rounded-full ring-1 ${cls} ${color}`} />;
};

export const StarRow: React.FC<{ count: number; className?: string }> = ({
  count,
  className = 'w-3.5 h-3.5',
}) => (
  <span className="inline-flex items-center gap-0.5 text-amber-400">
    {Array.from({ length: count }).map((_, i) => (
      <svg key={i} viewBox="0 0 20 20" fill="currentColor" className={className}>
        <path d="M10 1.5l2.55 5.17 5.7.83-4.12 4.02.97 5.68L10 14.52l-5.1 2.68.97-5.68-4.12-4.02 5.7-.83L10 1.5z" />
      </svg>
    ))}
  </span>
);
