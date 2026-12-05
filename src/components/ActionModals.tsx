import React, { useState } from 'react';
import { Check, Crown, ShieldAlert, Skull, Sparkles, Trophy } from 'lucide-react';
import { EVENT_CARDS, OBJECTIVES, ROLE_META, ROLE_ORDER } from '../game/data';
import {
  getInteractivePlayerId,
  getObjectiveProgress,
  getPlayerStock,
} from '../game/engine';
import {
  ActionType,
  BuildingType,
  GameState,
  Language,
} from '../game/types';
import { ACTION_LABELS, BUILDING_LABELS, t, UI } from '../i18n/translations';
import { ActionCardView } from './ActionCardView';
import { ActionPictogram, BuildingPictogram, StarRow } from './Pictogram';

interface ActionBarProps {
  state: GameState;
  lang: Language;
  onChooseCardOrder: (firstCardId: string) => void;
  onChooseAction: (action: ActionType) => void;
  onSelectPawn: (pawnId: string) => void;
  onFinishMove: () => void;
  onChooseBuild: (b: BuildingType | 'skip') => void;
  onExecuteVenue: (cellId: string) => void;
  onChooseReplacementTier: (tier: 1 | 2 | 3) => void;
  onFinishVenue: () => void;
  onConfirmSell: (d: number, w: number, hostages: ('drug' | 'weapon' | 'corruption')[]) => void;
  onSkipDynamite: () => void;
  onResolveWar: (targetId: number | 'skip') => void;
  onConfirmReroll: (discardIds: string[]) => void;
  onSubmitBid: (amount: number) => void;
  onAssignRole: (playerId: number) => void;
  onResolvePower: (
    payload:
      | { kind: 'skip' }
      | { kind: 'mayor'; targetPlayerId: number; pile: 'A' | 'B' }
      | { kind: 'commissioner'; targetPlayerId: number }
  ) => void;
  onDismissCurtain: () => void;
  onNewGame: () => void;
  selectedBuildForBoom: BuildingType;
  onSelectBuildForBoom: (b: BuildingType) => void;
}

export const ActionController: React.FC<ActionBarProps> = ({
  state,
  lang,
  onChooseCardOrder,
  onChooseAction,
  onSelectPawn,
  onFinishMove,
  onChooseBuild,
  onExecuteVenue,
  onChooseReplacementTier,
  onFinishVenue,
  onConfirmSell,
  onSkipDynamite,
  onResolveWar,
  onConfirmReroll,
  onSubmitBid,
  onAssignRole,
  onResolvePower,
  onDismissCurtain,
  onNewGame,
  selectedBuildForBoom,
  onSelectBuildForBoom,
}) => {
  const pid = getInteractivePlayerId(state);
  const player = state.players[pid];

  // Local states for interactive pickers
  const [sellD, setSellD] = useState(0);
  const [sellW, setSellW] = useState(0);
  const [hostageBonuses, setHostageBonuses] = useState<('drug' | 'weapon' | 'corruption')[]>([]);
  const [rerollSelected, setRerollSelected] = useState<string[]>([]);
  const [bidAmount, setBidAmount] = useState(0);

  // Pass-and-play Privacy Curtain
  if (state.needsPrivacyCurtainForPlayerId !== null) {
    const nextP = state.players[state.needsPrivacyCurtainForPlayerId];
    return (
      <div className="fixed inset-0 z-50 bg-noir-950/95 backdrop-blur-md flex items-center justify-center p-6">
        <div className="max-w-md w-full rounded-2xl border border-amber-500/40 card-surface p-8 text-center space-y-5">
          <div className="text-xs font-bold uppercase tracking-[0.2em] text-amber-400">
            {t(UI.passDeviceTitle, lang)}
          </div>
          <div className="flex items-center justify-center gap-3">
            <span
              className="h-5 w-5 rounded-full ring-2 ring-white/30"
              style={{ backgroundColor: nextP.color }}
            />
            <h2 className="font-display text-4xl font-extrabold uppercase tracking-wider text-white">
              {nextP.name}
            </h2>
          </div>
          <p className="text-sm text-slate-400">{t(UI.passDeviceSub, lang)}</p>
          <button
            type="button"
            onClick={onDismissCurtain}
            className="w-full rounded-xl bg-amber-500 py-3 font-display text-lg font-extrabold uppercase tracking-wider text-noir-950 hover:bg-amber-400"
          >
            {t(UI.readyReveal, lang)}
          </button>
        </div>
      </div>
    );
  }

  // Victory Modal
  if (state.phase === 'game_over' && state.winnerTeamId !== null) {
    const winnerTeam = state.teams.find((tm) => tm.id === state.winnerTeamId)!;
    return (
      <div className="fixed inset-0 z-50 bg-noir-950/90 backdrop-blur-md flex items-center justify-center p-4 overflow-y-auto">
        <div className="max-w-2xl w-full rounded-2xl border border-amber-400/60 card-surface p-6 sm:p-8 space-y-6">
          <div className="text-center space-y-2">
            <Trophy className="w-12 h-12 text-amber-400 mx-auto" />
            <div className="text-xs font-bold uppercase tracking-[0.2em] text-amber-400">
              {t(UI.victoryTitle, lang)}
            </div>
            <h2
              className="font-display text-4xl sm:text-5xl font-extrabold uppercase tracking-wider"
              style={{ color: winnerTeam.accent }}
            >
              {t(winnerTeam.name, lang)}
            </h2>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            {state.players.map((p) => {
              const p1 = getObjectiveProgress(state, p.id, p.objectives[0]);
              const p2 = getObjectiveProgress(state, p.id, p.objectives[1]);
              const isWin = p.teamId === state.winnerTeamId;
              return (
                <div
                  key={p.id}
                  className={`rounded-xl border p-3.5 ${
                    isWin ? 'border-amber-400/50 bg-amber-500/10' : 'border-slate-800 bg-noir-950/70'
                  }`}
                >
                  <div className="flex items-center gap-2 mb-2">
                    <span className="h-3 w-3 rounded-full" style={{ backgroundColor: p.color }} />
                    <span className="font-bold text-sm text-white">{p.name}</span>
                    {isWin && <Crown className="w-4 h-4 text-amber-400 ml-auto" />}
                  </div>
                  {[p.objectives[0], p.objectives[1]].map((oid, idx) => {
                    const prog = idx === 0 ? p1 : p2;
                    return (
                      <div key={oid} className="text-xs flex items-center justify-between py-0.5">
                        <span className={prog.completed ? 'text-emerald-300' : 'text-slate-400'}>
                          {prog.completed ? '✓ ' : '• '}
                          {t(OBJECTIVES[oid].title, lang)}
                        </span>
                        <span className="font-mono text-[11px] text-slate-400">
                          {prog.current}/{prog.target}
                        </span>
                      </div>
                    );
                  })}
                </div>
              );
            })}
          </div>

          <button
            type="button"
            onClick={onNewGame}
            className="w-full rounded-xl bg-amber-500 py-3 font-display text-xl font-extrabold uppercase tracking-wider text-noir-950 hover:bg-amber-400"
          >
            {t(UI.playAgain, lang)}
          </button>
        </div>
      </div>
    );
  }

  // If AI is acting, show sleek indicator banner
  if (player?.isAI) {
    return (
      <div className="rounded-xl border border-slate-700/80 bg-noir-900/90 px-4 py-2.5 flex items-center gap-3">
        <span
          className="h-3 w-3 rounded-full animate-pulse"
          style={{ backgroundColor: player.color }}
        />
        <span className="text-sm font-semibold text-slate-200">
          {player.name} — {t(UI.aiThinking, lang)}
        </span>
      </div>
    );
  }

  // ELECTION MODALS (Bid, Assign, Power)
  if (
    state.phase === 'election_bid' ||
    state.phase === 'election_assign' ||
    state.phase === 'election_power'
  ) {
    const roleIdx = state.pending.electionRoleIndex ?? 0;
    const role = ROLE_ORDER[roleIdx];
    const meta = ROLE_META[role];
    const teamMembers = state.players.filter((p) => p.teamId === state.pending.electionWinnerTeam);

    return (
      <div className="fixed inset-0 z-40 bg-noir-950/85 backdrop-blur-sm flex items-center justify-center p-4">
        <div className="max-w-lg w-full rounded-2xl border border-amber-500/40 card-surface overflow-hidden">
          <div className="relative h-44">
            <img src={meta.art} alt={meta.title.en} className="w-full h-full object-cover object-top" />
            <div className="absolute inset-0 bg-gradient-to-t from-noir-900 via-noir-900/40 to-transparent" />
            <div className="absolute bottom-3 left-5 right-5">
              <div className="text-[11px] font-bold uppercase tracking-[0.2em] text-amber-400">
                {t(UI.electionTitle, lang)} · {roleIdx + 1}/3
              </div>
              <h3 className="font-display text-3xl font-extrabold uppercase text-white">
                {t(meta.title, lang)}
              </h3>
              <p className="text-xs text-slate-300 mt-0.5">{t(meta.power, lang)}</p>
            </div>
          </div>

          <div className="p-5 space-y-4">
            {state.phase === 'election_bid' && (
              <>
                <div className="flex items-center justify-between">
                  <span className="text-sm font-bold text-white flex items-center gap-2">
                    <span className="h-3 w-3 rounded-full" style={{ backgroundColor: player.color }} />
                    {player.name}
                  </span>
                  <span className="text-xs font-mono text-amber-300">
                    {t(UI.corruption, lang)}: {player.corruption}
                  </span>
                </div>
                <p className="text-xs text-slate-400">{t(UI.blindBidPrompt, lang)}</p>
                <div className="flex items-center gap-4">
                  <input
                    type="range"
                    min={0}
                    max={player.corruption}
                    value={Math.min(bidAmount, player.corruption)}
                    onChange={(e) => setBidAmount(Number(e.target.value))}
                    className="flex-1 accent-amber-500"
                  />
                  <span className="w-12 text-center font-mono text-2xl font-bold text-amber-400">
                    {Math.min(bidAmount, player.corruption)}
                  </span>
                </div>
                <button
                  type="button"
                  onClick={() => {
                    const val = Math.min(bidAmount, player.corruption);
                    setBidAmount(0);
                    onSubmitBid(val);
                  }}
                  className="w-full rounded-xl bg-amber-500 py-2.5 font-display text-lg font-extrabold uppercase text-noir-950 hover:bg-amber-400"
                >
                  {t(UI.confirmBid, lang)}
                </button>
              </>
            )}

            {state.phase === 'election_assign' && (
              <>
                <p className="text-sm text-slate-200">{t(UI.assignRolePrompt, lang)}</p>
                <div className="grid grid-cols-2 gap-2.5">
                  {teamMembers.map((m) => (
                    <button
                      key={m.id}
                      type="button"
                      onClick={() => onAssignRole(m.id)}
                      className="flex items-center gap-2 rounded-xl border border-amber-400/50 bg-noir-950 p-3 text-left hover:bg-amber-500/15"
                    >
                      <span className="h-3.5 w-3.5 rounded-full" style={{ backgroundColor: m.color }} />
                      <span className="font-bold text-sm text-white">{m.name}</span>
                    </button>
                  ))}
                </div>
              </>
            )}

            {state.phase === 'election_power' && role === 'mayor' && (
              <>
                <p className="text-sm text-amber-200">{t(UI.mayorPowerPrompt, lang)}</p>
                <div className="space-y-2 max-h-56 overflow-y-auto">
                  {state.players.map((target) => (
                    <div
                      key={target.id}
                      className="flex items-center justify-between rounded-lg bg-noir-950 border border-slate-800 px-3 py-2"
                    >
                      <span className="text-sm font-semibold flex items-center gap-2">
                        <span className="h-2.5 w-2.5 rounded-full" style={{ backgroundColor: target.color }} />
                        {target.name}
                      </span>
                      <div className="flex gap-1.5">
                        <button
                          type="button"
                          onClick={() => onResolvePower({ kind: 'mayor', targetPlayerId: target.id, pile: 'A' })}
                          className="rounded-md bg-sky-500/20 border border-sky-400/40 px-2.5 py-1 text-xs font-bold text-sky-200 hover:bg-sky-500/35"
                        >
                          Pile A
                        </button>
                        <button
                          type="button"
                          onClick={() => onResolvePower({ kind: 'mayor', targetPlayerId: target.id, pile: 'B' })}
                          className="rounded-md bg-amber-500/20 border border-amber-400/40 px-2.5 py-1 text-xs font-bold text-amber-200 hover:bg-amber-500/35"
                        >
                          Pile B
                        </button>
                      </div>
                    </div>
                  ))}
                </div>
                <button
                  type="button"
                  onClick={() => onResolvePower({ kind: 'skip' })}
                  className="w-full rounded-lg border border-slate-700 py-2 text-xs font-semibold text-slate-300 hover:bg-noir-800"
                >
                  {t(UI.skipAction, lang)}
                </button>
              </>
            )}

            {state.phase === 'election_power' && role === 'commissioner' && (
              <>
                <p className="text-sm text-amber-200">{t(UI.commissionerPowerPrompt, lang)}</p>
                <div className="space-y-2">
                  {state.players
                    .filter((x) => x.id !== player.id)
                    .map((target) => {
                      const cnt = state.board.filter((c) => c.building?.ownerId === target.id).length;
                      return (
                        <button
                          key={target.id}
                          type="button"
                          onClick={() => onResolvePower({ kind: 'commissioner', targetPlayerId: target.id })}
                          className="w-full flex items-center justify-between rounded-lg bg-noir-950 border border-slate-800 px-3 py-2.5 hover:border-amber-400/60"
                        >
                          <span className="text-sm font-semibold flex items-center gap-2">
                            <span className="h-2.5 w-2.5 rounded-full" style={{ backgroundColor: target.color }} />
                            {target.name}
                          </span>
                          <span className="text-xs font-mono text-amber-300">{cnt} bld</span>
                        </button>
                      );
                    })}
                </div>
                <button
                  type="button"
                  onClick={() => onResolvePower({ kind: 'skip' })}
                  className="w-full rounded-lg border border-slate-700 py-2 text-xs font-semibold text-slate-300 hover:bg-noir-800"
                >
                  {t(UI.skipAction, lang)}
                </button>
              </>
            )}
          </div>
        </div>
      </div>
    );
  }

  // INLINE TACTICAL PROMPT BAR FOR ALL OTHER PHASES
  if (state.phase === 'setup_pawns') {
    const placed = state.pawns.filter((pw) => pw.ownerId === pid).length;
    return (
      <div className="rounded-xl border border-amber-500/50 bg-amber-500/10 px-4 py-3 flex items-center justify-between gap-3">
        <div className="flex items-center gap-2.5">
          <span className="h-3.5 w-3.5 rounded-full" style={{ backgroundColor: player.color }} />
          <span className="text-sm font-semibold text-amber-100">
            <strong>{player.name}</strong> — {t(UI.setupPawnPrompt, lang)} ({placed + 1}/2)
          </span>
        </div>
      </div>
    );
  }

  if (state.phase === 'choose_order') {
    return (
      <div className="rounded-xl border border-amber-500/50 card-surface p-4 space-y-3">
        <div className="text-sm font-bold uppercase tracking-wider text-amber-300">
          {player.name}: {t(UI.chooseCardOrder, lang)}
        </div>
        <div className="flex flex-wrap gap-3">
          {state.pending.remainingCards.map((c) => (
            <ActionCardView
              key={c.id}
              card={c}
              lang={lang}
              compact
              interactive
              onSelect={() => onChooseCardOrder(c.id)}
            />
          ))}
        </div>
      </div>
    );
  }

  if (state.phase === 'choose_action' && state.pending.activeCard) {
    return (
      <div className="rounded-xl border border-amber-500/50 card-surface p-4 space-y-3">
        <div className="text-sm font-bold uppercase tracking-wider text-amber-300">
          {player.name}: {t(UI.chooseAction, lang)}
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
          {state.pending.activeCard.actions.map((act) => {
            const meta = ACTION_LABELS[act];
            return (
              <button
                key={act}
                type="button"
                onClick={() => onChooseAction(act)}
                className="flex items-start gap-3 rounded-xl border border-slate-700 bg-noir-950 p-3 text-left transition hover:border-amber-400 hover:bg-amber-500/10"
              >
                <span className="rounded-lg bg-amber-500/15 p-2 text-amber-300 shrink-0">
                  <ActionPictogram action={act} className="w-6 h-6" />
                </span>
                <div>
                  <div className="font-display text-lg font-bold uppercase text-white leading-tight">
                    {t(meta.name, lang)}{' '}
                    <span className="text-xs font-sans font-normal text-amber-300">
                      ({t(meta.scope, lang)})
                    </span>
                  </div>
                  <p className="text-xs text-slate-400 mt-0.5">{t(meta.desc, lang)}</p>
                </div>
              </button>
            );
          })}
        </div>
      </div>
    );
  }

  if (
    state.phase === 'action_move' ||
    state.phase === 'symbol_vehicle' ||
    (state.phase === 'event_resolve' && state.pending.currentEvent === 'weekend')
  ) {
    const myPawns = state.pawns.filter((pw) => pw.ownerId === pid);
    return (
      <div className="rounded-xl border border-amber-500/50 card-surface p-3.5 flex flex-wrap items-center justify-between gap-3">
        <div className="space-y-1">
          <div className="text-sm font-bold text-amber-300">
            {player.name} — {t(UI.movePrompt, lang)}
          </div>
          <div className="flex flex-wrap gap-1.5">
            {myPawns.map((pw, idx) => {
              const sel = state.pending.selectedPawnId === pw.id;
              return (
                <button
                  key={pw.id}
                  type="button"
                  onClick={() => onSelectPawn(pw.id)}
                  className={`rounded-lg px-2.5 py-1 text-xs font-bold border transition ${
                    sel
                      ? 'border-amber-400 bg-amber-500 text-noir-950'
                      : 'border-slate-700 bg-noir-950 text-slate-200 hover:border-amber-400/50'
                  }`}
                >
                  #{idx + 1} ({pw.cellId})
                </button>
              );
            })}
          </div>
        </div>
        <button
          type="button"
          onClick={onFinishMove}
          className="inline-flex items-center gap-1.5 rounded-xl bg-emerald-500 px-4 py-2 font-display text-base font-extrabold uppercase text-noir-950 hover:bg-emerald-400"
        >
          <Check className="w-4 h-4" />
          {t(UI.doneMoving, lang)}
        </button>
      </div>
    );
  }

  if (state.phase === 'action_build') {
    const cur = state.pending.buildQueue?.[0];
    return (
      <div className="rounded-xl border border-emerald-500/50 card-surface p-3.5 flex flex-wrap items-center justify-between gap-3">
        <div className="text-sm font-bold text-emerald-300">
          {player.name}: {t(UI.buildPrompt, lang)} ({cur?.cellId})
        </div>
        <div className="flex flex-wrap gap-2">
          {(['warehouse', 'drug_lab', 'weapons_factory'] as BuildingType[]).map((bt) => (
            <button
              key={bt}
              type="button"
              onClick={() => onChooseBuild(bt)}
              className="inline-flex items-center gap-1.5 rounded-lg border border-emerald-400/40 bg-emerald-500/15 px-3 py-1.5 text-xs font-bold text-emerald-200 hover:bg-emerald-500/30"
            >
              <BuildingPictogram type={bt} className="w-4 h-4" />
              {t(BUILDING_LABELS[bt], lang)}
            </button>
          ))}
          <button
            type="button"
            onClick={() => onChooseBuild('skip')}
            className="rounded-lg border border-slate-700 px-3 py-1.5 text-xs font-semibold text-slate-300 hover:bg-noir-800"
          >
            {t(UI.skipBuild, lang)}
          </button>
        </div>
      </div>
    );
  }

  if (state.phase === 'event_resolve' && state.pending.currentEvent === 'construction_boom') {
    return (
      <div className="rounded-xl border border-emerald-500/50 card-surface p-3.5 flex flex-wrap items-center justify-between gap-3">
        <div>
          <div className="text-xs font-bold uppercase text-amber-400">
            {t(EVENT_CARDS.construction_boom.title, lang)}
          </div>
          <div className="text-sm text-slate-200">
            <strong>{player.name}</strong>:{' '}
            {lang === 'en'
              ? 'Pick building type below, then click any highlighted empty plot.'
              : 'Choisissez le type ci-dessous puis cliquez sur une case vide.'}
          </div>
        </div>
        <div className="flex flex-wrap gap-1.5">
          {(['warehouse', 'drug_lab', 'weapons_factory'] as BuildingType[]).map((bt) => (
            <button
              key={bt}
              type="button"
              onClick={() => onSelectBuildForBoom(bt)}
              className={`rounded-lg px-2.5 py-1.5 text-xs font-bold border ${
                selectedBuildForBoom === bt
                  ? 'border-emerald-400 bg-emerald-500 text-noir-950'
                  : 'border-slate-700 bg-noir-950 text-slate-200'
              }`}
            >
              {t(BUILDING_LABELS[bt], lang)}
            </button>
          ))}
          <button
            type="button"
            onClick={() => onChooseBuild('skip')}
            className="rounded-lg border border-slate-700 px-2.5 py-1.5 text-xs text-slate-400 hover:bg-noir-800"
          >
            {t(UI.skipBuild, lang)}
          </button>
        </div>
      </div>
    );
  }

  if (state.phase === 'action_venue') {
    if (state.pending.awaitingReplacementSlot) {
      const kind = state.pending.awaitingReplacementSlot.kind;
      const decks = kind === 'bank' ? state.bankDecks : state.casinoDecks;
      return (
        <div className="rounded-xl border border-amber-400/60 card-surface p-4 flex flex-wrap items-center justify-between gap-3">
          <div className="text-sm font-bold text-amber-200">
            {player.name}: {t(UI.replaceVenuePrompt, lang)}
          </div>
          <div className="flex gap-2">
            {([1, 2, 3] as const).map((tier) => (
              <button
                key={tier}
                type="button"
                disabled={decks[tier].length === 0}
                onClick={() => onChooseReplacementTier(tier)}
                className="inline-flex items-center gap-1.5 rounded-lg border border-amber-400/50 bg-amber-500/15 px-3 py-2 text-xs font-bold text-amber-200 hover:bg-amber-500/30 disabled:opacity-35"
              >
                <StarRow count={tier} className="w-3 h-3" />
                <span>({decks[tier].length})</span>
              </button>
            ))}
          </div>
        </div>
      );
    }

    const eligCells = (state.pending.eligibleVenueCells ?? [])
      .map((id) => state.board.find((c) => c.id === id)!)
      .filter(Boolean);

    return (
      <div className="rounded-xl border border-amber-400/60 card-surface p-4 space-y-3">
        <div className="flex items-center justify-between">
          <span className="text-sm font-bold uppercase text-amber-300 flex items-center gap-2">
            <Sparkles className="w-4 h-4" />
            {player.name}:{' '}
            {state.pending.venueKind === 'bank' ? t(UI.executeHeist, lang) : t(UI.takeCasino, lang)}
          </span>
          <button
            type="button"
            onClick={onFinishVenue}
            className="rounded-lg border border-slate-700 px-3 py-1 text-xs font-semibold text-slate-300 hover:bg-noir-800"
          >
            {t(UI.finishVenues, lang)}
          </button>
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
          {eligCells.map((cell) => (
            <button
              key={cell.id}
              type="button"
              onClick={() => onExecuteVenue(cell.id)}
              className="rounded-xl border border-amber-400/50 bg-noir-950 p-3 text-left hover:bg-amber-500/15"
            >
              <div className="flex items-center justify-between">
                <span className="font-bold text-sm text-white">
                  {cell.venue ? t(cell.venue.name, lang) : cell.id}
                </span>
                {cell.venue && <StarRow count={cell.venue.tier} />}
              </div>
              {cell.venue && (
                <div className="text-xs text-emerald-300 mt-1">
                  {t(cell.venue.rewardText, lang)}
                </div>
              )}
            </button>
          ))}
        </div>
      </div>
    );
  }

  if (state.phase === 'action_sell') {
    const stock = getPlayerStock(state, pid);
    const clampedD = Math.min(sellD, stock.drug);
    const clampedW = Math.min(sellW, stock.weapon);
    const clampedH = hostageBonuses.slice(0, stock.hostage);

    return (
      <div className="rounded-xl border border-sky-400/50 card-surface p-4 space-y-3">
        <div className="text-sm font-bold text-sky-300">
          {player.name} — {t(UI.sellPrompt, lang)}
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 text-xs">
          <div className="rounded-lg bg-noir-950 p-2.5 border border-slate-800 flex items-center justify-between">
            <span>
              {lang === 'en' ? 'Drugs' : 'Drogue'} ({stock.drug})
            </span>
            <div className="flex items-center gap-2">
              <button
                type="button"
                onClick={() => setSellD(Math.max(0, clampedD - 1))}
                className="w-6 h-6 rounded bg-noir-800 font-bold"
              >
                -
              </button>
              <span className="font-mono font-bold text-sky-300">{clampedD}</span>
              <button
                type="button"
                onClick={() => setSellD(Math.min(stock.drug, clampedD + 1))}
                className="w-6 h-6 rounded bg-noir-800 font-bold"
              >
                +
              </button>
            </div>
          </div>

          <div className="rounded-lg bg-noir-950 p-2.5 border border-slate-800 flex items-center justify-between">
            <span>
              {lang === 'en' ? 'Weapons' : 'Armes'} ({stock.weapon})
            </span>
            <div className="flex items-center gap-2">
              <button
                type="button"
                onClick={() => setSellW(Math.max(0, clampedW - 1))}
                className="w-6 h-6 rounded bg-noir-800 font-bold"
              >
                -
              </button>
              <span className="font-mono font-bold text-rose-300">{clampedW}</span>
              <button
                type="button"
                onClick={() => setSellW(Math.min(stock.weapon, clampedW + 1))}
                className="w-6 h-6 rounded bg-noir-800 font-bold"
              >
                +
              </button>
            </div>
          </div>

          <div className="rounded-lg bg-noir-950 p-2.5 border border-slate-800 space-y-1.5">
            <div className="flex items-center justify-between">
              <span>
                {lang === 'en' ? 'Hostages' : 'Otages'} ({clampedH.length}/{stock.hostage})
              </span>
              {clampedH.length > 0 && (
                <button
                  type="button"
                  onClick={() => setHostageBonuses(clampedH.slice(0, -1))}
                  className="text-[10px] text-rose-300 underline"
                >
                  Undo
                </button>
              )}
            </div>
            {clampedH.length < stock.hostage && (
              <div className="flex gap-1">
                {(['drug', 'weapon', 'corruption'] as const).map((b) => (
                  <button
                    key={b}
                    type="button"
                    onClick={() => setHostageBonuses([...clampedH, b])}
                    className="flex-1 rounded bg-amber-500/20 border border-amber-400/40 py-1 text-[10px] font-bold text-amber-200 hover:bg-amber-500/35"
                  >
                    +{b === 'drug' ? 'D' : b === 'weapon' ? 'W' : 'C'}
                  </button>
                ))}
              </div>
            )}
          </div>
        </div>
        <button
          type="button"
          onClick={() => {
            onConfirmSell(clampedD, clampedW, clampedH);
            setSellD(0);
            setSellW(0);
            setHostageBonuses([]);
          }}
          className="rounded-xl bg-sky-500 px-4 py-2 font-display text-base font-extrabold uppercase text-noir-950 hover:bg-sky-400"
        >
          {lang === 'en' ? 'Confirm Sale' : 'Valider la Vente'}
        </button>
      </div>
    );
  }

  if (state.phase === 'symbol_dynamite') {
    return (
      <div className="rounded-xl border border-rose-500/60 bg-rose-500/10 px-4 py-3 flex items-center justify-between gap-3">
        <span className="text-sm font-bold text-rose-200 flex items-center gap-2">
          <Skull className="w-4 h-4" />
          {player.name}: {t(UI.dynamitePrompt, lang)}
        </span>
        <button
          type="button"
          onClick={onSkipDynamite}
          className="rounded-lg border border-slate-700 bg-noir-950 px-3 py-1 text-xs font-semibold text-slate-300"
        >
          {t(UI.skipAction, lang)}
        </button>
      </div>
    );
  }

  if (state.phase === 'symbol_war') {
    const enemies = state.players.filter((p) => p.teamId !== player.teamId && p.corruption > 0);
    return (
      <div className="rounded-xl border border-rose-500/60 card-surface p-4 space-y-2.5">
        <div className="text-sm font-bold text-rose-200 flex items-center gap-2">
          <ShieldAlert className="w-4 h-4" />
          {player.name}: {t(UI.warPrompt, lang)}
        </div>
        <div className="flex flex-wrap gap-2">
          {enemies.map((e) => (
            <button
              key={e.id}
              type="button"
              onClick={() => onResolveWar(e.id)}
              className="inline-flex items-center gap-2 rounded-lg border border-rose-400/50 bg-rose-500/15 px-3 py-1.5 text-xs font-bold text-rose-100 hover:bg-rose-500/30"
            >
              <span className="h-2.5 w-2.5 rounded-full" style={{ backgroundColor: e.color }} />
              {e.name} ({e.corruption} 💰)
            </button>
          ))}
          <button
            type="button"
            onClick={() => onResolveWar('skip')}
            className="rounded-lg border border-slate-700 px-3 py-1.5 text-xs text-slate-300"
          >
            {t(UI.skipAction, lang)}
          </button>
        </div>
      </div>
    );
  }

  if (
    state.phase === 'symbol_reroll' ||
    (state.phase === 'event_resolve' && state.pending.currentEvent === 'friendly_negotiation')
  ) {
    return (
      <div className="rounded-xl border border-sky-400/60 card-surface p-4 space-y-3">
        <div className="flex items-center justify-between gap-2">
          <span className="text-sm font-bold text-sky-200">
            {player.name}: {t(UI.rerollPrompt, lang)}
          </span>
          <button
            type="button"
            onClick={() => {
              onConfirmReroll(rerollSelected);
              setRerollSelected([]);
            }}
            className="rounded-lg bg-sky-500 px-3.5 py-1.5 text-xs font-bold uppercase text-noir-950 hover:bg-sky-400"
          >
            {lang === 'en'
              ? `Swap ${rerollSelected.length} Card(s)`
              : `Échanger ${rerollSelected.length} carte(s)`}
          </button>
        </div>
        <div className="flex flex-wrap gap-2">
          {player.hand.map((c) => {
            const picked = rerollSelected.includes(c.id);
            return (
              <ActionCardView
                key={c.id}
                card={c}
                lang={lang}
                compact
                selected={picked}
                interactive
                onSelect={() =>
                  setRerollSelected((prev) =>
                    prev.includes(c.id) ? prev.filter((x) => x !== c.id) : [...prev, c.id]
                  )
                }
              />
            );
          })}
        </div>
      </div>
    );
  }

  return null;
};
