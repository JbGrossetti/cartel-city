import React, { useEffect, useState } from 'react';
import { Check, Crown, ShieldAlert, Skull, Sparkles, Trophy } from 'lucide-react';
import { ELECTION_UNLOCK_THRESHOLD, EVENT_CARDS, OBJECTIVES, ROLE_META, ROLE_ORDER } from '../game/data';
import {
  getInteractivePlayerId,
  getObjectiveProgress,
  getPlayerStock,
} from '../game/engine';
import { ActionType, BuildingType, GameState, Language } from '../game/types';
import { BUILDING_LABELS, t, UI } from '../i18n/translations';
import { ActionCardView } from './ActionCardView';
import { BuildingPictogram, ResourceDot, StarRow, TokenIcon } from './Pictogram';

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
  onSubmitUnlockBid: (amount: number) => void;
  onSubmitBid: (amount: number) => void;
  onAssignRole: (playerId: number) => void;
  onResolvePower: (
    payload:
      | { kind: 'skip' }
      | { kind: 'mayor'; targetPlayerId: number; pile: 'A' | 'B' }
      | { kind: 'commissioner'; tokens: ('drug' | 'weapon' | 'hostage')[]; cellId?: string }
  ) => void;
  onDismissCurtain: () => void;
  onNewGame: () => void;
  selectedBuildForBoom: BuildingType;
  onSelectBuildForBoom: (b: BuildingType) => void;
  commissionerTokens: ('drug' | 'weapon' | 'hostage')[];
  onChangeCommissionerTokens: (tokens: ('drug' | 'weapon' | 'hostage')[]) => void;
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
  onSubmitUnlockBid,
  onSubmitBid,
  onAssignRole,
  onResolvePower,
  onDismissCurtain,
  onNewGame,
  selectedBuildForBoom,
  onSelectBuildForBoom,
  commissionerTokens,
  onChangeCommissionerTokens,
}) => {
  const pid = getInteractivePlayerId(state);
  const player = state.players[pid];

  const [sellD, setSellD] = useState(0);
  const [sellW, setSellW] = useState(0);
  const [hostageBonuses, setHostageBonuses] = useState<('drug' | 'weapon' | 'corruption')[]>([]);
  const [rerollSelected, setRerollSelected] = useState<string[]>([]);
  const [bidAmount, setBidAmount] = useState(0);

  // Keyboard ergonomics: 1/2 to pick Action during choose_action, Enter to finish Move
  useEffect(() => {
    if (!player || player.isAI || state.needsPrivacyCurtainForPlayerId !== null) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.target instanceof HTMLInputElement || e.target instanceof HTMLTextAreaElement) return;
      if (state.phase === 'choose_action' && state.pending.activeCard) {
        if (e.key === '1' && state.pending.activeCard.actions[0]) {
          onChooseAction(state.pending.activeCard.actions[0]);
        } else if (e.key === '2' && state.pending.activeCard.actions[1]) {
          onChooseAction(state.pending.activeCard.actions[1]);
        }
      } else if (
        e.key === 'Enter' &&
        (state.phase === 'action_move' ||
          state.phase === 'action_venue_relocate' ||
          state.phase === 'symbol_vehicle' ||
          (state.phase === 'event_resolve' && state.pending.currentEvent === 'weekend'))
      ) {
        onFinishMove();
      }
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [state.phase, state.pending, state.needsPrivacyCurtainForPlayerId, player, onChooseAction, onFinishMove]);

  if (state.needsPrivacyCurtainForPlayerId !== null) {
    const nextP = state.players[state.needsPrivacyCurtainForPlayerId];
    return (
      <div className="fixed inset-0 z-50 bg-paper-100/95 riso-paper flex items-center justify-center p-6">
        <div className="max-w-md w-full rounded-2xl riso-panel overflow-hidden animate-rise">
          <div className="grid grid-cols-4 h-1.5">
            <div className="bg-riso-pink" />
            <div className="bg-riso-cobalt" />
            <div className="bg-riso-mustard" />
            <div className="bg-riso-coral" />
          </div>
          <div className="p-8 text-center space-y-5">
            <div className="inline-block riso-stamp px-3 py-1 text-xs font-extrabold text-riso-coral bg-paper-50">
              {t(UI.passDeviceTitle, lang)}
            </div>
            <div className="flex items-center justify-center gap-3">
              <span
                className="h-5 w-5 rounded-full border-2 border-ink-900 shadow-sm"
                style={{ backgroundColor: nextP.color }}
              />
              <h2 className="font-display text-4xl uppercase tracking-tight text-ink-900">
                {nextP.name}
              </h2>
            </div>
            <p className="text-sm font-medium text-ink-500">{t(UI.passDeviceSub, lang)}</p>
            <button
              type="button"
              onClick={onDismissCurtain}
              className="btn-tactile w-full rounded-xl bg-riso-coral border-2 border-ink-900 shadow-riso py-3 font-display text-lg uppercase tracking-wider text-paper-50 hover:bg-ink-900"
            >
              {t(UI.readyReveal, lang)}
            </button>
          </div>
        </div>
      </div>
    );
  }

  if (state.phase === 'game_over' && state.winnerTeamId !== null) {
    const winnerTeam = state.teams.find((tm) => tm.id === state.winnerTeamId)!;
    return (
      <div className="fixed inset-0 z-50 bg-ink-900/75 backdrop-blur-sm flex items-center justify-center p-4 overflow-y-auto">
        <div className="max-w-2xl w-full rounded-2xl riso-panel overflow-hidden animate-rise">
          <div className="grid grid-cols-4 h-2">
            <div className="bg-riso-pink" />
            <div className="bg-riso-cobalt" />
            <div className="bg-riso-mustard" />
            <div className="bg-riso-coral" />
          </div>
          <div className="p-6 sm:p-8 space-y-6">
            <div className="text-center space-y-2">
              <Trophy className="w-12 h-12 text-riso-mustard mx-auto drop-shadow-sm" />
              <div className="inline-block riso-stamp px-3 py-0.5 text-xs font-extrabold text-riso-coral bg-paper-50">
                {t(UI.victoryTitle, lang)}
              </div>
              <h2
                className="font-display text-4xl sm:text-5xl uppercase tracking-tight"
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
                    className={`rounded-xl border border-ink-900/40 p-3.5 ${
                      isWin ? 'bg-riso-mustard/25 border-ink-900 shadow-riso-sm' : 'bg-paper-100/70'
                    }`}
                  >
                    <div className="flex items-center gap-2 mb-2">
                      <span
                        className="h-3.5 w-3.5 rounded-full border border-ink-900"
                        style={{ backgroundColor: p.color }}
                      />
                      <span className="font-bold text-sm text-ink-900">{p.name}</span>
                      {isWin && <Crown className="w-4 h-4 text-riso-coral ml-auto" />}
                    </div>
                    {[p.objectives[0], p.objectives[1]].map((oid, idx) => {
                      const prog = idx === 0 ? p1 : p2;
                      return (
                        <div key={oid} className="text-xs flex items-center justify-between py-0.5">
                          <span className={prog.completed ? 'font-bold text-riso-teal' : 'text-ink-500'}>
                            {prog.completed ? '✓ ' : '• '}
                            {t(OBJECTIVES[oid].title, lang)}
                          </span>
                          <span className="font-mono text-[11px] font-bold text-ink-700">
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
              className="btn-tactile w-full rounded-xl bg-riso-coral border-2 border-ink-900 shadow-riso py-3 font-display text-xl uppercase tracking-wider text-paper-50 hover:bg-ink-900"
            >
              {t(UI.playAgain, lang)}
            </button>
          </div>
        </div>
      </div>
    );
  }

  if (player?.isAI) {
    return (
      <div className="rounded-xl riso-panel px-4 py-2.5 flex items-center justify-between gap-3 bg-paper-50 animate-rise">
        <div className="flex items-center gap-2.5">
          <span
            className="h-3 w-3 rounded-full border border-ink-900 animate-pulse"
            style={{ backgroundColor: player.color }}
          />
          <span className="text-xs sm:text-sm font-bold text-ink-900">
            {player.name} — {t(UI.aiThinking, lang)}
          </span>
        </div>
        <span className="text-[10px] font-mono font-bold uppercase tracking-wider text-ink-500">
          {lang === 'en' ? `Pass ${state.beat}/2` : `Tour ${state.beat}/2`}
        </span>
      </div>
    );
  }

  if (
    state.phase === 'election_power' &&
    ROLE_ORDER[state.pending.electionRoleIndex ?? 0] === 'commissioner'
  ) {
    const meta = ROLE_META.commissioner;
    const tokenOrder: ('drug' | 'weapon' | 'hostage')[] = ['drug', 'weapon', 'hostage'];
    const tokenLabel = (tok: 'drug' | 'weapon' | 'hostage') =>
      tok === 'drug'
        ? lang === 'en'
          ? 'Drug'
          : 'Drogue'
        : tok === 'weapon'
        ? lang === 'en'
          ? 'Weapon'
          : 'Arme'
        : lang === 'en'
        ? 'Hostage'
        : 'Otage';
    const setSlotToken = (idx: number, tok: 'drug' | 'weapon' | 'hostage') => {
      const next = [...commissionerTokens];
      next[idx] = tok;
      onChangeCommissionerTokens(next);
    };
    const firstEmpty = state.board.find((c) => c.kind === 'empty' && !c.building);

    return (
      <div className="rounded-xl riso-panel p-3.5 space-y-3 animate-rise border-2 border-riso-cobalt bg-paper-50">
        {/* Header */}
        <div className="flex flex-wrap items-center justify-between gap-2.5">
          <div className="flex items-center gap-2.5 min-w-0">
            <img
              src={meta.art}
              alt={meta.title.en}
              className="w-12 h-12 rounded-lg object-contain bg-[#F3EBDA] border-2 border-ink-900 shrink-0"
            />
            <div className="min-w-0">
              <span className="inline-block rounded bg-riso-cobalt text-paper-50 px-2 py-0.5 text-[9.5px] font-extrabold uppercase tracking-wider">
                {lang === 'en'
                  ? '★ COMMISSIONER POWER · 1 FREE WAREHOUSE + ANY 3 RESOURCES'
                  : '★ POUVOIR COMMISSAIRE · 1 ENTREPÔT GRATUIT + 3 RESSOURCES AU CHOIX'}
              </span>
              <div className="text-xs sm:text-sm font-bold text-ink-900 mt-0.5">
                {player.name} —{' '}
                {lang === 'en'
                  ? 'Choose which 3 resources fill your new Warehouse, then place it on any empty lot!'
                  : 'Choisissez les 3 ressources qui remplissent votre nouvel Entrepôt, puis posez-le sur un terrain libre !'}
              </div>
            </div>
          </div>
          <button
            type="button"
            onClick={() => onResolvePower({ kind: 'skip' })}
            className="rounded-lg border border-ink-900/50 bg-paper-100 px-2.5 py-1.5 text-xs font-bold text-ink-700 hover:bg-paper-200 shrink-0"
          >
            {t(UI.skipAction, lang)}
          </button>
        </div>

        {/* STEP 1: Explicit 3-Slot Resource Selector (Drug / Weapon / Hostage buttons per slot) */}
        <div className="rounded-xl border border-ink-900/25 bg-paper-100/80 p-2.5 space-y-2">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="flex items-center gap-1.5">
              <span className="inline-flex h-5 w-5 items-center justify-center rounded-full bg-riso-mustard border border-ink-900 font-display text-[10px] text-ink-900">
                1
              </span>
              <span className="text-[11px] font-display uppercase tracking-wide text-ink-900">
                {lang === 'en'
                  ? 'Pick the 3 resources inside your new Warehouse (any mix!)'
                  : 'Choisissez les 3 ressources de votre nouvel Entrepôt (au choix !)'}
              </span>
            </div>
            <div className="flex flex-wrap items-center gap-1">
              <span className="text-[9.5px] font-bold uppercase text-ink-500 mr-0.5">
                {lang === 'en' ? 'Quick fill:' : 'Présets :'}
              </span>
              {(
                [
                  { lbl: lang === 'en' ? '3× Drugs' : '3× Drogue', toks: ['drug', 'drug', 'drug'] as const },
                  { lbl: lang === 'en' ? '3× Weapons' : '3× Armes', toks: ['weapon', 'weapon', 'weapon'] as const },
                  { lbl: lang === 'en' ? '3× Hostages' : '3× Otages', toks: ['hostage', 'hostage', 'hostage'] as const },
                  { lbl: '1·1·1', toks: ['drug', 'weapon', 'hostage'] as const },
                ] as const
              ).map((preset) => (
                <button
                  key={preset.lbl}
                  type="button"
                  onClick={() => onChangeCommissionerTokens([...preset.toks])}
                  className="rounded-md border border-ink-900/50 bg-paper-50 hover:bg-riso-mustard px-2 py-0.5 text-[10px] font-bold text-ink-900 transition-colors"
                >
                  {preset.lbl}
                </button>
              ))}
            </div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-3 gap-2">
            {[0, 1, 2].map((idx) => {
              const selectedTok = commissionerTokens[idx] ?? 'drug';
              return (
                <div
                  key={idx}
                  className="rounded-lg border border-ink-900/35 bg-paper-50 p-1.5 space-y-1"
                >
                  <div className="flex items-center justify-between text-[10px] font-extrabold uppercase text-ink-700 px-0.5">
                    <span>
                      {lang === 'en' ? `Slot #${idx + 1}` : `Emplacement #${idx + 1}`}
                    </span>
                    <span className="inline-flex items-center gap-1 text-ink-900">
                      <ResourceDot type={selectedTok} size="sm" />
                      {tokenLabel(selectedTok)}
                    </span>
                  </div>
                  <div className="grid grid-cols-3 gap-1">
                    {tokenOrder.map((tok) => {
                      const active = selectedTok === tok;
                      return (
                        <button
                          key={tok}
                          type="button"
                          onClick={() => setSlotToken(idx, tok)}
                          className={`btn-tactile inline-flex items-center justify-center gap-1 rounded-md border py-1 px-1 text-[10px] font-extrabold transition-all ${
                            active
                              ? 'bg-riso-mustard border-ink-900 text-ink-900 shadow-[1.5px_1.5px_0px_#1E1715]'
                              : 'bg-paper-100/80 border-ink-900/25 text-ink-600 hover:bg-paper-200'
                          }`}
                        >
                          <ResourceDot type={tok} size="sm" />
                          <span className="truncate">{tokenLabel(tok)}</span>
                        </button>
                      );
                    })}
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        {/* STEP 2: Clear Board Placement Callout + Live Loaded Preview */}
        <div className="flex flex-wrap items-center justify-between gap-2.5 rounded-xl border-2 border-riso-teal bg-riso-teal/10 px-3 py-2">
          <div className="flex items-center gap-2 min-w-0">
            <span className="inline-flex h-5 w-5 items-center justify-center rounded-full bg-riso-teal border border-ink-900 font-display text-[10px] text-paper-50 shrink-0">
              2
            </span>
            <BuildingPictogram type="warehouse" className="w-6 h-6 shrink-0" />
            <div className="text-xs font-bold text-ink-900 leading-snug">
              <span className="inline-flex items-center gap-1 mr-1.5 rounded bg-paper-50 border border-ink-900/40 px-1.5 py-0.5 align-middle">
                {commissionerTokens.map((tok, i) => (
                  <ResourceDot key={i} type={tok} size="sm" />
                ))}
              </span>
              {lang === 'en'
                ? 'Click any highlighted empty lot on the board below to place this loaded Warehouse!'
                : 'Cliquez sur un terrain libre surligné sur le plateau ci-dessous pour poser cet Entrepôt rempli !'}
            </div>
          </div>
          {firstEmpty && (
            <button
              type="button"
              onClick={() =>
                onResolvePower({
                  kind: 'commissioner',
                  tokens: [...commissionerTokens],
                  cellId: firstEmpty.id,
                })
              }
              className="btn-tactile rounded-lg bg-riso-teal border-2 border-ink-900 shadow-riso-sm px-3 py-1.5 text-xs font-extrabold uppercase text-paper-50 hover:bg-ink-900 shrink-0"
            >
              {lang === 'en'
                ? `Auto-Place (${firstEmpty.id})`
                : `Poser ici (${firstEmpty.id})`}
            </button>
          )}
        </div>
      </div>
    );
  }

  if (state.phase === 'election_unlock') {
    const clampedBid = Math.min(bidAmount, player.corruption);
    const quickBids = Array.from(new Set([0, 1, 2, 3, player.corruption])).filter(
      (v) => v <= player.corruption
    );
    const remainingVoters = state.pending.electionBidderQueue?.length ?? 1;

    return (
      <div className="fixed inset-0 z-40 bg-ink-900/75 backdrop-blur-sm flex items-center justify-center p-4">
        <div className="max-w-lg w-full rounded-2xl riso-panel overflow-hidden animate-rise">
          <div className="relative bg-[#F3EBDA] border-b border-ink-900/30 flex items-stretch">
            <div className="w-36 sm:w-40 bg-[#F3EBDA] border-r border-ink-900/25 p-2 flex items-center justify-center shrink-0">
              <img
                src={EVENT_CARDS.elections_event.art}
                alt="Elections Unlock"
                className="w-full h-40 object-cover rounded-lg border border-ink-900/40"
              />
            </div>
            <div className="p-4 flex-1 flex flex-col justify-center bg-paper-50">
              <div className="inline-block self-start riso-stamp px-2 py-0.5 text-[10px] font-extrabold text-riso-coral bg-paper-50 mb-1.5">
                {lang === 'en'
                  ? `STAGE 0 · TABLE POT ≥ ${ELECTION_UNLOCK_THRESHOLD}`
                  : `ÉTAPE 0 · POT TABLE ≥ ${ELECTION_UNLOCK_THRESHOLD}`}
              </div>
              <h3 className="font-display text-xl uppercase text-ink-900 leading-tight">
                {t(UI.electionUnlockTitle, lang)}
              </h3>
              <p className="text-xs font-medium text-ink-700 mt-1.5 leading-relaxed">
                {t(UI.electionUnlockPrompt, lang)}
              </p>
            </div>
          </div>

          <div className="p-5 space-y-4 bg-paper-50">
            <div className="flex items-center justify-between">
              <span className="text-sm font-bold text-ink-900 flex items-center gap-2">
                <span
                  className="h-3.5 w-3.5 rounded-full border border-ink-900"
                  style={{ backgroundColor: player.color }}
                />
                {player.name}
                <span className="text-[11px] font-semibold text-ink-500">
                  ({remainingVoters} {lang === 'en' ? 'left to vote' : 'restant(s)'})
                </span>
              </span>
              <span className="inline-flex items-center gap-1 text-xs font-mono font-bold text-ink-900 bg-riso-mustard px-2 py-0.5 rounded border border-ink-900">
                <TokenIcon type="corruption" className="w-4 h-4" /> {player.corruption}
              </span>
            </div>

            <div className="flex items-center gap-1.5">
              {quickBids.map((v) => (
                <button
                  key={v}
                  type="button"
                  onClick={() => setBidAmount(v)}
                  className={`flex-1 rounded-lg border border-ink-900 py-1 text-xs font-mono font-bold transition ${
                    clampedBid === v
                      ? 'bg-riso-coral text-paper-50 shadow-riso-sm'
                      : 'bg-paper-100 text-ink-900 hover:bg-riso-mustard/50'
                  }`}
                >
                  {v === player.corruption && v > 3 ? `ALL (${v})` : v}
                </button>
              ))}
            </div>

            <div className="flex items-center gap-4">
              <input
                type="range"
                min={0}
                max={player.corruption}
                value={clampedBid}
                onChange={(e) => setBidAmount(Number(e.target.value))}
                className="flex-1 accent-[#8E1E29]"
              />
              <span className="font-mono text-3xl font-black text-riso-coral w-12 text-center">
                {clampedBid}
              </span>
            </div>

            <button
              type="button"
              onClick={() => {
                onSubmitUnlockBid(clampedBid);
                setBidAmount(0);
              }}
              className="btn-tactile w-full rounded-xl bg-riso-coral border-2 border-ink-900 shadow-riso py-2.5 font-display text-base uppercase tracking-wider text-paper-50 hover:bg-ink-900"
            >
              {t(UI.confirmUnlockBid, lang)} ({clampedBid})
            </button>
          </div>
        </div>
      </div>
    );
  }

  if (
    state.phase === 'election_bid' ||
    state.phase === 'election_assign' ||
    state.phase === 'election_power'
  ) {
    const roleIdx = state.pending.electionRoleIndex ?? 0;
    const role = ROLE_ORDER[roleIdx];
    const meta = ROLE_META[role];
    const teamMembers = state.players.filter((p) => p.teamId === state.pending.electionWinnerTeam);
    const clampedBid = Math.min(bidAmount, player.corruption);
    const quickBids = Array.from(new Set([0, 1, 2, player.corruption])).filter(
      (v) => v <= player.corruption
    );

    return (
      <div className="fixed inset-0 z-40 bg-ink-900/75 backdrop-blur-sm flex items-center justify-center p-4">
        <div className="max-w-lg w-full rounded-2xl riso-panel overflow-hidden animate-rise">
          <div className="relative bg-[#F3EBDA] border-b border-ink-900/30 flex items-stretch">
            <div className="w-36 sm:w-40 bg-[#F3EBDA] border-r border-ink-900/25 p-2 flex items-center justify-center shrink-0">
              <img
                src={meta.art}
                alt={meta.title.en}
                className="w-full h-44 object-contain"
              />
            </div>
            <div className="p-4 flex-1 flex flex-col justify-center bg-paper-50">
              <div className="inline-block self-start riso-stamp px-2 py-0.5 text-[10px] font-extrabold text-riso-cobalt bg-paper-50 mb-1.5">
                {t(UI.electionTitle, lang)} · {roleIdx + 1}/3
              </div>
              <h3 className="font-display text-2xl uppercase text-ink-900 leading-tight">
                {t(meta.title, lang)}
              </h3>
              <p className="text-xs font-medium text-ink-700 mt-1.5 leading-relaxed">
                {t(meta.power, lang)}
              </p>
            </div>
          </div>

          <div className="p-5 space-y-4 bg-paper-50">
            {state.phase === 'election_bid' && (
              <>
                <div className="flex items-center justify-between">
                  <span className="text-sm font-bold text-ink-900 flex items-center gap-2">
                    <span
                      className="h-3.5 w-3.5 rounded-full border border-ink-900"
                      style={{ backgroundColor: player.color }}
                    />
                    {player.name}
                  </span>
                  <span className="inline-flex items-center gap-1 text-xs font-mono font-bold text-ink-900 bg-riso-mustard px-2 py-0.5 rounded border border-ink-900">
                    <TokenIcon type="corruption" className="w-4 h-4" /> {player.corruption}
                  </span>
                </div>
                <p className="text-xs font-medium text-ink-500">{t(UI.blindBidPrompt, lang)}</p>

                {/* Quick-tap preset chips */}
                <div className="flex items-center gap-1.5">
                  {quickBids.map((v) => (
                    <button
                      key={v}
                      type="button"
                      onClick={() => setBidAmount(v)}
                      className={`flex-1 rounded-lg border border-ink-900 py-1 text-xs font-mono font-bold transition ${
                        clampedBid === v
                          ? 'bg-riso-coral text-paper-50 shadow-riso-sm'
                          : 'bg-paper-100 text-ink-900 hover:bg-riso-mustard/50'
                      }`}
                    >
                      {v === player.corruption && v > 2 ? `ALL (${v})` : v}
                    </button>
                  ))}
                </div>

                <div className="flex items-center gap-4">
                  <input
                    type="range"
                    min={0}
                    max={player.corruption}
                    value={clampedBid}
                    onChange={(e) => setBidAmount(Number(e.target.value))}
                    className="flex-1 accent-[#8E1E29]"
                  />
                  <span className="w-12 text-center font-display text-2xl text-riso-coral">
                    {clampedBid}
                  </span>
                </div>
                <button
                  type="button"
                  onClick={() => {
                    setBidAmount(0);
                    onSubmitBid(clampedBid);
                  }}
                  className="btn-tactile w-full rounded-xl bg-riso-coral border-2 border-ink-900 shadow-riso py-2.5 font-display text-lg uppercase text-paper-50 hover:bg-ink-900"
                >
                  {t(UI.confirmBid, lang)}
                </button>
              </>
            )}

            {state.phase === 'election_assign' && (
              <>
                <p className="text-sm font-bold text-ink-900">{t(UI.assignRolePrompt, lang)}</p>
                <div className="grid grid-cols-2 gap-2.5">
                  {teamMembers.map((m) => (
                    <button
                      key={m.id}
                      type="button"
                      onClick={() => onAssignRole(m.id)}
                      className="btn-tactile flex items-center gap-2 rounded-xl border-2 border-ink-900 bg-riso-mustard shadow-riso-sm p-3 text-left hover:bg-riso-coral hover:text-paper-50"
                    >
                      <span
                        className="h-3.5 w-3.5 rounded-full border border-ink-900"
                        style={{ backgroundColor: m.color }}
                      />
                      <span className="font-bold text-sm">{m.name}</span>
                    </button>
                  ))}
                </div>
              </>
            )}

            {state.phase === 'election_power' && role === 'mayor' && (
              <>
                <p className="text-sm font-bold text-ink-900">{t(UI.mayorPowerPrompt, lang)}</p>
                <div className="space-y-2 max-h-56 overflow-y-auto">
                  {state.players.map((target) => {
                    const doneA = getObjectiveProgress(state, target.id, target.objectives[0]).completed;
                    const doneB = getObjectiveProgress(state, target.id, target.objectives[1]).completed;
                    return (
                      <div
                        key={target.id}
                        className="flex items-center justify-between rounded-lg bg-paper-100 border border-ink-900/40 px-3 py-2"
                      >
                        <span className="text-sm font-bold flex items-center gap-2">
                          <span
                            className="h-3 w-3 rounded-full border border-ink-900"
                            style={{ backgroundColor: target.color }}
                          />
                          {target.name}
                        </span>
                        <div className="flex gap-1.5">
                          <button
                            type="button"
                            disabled={doneA}
                            onClick={() => onResolvePower({ kind: 'mayor', targetPlayerId: target.id, pile: 'A' })}
                            className={`rounded-md border border-ink-900 px-2.5 py-1 text-xs font-bold ${
                              doneA
                                ? 'bg-paper-200 text-ink-500 line-through cursor-not-allowed opacity-60'
                                : 'bg-riso-cobalt text-paper-50 hover:opacity-90'
                            }`}
                          >
                            {doneA ? 'Pile A ✓' : 'Pile A'}
                          </button>
                          <button
                            type="button"
                            disabled={doneB}
                            onClick={() => onResolvePower({ kind: 'mayor', targetPlayerId: target.id, pile: 'B' })}
                            className={`rounded-md border border-ink-900 px-2.5 py-1 text-xs font-bold ${
                              doneB
                                ? 'bg-paper-200 text-ink-500 line-through cursor-not-allowed opacity-60'
                                : 'bg-riso-coral text-paper-50 hover:opacity-90'
                            }`}
                          >
                            {doneB ? 'Pile B ✓' : 'Pile B'}
                          </button>
                        </div>
                      </div>
                    );
                  })}
                </div>
                <button
                  type="button"
                  onClick={() => onResolvePower({ kind: 'skip' })}
                  className="w-full rounded-lg border border-ink-900/60 py-2 text-xs font-bold text-ink-700 hover:bg-paper-200"
                >
                  {t(UI.skipAction, lang)}
                </button>
              </>
            )}

            {state.phase === 'election_power' && role === 'commissioner' && (
              <>
                <p className="text-sm font-bold text-ink-900">{t(UI.commissionerPowerPrompt, lang)}</p>
                <div className="grid grid-cols-2 gap-2">
                  {(
                    [
                      { lbl: lang === 'en' ? '3× Drugs' : '3× Drogue', tokens: ['drug', 'drug', 'drug'] as const },
                      { lbl: lang === 'en' ? '3× Weapons' : '3× Armes', tokens: ['weapon', 'weapon', 'weapon'] as const },
                      { lbl: lang === 'en' ? '3× Hostages' : '3× Otages', tokens: ['hostage', 'hostage', 'hostage'] as const },
                      { lbl: lang === 'en' ? '1 Drug · 1 Wpn · 1 Host.' : '1 Drg · 1 Arm · 1 Otg', tokens: ['drug', 'weapon', 'hostage'] as const },
                      { lbl: lang === 'en' ? '2 Drugs · 1 Hostage' : '2 Drogues · 1 Otage', tokens: ['drug', 'drug', 'hostage'] as const },
                      { lbl: lang === 'en' ? '2 Weapons · 1 Hostage' : '2 Armes · 1 Otage', tokens: ['weapon', 'weapon', 'hostage'] as const },
                    ]
                  ).map((opt) => (
                    <button
                      key={opt.lbl}
                      type="button"
                      onClick={() => onResolvePower({ kind: 'commissioner', tokens: [...opt.tokens] })}
                      className="btn-tactile rounded-lg bg-paper-100 border border-ink-900 px-3 py-2.5 text-xs font-extrabold text-ink-900 hover:bg-riso-mustard"
                    >
                      {opt.lbl}
                    </button>
                  ))}
                </div>
                <button
                  type="button"
                  onClick={() => onResolvePower({ kind: 'skip' })}
                  className="w-full rounded-lg border border-ink-900/60 py-2 text-xs font-bold text-ink-700 hover:bg-paper-200"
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

  if (state.phase === 'setup_pawns') {
    const placed = state.pawns.filter((pw) => pw.ownerId === pid).length;
    return (
      <div className="rounded-xl border-2 border-ink-900 bg-riso-mustard shadow-riso-sm px-4 py-2.5 flex items-center justify-between gap-3 animate-rise">
        <div className="flex items-center gap-2.5">
          <span
            className="h-3.5 w-3.5 rounded-full border-2 border-ink-900"
            style={{ backgroundColor: player.color }}
          />
          <span className="text-xs sm:text-sm font-bold text-ink-900">
            <strong>{player.name}</strong> — {t(UI.setupPawnPrompt, lang)} ({placed + 1}/2)
          </span>
        </div>
        <span className="rounded bg-ink-900 text-paper-50 px-2 py-0.5 font-mono text-[10px] font-bold">
          SETUP
        </span>
      </div>
    );
  }

  if (state.phase === 'choose_order') {
    return (
      <div className="rounded-xl riso-panel p-4 space-y-3 animate-rise">
        <div className="font-display text-sm uppercase text-riso-coral">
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

  // Action choice renders inline inside the Hand Dock at the exact same spot where the card was played
  if (state.phase === 'choose_action' && state.pending.activeCard) {
    return null;
  }

  if (
    state.phase === 'action_move' ||
    state.phase === 'action_venue_relocate' ||
    state.phase === 'symbol_vehicle' ||
    (state.phase === 'event_resolve' && state.pending.currentEvent === 'weekend')
  ) {
    const movableIds = state.pending.movablePawnIds;
    const myPawns = state.pawns.filter(
      (pw) => pw.ownerId === pid && (!movableIds || movableIds.includes(pw.id))
    );
    const isWeekend = state.phase === 'event_resolve' && state.pending.currentEvent === 'weekend';
    const isVehicle = state.phase === 'symbol_vehicle';
    const isVenueReloc = state.phase === 'action_venue_relocate';
    const venueTitle = state.pending.venueRelocateName
      ? t(state.pending.venueRelocateName, lang)
      : lang === 'en'
      ? 'Venue'
      : 'Lieu';
    const moveBadge = isVenueReloc
      ? lang === 'en'
        ? `★ ${venueTitle.toUpperCase()} COMPLETED · PICK WHERE YOUR PAWN(S) MOVE`
        : `★ ${venueTitle.toUpperCase()} CONQUIS · CHOISISSEZ OÙ DÉPLACER VOS PIONS`
      : isWeekend
      ? lang === 'en'
        ? '⚡ CITY EVENT: CARTEL WEEKEND · YOUR PAWNS ONLY'
        : '⚡ ÉVÉNEMENT : WEEK-END · VOS PIONS UNIQUEMENT'
      : isVehicle
      ? lang === 'en'
        ? '⚡ FAST VEHICLE SYMBOL · YOUR PAWNS ONLY'
        : '⚡ VÉHICULE RAPIDE · VOS PIONS UNIQUEMENT'
      : lang === 'en'
      ? 'MOVE ACTION · YOUR PAWNS ONLY (NEVER TEAMMATE)'
      : 'DÉPLACEMENT · VOS PIONS UNIQUEMENT (JAMAIS LE PARTENAIRE)';
    const moveHint = isVenueReloc
      ? lang === 'en'
        ? 'Click any tile on the city board to place your pawn(s) from the completed venue.'
        : 'Cliquez sur n’importe quelle case du plateau pour placer vos pions issus du lieu conquis.'
      : t(UI.movePrompt, lang);
    return (
      <div className="rounded-xl riso-panel p-3 flex flex-wrap items-center justify-between gap-3 animate-rise">
        <div className="flex items-center gap-3 min-w-0">
          {isWeekend && (
            <img
              src={EVENT_CARDS.weekend.art}
              alt="Weekend"
              className="w-11 h-11 rounded-lg object-cover border border-ink-900 shrink-0"
            />
          )}
          <div className="space-y-1.5">
            <div className="flex flex-wrap items-center gap-2">
              <span
                className={`rounded border border-ink-900 px-1.5 py-0.5 text-[9.5px] font-extrabold uppercase tracking-wider ${
                  isVenueReloc
                    ? 'bg-riso-coral text-paper-50'
                    : 'bg-riso-mustard text-ink-900'
                }`}
              >
                {moveBadge}
              </span>
            </div>
            <div className="text-xs sm:text-sm font-bold text-ink-900">
              {player.name} — {moveHint}
            </div>
            <div className="flex flex-wrap gap-1.5">
              {myPawns.map((pw, idx) => {
                const sel = state.pending.selectedPawnId === pw.id;
                return (
                  <button
                    key={pw.id}
                    type="button"
                    onClick={() => onSelectPawn(pw.id)}
                    className={`btn-tactile inline-flex items-center gap-1.5 rounded-lg px-2.5 py-1 text-xs font-bold border border-ink-900 ${
                      sel
                        ? 'bg-riso-mustard text-ink-900 shadow-riso-sm'
                        : 'bg-paper-100 text-ink-700 hover:bg-paper-200'
                    }`}
                  >
                    <span
                      className="h-2.5 w-2.5 rounded-full border border-ink-900"
                      style={{ backgroundColor: player.color }}
                    />
                    #{idx + 1} · {pw.cellId}
                  </button>
                );
              })}
            </div>
          </div>
        </div>
        <button
          type="button"
          onClick={onFinishMove}
          className="btn-tactile inline-flex items-center gap-1.5 rounded-xl bg-riso-teal border-2 border-ink-900 shadow-riso-sm px-4 py-2 font-display text-xs sm:text-sm uppercase text-paper-50 hover:bg-ink-900"
        >
          <Check className="w-4 h-4" />
          {isVenueReloc
            ? lang === 'en'
              ? 'Confirm Relocation'
              : 'Valider le déplacement'
            : t(UI.doneMoving, lang)}
        </button>
      </div>
    );
  }

  if (state.phase === 'action_build') {
    const cur = state.pending.buildQueue?.[0];
    const initiator = state.players[state.pending.actorId];
    const fromPartner = initiator && initiator.id !== player.id;
    return (
      <div className="rounded-xl riso-panel p-3.5 flex flex-wrap items-center justify-between gap-3 animate-rise">
        <div className="space-y-0.5">
          {fromPartner && (
            <div className="text-[10px] font-extrabold uppercase tracking-wider text-riso-teal">
              {lang === 'en'
                ? `Team Build played by ${initiator.name} — your pawn is on an empty lot`
                : `Construction jouée par ${initiator.name} — votre pion est sur un terrain vide`}
            </div>
          )}
          <div className="text-xs sm:text-sm font-bold text-ink-900">
            {player.name}: {t(UI.buildPrompt, lang)}{' '}
            <span className="font-mono text-riso-teal">({cur?.cellId})</span>
          </div>
        </div>
        <div className="flex flex-wrap gap-2">
          {(['warehouse', 'drug_lab', 'weapons_factory'] as BuildingType[]).map((bt) => (
            <button
              key={bt}
              type="button"
              onClick={() => onChooseBuild(bt)}
              className="btn-tactile inline-flex items-center gap-1.5 rounded-lg border-2 border-ink-900 bg-paper-100 shadow-riso-sm px-3 py-1.5 text-xs font-bold text-ink-900 hover:bg-riso-mustard"
            >
              <BuildingPictogram type={bt} className="w-5 h-5" />
              {t(BUILDING_LABELS[bt], lang)}
            </button>
          ))}
          <button
            type="button"
            onClick={() => onChooseBuild('skip')}
            className="rounded-lg border border-ink-900/60 bg-paper-50 px-3 py-1.5 text-xs font-bold text-ink-500 hover:bg-paper-200"
          >
            {t(UI.skipBuild, lang)}
          </button>
        </div>
      </div>
    );
  }

  if (state.phase === 'event_resolve' && state.pending.currentEvent === 'construction_boom') {
    return (
      <div className="rounded-xl riso-panel p-3.5 flex flex-wrap items-center justify-between gap-3 animate-rise">
        <div className="flex items-center gap-3">
          <img
            src={EVENT_CARDS.construction_boom.art}
            alt="Construction Boom"
            className="w-12 h-12 rounded-lg object-cover border border-ink-900 shrink-0"
          />
          <div>
            <div className="text-[10px] font-extrabold uppercase tracking-wider text-riso-coral">
              ⚡ {lang === 'en' ? 'CITY EVENT: ' : 'ÉVÉNEMENT : '}
              {t(EVENT_CARDS.construction_boom.title, lang)}{' '}
              {lang === 'en' ? '(FREE — NO PAWN NEEDED)' : '(GRATUIT — SANS PION)'}
            </div>
            <div className="text-xs sm:text-sm font-medium text-ink-900">
              <strong>{player.name}</strong>:{' '}
              {lang === 'en'
                ? 'Pick building type, then click any open lot.'
                : 'Choisissez le bâtiment puis cliquez sur un terrain libre.'}
            </div>
          </div>
        </div>
        <div className="flex flex-wrap gap-1.5">
          {(['warehouse', 'drug_lab', 'weapons_factory'] as BuildingType[]).map((bt) => (
            <button
              key={bt}
              type="button"
              onClick={() => onSelectBuildForBoom(bt)}
              className={`btn-tactile rounded-lg px-2.5 py-1.5 text-xs font-bold border border-ink-900 ${
                selectedBuildForBoom === bt
                  ? 'bg-riso-teal text-paper-50 shadow-riso-sm'
                  : 'bg-paper-100 text-ink-900 hover:bg-paper-200'
              }`}
            >
              {t(BUILDING_LABELS[bt], lang)}
            </button>
          ))}
          <button
            type="button"
            onClick={() => onChooseBuild('skip')}
            className="rounded-lg border border-ink-900/50 px-2.5 py-1.5 text-xs font-bold text-ink-500 hover:bg-paper-200"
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
        <div className="rounded-xl riso-panel p-3.5 flex flex-wrap items-center justify-between gap-3 animate-rise">
          <div className="text-xs sm:text-sm font-bold text-ink-900">
            {player.name}: {t(UI.replaceVenuePrompt, lang)}
          </div>
          <div className="flex gap-2">
            {([1, 2, 3] as const).map((tier) => (
              <button
                key={tier}
                type="button"
                disabled={decks[tier].length === 0}
                onClick={() => onChooseReplacementTier(tier)}
                className="btn-tactile inline-flex items-center gap-1.5 rounded-lg border-2 border-ink-900 bg-riso-mustard shadow-riso-sm px-3 py-1.5 text-xs font-bold text-ink-900 hover:bg-riso-coral hover:text-paper-50 disabled:opacity-35"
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
      <div className="rounded-xl riso-panel p-3.5 space-y-2.5 animate-rise">
        <div className="flex items-center justify-between">
          <span className="font-display text-xs sm:text-sm uppercase text-riso-coral flex items-center gap-2">
            <Sparkles className="w-4 h-4" />
            {player.name}:{' '}
            {state.pending.venueKind === 'bank' ? t(UI.executeHeist, lang) : t(UI.takeCasino, lang)}
          </span>
          <button
            type="button"
            onClick={onFinishVenue}
            className="rounded-lg border border-ink-900 bg-paper-100 px-3 py-1 text-xs font-bold text-ink-900 hover:bg-paper-200"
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
              className="btn-tactile flex items-center gap-2.5 rounded-xl border-2 border-ink-900 bg-riso-mustard/40 shadow-riso-sm p-2.5 text-left hover:bg-riso-mustard"
            >
              {cell.venue && (
                <img
                  src={`art/venues/${cell.venue.id.replace('-', '_')}.webp`}
                  alt={t(cell.venue.name, lang)}
                  className="w-10 h-10 rounded-lg object-cover border border-ink-900 shrink-0"
                />
              )}
              <div className="min-w-0 flex-1">
                <div className="flex items-center justify-between gap-1">
                  <span className="font-bold text-xs sm:text-sm text-ink-900 truncate">
                    {cell.venue ? t(cell.venue.name, lang) : cell.id}
                  </span>
                  {cell.venue && <StarRow count={cell.venue.tier} />}
                </div>
                {cell.venue && (
                  <div className="text-[11px] font-bold text-riso-teal mt-0.5 truncate">
                    {t(cell.venue.rewardText, lang)}
                  </div>
                )}
              </div>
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
      <div className="rounded-xl riso-panel p-3.5 space-y-3 animate-rise">
        <div className="font-display text-xs sm:text-sm uppercase text-riso-cobalt">
          {player.name} — {t(UI.sellPrompt, lang)}
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-2.5 text-xs font-bold">
          <div className="rounded-lg bg-paper-100 p-2.5 border border-ink-900/40 flex items-center justify-between">
            <span>
              {lang === 'en' ? 'Drugs' : 'Drogue'} ({stock.drug})
            </span>
            <div className="flex items-center gap-2">
              <button
                type="button"
                onClick={() => setSellD(Math.max(0, clampedD - 1))}
                className="w-6 h-6 rounded border border-ink-900 bg-paper-50 hover:bg-paper-200"
              >
                -
              </button>
              <span className="font-mono text-riso-cobalt w-4 text-center">{clampedD}</span>
              <button
                type="button"
                onClick={() => setSellD(Math.min(stock.drug, clampedD + 1))}
                className="w-6 h-6 rounded border border-ink-900 bg-paper-50 hover:bg-paper-200"
              >
                +
              </button>
            </div>
          </div>

          <div className="rounded-lg bg-paper-100 p-2.5 border border-ink-900/40 flex items-center justify-between">
            <span>
              {lang === 'en' ? 'Weapons' : 'Armes'} ({stock.weapon})
            </span>
            <div className="flex items-center gap-2">
              <button
                type="button"
                onClick={() => setSellW(Math.max(0, clampedW - 1))}
                className="w-6 h-6 rounded border border-ink-900 bg-paper-50 hover:bg-paper-200"
              >
                -
              </button>
              <span className="font-mono text-riso-coral w-4 text-center">{clampedW}</span>
              <button
                type="button"
                onClick={() => setSellW(Math.min(stock.weapon, clampedW + 1))}
                className="w-6 h-6 rounded border border-ink-900 bg-paper-50 hover:bg-paper-200"
              >
                +
              </button>
            </div>
          </div>

          <div className="rounded-lg bg-paper-100 p-2.5 border border-ink-900/40 space-y-1.5">
            <div className="flex items-center justify-between">
              <span>
                {lang === 'en' ? 'Hostages' : 'Otages'} ({clampedH.length}/{stock.hostage})
              </span>
              {clampedH.length > 0 && (
                <button
                  type="button"
                  onClick={() => setHostageBonuses(clampedH.slice(0, -1))}
                  className="text-[10px] text-riso-coral underline"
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
                    className="flex-1 rounded bg-riso-mustard border border-ink-900 py-1 text-[10px] font-bold text-ink-900 hover:bg-riso-coral hover:text-paper-50"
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
          className="btn-tactile rounded-xl bg-riso-cobalt border-2 border-ink-900 shadow-riso-sm px-4 py-2 font-display text-xs sm:text-sm uppercase text-paper-50 hover:bg-ink-900"
        >
          {lang === 'en' ? 'Confirm Sale' : 'Valider la Vente'}
        </button>
      </div>
    );
  }

  if (state.phase === 'symbol_dynamite') {
    return (
      <div className="rounded-xl border-2 border-ink-900 bg-riso-coral shadow-riso-sm px-4 py-2.5 flex items-center justify-between gap-3 text-paper-50 animate-rise">
        <span className="text-xs sm:text-sm font-bold flex items-center gap-2">
          <Skull className="w-4 h-4 shrink-0" />
          {player.name}: {t(UI.dynamitePrompt, lang)}
        </span>
        <button
          type="button"
          onClick={onSkipDynamite}
          className="btn-tactile rounded-lg border-2 border-ink-900 bg-paper-50 px-3 py-1 text-xs font-bold text-ink-900 shrink-0"
        >
          {t(UI.skipAction, lang)}
        </button>
      </div>
    );
  }

  if (state.phase === 'symbol_war') {
    const enemies = state.players.filter((p) => p.teamId !== player.teamId && p.corruption > 0);
    return (
      <div className="rounded-xl riso-panel p-3.5 space-y-2.5 animate-rise">
        <div className="font-display text-xs sm:text-sm uppercase text-riso-coral flex items-center gap-2">
          <ShieldAlert className="w-4 h-4" />
          {player.name}: {t(UI.warPrompt, lang)}
        </div>
        <div className="flex flex-wrap gap-2">
          {enemies.map((e) => (
            <button
              key={e.id}
              type="button"
              onClick={() => onResolveWar(e.id)}
              className="btn-tactile inline-flex items-center gap-2 rounded-lg border-2 border-ink-900 bg-riso-coral text-paper-50 shadow-riso-sm px-3 py-1.5 text-xs font-bold hover:bg-ink-900"
            >
              <span
                className="h-3 w-3 rounded-full border border-paper-50"
                style={{ backgroundColor: e.color }}
              />
              {e.name} ({e.corruption} C)
            </button>
          ))}
          <button
            type="button"
            onClick={() => onResolveWar('skip')}
            className="rounded-lg border border-ink-900/60 px-3 py-1.5 text-xs font-bold text-ink-700 hover:bg-paper-200"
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
    const isNegotiation =
      state.phase === 'event_resolve' && state.pending.currentEvent === 'friendly_negotiation';
    return (
      <div className="rounded-xl riso-panel p-3.5 space-y-3 animate-rise">
        <div className="flex items-center justify-between gap-2">
          <div className="flex items-center gap-2.5">
            {isNegotiation && (
              <img
                src={EVENT_CARDS.friendly_negotiation.art}
                alt="Friendly Negotiation"
                className="w-10 h-10 rounded-lg object-cover border border-ink-900 shrink-0"
              />
            )}
            <span className="font-display text-xs sm:text-sm uppercase text-riso-cobalt">
              {player.name}: {t(UI.rerollPrompt, lang)}
            </span>
          </div>
          <button
            type="button"
            onClick={() => {
              onConfirmReroll(rerollSelected);
              setRerollSelected([]);
            }}
            className="btn-tactile rounded-lg bg-riso-cobalt border-2 border-ink-900 shadow-riso-sm px-3.5 py-1.5 text-xs font-bold uppercase text-paper-50 shrink-0 hover:bg-ink-900"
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
