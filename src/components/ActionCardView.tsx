import React from 'react';
import { ActionCard, Language } from '../game/types';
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

  return (
    <div
      onClick={interactive ? onSelect : undefined}
      className={`group relative flex flex-col justify-between rounded-xl border transition-all duration-200 select-none ${
        compact ? 'w-32 p-2.5' : 'w-40 sm:w-44 p-3'
      } ${
        selected
          ? 'border-amber-400 bg-noir-800 -translate-y-2 shadow-lamp ring-1 ring-amber-400/50'
          : 'border-slate-700/80 card-surface hover:border-amber-500/60 hover:-translate-y-1'
      } ${interactive ? 'cursor-pointer' : ''}`}
    >
      {/* Top Action Icons */}
      <div className="space-y-1.5">
        {card.actions.map((act, idx) => {
          const meta = ACTION_LABELS[act];
          return (
            <div
              key={`${act}-${idx}`}
              className="flex items-center gap-2 rounded-lg bg-noir-950/75 px-2 py-1.5 border border-slate-800/90"
            >
              <div
                className={`shrink-0 rounded-md p-1 ${
                  act === 'move'
                    ? 'bg-amber-500/15 text-amber-300'
                    : act === 'heist' || act === 'casino'
                    ? 'bg-rose-500/15 text-rose-300'
                    : 'bg-sky-500/15 text-sky-300'
                }`}
              >
                <ActionPictogram action={act} className={compact ? 'w-4 h-4' : 'w-5 h-5'} />
              </div>
              <div className="min-w-0">
                <div className="font-display text-sm font-bold uppercase tracking-wide text-slate-100 leading-tight truncate">
                  {t(meta.name, lang)}
                </div>
                {!compact && (
                  <div className="text-[10px] text-slate-400 leading-tight truncate">
                    {t(meta.scope, lang)}
                  </div>
                )}
              </div>
            </div>
          );
        })}
      </div>

      {/* Bottom Event Symbol Strip */}
      <div className="mt-2.5 flex items-center justify-between border-t border-slate-700/70 pt-2">
        <div className="flex items-center gap-1.5">
          <span className="flex h-7 w-7 items-center justify-center rounded-full bg-noir-950 border border-slate-700 text-slate-200">
            <SymbolPictogram symbol={card.symbol} className="w-4 h-4" />
          </span>
          <span className="text-[11px] font-semibold uppercase tracking-wider text-slate-300 truncate max-w-[82px]">
            {t(symMeta.name, lang)}
          </span>
        </div>
      </div>

      {/* Play Actions when Selected */}
      {selected && (onPlayVertical || onPlayHorizontal) && (
        <div className="mt-2.5 flex flex-col gap-1.5 pt-1" onClick={(e) => e.stopPropagation()}>
          {onPlayVertical && (
            <button
              type="button"
              onClick={onPlayVertical}
              className="w-full rounded-lg bg-amber-500 px-2.5 py-1.5 text-xs font-bold uppercase tracking-wide text-noir-950 transition hover:bg-amber-400"
            >
              {canBank ? t(UI.playNow, lang) : t(UI.playBeat2, lang)}
            </button>
          )}
          {canBank && onPlayHorizontal && (
            <button
              type="button"
              onClick={onPlayHorizontal}
              className="w-full rounded-lg border border-sky-400/50 bg-sky-500/15 px-2.5 py-1.5 text-xs font-semibold text-sky-200 transition hover:bg-sky-500/25"
            >
              {t(UI.bankForBeat2, lang)}
            </button>
          )}
        </div>
      )}
    </div>
  );
};
