import React from 'react';
import { Zap } from 'lucide-react';
import { ActionCard, ActionType, EventSymbol, Language } from '../game/types';
import { ACTION_LABELS, SYMBOL_LABELS, t } from '../i18n/translations';
import { ActionPictogram, SymbolPictogram } from './Pictogram';

interface ActionCardViewProps {
  card: ActionCard;
  lang: Language;
  selected?: boolean;
  compact?: boolean;
  canBank?: boolean;
  interactive?: boolean;
  willTriggerSymbol?: boolean;
  willQueueSymbol?: boolean;
  symbolCount?: number;
  symbolThreshold?: number;
  actionEligibilities?: Partial<
    Record<ActionType, { canTrigger: boolean; summary: { en: string; fr: string } }>
  >;
  onSelect?: () => void;
  onPlayVertical?: () => void;
  onPlayWithAction?: (action: ActionType) => void;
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
  willQueueSymbol = false,
  symbolCount,
  symbolThreshold,
  actionEligibilities,
  onSelect,
  onPlayVertical,
  onPlayWithAction,
}) => {
  const symMeta = SYMBOL_LABELS[card.symbol];
  const topTint = ACTION_TINT[card.actions[0]];
  const botTint = ACTION_TINT[card.actions[1] ?? card.actions[0]];
  const directPickMode = Boolean(selected && interactive && !willQueueSymbol && onPlayWithAction);

  return (
    <div
      onClick={interactive ? onSelect : undefined}
      onDoubleClick={
        interactive && onPlayVertical && willQueueSymbol
          ? (e) => {
              e.stopPropagation();
              onPlayVertical();
            }
          : undefined
      }
      title={
        interactive
          ? lang === 'en'
            ? 'Click to select, then pick an action directly on this card'
            : 'Cliquez pour sélectionner, puis choisissez une action directement sur cette carte'
          : undefined
      }
      className={`group relative flex flex-col justify-between rounded-xl border-2 border-ink-900 overflow-hidden transition-all duration-150 select-none bg-paper-50 ${
        compact ? 'w-[126px] p-1.5' : 'w-full min-w-[108px] max-w-[152px] p-1.5'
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
          {selected ? (lang === 'en' ? 'CANCEL ×' : 'ANNULER ×') : lang === 'en' ? '1/TURN' : '1/TOUR'}
        </span>
      </div>

      {/* Dual Action Panels — become direct in-place action buttons when selected! */}
      <div className="relative space-y-1">
        {card.actions.map((act, idx) => {
          const meta = ACTION_LABELS[act];
          const tint = ACTION_TINT[act];
          const elig = actionEligibilities?.[act];
          const canAct = elig ? elig.canTrigger : true;

          if (directPickMode && onPlayWithAction) {
            return (
              <button
                key={`${act}-${idx}`}
                type="button"
                onClick={(e) => {
                  e.stopPropagation();
                  onPlayWithAction(act);
                }}
                title={elig ? t(elig.summary, lang) : t(meta.desc, lang)}
                className={`btn-tactile w-full text-left relative overflow-hidden flex items-center gap-1 rounded-md pl-2 pr-1 py-1 border-2 transition-colors ${
                  canAct
                    ? 'bg-riso-mustard/55 hover:bg-riso-mustard border-ink-900 shadow-[1.5px_1.5px_0px_#1E1715]'
                    : 'bg-paper-100/80 hover:bg-paper-200 border-ink-900/45 opacity-75'
                }`}
              >
                <span
                  className="absolute left-0 inset-y-0 w-1.5"
                  style={{ backgroundColor: tint }}
                />
                <ActionPictogram action={act} className="w-5 h-5 shrink-0" />
                <div className="min-w-0 flex-1">
                  <div className="font-display text-[8.5px] uppercase tracking-tighter text-ink-900 leading-tight truncate flex items-center justify-between gap-0.5">
                    <span className="truncate">{t(meta.name, lang)}</span>
                    <span
                      className={`text-[8px] font-black shrink-0 ${
                        canAct ? 'text-riso-teal' : 'text-ink-500'
                      }`}
                    >
                      {canAct ? '✓' : '✕'}
                    </span>
                  </div>
                  <div className="text-[6.8px] font-bold uppercase tracking-tight text-ink-700 leading-tight truncate">
                    {elig ? t(elig.summary, lang) : t(meta.scope, lang)}
                  </div>
                </div>
              </button>
            );
          }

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

      {/* Perforated Bottom Event Symbol Strip */}
      <div className="relative mt-1.5 pt-1.5 riso-perforated flex items-center justify-between gap-1 h-[30px]">
        {selected && willQueueSymbol && onPlayVertical ? (
          <button
            type="button"
            onClick={(e) => {
              e.stopPropagation();
              onPlayVertical();
            }}
            className="btn-tactile w-full h-full rounded-md bg-riso-coral border border-ink-900 shadow-[1.5px_1.5px_0px_#1E1715] px-1.5 text-[8.5px] font-display uppercase tracking-wide text-paper-50 hover:bg-ink-900 inline-flex items-center justify-center gap-1"
          >
            <Zap className="w-2.5 h-2.5 text-riso-mustard fill-current shrink-0" />
            <span className="truncate">
              {lang === 'en' ? `Play · ${t(symMeta.name, lang)}` : `Jouer · ${t(symMeta.name, lang)}`}
            </span>
          </button>
        ) : directPickMode ? (
          <div className="w-full text-center rounded bg-ink-900 text-riso-mustard text-[8px] font-display uppercase tracking-wider py-1 px-1 truncate">
            {lang === 'en' ? '↑ Click an Action' : '↑ Choisissez 1 Action'}
          </div>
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
