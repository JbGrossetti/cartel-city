import React, { useState } from 'react';
import { Check, Crown, ShieldAlert, Skull, Sparkles, Trophy } from 'lucide-react';
import { EVENT_CARDS, OBJECTIVES, ROLE_META, ROLE_ORDER } from '../game/data';
import { getInteractivePlayerId, getObjectiveProgress, getPlayerStock } from '../game/engine';
import { ActionType, BuildingType, GameState, Language } from '../game/types';
import { ACTION_LABELS, BUILDING_LABELS, t, UI } from '../i18n/translations';
import { ActionCardView } from './ActionCardView';
import { ActionPictogram, BuildingPictogram, StarRow, TokenIcon } from './Pictogram';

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
      | { kind: 'commissioner'; tokens: ('drug' | 'weapon' | 'hostage')[] }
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

  const [sellD, setSellD] = useState(0);
  const [sellW, setSellW] = useState(0);
  const [hostageBonuses, setHostageBonuses] = useState<('drug' | 'weapon' | 'corruption')[]>([]);
  const [rerollSelected, setRerollSelected] = useState<string[]>([]);
  const [bidAmount, setBidAmount] = useState(0);

  if (state.needsPrivacyCurtainForPlayerId !== null) {
    const nextP = state.players[state.needsPrivacyCurtainForPlayerId];
    return (
      <div className="fixed inset-0 z-50 bg-paper-100/95 riso-paper flex items-center justify-center p-6">
        <div className="max-w-md w-full rounded-2xl riso-card p-8 text-center space-y-5">
          <div className="inline-block riso-stamp px-3 py-1 text-xs font-extrabold text-riso-coral bg-paper-50">
            {t(UI.passDeviceTitle, lang)}
          </div>
          <div className="flex items-center justify-center gap-3">
            <span
              className="h-5 w-5 rounded-full border-2 border-ink-900"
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
            className="w-full rounded-xl bg-riso-coral border-2 border-ink-900 shadow-riso py-3 font-display text-lg uppercase tracking-wider text-paper-50 hover:bg-ink-900"
          >
            {t(UI.readyReveal, lang)}
          </button>
        </div>
      </div>
    );
  }

  if (state.phase === 'game_over' && state.winnerTeamId !== null) {
    const winnerTeam = state.teams.find((tm) => tm.id === state.winnerTeamId)!;
    return (
      <div className="fixed inset-0 z-50 bg-ink-900/80 backdrop-blur-sm flex items-center justify-center p-4 overflow-y-auto">
        <div className="max-w-2xl w-full rounded-2xl riso-card p-6 sm:p-8 space-y-6">
          <div className="text-center space-y-2">
            <Trophy className="w-12 h-12 text-riso-coral mx-auto" />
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
                  className={`rounded-xl border-2 border-ink-900 p-3.5 ${
                    isWin ? 'bg-riso-mustard/35 shadow-riso-sm' : 'bg-paper-100'
                  }`}
                >
                  <div className="flex items-center gap-2 mb-2">
                    <span className="h-3.5 w-3.5 rounded-full border border-ink-900" style={{ backgroundColor: p.color }} />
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
            className="w-full rounded-xl bg-riso-coral border-2 border-ink-900 shadow-riso py-3 font-display text-xl uppercase tracking-wider text-paper-50 hover:bg-ink-900"
          >
            {t(UI.playAgain, lang)}
          </button>
        </div>
      </div>
    );
  }

  if (player?.isAI) {
    return (
      <div className="rounded-xl riso-card-sm px-4 py-2.5 flex items-center gap-3 bg-paper-50">
        <span
          className="h-3.5 w-3.5 rounded-full border-2 border-ink-900 animate-pulse"
          style={{ backgroundColor: player.color }}
        />
        <span className="text-sm font-bold text-ink-900">
          {player.name} — {t(UI.aiThinking, lang)}
        </span>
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

    return (
      <div className="fixed inset-0 z-40 bg-ink-900/75 backdrop-blur-sm flex items-center justify-center p-4">
        <div className="max-w-lg w-full rounded-2xl riso-card overflow-hidden">
          <div className="relative h-52 bg-paper-100 border-b-2 border-ink-900 flex items-center">
            <img src={meta.art} alt={meta.title.en} className="w-40 h-full object-cover border-r-2 border-ink-900" />
            <div className="p-4 flex-1">
              <div className="inline-block riso-stamp px-2 py-0.5 text-[10px] font-extrabold text-riso-cobalt bg-paper-50 mb-1.5">
                {t(UI.electionTitle, lang)} · {roleIdx + 1}/3
              </div>
              <h3 className="font-display text-2xl uppercase text-ink-900 leading-tight">
                {t(meta.title, lang)}
              </h3>
              <p className="text-xs font-medium text-ink-700 mt-1.5">{t(meta.power, lang)}</p>
            </div>
          </div>

          <div className="p-5 space-y-4 bg-paper-50">
            {state.phase === 'election_bid' && (
              <>
                <div className="flex items-center justify-between">
                  <span className="text-sm font-bold text-ink-900 flex items-center gap-2">
                    <span className="h-3.5 w-3.5 rounded-full border border-ink-900" style={{ backgroundColor: player.color }} />
                    {player.name}
                  </span>
                  <span className="inline-flex items-center gap-1 text-xs font-mono font-bold text-ink-900 bg-riso-mustard px-2 py-0.5 rounded border border-ink-900">
                    <TokenIcon type="corruption" className="w-4 h-4" /> {player.corruption}
                  </span>
                </div>
                <p className="text-xs font-medium text-ink-500">{t(UI.blindBidPrompt, lang)}</p>
                <div className="flex items-center gap-4">
                  <input
                    type="range"
                    min={0}
                    max={player.corruption}
                    value={Math.min(bidAmount, player.corruption)}
                    onChange={(e) => setBidAmount(Number(e.target.value))}
                    className="flex-1 accent-[#8E1E29]"
                  />
                  <span className="w-12 text-center font-display text-2xl text-riso-coral">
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
                  className="w-full rounded-xl bg-riso-coral border-2 border-ink-900 shadow-riso py-2.5 font-display text-lg uppercase text-paper-50 hover:bg-ink-900"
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
                      className="flex items-center gap-2 rounded-xl border-2 border-ink-900 bg-riso-mustard shadow-riso-sm p-3 text-left hover:bg-riso-coral hover:text-paper-50"
                    >
                      <span className="h-3.5 w-3.5 rounded-full border border-ink-900" style={{ backgroundColor: m.color }} />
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
                        className="flex items-center justify-between rounded-lg bg-paper-100 border-2 border-ink-900 px-3 py-2"
                      >
                        <span className="text-sm font-bold flex items-center gap-2">
                          <span className="h-3 w-3 rounded-full border border-ink-900" style={{ backgroundColor: target.color }} />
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
                            {doneA ? (lang === 'en' ? 'Pile A ✓' : 'Pile A ✓') : 'Pile A'}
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
                            {doneB ? (lang === 'en' ? 'Pile B ✓' : 'Pile B ✓') : 'Pile B'}
                          </button>
                        </div>
                      </div>
                    );
                  })}
                </div>
                <button
                  type="button"
                  onClick={() => onResolvePower({ kind: 'skip' })}
                  className="w-full rounded-lg border-2 border-ink-900 py-2 text-xs font-bold text-ink-700 hover:bg-paper-200"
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
                      className="rounded-lg bg-paper-100 border-2 border-ink-900 px-3 py-2.5 text-xs font-extrabold text-ink-900 hover:bg-riso-mustard"
                    >
                      {opt.lbl}
                    </button>
                  ))}
                </div>
                <button
                  type="button"
                  onClick={() => onResolvePower({ kind: 'skip' })}
                  className="w-full rounded-lg border-2 border-ink-900 py-2 text-xs font-bold text-ink-700 hover:bg-paper-200"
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
      <div className="rounded-xl border-2 border-ink-900 bg-riso-mustard shadow-riso-sm px-4 py-3 flex items-center justify-between gap-3">
        <div className="flex items-center gap-2.5">
          <span className="h-4 w-4 rounded-full border-2 border-ink-900" style={{ backgroundColor: player.color }} />
          <span className="text-sm font-bold text-ink-900">
            <strong>{player.name}</strong> — {t(UI.setupPawnPrompt, lang)} ({placed + 1}/2)
          </span>
        </div>
      </div>
    );
  }

  if (state.phase === 'choose_order') {
    return (
      <div className="rounded-xl riso-card p-4 space-y-3">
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

  if (state.phase === 'choose_action' && state.pending.activeCard) {
    return (
      <div className="rounded-xl riso-card p-4 space-y-3">
        <div className="font-display text-sm uppercase text-riso-coral">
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
                className="flex items-start gap-3 rounded-xl border-2 border-ink-900 bg-paper-100 shadow-riso-sm p-3 text-left transition hover:bg-riso-mustard"
              >
                <ActionPictogram action={act} className="w-10 h-10" />
                <div>
                  <div className="font-display text-base uppercase text-ink-900 leading-tight">
                    {t(meta.name, lang)}{' '}
                    <span className="text-[11px] font-sans font-bold text-riso-coral">
                      ({t(meta.scope, lang)})
                    </span>
                  </div>
                  <p className="text-xs text-ink-700 mt-0.5">{t(meta.desc, lang)}</p>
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
      <div className="rounded-xl riso-card p-3.5 flex flex-wrap items-center justify-between gap-3">
        <div className="space-y-1.5">
          <div className="text-sm font-bold text-ink-900">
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
                  className={`rounded-lg px-2.5 py-1 text-xs font-bold border-2 border-ink-900 transition ${
                    sel ? 'bg-riso-mustard text-ink-900 shadow-riso-sm' : 'bg-paper-100 text-ink-700'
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
          className="inline-flex items-center gap-1.5 rounded-xl bg-riso-teal border-2 border-ink-900 shadow-riso-sm px-4 py-2 font-display text-sm uppercase text-paper-50 hover:bg-ink-900"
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
      <div className="rounded-xl riso-card p-3.5 flex flex-wrap items-center justify-between gap-3">
        <div className="text-sm font-bold text-ink-900">
          {player.name}: {t(UI.buildPrompt, lang)} ({cur?.cellId})
        </div>
        <div className="flex flex-wrap gap-2">
          {(['warehouse', 'drug_lab', 'weapons_factory'] as BuildingType[]).map((bt) => (
            <button
              key={bt}
              type="button"
              onClick={() => onChooseBuild(bt)}
              className="inline-flex items-center gap-1.5 rounded-lg border-2 border-ink-900 bg-paper-100 shadow-riso-sm px-3 py-1.5 text-xs font-bold text-ink-900 hover:bg-riso-mustard"
            >
              <BuildingPictogram type={bt} className="w-5 h-5" />
              {t(BUILDING_LABELS[bt], lang)}
            </button>
          ))}
          <button
            type="button"
            onClick={() => onChooseBuild('skip')}
            className="rounded-lg border-2 border-ink-900 bg-paper-50 px-3 py-1.5 text-xs font-bold text-ink-500 hover:bg-paper-200"
          >
            {t(UI.skipBuild, lang)}
          </button>
        </div>
      </div>
    );
  }

  if (state.phase === 'event_resolve' && state.pending.currentEvent === 'construction_boom') {
    return (
      <div className="rounded-xl riso-card p-3.5 flex flex-wrap items-center justify-between gap-3">
        <div>
          <div className="text-xs font-extrabold uppercase text-riso-coral">
            {t(EVENT_CARDS.construction_boom.title, lang)}
          </div>
          <div className="text-sm font-medium text-ink-900">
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
              className={`rounded-lg px-2.5 py-1.5 text-xs font-bold border-2 border-ink-900 ${
                selectedBuildForBoom === bt ? 'bg-riso-teal text-paper-50' : 'bg-paper-100 text-ink-900'
              }`}
            >
              {t(BUILDING_LABELS[bt], lang)}
            </button>
          ))}
          <button
            type="button"
            onClick={() => onChooseBuild('skip')}
            className="rounded-lg border-2 border-ink-900 px-2.5 py-1.5 text-xs font-bold text-ink-500"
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
        <div className="rounded-xl riso-card p-4 flex flex-wrap items-center justify-between gap-3">
          <div className="text-sm font-bold text-ink-900">
            {player.name}: {t(UI.replaceVenuePrompt, lang)}
          </div>
          <div className="flex gap-2">
            {([1, 2, 3] as const).map((tier) => (
              <button
                key={tier}
                type="button"
                disabled={decks[tier].length === 0}
                onClick={() => onChooseReplacementTier(tier)}
                className="inline-flex items-center gap-1.5 rounded-lg border-2 border-ink-900 bg-riso-mustard shadow-riso-sm px-3 py-2 text-xs font-bold text-ink-900 hover:bg-riso-coral hover:text-paper-50 disabled:opacity-35"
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
      <div className="rounded-xl riso-card p-4 space-y-3">
        <div className="flex items-center justify-between">
          <span className="font-display text-sm uppercase text-riso-coral flex items-center gap-2">
            <Sparkles className="w-4 h-4" />
            {player.name}:{' '}
            {state.pending.venueKind === 'bank' ? t(UI.executeHeist, lang) : t(UI.takeCasino, lang)}
          </span>
          <button
            type="button"
            onClick={onFinishVenue}
            className="rounded-lg border-2 border-ink-900 bg-paper-100 px-3 py-1 text-xs font-bold text-ink-900"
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
              className="rounded-xl border-2 border-ink-900 bg-riso-mustard/50 shadow-riso-sm p-3 text-left hover:bg-riso-mustard"
            >
              <div className="flex items-center justify-between">
                <span className="font-bold text-sm text-ink-900">
                  {cell.venue ? t(cell.venue.name, lang) : cell.id}
                </span>
                {cell.venue && <StarRow count={cell.venue.tier} />}
              </div>
              {cell.venue && (
                <div className="text-xs font-bold text-riso-teal mt-1">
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
      <div className="rounded-xl riso-card p-4 space-y-3">
        <div className="font-display text-sm uppercase text-riso-cobalt">
          {player.name} — {t(UI.sellPrompt, lang)}
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 text-xs font-bold">
          <div className="rounded-lg bg-paper-100 p-2.5 border-2 border-ink-900 flex items-center justify-between">
            <span>
              {lang === 'en' ? 'Drugs' : 'Drogue'} ({stock.drug})
            </span>
            <div className="flex items-center gap-2">
              <button type="button" onClick={() => setSellD(Math.max(0, clampedD - 1))} className="w-6 h-6 rounded border border-ink-900 bg-paper-50">-</button>
              <span className="font-mono text-riso-cobalt">{clampedD}</span>
              <button type="button" onClick={() => setSellD(Math.min(stock.drug, clampedD + 1))} className="w-6 h-6 rounded border border-ink-900 bg-paper-50">+</button>
            </div>
          </div>

          <div className="rounded-lg bg-paper-100 p-2.5 border-2 border-ink-900 flex items-center justify-between">
            <span>
              {lang === 'en' ? 'Weapons' : 'Armes'} ({stock.weapon})
            </span>
            <div className="flex items-center gap-2">
              <button type="button" onClick={() => setSellW(Math.max(0, clampedW - 1))} className="w-6 h-6 rounded border border-ink-900 bg-paper-50">-</button>
              <span className="font-mono text-riso-coral">{clampedW}</span>
              <button type="button" onClick={() => setSellW(Math.min(stock.weapon, clampedW + 1))} className="w-6 h-6 rounded border border-ink-900 bg-paper-50">+</button>
            </div>
          </div>

          <div className="rounded-lg bg-paper-100 p-2.5 border-2 border-ink-900 space-y-1.5">
            <div className="flex items-center justify-between">
              <span>
                {lang === 'en' ? 'Hostages' : 'Otages'} ({clampedH.length}/{stock.hostage})
              </span>
              {clampedH.length > 0 && (
                <button type="button" onClick={() => setHostageBonuses(clampedH.slice(0, -1))} className="text-[10px] text-riso-coral underline">Undo</button>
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
          className="rounded-xl bg-riso-cobalt border-2 border-ink-900 shadow-riso-sm px-4 py-2 font-display text-sm uppercase text-paper-50 hover:bg-ink-900"
        >
          {lang === 'en' ? 'Confirm Sale' : 'Valider la Vente'}
        </button>
      </div>
    );
  }

  if (state.phase === 'symbol_dynamite') {
    return (
      <div className="rounded-xl border-2 border-ink-900 bg-riso-coral shadow-riso-sm px-4 py-3 flex items-center justify-between gap-3 text-paper-50">
        <span className="text-sm font-bold flex items-center gap-2">
          <Skull className="w-4 h-4" />
          {player.name}: {t(UI.dynamitePrompt, lang)}
        </span>
        <button
          type="button"
          onClick={onSkipDynamite}
          className="rounded-lg border-2 border-ink-900 bg-paper-50 px-3 py-1 text-xs font-bold text-ink-900"
        >
          {t(UI.skipAction, lang)}
        </button>
      </div>
    );
  }

  if (state.phase === 'symbol_war') {
    const enemies = state.players.filter((p) => p.teamId !== player.teamId && p.corruption > 0);
    return (
      <div className="rounded-xl riso-card p-4 space-y-2.5">
        <div className="font-display text-sm uppercase text-riso-coral flex items-center gap-2">
          <ShieldAlert className="w-4 h-4" />
          {player.name}: {t(UI.warPrompt, lang)}
        </div>
        <div className="flex flex-wrap gap-2">
          {enemies.map((e) => (
            <button
              key={e.id}
              type="button"
              onClick={() => onResolveWar(e.id)}
              className="inline-flex items-center gap-2 rounded-lg border-2 border-ink-900 bg-riso-coral text-paper-50 shadow-riso-sm px-3 py-1.5 text-xs font-bold hover:bg-ink-900"
            >
              <span className="h-3 w-3 rounded-full border border-paper-50" style={{ backgroundColor: e.color }} />
              {e.name} ({e.corruption} C)
            </button>
          ))}
          <button
            type="button"
            onClick={() => onResolveWar('skip')}
            className="rounded-lg border-2 border-ink-900 px-3 py-1.5 text-xs font-bold text-ink-700"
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
      <div className="rounded-xl riso-card p-4 space-y-3">
        <div className="flex items-center justify-between gap-2">
          <span className="font-display text-sm uppercase text-riso-cobalt">
            {player.name}: {t(UI.rerollPrompt, lang)}
          </span>
          <button
            type="button"
            onClick={() => {
              onConfirmReroll(rerollSelected);
              setRerollSelected([]);
            }}
            className="rounded-lg bg-riso-cobalt border-2 border-ink-900 shadow-riso-sm px-3.5 py-1.5 text-xs font-bold uppercase text-paper-50"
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
