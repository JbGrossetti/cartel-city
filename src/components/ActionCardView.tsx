import React from 'react';
import { ActionCard, ActionType, EventSymbol, Language } from '../game/types';
import { ACTION_LABELS, SYMBOL_LABELS, t, UI } from '../i18n/translations';
import { ActionPictogram, SymbolPictogram } from './Pictogram';

interface ActionCardViewProps {
  card: ActionCard;
  lang: Language;
  selected?: boolean;
  compact?: boolean;
  canBank?: boolean;
  interactive?: boolean;
  onSelect?: () => void;
  onPlayVertical?: () => void;
  onPlayHorizontal?: () => void;
}

const ACTION_TINT: Record<ActionType, string> = {
  move: '#F4C427',
  build: '#149B7A',
  heist: '#F04E3E',
  casino: '#1E5CE6',
  produce: '#1E5CE6',
  sell: '#149B7A',
  kidnap: '#F04E3E',
};

const SYMBOL_BG: Record<EventSymbol, string> = {
  dynamite: 'bg-riso-coral text-paper-50',
  vehicle: 'bg-riso-mustard text-ink-900',
  war: 'bg-riso-coral text-paper-50',
  elections: 'bg-riso-cobalt text-paper-50',
  reroll: 'bg-riso-teal text-paper-50',
};

export const ActionCardView: React.FC<ActionCardViewProps> = ({
  card,
  lang,
  selected = false,
  compact = false,
  canBank = false,
  interactive = false,
  onSelect,
  onPlayVertical,
  onPlayHorizontal,
}) => {
  const symMeta = SYMBOL_LABELS[card.symbol];
  const topTint = ACTION_TINT[card.actions[0]];
  const botTint = ACTION_TINT[card.actions[1] ?? card.actions[0]];

  return (
    <div
      onClick={interactive ? onSelect : undefined}
      className={`group relative flex flex-col justify-between rounded-xl border-2 border-ink-900 overflow-hidden transition-all duration-150 select-none bg-paper-50 ${
        compact ? 'w-36 p-2' : 'w-44 sm:w-48 p-2.5'
      } ${
        selected
          ? '-translate-y-2 shadow-[6px_6px_0px_#F04E3E] ring-2 ring-riso-coral'
          : 'shadow-riso hover:-translate-y-1 hover:shadow-[5px_5px_0px_#1E5CE6]'
      } ${interactive ? 'cursor-pointer' : ''}`}
    >
      {/* Signature Diagonal Risograph Ink Split Backdrop */}
      <div
        className="absolute inset-0 pointer-events-none opacity-[0.16]"
        style={{
          background: `linear-gradient(128deg, ${topTint} 0%, ${topTint} 48%, ${botTint} 48.5%, ${botTint} 100%)`,
        }}
      />
      <div className="absolute inset-0 pointer-events-none riso-halftone opacity-25" />

      {/* Ergonomic Fanned-Hand Top Index (Dual-Action Icons + Event Symbol) */}
      <div className="relative flex items-center justify-between gap-1 mb-1.5">
        <div className="inline-flex items-center gap-1 rounded-md bg-paper-50/95 border border-ink-900 px-1.5 py-0.5 shadow-[1px_1px_0px_#16161B]">
          <ActionPictogram action={card.actions[0]} className="w-3.5 h-3.5" />
          {card.actions[1] && (
            <>
              <span className="text-[9px] font-black text-ink-500">/</span>
              <ActionPictogram action={card.actions[1]} className="w-3.5 h-3.5" />
            </>
          )}
          <span className="mx-0.5 h-3 w-[1.5px] bg-ink-900/30" />
          <SymbolPictogram symbol={card.symbol} className="w-3.5 h-3.5" />
        </div>
        <span className="text-[8px] font-bold uppercase tracking-wider text-ink-700">
          {lang === 'en' ? '↑ NOW · → BANK' : '↑ DIR · → STK'}
        </span>
      </div>

      {/* Top Action Panels */}
      <div className="relative space-y-1.5">
        {card.actions.map((act, idx) => {
          const meta = ACTION_LABELS[act];
          return (
            <div
              key={`${act}-${idx}`}
              className="flex items-center gap-2 rounded-lg bg-paper-50/95 px-2 py-1.5 border-2 border-ink-900 shadow-riso-sm"
            >
              <ActionPictogram action={act} className={compact ? 'w-7 h-7' : 'w-9 h-9'} />
              <div className="min-w-0">
                <div className="font-display text-[12px] uppercase tracking-tight text-ink-900 leading-tight truncate">
                  {t(meta.name, lang)}
                </div>
                {!compact && (
                  <div className="text-[10px] font-bold uppercase tracking-wider text-ink-500 leading-tight truncate">
                    {t(meta.scope, lang)}
                  </div>
                )}
              </div>
            </div>
          );
        })}
      </div>

      {/* Perforated Bottom Event Symbol Strip */}
      <div className="relative mt-2.5 pt-2 riso-perforated flex items-center justify-between gap-1.5">
        <div className="flex items-center gap-1.5 min-w-0">
          <span className="flex h-8 w-8 items-center justify-center rounded-full bg-paper-50 border-2 border-ink-900 shrink-0">
            <SymbolPictogram symbol={card.symbol} className="w-6 h-6" />
          </span>
          <span
            className={`px-1.5 py-0.5 rounded font-display text-[10px] uppercase tracking-wide border border-ink-900 truncate ${SYMBOL_BG[card.symbol]}`}
          >
            {t(symMeta.name, lang)}
          </span>
        </div>
      </div>

      {/* Vertical / Horizontal Play Controls */}
      {selected && (onPlayVertical || onPlayHorizontal) && (
        <div className="relative mt-2.5 flex flex-col gap-1.5 pt-1" onClick={(e) => e.stopPropagation()}>
          {onPlayVertical && (
            <button
              type="button"
              onClick={onPlayVertical}
              className="w-full rounded-lg bg-riso-coral border-2 border-ink-900 shadow-riso-sm px-2.5 py-1.5 text-[11px] font-bold uppercase tracking-wide text-paper-50 transition hover:bg-ink-900"
            >
              {canBank ? t(UI.playNow, lang) : t(UI.playBeat2, lang)}
            </button>
          )}
          {canBank && onPlayHorizontal && (
            <button
              type="button"
              onClick={onPlayHorizontal}
              className="w-full rounded-lg bg-riso-mustard border-2 border-ink-900 shadow-riso-sm px-2.5 py-1.5 text-[11px] font-bold uppercase tracking-wide text-ink-900 transition hover:bg-riso-cobalt hover:text-paper-50"
            >
              {t(UI.bankForBeat2, lang)}
            </button>
          )}
        </div>
      )}
    </div>
  );
};
