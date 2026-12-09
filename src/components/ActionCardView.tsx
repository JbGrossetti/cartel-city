import React from 'react';
import { Zap } from 'lucide-react';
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
  willTriggerSymbol?: boolean;
  symbolCount?: number;
  symbolThreshold?: number;
  onSelect?: () => void;
  onPlayVertical?: () => void;
  onPlayHorizontal?: () => void;
}

const ACTION_TINT: Record<ActionType, string> = {
  move: '#E9A63B',
  build: '#4E9AA8',
  heist: '#8E1E29',
  casino: '#E2528F',
  produce: '#324A54',
  sell: '#4E9AA8',
  kidnap: '#8E1E29',
};

const SYMBOL_BG: Record<EventSymbol, string> = {
  dynamite: 'bg-riso-coral text-paper-50',
  vehicle: 'bg-riso-mustard text-ink-900',
  war: 'bg-riso-coral text-paper-50',
  elections: 'bg-riso-pink text-paper-50',
  reroll: 'bg-riso-teal text-paper-50',
};

export const ActionCardView: React.FC<ActionCardViewProps> = ({
  card,
  lang,
  selected = false,
  compact = false,
  interactive = false,
  willTriggerSymbol = false,
  symbolCount,
  symbolThreshold,
  onSelect,
  onPlayVertical,
}) => {
  const symMeta = SYMBOL_LABELS[card.symbol];
  const topTint = ACTION_TINT[card.actions[0]];
  const botTint = ACTION_TINT[card.actions[1] ?? card.actions[0]];

  return (
    <div
      onClick={interactive ? onSelect : undefined}
      onDoubleClick={
        interactive && onPlayVertical
          ? (e) => {
              e.stopPropagation();
              onPlayVertical();
            }
          : undefined
      }
      title={
        interactive && onPlayVertical
          ? lang === 'en'
            ? 'Click to select · Double-click to play immediately'
            : 'Cliquez pour sélectionner · Double-cliquez pour jouer'
          : undefined
      }
      className={`group relative flex flex-col justify-between rounded-xl border-2 border-ink-900 overflow-hidden transition-all duration-150 select-none bg-paper-50 ${
        compact ? 'w-[126px] p-1.5' : 'w-full min-w-[104px] max-w-[146px] p-1.5'
      } ${
        selected
          ? '-translate-y-2 shadow-[3px_5px_0px_#8E1E29] ring-2 ring-riso-mustard z-20'
          : interactive
          ? 'shadow-riso-sm hover:-translate-y-1.5 hover:shadow-[3px_5px_0px_#1E1715] cursor-pointer'
          : 'shadow-riso-sm opacity-95'
      }`}
    >
      {/* Subtle Diagonal Risograph Ink Split Backdrop */}
      <div
        className="absolute inset-0 pointer-events-none opacity-[0.11]"
        style={{
          background: `linear-gradient(128deg, ${topTint} 0%, ${topTint} 48%, ${botTint} 48.5%, ${botTint} 100%)`,
        }}
      />

      {/* Ergonomic Fanned-Hand Top Index */}
      <div className="relative flex items-center justify-between gap-1 mb-1">
        <div className="inline-flex items-center gap-0.5 rounded bg-paper-50/95 border border-ink-900/80 px-1 py-0.5">
          <ActionPictogram action={card.actions[0]} className="w-3 h-3" />
          {card.actions[1] && (
            <>
              <span className="text-[8px] font-black text-ink-500">/</span>
              <ActionPictogram action={card.actions[1]} className="w-3 h-3" />
            </>
          )}
          <span className="mx-0.5 h-2.5 w-[1px] bg-ink-900/25" />
          <SymbolPictogram symbol={card.symbol} className="w-3 h-3" />
        </div>
        <span className="text-[7px] font-extrabold uppercase tracking-wider text-ink-500">
          {lang === 'en' ? '1/TURN' : '1/TOUR'}
        </span>
      </div>

      {/* Dual Action Panels with Color-Coded Left Stripe (matches printed cards) */}
      <div className="relative space-y-1">
        {card.actions.map((act, idx) => {
          const meta = ACTION_LABELS[act];
          const tint = ACTION_TINT[act];
          return (
            <div
              key={`${act}-${idx}`}
              className="relative overflow-hidden flex items-center gap-1 rounded-md bg-paper-50/95 pl-2 pr-1 py-1 border border-ink-900/85 shadow-[1.5px_1.5px_0px_#1E1715]"
            >
              <span
                className="absolute left-0 inset-y-0 w-1"
                style={{ backgroundColor: tint }}
              />
              <ActionPictogram action={act} className={compact ? 'w-5 h-5' : 'w-5 h-5'} />
              <div className="min-w-0">
                <div className="font-display text-[8.5px] uppercase tracking-tighter text-ink-900 leading-tight truncate">
                  {t(meta.name, lang)}
                </div>
                {!compact && (
                  <div className="text-[7px] font-bold uppercase tracking-tight text-ink-500 leading-tight truncate">
                    {t(meta.scope, lang)}
                  </div>
                )}
              </div>
            </div>
          );
        })}
      </div>

      {/* Perforated Bottom Event Symbol Strip — transforms cleanly into Play CTA when selected (zero height shift!) */}
      <div className="relative mt-1.5 pt-1.5 riso-perforated flex items-center justify-between gap-1 h-[30px]">
        {selected && onPlayVertical ? (
          <button
            type="button"
            onClick={(e) => {
              e.stopPropagation();
              onPlayVertical();
            }}
            className="btn-tactile w-full h-full rounded-md bg-riso-coral border border-ink-900 shadow-[1.5px_1.5px_0px_#1E1715] px-2 text-[9.5px] font-display uppercase tracking-wider text-paper-50 hover:bg-ink-900 inline-flex items-center justify-center gap-1"
          >
            {willTriggerSymbol && <Zap className="w-2.5 h-2.5 text-riso-mustard fill-current shrink-0" />}
            <span>{t(UI.playBeat2, lang)}</span>
          </button>
        ) : (
          <>
            <div className="flex items-center gap-1 min-w-0">
              <span className="flex h-5 w-5 items-center justify-center rounded-full bg-paper-50 border border-ink-900 shrink-0">
                <SymbolPictogram symbol={card.symbol} className="w-3.5 h-3.5" />
              </span>
              <span
                className={`px-1 py-0.5 rounded font-display text-[8px] uppercase tracking-wide border border-ink-900/80 truncate ${SYMBOL_BG[card.symbol]}`}
              >
                {t(symMeta.name, lang)}
              </span>
            </div>

            {willTriggerSymbol ? (
              <span
                title={
                  lang === 'en'
                    ? 'Playing this card immediately triggers this Event Symbol!'
                    : 'Jouer cette carte déclenche immédiatement ce Symbole !'
                }
                className="inline-flex items-center gap-0.5 rounded bg-riso-mustard border border-ink-900 px-1 py-0.5 text-[8px] font-black uppercase text-ink-900 shrink-0 animate-pulse"
              >
                <Zap className="w-2.5 h-2.5 fill-current" />
              </span>
            ) : symbolCount !== undefined && symbolThreshold !== undefined ? (
              <span className="font-mono text-[8.5px] font-bold text-ink-500 shrink-0">
                {symbolCount}/{symbolThreshold}
              </span>
            ) : null}
          </>
        )}
      </div>
    </div>
  );
};
