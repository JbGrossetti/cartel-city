import React, { useState } from 'react';
import { Info } from 'lucide-react';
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
  const [hoveredCellId, setHoveredCellId] = useState<string | null>(null);

  const interactiveId = getInteractivePlayerId(state);
  const interactivePlayer = state.players[interactiveId];
  const isHumanTurn = interactivePlayer && !interactivePlayer.isAI;

  const isMoveMode =
    isHumanTurn &&
    (state.phase === 'action_move' ||
      state.phase === 'action_venue_relocate' ||
      state.phase === 'symbol_vehicle' ||
      (state.phase === 'event_resolve' && state.pending.currentEvent === 'weekend'));

  const isCellHighlight = (cell: BoardCell): 'none' | 'move' | 'build' | 'venue' | 'dynamite' => {
    if (!isHumanTurn || cell.kind === 'water') return 'none';
    if (state.phase === 'setup_pawns' || isMoveMode) {
      return 'move';
    }
    if (state.phase === 'action_build') {
      return state.pending.buildQueue?.[0]?.cellId === cell.id ? 'build' : 'none';
    }
    if (state.phase === 'event_resolve' && state.pending.currentEvent === 'construction_boom') {
      return cell.kind === 'empty' && !cell.building ? 'build' : 'none';
    }
    if (
      state.phase === 'election_power' &&
      (state.pending.electionRoleIndex ?? 0) === 1
    ) {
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

  const hoveredCell = hoveredCellId
    ? state.board.find((c) => c.id === hoveredCellId) ?? null
    : null;
  const hoveredOwner =
    hoveredCell?.building ? state.players[hoveredCell.building.ownerId] : null;
  const hoveredPawns = hoveredCell
    ? state.pawns.filter((pw) => pw.cellId === hoveredCell.id)
    : [];

  return (
    <div className="rounded-2xl riso-panel overflow-hidden bg-paper-50">
      {/* Slim Architectural Zone Legend */}
      <div className="flex flex-wrap items-center justify-between gap-2 px-3.5 py-2 bg-paper-100/80 border-b border-ink-900/20 text-[10px] font-bold">
        <div className="flex flex-wrap items-center gap-x-3.5 gap-y-1">
          <span className="inline-flex items-center gap-1.5">
            <span className="w-2.5 h-2.5 rounded-sm bg-riso-mustard border border-ink-900/80" />
            <span className="font-display uppercase text-ink-900">Hacienda</span>
            <span className="text-ink-500 font-semibold hidden sm:inline">
              {lang === 'en' ? 'Sell · Kidnap' : 'Vente · Enlèv.'}
            </span>
          </span>
          <span className="inline-flex items-center gap-1.5">
            <span className="w-2.5 h-2.5 rounded-sm bg-riso-coral border border-ink-900/80" />
            <span className="font-display uppercase text-ink-900">{lang === 'en' ? 'Bank' : 'Banque'}</span>
            <span className="text-ink-500 font-semibold hidden sm:inline">
              {lang === 'en' ? 'Weapons' : 'Armes'}
            </span>
          </span>
          <span className="inline-flex items-center gap-1.5">
            <span className="w-2.5 h-2.5 rounded-sm bg-riso-pink border border-ink-900/80" />
            <span className="font-display uppercase text-ink-900">{lang === 'en' ? 'Casino' : 'Casino'}</span>
            <span className="text-ink-500 font-semibold hidden sm:inline">
              {lang === 'en' ? 'Drugs' : 'Drogue'}
            </span>
          </span>
          <span className="inline-flex items-center gap-1.5">
            <span className="w-2.5 h-2.5 rounded-sm bg-paper-50 border border-ink-900/40" />
            <span className="font-display uppercase text-ink-900">
              {lang === 'en' ? 'Open Lots' : 'Terrains'}
            </span>
            <span className="text-ink-500 font-semibold hidden sm:inline">
              {lang === 'en' ? 'Build' : 'Construire'}
            </span>
          </span>
        </div>
        <span className="text-[10px] font-mono font-bold text-ink-500 uppercase">
          10×7 Atlas
        </span>
      </div>

      {/* 10x7 M4 Luis Barragán Coastal City Map */}
      <div className="relative bg-paper-100">
        <div
          className="absolute inset-0 bg-[length:100%_100%] bg-no-repeat pointer-events-none"
          style={{ backgroundImage: 'url(art/riso_board_map.webp)' }}
        />

        <div
          className="relative grid gap-1 p-2"
          style={{ gridTemplateColumns: `repeat(${BOARD_COLS}, minmax(0, 1fr))` }}
          onMouseLeave={() => setHoveredCellId(null)}
        >
          {state.board.map((cell) => {
            const pawnsHere = state.pawns.filter((pw) => pw.cellId === cell.id);
            const highlight = isCellHighlight(cell);
            const owner = cell.building ? state.players[cell.building.ownerId] : null;

            let bgCls =
              'bg-transparent border-ink-900/15 hover:bg-paper-50/50 hover:border-ink-900/60';
            if (cell.kind === 'water') {
              bgCls = 'bg-transparent border-transparent pointer-events-none';
            } else if (cell.kind === 'residence') {
              bgCls = 'bg-transparent border-ink-900/35 hover:border-ink-900 hover:bg-riso-mustard/20';
            } else if (cell.kind === 'bank') {
              bgCls =
                'bg-riso-coral text-paper-50 border-ink-900 shadow-riso-sm overflow-hidden hover:brightness-110';
            } else if (cell.kind === 'casino') {
              bgCls =
                'bg-riso-cobalt text-paper-50 border-riso-pink shadow-riso-sm overflow-hidden hover:brightness-110';
            } else if (cell.building && owner) {
              bgCls = 'bg-paper-50/95 border-ink-900/85 shadow-[1.5px_1.5px_0px_#1E1715] overflow-hidden';
            }

            const hlCls =
              highlight === 'venue'
                ? 'ring-3 ring-riso-mustard animate-beacon scale-[1.03] z-20 cursor-pointer'
                : highlight === 'dynamite'
                ? 'ring-3 ring-riso-coral animate-beacon scale-[1.03] z-20 cursor-pointer'
                : highlight === 'build'
                ? 'ring-3 ring-riso-teal scale-[1.03] z-20 cursor-pointer bg-riso-teal/20'
                : highlight === 'move'
                ? 'cursor-pointer hover:border-ink-900 hover:bg-riso-mustard/35'
                : '';

            return (
              <div
                key={cell.id}
                onMouseEnter={() => cell.kind !== 'water' && setHoveredCellId(cell.id)}
                onClick={() => cell.kind !== 'water' && onCellClick(cell)}
                className={`relative min-h-[48px] sm:min-h-[54px] rounded-md border p-1 flex flex-col justify-between transition-all duration-150 ${bgCls} ${hlCls}`}
              >
                {/* Bespoke M4 Artwork for Banks & Casinos */}
                {(cell.kind === 'bank' || cell.kind === 'casino') && cell.venue && (
                  <>
                    <img
                      src={`art/venues/${cell.venue.id.replace('-', '_')}.webp`}
                      alt={t(cell.venue.name, lang)}
                      className="absolute inset-0 w-full h-full object-cover opacity-70 pointer-events-none select-none"
                      draggable={false}
                    />
                    <div
                      className={`absolute inset-0 pointer-events-none ${
                        cell.kind === 'bank'
                          ? 'bg-gradient-to-b from-[#4B0E14]/90 via-[#8E1E29]/35 to-[#1E1715]/85'
                          : 'bg-gradient-to-b from-[#16252C]/90 via-[#324A54]/35 to-[#1E1715]/85'
                      }`}
                    />
                  </>
                )}

                {/* Owner Accent Stripe for Buildings (prevents cramped text truncation!) */}
                {cell.building && owner && (
                  <div
                    className="absolute top-0 inset-x-0 h-1.5 border-b border-ink-900/50"
                    style={{ backgroundColor: owner.color }}
                  />
                )}

                {/* Cell Top Header */}
                <div className="relative z-10 flex items-start justify-between gap-0.5">
                  {cell.kind === 'residence' && (
                    <span className="font-display text-[6.5px] uppercase tracking-tight text-ink-900 bg-paper-50/92 px-1 py-0.5 rounded border border-ink-900/60 leading-none">
                      HACIENDA
                    </span>
                  )}

                  {(cell.kind === 'bank' || cell.kind === 'casino') && (
                    <div className="w-full">
                      <div className="flex items-center justify-between gap-0.5">
                        <span className="font-display text-[7.5px] uppercase tracking-wider text-paper-50 drop-shadow leading-none">
                          {cell.kind === 'bank' ? t(UI.bank, lang) : t(UI.casino, lang)}
                        </span>
                        {cell.venue && (
                          <StarRow
                            count={cell.venue.tier}
                            className="w-2.5 h-2.5 text-riso-mustard shrink-0"
                          />
                        )}
                      </div>
                      {cell.venue ? (
                        <div className="mt-0.5 inline-block rounded bg-ink-900/65 px-1 py-[1px] text-[8px] font-mono font-bold text-paper-50 leading-tight">
                          {cell.venue.cost.pawns}P·
                          {cell.kind === 'bank'
                            ? `${cell.venue.cost.weapons}W`
                            : `${cell.venue.cost.drugs}D`}
                          {cell.venue.cost.corruption ? `·${cell.venue.cost.corruption}C` : ''}
                        </div>
                      ) : (
                        <div className="text-[9px] opacity-60">—</div>
                      )}
                    </div>
                  )}

                  {cell.building && owner && (
                    <div className="w-full pt-1 flex flex-col items-center">
                      <BuildingPictogram type={cell.building.type} className="w-5 h-5 sm:w-6 sm:h-6" />
                      {cell.building.type === 'warehouse' && (
                        <div className="mt-0.5 flex items-center justify-center gap-0.5">
                          {Array.from({ length: WAREHOUSE_CAPACITY }).map((_, slotIdx) => {
                            const tok = cell.building?.tokens[slotIdx];
                            return tok ? (
                              <ResourceDot key={slotIdx} type={tok} size="sm" />
                            ) : (
                              <span
                                key={slotIdx}
                                className="inline-block w-2.5 h-2.5 rounded-full border border-ink-900/35 bg-paper-100"
                              />
                            );
                          })}
                        </div>
                      )}
                    </div>
                  )}
                </div>

                {/* Tactile Enamel Gangster Pawns */}
                {pawnsHere.length > 0 && (
                  <div className="relative z-10 mt-auto pt-0.5 flex flex-wrap gap-0.5 items-center">
                    {pawnsHere.map((pw) => {
                      const p = state.players[pw.ownerId];
                      const isSelected = state.pending.selectedPawnId === pw.id;
                      const movableIds = state.pending.movablePawnIds;
                      const isMovable =
                        isMoveMode &&
                        pw.ownerId === interactiveId &&
                        (!movableIds || movableIds.includes(pw.id));
                      return (
                        <button
                          key={pw.id}
                          type="button"
                          onClick={(e) => {
                            if (isMovable) {
                              e.stopPropagation();
                              onPawnClick(pw.id);
                            }
                          }}
                          title={`${p.name}${pw.isGodfatherBonus ? ' (Godfather)' : ''}`}
                          className={`relative flex h-5 w-5 sm:h-[22px] sm:w-[22px] items-center justify-center rounded-full border-[1.5px] border-ink-900 text-[9px] font-black text-paper-50 transition-all duration-150 ${
                            isSelected
                              ? 'scale-125 ring-2 ring-riso-mustard z-30 shadow-md'
                              : isMovable
                              ? 'ring-2 ring-paper-50/90 hover:scale-115 shadow-sm cursor-pointer'
                              : isMoveMode
                              ? 'opacity-40 pointer-events-none'
                              : 'ring-1 ring-paper-50/60 shadow-sm'
                          }`}
                          style={{ backgroundColor: p.color }}
                        >
                          {p.name.slice(0, 1).toUpperCase()}
                          {pw.isGodfatherBonus && (
                            <span className="absolute -top-2 -right-1 text-[8px] leading-none">
                              👑
                            </span>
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

      {/* Live Fixed-Height Tabletop Tile Inspector Bar (zero layout jump!) */}
      <div className="h-[46px] px-3.5 bg-paper-50 border-t border-ink-900/20 flex items-center justify-between gap-3 overflow-hidden">
        {hoveredCell ? (
          hoveredCell.venue ? (
            <div className="flex items-center gap-2.5 min-w-0 flex-1 animate-rise">
              <img
                src={`art/venues/${hoveredCell.venue.id.replace('-', '_')}.webp`}
                alt={t(hoveredCell.venue.name, lang)}
                className="w-8 h-8 rounded-md object-cover border border-ink-900 shrink-0"
              />
              <div className="min-w-0 flex-1">
                <div className="flex items-center gap-2">
                  <span className="font-display text-xs uppercase text-ink-900 truncate">
                    {t(hoveredCell.venue.name, lang)}
                  </span>
                  <StarRow count={hoveredCell.venue.tier} className="w-3 h-3 text-riso-mustard shrink-0" />
                  <span className="text-[10px] font-mono font-bold text-ink-700 bg-paper-100 border border-ink-900/25 rounded px-1.5 py-0.5 shrink-0">
                    {hoveredCell.venue.cost.pawns}P ·{' '}
                    {hoveredCell.kind === 'bank'
                      ? `${hoveredCell.venue.cost.weapons} ${lang === 'en' ? 'Wpn' : 'Arm'}`
                      : `${hoveredCell.venue.cost.drugs} ${lang === 'en' ? 'Drg' : 'Drg'}`}
                    {hoveredCell.venue.cost.corruption
                      ? ` · ${hoveredCell.venue.cost.corruption} Corr`
                      : ''}
                  </span>
                </div>
                <div className="text-[11px] font-semibold text-riso-teal truncate">
                  {lang === 'en' ? 'Reward: ' : 'Récompense : '}
                  {t(hoveredCell.venue.rewardText, lang)}
                </div>
              </div>
              {hoveredPawns.length > 0 && (
                <div className="hidden sm:flex items-center gap-1 text-[10px] font-bold text-ink-700 shrink-0">
                  {hoveredPawns.length} {lang === 'en' ? 'pawn(s)' : 'pion(s)'}
                </div>
              )}
            </div>
          ) : hoveredCell.building && hoveredOwner ? (
            <div className="flex items-center gap-3 min-w-0 flex-1 animate-rise">
              <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-paper-100 border border-ink-900/60 shrink-0">
                <BuildingPictogram type={hoveredCell.building.type} className="w-7 h-7" />
              </div>
              <div className="min-w-0 flex-1">
                <div className="flex items-center gap-2">
                  <span
                    className="h-2.5 w-2.5 rounded-full border border-ink-900 shrink-0"
                    style={{ backgroundColor: hoveredOwner.color }}
                  />
                  <span className="font-display text-xs uppercase text-ink-900 truncate">
                    {hoveredOwner.name} · {t(BUILDING_LABELS[hoveredCell.building.type], lang)}
                  </span>
                </div>
                <div className="text-[11px] font-medium text-ink-700 flex items-center gap-2">
                  {hoveredCell.building.type === 'warehouse' ? (
                    <>
                      <span>
                        {lang === 'en' ? 'Stored' : 'Stock'} ({hoveredCell.building.tokens.length}/
                        {WAREHOUSE_CAPACITY})
                      </span>
                      <span className="inline-flex items-center gap-1">
                        {hoveredCell.building.tokens.map((tok, i) => (
                          <ResourceDot key={i} type={tok} size="sm" />
                        ))}
                      </span>
                    </>
                  ) : hoveredCell.building.type === 'drug_lab' ? (
                    <span>
                      {lang === 'en'
                        ? 'Produce while occupied: +1 Drug token & +1 Drugs Track'
                        : 'Production si occupé : +1 jeton Drogue & +1 piste Drogue'}
                    </span>
                  ) : (
                    <span>
                      {lang === 'en'
                        ? 'Produce while occupied: +1 Weapon token & +1 Weapons Track'
                        : 'Production si occupé : +1 jeton Arme & +1 piste Armes'}
                    </span>
                  )}
                </div>
              </div>
            </div>
          ) : hoveredCell.kind === 'residence' ? (
            <div className="flex items-center gap-2.5 text-xs text-ink-700 animate-rise">
              <span className="px-2 py-0.5 rounded bg-riso-mustard border border-ink-900 font-display text-[10px] uppercase text-ink-900">
                HACIENDA
              </span>
              <span className="font-medium truncate">
                {lang === 'en'
                  ? 'Station a pawn here to Sell warehouse stock (+1 track/token) or Kidnap (+1 Hostage, +1 Corruption).'
                  : 'Placez un pion ici pour Vendre votre stock (+1 piste/jeton) ou Enlever (+1 Otage, +1 Corruption).'}
              </span>
            </div>
          ) : (
            <div className="flex items-center gap-2 text-xs text-ink-500 animate-rise">
              <span className="font-mono font-bold text-ink-700">{hoveredCell.id}</span>
              <span>·</span>
              <span>
                {lang === 'en'
                  ? 'Open City Lot — Move a pawn here and Build a Warehouse, Drug Lab, or Weapons Factory.'
                  : 'Terrain libre — Déplacez un pion ici pour Construire un Entrepôt, Labo ou Usine.'}
              </span>
            </div>
          )
        ) : (
          <div className="flex items-center gap-2 text-xs text-ink-500">
            <Info className="w-4 h-4 text-ink-500 shrink-0" />
            <span className="truncate">
              {lang === 'en'
                ? 'Hover any Bank, Casino, Hacienda, or Building to inspect exact costs & rewards.'
                : 'Survolez une Banque, un Casino, une Hacienda ou un bâtiment pour voir les coûts et récompenses.'}
            </span>
          </div>
        )}
      </div>
    </div>
  );
};
