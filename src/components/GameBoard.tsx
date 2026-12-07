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
    if (!isHumanTurn || cell.kind === 'water') return 'none';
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
    <div className="space-y-2">
      {/* Instant 3-Second 4-Zone Color Key */}
      <div className="flex flex-wrap items-center justify-between gap-2 px-3 py-1.5 rounded-xl bg-paper-50 border-2 border-ink-900 text-[10px] font-bold">
        <div className="flex flex-wrap items-center gap-3">
          <span className="inline-flex items-center gap-1.5">
            <span className="w-2.5 h-2.5 rounded-sm bg-riso-mustard border border-ink-900" />
            <span className="font-display uppercase">{lang === 'en' ? 'Hacienda (3)' : 'Hacienda (3)'}</span>
            <span className="text-ink-500 font-semibold">{lang === 'en' ? 'Sell · Kidnap' : 'Vente · Enlèv.'}</span>
          </span>
          <span className="inline-flex items-center gap-1.5">
            <span className="w-2.5 h-2.5 rounded-sm bg-riso-coral border border-ink-900" />
            <span className="font-display uppercase">{lang === 'en' ? 'Bank' : 'Banque'}</span>
            <span className="text-ink-500 font-semibold">{lang === 'en' ? 'Weapons' : 'Armes'}</span>
          </span>
          <span className="inline-flex items-center gap-1.5">
            <span className="w-2.5 h-2.5 rounded-sm bg-riso-pink border border-ink-900" />
            <span className="font-display uppercase">{lang === 'en' ? 'Plaza Casino' : 'Casino'}</span>
            <span className="text-ink-500 font-semibold">{lang === 'en' ? 'Drugs' : 'Drogue'}</span>
          </span>
          <span className="inline-flex items-center gap-1.5">
            <span className="w-2.5 h-2.5 rounded-sm bg-paper-50 border border-ink-900/50" />
            <span className="font-display uppercase">{lang === 'en' ? '56 Open Lots' : '56 Terrains'}</span>
            <span className="text-ink-500 font-semibold">{lang === 'en' ? 'Build' : 'Construire'}</span>
          </span>
        </div>
      </div>

      <div className="relative rounded-2xl overflow-hidden border-2 border-ink-900 shadow-riso bg-paper-100">
        {/* Crisp 1:1 Grid-Aligned M4 Barragán Architectural 10x7 Coastal City Backdrop */}
        <div
          className="absolute inset-0 bg-[length:100%_100%] bg-no-repeat pointer-events-none"
          style={{ backgroundImage: 'url(/art/riso_board_map.webp)' }}
        />

        {/* 10 x 7 City Blocks over the Avenue Grid */}
        <div
          className="relative grid gap-1 p-2"
          style={{ gridTemplateColumns: `repeat(${BOARD_COLS}, minmax(0, 1fr))` }}
        >
          {state.board.map((cell) => {
            const pawnsHere = state.pawns.filter((pw) => pw.cellId === cell.id);
            const highlight = isCellHighlight(cell);
            const owner = cell.building ? state.players[cell.building.ownerId] : null;

            let bgCls = 'bg-transparent border-ink-900/15 hover:bg-paper-50/45 hover:border-ink-900/60';
            if (cell.kind === 'water') {
              bgCls = 'bg-transparent border-transparent pointer-events-none';
            } else if (cell.kind === 'residence') {
              bgCls = 'bg-transparent border-ink-900/35 hover:border-ink-900';
            } else if (cell.kind === 'bank') {
              bgCls = 'bg-riso-coral text-paper-50 border-ink-900 shadow-riso-sm overflow-hidden';
            } else if (cell.kind === 'casino') {
              bgCls = 'bg-riso-cobalt text-paper-50 border-riso-pink shadow-riso-sm overflow-hidden';
            } else if (cell.building && owner) {
              bgCls = 'bg-paper-50/95 border-ink-900 shadow-riso-sm';
            }

          const hlCls =
            highlight === 'venue'
              ? 'ring-4 ring-riso-mustard scale-[1.02] cursor-pointer'
              : highlight === 'dynamite'
              ? 'ring-4 ring-riso-coral scale-[1.02] cursor-pointer'
              : highlight === 'build'
              ? 'ring-4 ring-riso-teal scale-[1.02] cursor-pointer bg-riso-teal/20'
              : highlight === 'move'
              ? 'cursor-pointer hover:border-ink-900 hover:bg-riso-mustard/35'
              : '';

          return (
            <div
              key={cell.id}
              onClick={() => cell.kind !== 'water' && onCellClick(cell)}
              title={
                cell.kind === 'water'
                  ? lang === 'en'
                    ? 'Coastal Bay (Non-playable)'
                    : 'Baie côtière (Mer)'
                  : cell.venue
                  ? `${t(cell.venue.name, lang)} (${cell.venue.tier}★) — ${t(cell.venue.rewardText, lang)}`
                  : cell.building && owner
                  ? `${owner.name}: ${t(BUILDING_LABELS[cell.building.type], lang)}`
                  : cell.kind === 'residence'
                  ? t(UI.residence, lang)
                  : t(UI.emptyPlot, lang)
              }
              className={`relative min-h-[58px] sm:min-h-[68px] rounded-md border p-1 flex flex-col justify-between transition-all ${bgCls} ${hlCls}`}
            >
              {/* Unique Bespoke M4 Artwork for every Bank & Casino tile! */}
              {(cell.kind === 'bank' || cell.kind === 'casino') && cell.venue && (
                <>
                  <img
                    src={`/art/venues/${cell.venue.id.replace('-', '_')}.webp`}
                    alt={t(cell.venue.name, lang)}
                    className="absolute inset-0 w-full h-full object-cover opacity-65 pointer-events-none select-none"
                    draggable={false}
                  />
                  <div
                    className={`absolute inset-0 pointer-events-none ${
                      cell.kind === 'bank'
                        ? 'bg-gradient-to-b from-[#5E1119]/85 via-[#8E1E29]/45 to-[#1E1715]/80'
                        : 'bg-gradient-to-b from-[#1E2E36]/85 via-[#324A54]/45 to-[#1E1715]/80'
                    }`}
                  />
                </>
              )}

              {/* Cell Top Header */}
              <div className="relative z-10 flex items-start justify-between gap-1">
                {cell.kind === 'residence' && (
                  <div className="w-full flex items-center justify-between gap-1">
                    <span className="font-display text-[7px] uppercase tracking-tighter text-ink-900 bg-paper-50/90 px-1 py-0.5 rounded border border-ink-900/70 leading-none">
                      HACIENDA
                    </span>
                  </div>
                )}

                {cell.kind === 'bank' && (
                  <div className="w-full">
                    <div className="flex items-center justify-between">
                      <span className="font-display text-[8px] uppercase tracking-wider text-paper-50 drop-shadow">
                        {t(UI.bank, lang)}
                      </span>
                      {cell.venue && (
                        <span className="inline-flex items-center gap-0.5 text-riso-mustard">
                          <StarRow count={cell.venue.tier} className="w-2.5 h-2.5 text-riso-mustard" />
                        </span>
                      )}
                    </div>
                    {cell.venue ? (
                      <div className="mt-0.5 text-[8.5px] font-mono font-bold text-paper-50 leading-tight drop-shadow">
                        {cell.venue.cost.pawns}P · {cell.venue.cost.weapons}W
                        {cell.venue.cost.corruption ? ` · ${cell.venue.cost.corruption}C` : ''}
                      </div>
                    ) : (
                      <div className="text-[9px] opacity-60">—</div>
                    )}
                  </div>
                )}

                {cell.kind === 'casino' && (
                  <div className="w-full">
                    <div className="flex items-center justify-between">
                      <span className="font-display text-[8px] uppercase tracking-wider text-paper-50 drop-shadow">
                        {t(UI.casino, lang)}
                      </span>
                      {cell.venue && (
                        <StarRow count={cell.venue.tier} className="w-2.5 h-2.5 text-riso-mustard" />
                      )}
                    </div>
                    {cell.venue ? (
                      <div className="mt-0.5 text-[8.5px] font-mono font-bold text-paper-50 leading-tight drop-shadow">
                        {cell.venue.cost.pawns}P · {cell.venue.cost.drugs}D
                        {cell.venue.cost.corruption ? ` · ${cell.venue.cost.corruption}C` : ''}
                      </div>
                    ) : (
                      <div className="text-[9px] opacity-60">—</div>
                    )}
                  </div>
                )}

                {cell.building && owner && (
                  <div className="w-full">
                    <div className="flex items-center gap-1">
                      <span
                        className="h-3 w-3 rounded-sm border border-ink-900 shrink-0"
                        style={{ backgroundColor: owner.color }}
                      />
                      <BuildingPictogram type={cell.building.type} className="w-5 h-5" />
                      <span className="font-display text-[9px] uppercase tracking-tight text-ink-900 truncate">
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
                    {cell.building.type === 'warehouse' && (
                      <div className="mt-1 flex items-center gap-1">
                        {Array.from({ length: WAREHOUSE_CAPACITY }).map((_, slotIdx) => {
                          const tok = cell.building?.tokens[slotIdx];
                          return tok ? (
                            <ResourceDot key={slotIdx} type={tok} size="sm" />
                          ) : (
                            <span
                              key={slotIdx}
                              className="inline-block w-3 h-3 rounded-full border-2 border-ink-900/35 bg-paper-100"
                            />
                          );
                        })}
                      </div>
                    )}
                  </div>
                )}
              </div>

              {/* Gangster Pawns */}
              {pawnsHere.length > 0 && (
                <div className="relative z-10 mt-auto pt-1 flex flex-wrap gap-1 items-center">
                  {pawnsHere.map((pw) => {
                    const p = state.players[pw.ownerId];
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
                        className={`relative flex h-6 w-6 items-center justify-center rounded-full border-2 border-ink-900 text-[10px] font-extrabold text-paper-50 transition ${
                          isSelected
                            ? 'scale-125 ring-2 ring-riso-mustard shadow-riso-sm'
                            : 'shadow-riso-sm'
                        }`}
                        style={{ backgroundColor: p.color }}
                      >
                        {p.name.slice(0, 1).toUpperCase()}
                        {pw.isGodfatherBonus && (
                          <span className="absolute -top-2 -right-1 text-[9px] leading-none">👑</span>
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
    </div>
  );
};
