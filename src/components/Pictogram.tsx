import React from 'react';
import { ActionType, BuildingType, EventSymbol, ResourceType } from '../game/types';

export const ActionPictogram: React.FC<{ action: ActionType; className?: string }> = ({
  action,
  className = 'w-6 h-6',
}) => (
  <span
    className={`inline-flex items-center justify-center rounded-md icon-plate p-0.5 shrink-0 ${className}`}
  >
    <img
      src={`/icons/action_${action}.webp`}
      alt={action}
      className="w-full h-full object-contain"
      draggable={false}
    />
  </span>
);

export const SymbolPictogram: React.FC<{ symbol: EventSymbol; className?: string }> = ({
  symbol,
  className = 'w-6 h-6',
}) => (
  <span
    className={`inline-flex items-center justify-center rounded-full icon-plate p-0.5 shrink-0 ${className}`}
  >
    <img
      src={`/icons/symbol_${symbol}.webp`}
      alt={symbol}
      className="w-full h-full object-contain"
      draggable={false}
    />
  </span>
);

export const BuildingPictogram: React.FC<{ type: BuildingType; className?: string }> = ({
  type,
  className = 'w-5 h-5',
}) => (
  <span
    className={`inline-flex items-center justify-center rounded icon-plate p-0.5 shrink-0 ${className}`}
  >
    <img
      src={`/icons/bld_${type}.webp`}
      alt={type}
      className="w-full h-full object-contain"
      draggable={false}
    />
  </span>
);

export const TokenIcon: React.FC<{
  type: ResourceType | 'corruption';
  className?: string;
}> = ({ type, className = 'w-4 h-4' }) => (
  <span
    className={`inline-flex items-center justify-center rounded-full icon-plate p-[1px] shrink-0 ${className}`}
  >
    <img
      src={`/icons/tok_${type}.webp`}
      alt={type}
      className="w-full h-full object-contain"
      draggable={false}
    />
  </span>
);

export const ResourceDot: React.FC<{ type: ResourceType; size?: 'sm' | 'md' }> = ({
  type,
  size = 'sm',
}) => {
  const cls = size === 'sm' ? 'w-3.5 h-3.5' : 'w-5 h-5';
  return <TokenIcon type={type} className={cls} />;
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
