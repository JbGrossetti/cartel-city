import React from 'react';
import { BOARD_COLS, WAREHOUSE_CAPACITY } from '../game/data';
import { getInteractivePlayerId } from '../game/engine';
import { BoardCell, GameState, Language } from '../game/types';
import { BUILDING_LABELS, t, UI } from '../i18n/translations';
import { BuildingPictogram, ResourceDot, StarRow } from './Pictogram';

interface GameBoardProps {
  state: GameState;
  lang: Language;
  onCellClick: (cell: BoardCell) => void;
  onPawnClick: (pawnId: string) => void;
}

export const GameBoard: React.FC<GameBoardProps> = ({
  state,
  lang,
  onCellClick,
  onPawnClick,
}) => {
  const interactiveId = getInteractivePlayerId(state);
  const interactivePlayer = state.players[interactiveId];
  const isHumanTurn = interactivePlayer && !interactivePlayer.isAI;

  const isCellHighlight = (cell: BoardCell): 'none' | 'move' | 'build' | 'venue' | 'dynamite' => {
    if (!isHumanTurn) return 'none';
    if (
      state.phase === 'setup_pawns' ||
      state.phase === 'action_move' ||
      state.phase === 'symbol_vehicle' ||
      (state.phase === 'event_resolve' && state.pending.currentEvent === 'weekend')
    ) {
      return 'move';
    }
    if (state.phase === 'action_build') {
      return state.pending.buildQueue?.[0]?.cellId === cell.id ? 'build' : 'none';
    }
    if (state.phase === 'event_resolve' && state.pending.currentEvent === 'construction_boom') {
      return cell.kind === 'empty' && !cell.building ? 'build' : 'none';
    }
    if (state.phase === 'action_venue' && !state.pending.awaitingReplacementSlot) {
      return state.pending.eligibleVenueCells?.includes(cell.id) ? 'venue' : 'none';
    }
    if (state.phase === 'symbol_dynamite') {
      const myTeam = interactivePlayer.teamId;
      if (cell.building && state.players[cell.building.ownerId].teamId !== myTeam) {
        return 'dynamite';
      }
    }
    return 'none';
  };

  return (
    <div className="relative rounded-2xl overflow-hidden border border-slate-700/80 shadow-card bg-noir-900">
      {/* Twilight Isometric City Art Backdrop */}
      <div
        className="absolute inset-0 bg-cover bg-center opacity-48 pointer-events-none"
        style={{ backgroundImage: 'url(/art/city_board_bg.webp)', opacity: 0.48 }}
      />
      <div className="absolute inset-0 bg-gradient-to-b from-noir-950/60 via-noir-900/45 to-noir-950/70 pointer-events-none" />

      {/* 8 x 6 Interactive City Grid */}
      <div
        className="relative grid gap-1.5 p-2.5 sm:p-3"
        style={{ gridTemplateColumns: `repeat(${BOARD_COLS}, minmax(0, 1fr))` }}
      >
        {state.board.map((cell) => {
          const pawnsHere = state.pawns.filter((pw) => pw.cellId === cell.id);
          const highlight = isCellHighlight(cell);
          const owner = cell.building ? state.players[cell.building.ownerId] : null;

          let bgCls = 'bg-noir-950/55 border-slate-700/50';
          if (cell.kind === 'residence') {
            bgCls = 'bg-amber-950/55 border-amber-500/45';
          } else if (cell.kind === 'bank') {
            bgCls = 'bg-slate-900/85 border-amber-400/55';
          } else if (cell.kind === 'casino') {
            bgCls = 'bg-rose-950/75 border-rose-400/55';
          } else if (cell.building && owner) {
            bgCls = 'bg-noir-900/85 border-slate-600/80';
          }

          const hlCls =
            highlight === 'venue'
              ? 'ring-2 ring-amber-400 shadow-lamp cursor-pointer hover:bg-amber-500/20'
              : highlight === 'dynamite'
              ? 'ring-2 ring-rose-500 cursor-pointer hover:bg-rose-500/25'
              : highlight === 'build'
              ? 'ring-2 ring-emerald-400 cursor-pointer hover:bg-emerald-500/20'
              : highlight === 'move'
              ? 'cursor-pointer hover:border-amber-400/80 hover:bg-amber-500/10'
              : '';

          return (
            <div
              key={cell.id}
              onClick={() => onCellClick(cell)}
              title={
                cell.venue
                  ? `${t(cell.venue.name, lang)} (${cell.venue.tier}★) — ${t(cell.venue.rewardText, lang)}`
                  : cell.building && owner
                  ? `${owner.name}: ${t(BUILDING_LABELS[cell.building.type], lang)}`
                  : cell.kind === 'residence'
                  ? t(UI.residence, lang)
                  : t(UI.emptyPlot, lang)
              }
              className={`relative min-h-[66px] sm:min-h-[74px] rounded-xl border p-1.5 flex flex-col justify-between transition-all ${bgCls} ${hlCls}`}
            >
              {/* Cell Top Header */}
              <div className="flex items-start justify-between gap-1">
                {cell.kind === 'residence' && (
                  <span className="text-[9px] font-bold uppercase tracking-wider text-amber-300 bg-amber-500/15 px-1.5 py-0.5 rounded">
                    {t(UI.residence, lang)}
                  </span>
                )}

                {cell.kind === 'bank' && (
                  <div className="w-full">
                    <div className="flex items-center justify-between">
                      <span className="text-[9px] font-extrabold uppercase tracking-wider text-amber-300">
                        {t(UI.bank, lang)}
                      </span>
                      {cell.venue && <StarRow count={cell.venue.tier} className="w-2.5 h-2.5" />}
                    </div>
                    {cell.venue ? (
                      <div className="mt-0.5 text-[9px] font-mono text-slate-200 leading-tight space-y-0.5">
                        <div>
                          {cell.venue.cost.pawns}👤 · {cell.venue.cost.weapons}🔫
                          {cell.venue.cost.corruption ? ` · ${cell.venue.cost.corruption}💰` : ''}
                        </div>
                        {cell.venue.cost.weaponToken ? (
                          <div className="text-rose-300">+1 W-Tok</div>
                        ) : null}
                      </div>
                    ) : (
                      <div className="text-[9px] text-slate-500 italic">—</div>
                    )}
                  </div>
                )}

                {cell.kind === 'casino' && (
                  <div className="w-full">
                    <div className="flex items-center justify-between">
                      <span className="text-[9px] font-extrabold uppercase tracking-wider text-rose-300">
                        {t(UI.casino, lang)}
                      </span>
                      {cell.venue && <StarRow count={cell.venue.tier} className="w-2.5 h-2.5" />}
                    </div>
                    {cell.venue ? (
                      <div className="mt-0.5 text-[9px] font-mono text-slate-200 leading-tight space-y-0.5">
                        <div>
                          {cell.venue.cost.pawns}👤 · {cell.venue.cost.drugs}💊
                          {cell.venue.cost.corruption ? ` · ${cell.venue.cost.corruption}💰` : ''}
                        </div>
                        {cell.venue.cost.drugToken ? (
                          <div className="text-sky-300">+1 D-Tok</div>
                        ) : null}
                      </div>
                    ) : (
                      <div className="text-[9px] text-slate-500 italic">—</div>
                    )}
                  </div>
                )}

                {cell.building && owner && (
                  <div className="w-full">
                    <div className="flex items-center gap-1">
                      <span
                        className="flex h-4 w-4 items-center justify-center rounded text-noir-950 shrink-0"
                        style={{ backgroundColor: owner.color }}
                      >
                        <BuildingPictogram type={cell.building.type} className="w-3 h-3" />
                      </span>
                      <span className="text-[9px] font-bold uppercase tracking-tight text-slate-200 truncate">
                        {cell.building.type === 'warehouse'
                          ? lang === 'en'
                            ? 'WH'
                            : 'ENT'
                          : cell.building.type === 'drug_lab'
                          ? 'LAB'
                          : lang === 'en'
                          ? 'ARMS'
                          : 'ARM'}
                      </span>
                    </div>
                    {/* Warehouse 3-slot Inventory Pips */}
                    {cell.building.type === 'warehouse' && (
                      <div className="mt-1 flex items-center gap-1">
                        {Array.from({ length: WAREHOUSE_CAPACITY }).map((_, slotIdx) => {
                          const tok = cell.building?.tokens[slotIdx];
                          return tok ? (
                            <ResourceDot key={slotIdx} type={tok} size="sm" />
                          ) : (
                            <span
                              key={slotIdx}
                              className="inline-block w-2.5 h-2.5 rounded-full border border-slate-600/80 bg-noir-950/70"
                            />
                          );
                        })}
                      </div>
                    )}
                  </div>
                )}
              </div>

              {/* Pawns standing on this cell */}
              {pawnsHere.length > 0 && (
                <div className="mt-auto pt-1 flex flex-wrap gap-1 items-center">
                  {pawnsHere.map((pw) => {
                    const p = state.players[pw.ownerId];
                    const tm = state.teams.find((x) => x.id === p.teamId);
                    const isSelected = state.pending.selectedPawnId === pw.id;
                    return (
                      <button
                        key={pw.id}
                        type="button"
                        onClick={(e) => {
                          if (
                            isHumanTurn &&
                            pw.ownerId === interactiveId &&
                            (state.phase === 'action_move' ||
                              state.phase === 'symbol_vehicle' ||
                              (state.phase === 'event_resolve' &&
                                state.pending.currentEvent === 'weekend'))
                          ) {
                            e.stopPropagation();
                            onPawnClick(pw.id);
                          }
                        }}
                        title={`${p.name}${pw.isGodfatherBonus ? ' (Godfather)' : ''}`}
                        className={`relative flex h-6 w-6 items-center justify-center rounded-full text-[10px] font-extrabold text-noir-950 shadow transition ${
                          isSelected
                            ? 'scale-110 ring-2 ring-amber-300 ring-offset-1 ring-offset-noir-950'
                            : 'ring-2'
                        }`}
                        style={{
                          backgroundColor: p.color,
                          borderColor: tm?.accent ?? '#fff',
                          boxShadow: isSelected ? '0 0 12px rgba(251,191,36,0.9)' : undefined,
                        }}
                      >
                        {p.name.slice(0, 1).toUpperCase()}
                        {pw.isGodfatherBonus && (
                          <span className="absolute -top-1 -right-1 text-[8px] leading-none">👑</span>
                        )}
                      </button>
                    );
                  })}
                </div>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
};
