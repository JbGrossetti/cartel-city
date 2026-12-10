import React, { useEffect, useMemo, useState } from 'react';
import {
  BookOpen,
  CheckCircle2,
  Eye,
  EyeOff,
  FastForward,
  Globe,
  Landmark,
  RotateCcw,
  Shield,
  Spade,
  VolumeX,
} from 'lucide-react';
import { ActionCardView } from './components/ActionCardView';
import { ActionController } from './components/ActionModals';
import { GameBoard } from './components/GameBoard';
import { ActionPictogram, ResourceDot, SymbolPictogram, TokenIcon } from './components/Pictogram';
import { RulesModal } from './components/RulesModal';
import { TitleSetupScreen } from './components/TitleSetupScreen';
import { runAIStep } from './game/ai';
import { OBJECTIVES, ROLE_META, ROLE_ORDER } from './game/data';
import {
  assignElectionRole,
  chooseCardOrder,
  chooseVenueReplacementTier,
  createInitialGameState,
  dismissPrivacyCurtain,
  executeVenueAction,
  finishMovingPawns,
  finishVenuePhase,
  getActionEligibility,
  getInteractivePlayerId,
  getObjectiveProgress,
  getPlayerStock,
  getSymbolThreshold,
  moveSelectedPawnToCell,
  placeSetupPawn,
  playCard,
  resolveBuildChoice,
  resolveChosenAction,
  resolveDynamite,
  resolveElectionPower,
  resolveReroll,
  resolveSellTokens,
  resolveWar,
  selectPawnToMove,
  submitElectionBid,
  submitElectionUnlockBid,
} from './game/engine';
import {
  ActionType,
  BoardCell,
  BuildingType,
  EventSymbol,
  GameConfig,
  GameState,
  Language,
  ResourceType,
} from './game/types';
import { ACTION_LABELS, SYMBOL_LABELS, t, UI } from './i18n/translations';

const ALL_SYMBOLS: EventSymbol[] = ['dynamite', 'vehicle', 'war', 'elections', 'reroll'];

export function App() {
  const [lang, setLang] = useState<Language>('en');
  const [rulesOpen, setRulesOpen] = useState(false);
  const [state, setState] = useState<GameState | null>(null);
  const [selectedCardId, setSelectedCardId] = useState<string | null>(null);
  const [hideSecrets, setHideSecrets] = useState(false);
  const [fastAI, setFastAI] = useState(false);
  const [selectedBuildForBoom, setSelectedBuildForBoom] = useState<BuildingType>('warehouse');
  const [commissionerTokens, setCommissionerTokens] = useState<ResourceType[]>([
    'drug',
    'weapon',
    'hostage',
  ]);

  const interactiveId = state ? getInteractivePlayerId(state) : 0;
  const interactivePlayer = state ? state.players[interactiveId] : null;

  const viewerPlayerId = useMemo(() => {
    if (!state) return 0;
    if (interactivePlayer && !interactivePlayer.isAI) return interactivePlayer.id;
    const firstHuman = state.players.find((p) => !p.isAI);
    return firstHuman ? firstHuman.id : 0;
  }, [state, interactivePlayer]);

  useEffect(() => {
    if (!state || state.phase === 'game_over') return;
    if (state.needsPrivacyCurtainForPlayerId !== null) return;
    const pid = getInteractivePlayerId(state);
    const p = state.players[pid];
    if (!p || !p.isAI) return;

    const delay = fastAI ? 180 : 620;
    const timer = window.setTimeout(() => {
      setState((prev) => (prev ? runAIStep(prev) : prev));
    }, delay);
    return () => window.clearTimeout(timer);
  }, [state, fastAI]);

  useEffect(() => {
    setSelectedCardId(null);
  }, [state?.phase, interactiveId, state?.beat, state?.round]);

  const handleStartGame = (config: GameConfig) => {
    setState(createInitialGameState(config));
    setHideSecrets(false);
    window.scrollTo({ top: 0, left: 0 });
  };

  const handleCellClick = (cell: BoardCell) => {
    if (!state || !interactivePlayer || interactivePlayer.isAI) return;

    if (state.phase === 'setup_pawns') {
      setState((prev) => (prev ? placeSetupPawn(prev, cell.id) : prev));
      return;
    }
    if (
      state.phase === 'action_move' ||
      state.phase === 'action_venue_relocate' ||
      state.phase === 'symbol_vehicle' ||
      (state.phase === 'event_resolve' && state.pending.currentEvent === 'weekend')
    ) {
      setState((prev) => (prev ? moveSelectedPawnToCell(prev, cell.id) : prev));
      return;
    }
    if (state.phase === 'event_resolve' && state.pending.currentEvent === 'construction_boom') {
      if (cell.kind === 'empty' && !cell.building) {
        setState((prev) => (prev ? resolveBuildChoice(prev, selectedBuildForBoom, cell.id) : prev));
      }
      return;
    }
    if (
      state.phase === 'election_power' &&
      (state.pending.electionRoleIndex ?? 0) === 1
    ) {
      if (cell.kind === 'empty' && !cell.building) {
        setState((prev) =>
          prev
            ? resolveElectionPower(prev, {
                kind: 'commissioner',
                tokens: commissionerTokens,
                cellId: cell.id,
              })
            : prev
        );
      }
      return;
    }
    if (state.phase === 'action_venue' && !state.pending.awaitingReplacementSlot) {
      if (state.pending.eligibleVenueCells?.includes(cell.id)) {
        setState((prev) => (prev ? executeVenueAction(prev, cell.id) : prev));
      }
      return;
    }
    if (state.phase === 'symbol_dynamite') {
      if (
        cell.building &&
        state.players[cell.building.ownerId].teamId !== interactivePlayer.teamId
      ) {
        setState((prev) => (prev ? resolveDynamite(prev, cell.id) : prev));
      }
    }
  };

  if (!state) {
    return (
      <>
        <TitleSetupScreen
          lang={lang}
          onToggleLang={() => setLang((l) => (l === 'en' ? 'fr' : 'en'))}
          onOpenRules={() => setRulesOpen(true)}
          onStart={handleStartGame}
        />
        <RulesModal open={rulesOpen} lang={lang} onClose={() => setRulesOpen(false)} />
      </>
    );
  }

  const viewer = state.players[viewerPlayerId];
  const teammate = state.players.find(
    (p) => p.teamId === viewer.teamId && p.id !== viewer.id
  );
  const threshold = getSymbolThreshold(state.players.length);
  const canPlayCardNow =
    state.phase === 'beat_play' &&
    interactivePlayer &&
    !interactivePlayer.isAI &&
    interactivePlayer.id === viewer.id;

  // Clockwise table order starting from Pizza Boss (firstPlayerIndex)
  const clockwiseOrder = Array.from(
    { length: state.players.length },
    (_, offset) => state.players[(state.firstPlayerIndex + offset) % state.players.length]
  );

  return (
    <div className="min-h-screen riso-paper text-ink-900 flex flex-col">
      {/* Slim Editorial Command Header + Live Clockwise Turn Order Ribbon */}
      <header className="sticky top-0 z-30 border-b border-ink-900/25 bg-paper-50/95 backdrop-blur-md">
        <div className="max-w-[1640px] mx-auto px-3 sm:px-5 py-2 flex flex-wrap items-center justify-between gap-2.5">
          {/* Left: Wordmark + Round / Pass Counter */}
          <div className="flex items-center gap-2.5">
            <img
              src="art/logo_2a_riso.png"
              alt="CARTEL CITY"
              className="h-8 w-auto"
            />
            <div className="inline-flex items-center gap-1.5 rounded-lg bg-riso-mustard border-2 border-ink-900 shadow-riso-sm px-2.5 py-1 text-[11px] font-mono font-extrabold text-ink-900">
              <span>
                {t(UI.round, lang)} {state.round}
              </span>
              <span className="opacity-45">|</span>
              <span>
                {t(UI.beat, lang)} {state.beat}/2
              </span>
            </div>
          </div>

          {/* Center: Live Clockwise Turn-Order Ribbon (2 Table Passes Visibility!) */}
          <div className="hidden lg:flex items-center gap-1.5 rounded-xl bg-paper-100/90 border border-ink-900/20 px-2 py-1">
            {clockwiseOrder.map((p, idx) => {
              const isTurn = p.id === interactiveId;
              const isPizza = idx === 0;
              return (
                <div
                  key={p.id}
                  title={`${p.name}${isPizza ? ' — Pizza Boss (First Player)' : ''}`}
                  className={`inline-flex items-center gap-1.5 rounded-lg px-2 py-1 text-[11px] font-bold transition-all ${
                    isTurn
                      ? 'bg-ink-900 text-paper-50 shadow-sm scale-[1.03]'
                      : 'text-ink-700 bg-paper-50/70 border border-ink-900/15'
                  }`}
                >
                  <span
                    className="h-2.5 w-2.5 rounded-full border border-paper-50/80 shrink-0"
                    style={{ backgroundColor: p.color }}
                  />
                  <span className="max-w-[78px] truncate">{p.name}</span>
                  {isPizza && <TokenIcon type="pizza" className="w-3.5 h-3.5 shrink-0" />}
                </div>
              );
            })}
            <span
              title={t(UI.silentWarning, lang)}
              className="ml-1 pl-2 border-l border-ink-900/20 inline-flex items-center gap-1 text-[10px] font-bold text-riso-coral"
            >
              <VolumeX className="w-3.5 h-3.5" />
              <span className="hidden 2xl:inline">
                {lang === 'en' ? 'Silent' : 'Silence'}
              </span>
            </span>
          </div>

          {/* Right: Compact Utility Controls */}
          <div className="flex items-center gap-1.5">
            <button
              type="button"
              onClick={() => setFastAI((f) => !f)}
              className={`btn-tactile inline-flex items-center gap-1 rounded-lg border border-ink-900 px-2.5 py-1.5 text-[11px] font-bold ${
                fastAI
                  ? 'bg-riso-mustard text-ink-900 shadow-riso-sm'
                  : 'bg-paper-50 text-ink-700 hover:bg-paper-100'
              }`}
            >
              <FastForward className="w-3.5 h-3.5" />
              AI {fastAI ? '2×' : '1×'}
            </button>
            <button
              type="button"
              onClick={() => setRulesOpen(true)}
              className="btn-tactile inline-flex items-center gap-1.5 rounded-lg border border-ink-900 bg-paper-50 shadow-riso-sm px-2.5 py-1.5 text-[11px] font-bold text-ink-900 hover:bg-riso-mustard"
            >
              <BookOpen className="w-3.5 h-3.5" />
              <span className="hidden sm:inline">{t(UI.rulesBtn, lang)}</span>
            </button>
            <button
              type="button"
              onClick={() => setLang((l) => (l === 'en' ? 'fr' : 'en'))}
              className="btn-tactile inline-flex items-center gap-1 rounded-lg border border-ink-900 bg-riso-cobalt shadow-riso-sm px-2.5 py-1.5 text-[11px] font-bold text-paper-50 hover:bg-ink-900"
            >
              <Globe className="w-3.5 h-3.5" />
              {lang.toUpperCase()}
            </button>
            <button
              type="button"
              onClick={() => setState(null)}
              title={t(UI.playAgain, lang)}
              className="btn-tactile rounded-lg border border-ink-900 bg-paper-50 shadow-riso-sm p-1.5 text-ink-900 hover:bg-riso-coral hover:text-paper-50"
            >
              <RotateCcw className="w-3.5 h-3.5" />
            </button>
          </div>
        </div>
      </header>

      {/* Main 3-Column Editorial Tabletop Cockpit */}
      <main className="flex-1 max-w-[1640px] w-full mx-auto px-3 sm:px-5 py-2.5 grid grid-cols-1 lg:grid-cols-[276px_minmax(0,1fr)_276px] gap-3.5 items-start">
        {/* LEFT RAIL: Telemetry — Event Symbols, City Hall Roles, Syndicates */}
        <aside className="space-y-3 order-2 lg:order-1">
          {/* Round Event Symbols with Visual Pip Trackers */}
          <div className="rounded-xl riso-panel p-3 space-y-2">
            <div className="flex items-center justify-between text-[10px] font-bold uppercase tracking-[0.12em] text-ink-700">
              <span>{t(UI.symbolsThisRound, lang)}</span>
              <span className="bg-riso-coral text-paper-50 px-1.5 py-0.5 rounded font-mono text-[9.5px] tracking-normal">
                {t(UI.triggerAt, lang)} {threshold}
              </span>
            </div>
            <div className="grid grid-cols-5 gap-1.5">
              {ALL_SYMBOLS.map((sym) => {
                const cnt = state.roundSymbolCounts[sym];
                const triggered = state.triggeredSymbolsThisRound.includes(sym);
                const nearTrigger = !triggered && cnt === threshold - 1;
                return (
                  <div
                    key={sym}
                    title={`${t(SYMBOL_LABELS[sym].name, lang)}: ${t(SYMBOL_LABELS[sym].desc, lang)}`}
                    className={`flex flex-col items-center rounded-lg border p-1.5 transition-all ${
                      triggered
                        ? 'bg-riso-mustard border-ink-900 shadow-riso-sm'
                        : nearTrigger
                        ? 'bg-riso-coral/10 border-riso-coral'
                        : cnt > 0
                        ? 'bg-paper-50 border-ink-900/40'
                        : 'bg-paper-100/70 border-ink-900/15 opacity-75'
                    }`}
                  >
                    <SymbolPictogram symbol={sym} className="w-6 h-6" />
                    {/* Pip Progress Bar */}
                    <div className="mt-1.5 flex items-center gap-[3px]">
                      {Array.from({ length: threshold }).map((_, i) => (
                        <span
                          key={i}
                          className={`h-1.5 w-1.5 rounded-full border border-ink-900/60 ${
                            i < cnt
                              ? triggered
                                ? 'bg-ink-900'
                                : 'bg-riso-coral'
                              : 'bg-paper-50'
                          }`}
                        />
                      ))}
                    </div>
                  </div>
                );
              })}
            </div>
          </div>

          {/* City Hall Roles (Full-Aspect v7 Portraits + Uncropped Crowns) */}
          <div className="rounded-xl riso-panel p-3 space-y-2">
            <div className="text-[10px] font-bold uppercase tracking-[0.12em] text-ink-700">
              {t(UI.roles, lang)}
            </div>
            <div className="grid grid-cols-3 gap-2">
              {ROLE_ORDER.map((role) => {
                const holderId = state.roles[role];
                const holder = holderId !== null ? state.players[holderId] : null;
                const meta = ROLE_META[role];
                return (
                  <div
                    key={role}
                    title={`${t(meta.title, lang)}: ${t(meta.power, lang)}`}
                    className={`relative overflow-hidden rounded-lg border bg-[#F3EBDA] aspect-[4/5] transition-transform hover:-translate-y-0.5 ${
                      holder ? 'border-2 border-ink-900 shadow-riso-sm' : 'border-ink-900/35'
                    }`}
                  >
                    <img
                      src={meta.art}
                      alt={meta.title.en}
                      className="w-full h-full object-contain pt-0.5 pb-7"
                    />
                    <div className="absolute bottom-0 inset-x-0 bg-paper-50/95 border-t border-ink-900/70 px-1 py-1">
                      <div className="font-display text-[7px] uppercase tracking-tighter text-ink-900 leading-tight truncate">
                        {t(meta.title, lang).replace(/^(The |La |Le )/i, '')}
                      </div>
                      <div className="flex items-center gap-1 mt-0.5">
                        {holder ? (
                          <>
                            <span
                              className="h-2 w-2 rounded-full border border-ink-900 shrink-0"
                              style={{ backgroundColor: holder.color }}
                            />
                            <span className="text-[8.5px] font-extrabold text-ink-900 truncate">
                              {holder.name}
                            </span>
                          </>
                        ) : (
                          <span className="text-[8.5px] font-medium text-ink-500">
                            {t(UI.vacant, lang)}
                          </span>
                        )}
                      </div>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>

          {/* Syndicates & Score Tracks (Clean Divided Panels, No Heavy Box Nesting) */}
          <div className="space-y-2.5">
            {state.teams.map((tm) => {
              const members = state.players.filter((p) => p.teamId === tm.id);
              return (
                <div key={tm.id} className="rounded-xl riso-panel overflow-hidden">
                  <div className="flex items-center justify-between px-3 py-2 bg-paper-100/80 border-b border-ink-900/20">
                    <span
                      className="font-display text-[11px] uppercase tracking-wider px-2 py-0.5 rounded text-paper-50"
                      style={{ backgroundColor: tm.accent }}
                    >
                      {t(tm.name, lang)}
                    </span>
                    <div className="flex items-center gap-2.5 text-[11px] font-mono font-bold text-ink-900">
                      <span
                        title={lang === 'en' ? 'Banks robbed' : 'Banques braquées'}
                        className="inline-flex items-center gap-1 text-riso-coral"
                      >
                        <Landmark className="w-3.5 h-3.5" />
                        {tm.banksRobbed.length}
                      </span>
                      <span
                        title={lang === 'en' ? 'Casinos controlled' : 'Casinos contrôlés'}
                        className="inline-flex items-center gap-1 text-riso-cobalt"
                      >
                        <Spade className="w-3.5 h-3.5" />
                        {tm.casinosControlled.length}
                      </span>
                    </div>
                  </div>

                  <div className="divide-y divide-ink-900/15">
                    {members.map((p) => {
                      const stock = getPlayerStock(state, p.id);
                      const isActive = interactiveId === p.id;
                      const isPizza = state.firstPlayerIndex === p.id;
                      return (
                        <div
                          key={p.id}
                          className={`px-3 py-2.5 transition-colors ${
                            isActive ? 'bg-riso-mustard/25' : 'bg-paper-50'
                          }`}
                        >
                          <div className="flex items-center justify-between gap-1 mb-1.5">
                            <div className="flex items-center gap-1.5 min-w-0">
                              <span
                                className="h-3 w-3 rounded-full border border-ink-900 shrink-0"
                                style={{ backgroundColor: p.color }}
                              />
                              <span className="text-xs font-extrabold text-ink-900 truncate">
                                {p.name}
                              </span>
                              {isPizza && (
                                <TokenIcon type="pizza" className="w-3.5 h-3.5 shrink-0" />
                              )}
                              {(() => {
                                const doneCount =
                                  (p.completedObjectiveSlots?.[0] ? 1 : 0) +
                                  (p.completedObjectiveSlots?.[1] ? 1 : 0);
                                if (doneCount === 0) return null;
                                return (
                                  <span
                                    title={
                                      lang === 'en'
                                        ? `${doneCount}/2 objectives DONE & removed`
                                        : `${doneCount}/2 objectifs TERMINÉS et retirés`
                                    }
                                    className="inline-flex items-center gap-0.5 rounded bg-riso-teal text-paper-50 px-1 py-0.5 text-[9px] font-mono font-extrabold leading-none shrink-0"
                                  >
                                    <CheckCircle2 className="w-2.5 h-2.5" />
                                    {doneCount}/2
                                  </span>
                                );
                              })()}
                            </div>

                            <div className="flex items-center gap-2.5">
                              <span
                                title="Corruption"
                                className="inline-flex items-center gap-0.5 font-mono text-[11px] font-extrabold text-ink-900"
                              >
                                <TokenIcon type="corruption" className="w-3.5 h-3.5" />
                                {p.corruption}
                              </span>
                              <div className="flex items-center gap-1.5 text-[10px] font-mono font-bold text-ink-700 border-l border-ink-900/15 pl-2">
                                <span className="inline-flex items-center gap-0.5" title="Drugs">
                                  <ResourceDot type="drug" size="sm" />
                                  {stock.drug}
                                </span>
                                <span className="inline-flex items-center gap-0.5" title="Weapons">
                                  <ResourceDot type="weapon" size="sm" />
                                  {stock.weapon}
                                </span>
                                <span className="inline-flex items-center gap-0.5" title="Hostages">
                                  <ResourceDot type="hostage" size="sm" />
                                  {stock.hostage}
                                </span>
                              </div>
                            </div>
                          </div>

                          <div className="grid grid-cols-2 gap-2.5 text-[9.5px] font-mono font-bold">
                            <div>
                              <div className="flex justify-between text-riso-coral">
                                <span>{lang === 'en' ? 'WPN' : 'ARM'}</span>
                                <span>{p.weaponsTrack}/10</span>
                              </div>
                              <div className="h-1.5 rounded-full bg-paper-200 overflow-hidden mt-0.5">
                                <div
                                  className="h-full bg-riso-coral rounded-full transition-all duration-300"
                                  style={{ width: `${Math.min(100, (p.weaponsTrack / 10) * 100)}%` }}
                                />
                              </div>
                            </div>
                            <div>
                              <div className="flex justify-between text-riso-cobalt">
                                <span>DRG</span>
                                <span>{p.drugsTrack}/10</span>
                              </div>
                              <div className="h-1.5 rounded-full bg-paper-200 overflow-hidden mt-0.5">
                                <div
                                  className="h-full bg-riso-cobalt rounded-full transition-all duration-300"
                                  style={{ width: `${Math.min(100, (p.drugsTrack / 10) * 100)}%` }}
                                />
                              </div>
                            </div>
                          </div>
                        </div>
                      );
                    })}
                  </div>
                </div>
              );
            })}
          </div>
        </aside>

        {/* CENTER STAGE: Action Prompt, Coastal City Atlas, and Tactile Hand Dock */}
        <section className="min-w-0 space-y-2.5 order-1 lg:order-2">
          <ActionController
            state={state}
            lang={lang}
            onChooseCardOrder={(id) => setState((prev) => (prev ? chooseCardOrder(prev, id) : prev))}
            onChooseAction={(a) => setState((prev) => (prev ? resolveChosenAction(prev, a) : prev))}
            onSelectPawn={(id) => setState((prev) => (prev ? selectPawnToMove(prev, id) : prev))}
            onFinishMove={() => setState((prev) => (prev ? finishMovingPawns(prev) : prev))}
            onChooseBuild={(b) => setState((prev) => (prev ? resolveBuildChoice(prev, b) : prev))}
            onExecuteVenue={(id) => setState((prev) => (prev ? executeVenueAction(prev, id) : prev))}
            onChooseReplacementTier={(tier) =>
              setState((prev) => (prev ? chooseVenueReplacementTier(prev, tier) : prev))
            }
            onFinishVenue={() => setState((prev) => (prev ? finishVenuePhase(prev) : prev))}
            onConfirmSell={(d, w, h) =>
              setState((prev) => (prev ? resolveSellTokens(prev, d, w, h) : prev))
            }
            onSkipDynamite={() => setState((prev) => (prev ? resolveDynamite(prev, 'skip') : prev))}
            onResolveWar={(tid) => setState((prev) => (prev ? resolveWar(prev, tid) : prev))}
            onConfirmReroll={(ids) => setState((prev) => (prev ? resolveReroll(prev, ids) : prev))}
            onSubmitUnlockBid={(amt) =>
              setState((prev) => (prev ? submitElectionUnlockBid(prev, amt) : prev))
            }
            onSubmitBid={(amt) => setState((prev) => (prev ? submitElectionBid(prev, amt) : prev))}
            onAssignRole={(pid) => setState((prev) => (prev ? assignElectionRole(prev, pid) : prev))}
            onResolvePower={(pl) => setState((prev) => (prev ? resolveElectionPower(prev, pl) : prev))}
            onDismissCurtain={() => setState((prev) => (prev ? dismissPrivacyCurtain(prev) : prev))}
            onNewGame={() => setState(null)}
            selectedBuildForBoom={selectedBuildForBoom}
            onSelectBuildForBoom={setSelectedBuildForBoom}
            commissionerTokens={commissionerTokens}
            onChangeCommissionerTokens={setCommissionerTokens}
          />

          <GameBoard
            state={state}
            lang={lang}
            onCellClick={handleCellClick}
            onPawnClick={(pwId) => setState((prev) => (prev ? selectPawnToMove(prev, pwId) : prev))}
          />

          {/* Chronological Table Play Order Strip — See Every Card Played This Round In Exact Order */}
          <div className="rounded-xl riso-panel overflow-hidden bg-paper-50">
            <div className="px-3 py-1.5 bg-paper-100/85 border-b border-ink-900/20 flex items-center justify-between gap-2">
              <div className="flex items-center gap-2 text-[10px] font-display uppercase tracking-wider text-ink-900">
                <span>
                  {lang === 'en'
                    ? `Cards Played · Round ${state.round} (In Order)`
                    : `Cartes jouées · Manche ${state.round} (dans l'ordre)`}
                </span>
                <span className="rounded bg-paper-50 border border-ink-900/30 px-1.5 py-0.5 font-mono text-[9.5px] font-bold text-ink-700">
                  {state.playedCardsThisRound.length}/{state.players.length * 2}
                </span>
              </div>
              <span className="text-[9.5px] font-mono font-bold text-ink-500">
                {lang === 'en' ? `Pass ${state.beat}/2` : `Tour ${state.beat}/2`}
              </span>
            </div>
            <div className="px-2.5 py-2 overflow-x-auto">
              {state.playedCardsThisRound.length === 0 ? (
                <div className="text-[11px] font-medium text-ink-500 py-0.5 flex items-center gap-1.5">
                  <span>
                    {lang === 'en'
                      ? `No cards played yet this round — Pass 1 starts with ${state.players[state.firstPlayerIndex]?.name}.`
                      : `Aucune carte jouée cette manche — le Tour 1 commence avec ${state.players[state.firstPlayerIndex]?.name}.`}
                  </span>
                </div>
              ) : (
                <div className="flex items-stretch gap-1.5 min-w-max">
                  {state.playedCardsThisRound.map((entry, idx) => {
                    const p = state.players[entry.playerId];
                    const isAlly = p.teamId === viewer.teamId && p.id !== viewer.id;
                    const isSelf = p.id === viewer.id;
                    const prevBeat = idx > 0 ? state.playedCardsThisRound[idx - 1].beat : entry.beat;
                    const showPass2Divider = idx > 0 && prevBeat === 1 && entry.beat === 2;
                    return (
                      <React.Fragment key={`${entry.seq}-${entry.card.id}`}>
                        {showPass2Divider && (
                          <div className="flex flex-col items-center justify-center px-1">
                            <span className="rounded bg-riso-cobalt text-paper-50 px-1.5 py-0.5 font-display text-[8px] uppercase tracking-wider whitespace-nowrap">
                              {lang === 'en' ? 'PASS 2' : 'TOUR 2'}
                            </span>
                            <div className="w-[1.5px] flex-1 bg-riso-cobalt/40 my-0.5" />
                          </div>
                        )}
                        <div
                          title={`${p.name} (#${entry.seq}, ${lang === 'en' ? 'Pass' : 'Tour'} ${entry.beat}): ${entry.card.actions
                            .map((a) => t(ACTION_LABELS[a].name, lang))
                            .join(' / ')} · ${t(SYMBOL_LABELS[entry.card.symbol].name, lang)}`}
                          className={`rounded-lg border px-2 py-1.5 min-w-[112px] max-w-[138px] flex flex-col justify-between gap-1 transition-all ${
                            entry.triggeredSymbol
                              ? 'bg-riso-mustard/30 border-2 border-ink-900 shadow-riso-sm'
                              : isAlly
                              ? 'bg-riso-teal/10 border-riso-teal/70'
                              : isSelf
                              ? 'bg-paper-100 border-ink-900/50'
                              : 'bg-paper-50 border-ink-900/25'
                          }`}
                        >
                          {/* Top row: #seq + Player color/name + Pass tag */}
                          <div className="flex items-center justify-between gap-1">
                            <div className="flex items-center gap-1 min-w-0">
                              <span className="font-mono text-[9px] font-black text-ink-500">
                                #{entry.seq}
                              </span>
                              <span
                                className="h-2.5 w-2.5 rounded-full border border-ink-900 shrink-0"
                                style={{ backgroundColor: p.color }}
                              />
                              <span className="text-[10px] font-extrabold text-ink-900 truncate">
                                {p.name}
                              </span>
                            </div>
                            {isAlly && (
                              <span className="rounded bg-riso-teal text-paper-50 px-1 text-[7.5px] font-black uppercase shrink-0">
                                {lang === 'en' ? 'ALLY' : 'GANG'}
                              </span>
                            )}
                          </div>

                          {/* Middle row: Both card actions, highlighting the chosen one */}
                          <div className="flex flex-col gap-0.5">
                            {entry.card.actions.map((act, aIdx) => {
                              const picked = entry.chosenAction === act;
                              const resolvedOther =
                                entry.chosenAction !== undefined && entry.chosenAction !== act;
                              return (
                                <div
                                  key={`${act}-${aIdx}`}
                                  className={`flex items-center gap-1 rounded px-1 py-0.5 text-[9px] leading-tight ${
                                    picked
                                      ? 'bg-ink-900 text-riso-mustard font-extrabold'
                                      : resolvedOther
                                      ? 'text-ink-400 line-through opacity-55'
                                      : 'bg-paper-100 text-ink-800 font-bold'
                                  }`}
                                >
                                  <ActionPictogram action={act} className="w-3.5 h-3.5 shrink-0" />
                                  <span className="truncate">{t(ACTION_LABELS[act].name, lang)}</span>
                                </div>
                              );
                            })}
                          </div>

                          {/* Bottom row: Event Symbol + Trigger indicator */}
                          <div className="flex items-center justify-between gap-1 pt-0.5 border-t border-ink-900/15">
                            <div className="flex items-center gap-1 min-w-0">
                              <SymbolPictogram symbol={entry.card.symbol} className="w-3.5 h-3.5 shrink-0" />
                              <span className="text-[8px] font-bold uppercase text-ink-700 truncate">
                                {t(SYMBOL_LABELS[entry.card.symbol].name, lang)}
                              </span>
                            </div>
                            {entry.triggeredSymbol && (
                              <span className="rounded bg-riso-coral text-paper-50 px-1 text-[7.5px] font-black uppercase shrink-0">
                                ⚡
                              </span>
                            )}
                          </div>
                        </div>
                      </React.Fragment>
                    );
                  })}
                </div>
              )}
            </div>
          </div>

          {/* Tactile Recessed Action Hand Dock (Same-Spot Card Play + Inline Action Choice!) */}
          <div
            className={`rounded-2xl riso-panel overflow-hidden ${
              state.phase === 'choose_action' &&
              interactivePlayer &&
              !interactivePlayer.isAI &&
              interactivePlayer.id === viewer.id
                ? 'ring-2 ring-riso-coral'
                : ''
            }`}
          >
            <div className="px-3.5 py-1.5 bg-paper-100/80 border-b border-ink-900/20 flex flex-wrap items-center justify-between gap-2">
              <div className="flex items-center gap-2">
                <span
                  className="h-3 w-3 rounded-full border border-ink-900"
                  style={{ backgroundColor: viewer.color }}
                />
                <span className="font-display text-xs uppercase tracking-wide text-ink-900">
                  {viewer.name} — {lang === 'en' ? 'Action Hand' : 'Main'} ({viewer.hand.length}/6)
                </span>
                {canPlayCardNow && (
                  <span className="rounded bg-riso-coral px-2 py-0.5 text-[10px] font-extrabold uppercase text-paper-50">
                    {lang === 'en' ? 'Your Turn · Click a Card & Pick Action' : 'Votre tour · Cliquez une carte'}
                  </span>
                )}
                {state.phase === 'choose_action' &&
                  interactivePlayer &&
                  !interactivePlayer.isAI &&
                  interactivePlayer.id === viewer.id && (
                    <span className="rounded bg-riso-mustard border border-ink-900 px-2 py-0.5 text-[10px] font-extrabold uppercase text-ink-900">
                      {lang === 'en' ? 'Pick 1 Action Right Here ([1] / [2])' : 'Choisissez 1 Action ici ([1] / [2])'}
                    </span>
                  )}
              </div>
              <div className="flex items-center gap-3 text-[10px] font-mono font-bold text-ink-500">
                {canPlayCardNow && (
                  <span className="hidden sm:inline text-ink-700">
                    {lang === 'en'
                      ? 'Click card → pick action directly on the card'
                      : 'Cliquez la carte → choisissez l’action dessus'}
                  </span>
                )}
                <span>
                  {lang === 'en' ? 'Deck' : 'Pioche'}: {state.actionDeck.length}
                </span>
              </div>
            </div>

            <div className="px-2 py-1.5 riso-tray border-0">
              {state.phase === 'choose_action' &&
              state.pending.activeCard &&
              interactivePlayer &&
              !interactivePlayer.isAI &&
              interactivePlayer.id === viewer.id ? (
                /* Same-spot inline Choose Action panel inside the Hand Dock (when symbol resolved first or single card) */
                <div className="p-2 flex flex-col sm:flex-row items-stretch gap-3 animate-rise">
                  <div className="shrink-0 flex items-center justify-center">
                    <ActionCardView card={state.pending.activeCard} lang={lang} compact selected />
                  </div>
                  <div className="flex-1 flex flex-col justify-center gap-2">
                    <div className="text-xs font-display uppercase text-riso-coral">
                      {viewer.name}: {t(UI.chooseAction, lang)}
                    </div>
                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
                      {state.pending.activeCard.actions.map((act, idx) => {
                        const meta = ACTION_LABELS[act];
                        const elig = getActionEligibility(state, viewer.id, act);
                        return (
                          <button
                            key={act}
                            type="button"
                            onClick={() =>
                              setState((prev) => (prev ? resolveChosenAction(prev, act) : prev))
                            }
                            className={`btn-tactile flex items-start gap-2.5 rounded-xl border-2 p-2.5 text-left transition ${
                              elig.canTrigger
                                ? 'border-ink-900 bg-paper-50 shadow-riso-sm hover:bg-riso-mustard'
                                : 'border-ink-900/35 bg-paper-100/60 opacity-65 hover:opacity-95'
                            }`}
                          >
                            <ActionPictogram action={act} className="w-8 h-8 shrink-0" />
                            <div className="min-w-0 flex-1">
                              <div className="flex items-center justify-between gap-1">
                                <div className="font-display text-xs sm:text-sm uppercase text-ink-900 leading-tight">
                                  {t(meta.name, lang)}{' '}
                                  <span className="text-[10px] font-sans font-bold text-riso-coral">
                                    ({t(meta.scope, lang)})
                                  </span>
                                </div>
                                <kbd className="hidden sm:inline-block rounded bg-paper-100 border border-ink-900/40 px-1.5 py-0.5 font-mono text-[9px] font-bold text-ink-500">
                                  {idx + 1}
                                </kbd>
                              </div>
                              <p className="text-[11px] text-ink-700 mt-0.5 leading-snug">
                                {t(meta.desc, lang)}
                              </p>
                              <div
                                className={`mt-1 inline-flex items-center gap-1 rounded px-1.5 py-0.5 text-[10px] font-bold ${
                                  !elig.canTrigger
                                    ? 'bg-paper-200 text-ink-500'
                                    : elig.selfCount === 0 && elig.partnerCount > 0
                                    ? 'bg-riso-mustard/50 text-ink-900'
                                    : 'bg-riso-teal/20 text-riso-cobalt'
                                }`}
                              >
                                <span>{elig.canTrigger ? '✓' : '✕'}</span>
                                <span>{t(elig.summary, lang)}</span>
                              </div>
                            </div>
                          </button>
                        );
                      })}
                    </div>
                  </div>
                </div>
              ) : (
                <div className="flex items-stretch gap-1.5 overflow-x-auto pb-1 pt-2.5 px-0.5">
                  {viewer.hand.map((card) => {
                    const symCnt = state.roundSymbolCounts[card.symbol];
                    const alreadyTriggered = state.triggeredSymbolsThisRound.includes(card.symbol);
                    const willTrigger = !alreadyTriggered && symCnt + 1 >= threshold;
                    const willQueueSymbol =
                      willTrigger ||
                      (alreadyTriggered && card.symbol !== 'elections' && card.symbol !== 'reroll');
                    const isSel = selectedCardId === card.id;

                    const eligMap: Partial<
                      Record<ActionType, { canTrigger: boolean; summary: { en: string; fr: string } }>
                    > = {};
                    if (isSel && canPlayCardNow) {
                      for (const act of card.actions) {
                        eligMap[act] = getActionEligibility(state, viewer.id, act);
                      }
                    }

                    return (
                      <div key={card.id} className="flex-1 min-w-[108px] max-w-[152px] flex">
                        <ActionCardView
                          card={card}
                          lang={lang}
                          selected={isSel}
                          interactive={Boolean(canPlayCardNow)}
                          willTriggerSymbol={willTrigger}
                          willQueueSymbol={willQueueSymbol}
                          symbolCount={symCnt}
                          symbolThreshold={threshold}
                          actionEligibilities={isSel ? eligMap : undefined}
                          onSelect={() =>
                            setSelectedCardId((prev) => (prev === card.id ? null : card.id))
                          }
                          onPlayVertical={
                            canPlayCardNow
                              ? () => {
                                  setSelectedCardId(null);
                                  setState((prev) => (prev ? playCard(prev, card.id, 'vertical') : prev));
                                }
                              : undefined
                          }
                          onPlayWithAction={
                            canPlayCardNow
                              ? (chosenAct) => {
                                  setSelectedCardId(null);
                                  setState((prev) => {
                                    if (!prev) return prev;
                                    const afterPlay = playCard(prev, card.id, 'vertical');
                                    if (
                                      afterPlay.phase === 'choose_action' &&
                                      afterPlay.pending.actorId === viewer.id
                                    ) {
                                      return resolveChosenAction(afterPlay, chosenAct);
                                    }
                                    return afterPlay;
                                  });
                                }
                              : undefined
                          }
                        />
                      </div>
                    );
                  })}
                </div>
              )}
            </div>
          </div>
        </section>

        {/* RIGHT RAIL: Illustrated Secret Mission Dossier & Operations Timeline */}
        <aside className="space-y-3 order-3">
          {/* Illustrated Secret Objectives Dossier */}
          <div className="rounded-xl riso-panel overflow-hidden">
            <div className="px-3.5 py-2.5 bg-paper-100/80 border-b border-ink-900/20 flex items-center justify-between">
              <div className="flex items-center gap-1.5 font-display text-[11px] uppercase tracking-wider text-riso-coral">
                <Shield className="w-3.5 h-3.5" />
                {t(UI.secretObjectives, lang)}
              </div>
              <button
                type="button"
                onClick={() => setHideSecrets((h) => !h)}
                title={hideSecrets ? 'Reveal objectives' : 'Hide objectives'}
                className="inline-flex items-center gap-1 text-[10px] font-bold uppercase text-ink-500 hover:text-riso-coral transition-colors"
              >
                {hideSecrets ? <Eye className="w-3.5 h-3.5" /> : <EyeOff className="w-3.5 h-3.5" />}
                <span>{hideSecrets ? (lang === 'en' ? 'Show' : 'Voir') : (lang === 'en' ? 'Hide' : 'Cacher')}</span>
              </button>
            </div>

            <div className="p-3 space-y-2.5">
              {hideSecrets ? (
                <div className="rounded-lg bg-paper-100 border border-dashed border-ink-900/40 p-5 text-center text-xs font-bold text-ink-500">
                  {lang === 'en' ? 'Secret objectives hidden' : 'Objectifs secrets masqués'}
                </div>
              ) : (
                <>
                  {viewer.objectives.map((oid, slotIdx) => {
                    const def = OBJECTIVES[oid];
                    const prog = getObjectiveProgress(state, viewer.id, oid);
                    const isRemoved =
                      (viewer.completedObjectiveSlots?.[slotIdx] ?? false) || prog.removed || prog.completed;
                    const pct = isRemoved ? 100 : Math.min(100, Math.round((prog.current / prog.target) * 100));
                    return (
                      <div
                        key={oid}
                        className={`rounded-xl border p-2.5 flex gap-2.5 transition-all ${
                          isRemoved
                            ? 'bg-riso-teal/15 border-riso-teal/80 opacity-80'
                            : 'bg-paper-100/65 border-ink-900/25'
                        }`}
                      >
                        {/* Bespoke Objective Card Illustration */}
                        <div className="relative w-14 h-[74px] rounded-lg border border-ink-900/50 bg-[#F3EBDA] overflow-hidden shrink-0 flex items-center justify-center">
                          <img
                            src={def.art}
                            alt={t(def.title, lang)}
                            className={`w-full h-full object-contain ${isRemoved ? 'grayscale opacity-60' : ''}`}
                          />
                          {isRemoved && (
                            <span className="absolute inset-x-0.5 bottom-1 rounded bg-riso-teal text-paper-50 text-[7.5px] font-black uppercase text-center py-0.5 tracking-wider shadow">
                              {lang === 'en' ? 'DONE' : 'FAIT'}
                            </span>
                          )}
                        </div>

                        <div className="min-w-0 flex-1 flex flex-col justify-between">
                          <div>
                            <div className="flex items-center justify-between gap-1.5">
                              <span
                                className={`text-[8.5px] font-extrabold uppercase px-1.5 py-0.5 rounded ${
                                  isRemoved
                                    ? 'bg-riso-teal text-paper-50'
                                    : def.pile === 'A'
                                    ? 'bg-riso-cobalt text-paper-50'
                                    : 'bg-riso-coral text-paper-50'
                                }`}
                              >
                                {isRemoved
                                  ? lang === 'en'
                                    ? `Pile ${def.pile} · REMOVED`
                                    : `Pile ${def.pile} · RETIRÉ`
                                  : `Pile ${def.pile}`}
                              </span>
                              <span
                                className={`font-mono text-[11px] font-extrabold ${
                                  isRemoved ? 'text-riso-teal' : 'text-ink-900'
                                }`}
                              >
                                {isRemoved
                                  ? lang === 'en'
                                    ? 'DONE ✓'
                                    : 'FAIT ✓'
                                  : `${prog.current}/${prog.target}`}
                              </span>
                            </div>
                            <div
                              className={`font-display text-xs uppercase text-ink-900 mt-1 leading-tight truncate ${
                                isRemoved ? 'line-through opacity-75' : ''
                              }`}
                            >
                              {t(def.title, lang)}
                            </div>
                            <p className="text-[10.5px] font-medium text-ink-700 leading-snug mt-0.5">
                              {isRemoved
                                ? lang === 'en'
                                  ? 'Completed & removed permanently.'
                                  : 'Validé et retiré définitivement.'
                                : t(def.description, lang)}
                            </p>
                          </div>

                          <div className="h-1.5 rounded-full bg-paper-200 overflow-hidden mt-1.5">
                            <div
                              className={`h-full rounded-full transition-all duration-300 ${
                                isRemoved ? 'bg-riso-teal' : 'bg-riso-coral'
                              }`}
                              style={{ width: `${pct}%` }}
                            />
                          </div>
                        </div>
                      </div>
                    );
                  })}

                  {teammate && (
                    <div className="riso-perforated pt-2.5">
                      {viewer.completedObjectives ? (
                        <div className="space-y-1.5">
                          <div className="text-[10px] font-extrabold uppercase tracking-wider text-riso-teal">
                            {t(UI.teammateObjectives, lang)} — {teammate.name}
                          </div>
                          {teammate.objectives.map((oid, slotIdx) => {
                            const prog = getObjectiveProgress(state, teammate.id, oid);
                            const isRemoved =
                              (teammate.completedObjectiveSlots?.[slotIdx] ?? false) ||
                              prog.removed ||
                              prog.completed;
                            return (
                              <div
                                key={oid}
                                className={`flex items-center justify-between text-xs rounded-lg px-2.5 py-1.5 border ${
                                  isRemoved
                                    ? 'bg-riso-teal/10 border-riso-teal/50'
                                    : 'bg-paper-100 border-ink-900/25'
                                }`}
                              >
                                <span
                                  className={`font-bold text-ink-900 truncate ${
                                    isRemoved ? 'line-through opacity-70' : ''
                                  }`}
                                >
                                  {t(OBJECTIVES[oid].title, lang)}
                                </span>
                                <span
                                  className={`font-mono font-bold shrink-0 ml-2 ${
                                    isRemoved ? 'text-riso-teal' : 'text-riso-coral'
                                  }`}
                                >
                                  {isRemoved
                                    ? lang === 'en'
                                      ? 'DONE ✓'
                                      : 'FAIT ✓'
                                    : `${prog.current}/${prog.target}`}
                                </span>
                              </div>
                            );
                          })}
                        </div>
                      ) : (
                        <p className="text-[10.5px] font-medium text-ink-500 italic leading-snug">
                          {t(UI.teammateLocked, lang)}
                        </p>
                      )}
                    </div>
                  )}
                </>
              )}
            </div>
          </div>

          {/* Clean Editorial Operations Timeline */}
          <div className="rounded-xl riso-panel overflow-hidden">
            <div className="px-3.5 py-2 bg-paper-100/80 border-b border-ink-900/20 flex items-center justify-between">
              <span className="font-display text-[11px] uppercase tracking-wider text-ink-700">
                {t(UI.gameLog, lang)}
              </span>
              <span className="font-mono text-[10px] font-bold text-ink-500">
                {state.log.length}
              </span>
            </div>
            <div className="p-2.5 space-y-1 max-h-[300px] overflow-y-auto">
              {state.log.map((entry, idx) => {
                const accentCls =
                  entry.tone === 'victory'
                    ? 'border-l-riso-mustard bg-riso-mustard/25 text-ink-900 font-bold'
                    : entry.tone === 'heist'
                    ? 'border-l-riso-teal bg-riso-teal/10 text-ink-900 font-medium'
                    : entry.tone === 'symbol' || entry.tone === 'election'
                    ? 'border-l-riso-coral bg-riso-coral/10 text-ink-900 font-medium'
                    : entry.tone === 'event'
                    ? 'border-l-riso-cobalt bg-riso-cobalt/10 text-ink-900 font-medium'
                    : 'border-l-ink-900/25 bg-paper-100/50 text-ink-700';
                return (
                  <div
                    key={entry.id}
                    className={`rounded-r-md border-l-[3px] px-2.5 py-1.5 text-[11px] leading-snug ${accentCls} ${
                      idx === 0 ? 'ring-1 ring-ink-900/15' : ''
                    }`}
                  >
                    <span className="font-mono text-[9px] font-bold text-ink-500 mr-1.5">
                      R{entry.round}·T{entry.beat}
                    </span>
                    {t(entry.text, lang)}
                  </div>
                );
              })}
            </div>
          </div>
        </aside>
      </main>

      <RulesModal open={rulesOpen} lang={lang} onClose={() => setRulesOpen(false)} />
    </div>
  );
}

export default App;
