import React, { useEffect, useMemo, useState } from 'react';
import {
  BookOpen,
  Eye,
  EyeOff,
  FastForward,
  Globe,
  RotateCcw,
  Shield,
  VolumeX,
} from 'lucide-react';
import { ActionCardView } from './components/ActionCardView';
import { ActionController } from './components/ActionModals';
import { GameBoard } from './components/GameBoard';
import { ResourceDot, SymbolPictogram, TokenIcon } from './components/Pictogram';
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
} from './game/engine';
import {
  BoardCell,
  BuildingType,
  EventSymbol,
  GameConfig,
  GameState,
  Language,
} from './game/types';
import { SYMBOL_LABELS, t, UI } from './i18n/translations';

const ALL_SYMBOLS: EventSymbol[] = ['dynamite', 'vehicle', 'war', 'elections', 'reroll'];

export function App() {
  const [lang, setLang] = useState<Language>('en');
  const [rulesOpen, setRulesOpen] = useState(false);
  const [state, setState] = useState<GameState | null>(null);
  const [selectedCardId, setSelectedCardId] = useState<string | null>(null);
  const [hideSecrets, setHideSecrets] = useState(false);
  const [fastAI, setFastAI] = useState(false);
  const [selectedBuildForBoom, setSelectedBuildForBoom] = useState<BuildingType>('warehouse');

  const interactiveId = state ? getInteractivePlayerId(state) : 0;
  const interactivePlayer = state ? state.players[interactiveId] : null;

  // Determine which human player's hand & secret objectives to display
  const viewerPlayerId = useMemo(() => {
    if (!state) return 0;
    if (interactivePlayer && !interactivePlayer.isAI) return interactivePlayer.id;
    const firstHuman = state.players.find((p) => !p.isAI);
    return firstHuman ? firstHuman.id : 0;
  }, [state, interactivePlayer]);

  // Auto-run AI steps smoothly when an AI player has priority
  useEffect(() => {
    if (!state || state.phase === 'game_over') return;
    if (state.needsPrivacyCurtainForPlayerId !== null) return;
    const pid = getInteractivePlayerId(state);
    const p = state.players[pid];
    if (!p || !p.isAI) return;

    const delay = fastAI ? 200 : 650;
    const timer = window.setTimeout(() => {
      setState((prev) => (prev ? runAIStep(prev) : prev));
    }, delay);
    return () => window.clearTimeout(timer);
  }, [state, fastAI]);

  // Clear selected card when phase or interactive player changes
  useEffect(() => {
    setSelectedCardId(null);
  }, [state?.phase, interactiveId, state?.beat, state?.round]);

  const handleStartGame = (config: GameConfig) => {
    setState(createInitialGameState(config));
    setHideSecrets(false);
  };

  const handleCellClick = (cell: BoardCell) => {
    if (!state || !interactivePlayer || interactivePlayer.isAI) return;

    if (state.phase === 'setup_pawns') {
      setState((prev) => (prev ? placeSetupPawn(prev, cell.id) : prev));
      return;
    }
    if (
      state.phase === 'action_move' ||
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

  return (
    <div className="min-h-screen bg-noir-950 text-slate-100 cartel-grain flex flex-col">
      {/* Top Navigation & Round HUD */}
      <header className="sticky top-0 z-30 border-b border-slate-800/90 bg-noir-950/90 backdrop-blur-md">
        <div className="max-w-[1600px] mx-auto px-4 py-2.5 flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-3">
            <img
              src="/art/logo_cartel_city_white_amber.png"
              alt="CARTEL CITY"
              className="h-7 w-auto"
            />
            <div className="flex items-center gap-1.5 rounded-lg bg-noir-900 border border-slate-800 px-3 py-1 text-xs font-mono">
              <span className="text-amber-300 font-bold">
                {t(UI.round, lang)} {state.round}
              </span>
              <span className="text-slate-600">·</span>
              <span className="text-sky-300 font-bold">
                {t(UI.beat, lang)} {state.beat}/2
              </span>
            </div>
            <div className="hidden xl:flex items-center gap-1.5 text-[11px] text-slate-400 bg-noir-900/70 border border-slate-800/80 rounded-lg px-2.5 py-1">
              <VolumeX className="w-3.5 h-3.5 text-amber-400" />
              {t(UI.silentWarning, lang)}
            </div>
          </div>

          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={() => setFastAI((f) => !f)}
              title="Toggle AI speed"
              className={`inline-flex items-center gap-1 rounded-lg border px-2.5 py-1.5 text-xs font-semibold transition ${
                fastAI
                  ? 'border-amber-400/60 bg-amber-500/15 text-amber-300'
                  : 'border-slate-700 bg-noir-900 text-slate-300 hover:border-slate-500'
              }`}
            >
              <FastForward className="w-3.5 h-3.5" />
              AI {fastAI ? '2×' : '1×'}
            </button>
            <button
              type="button"
              onClick={() => setRulesOpen(true)}
              className="inline-flex items-center gap-1.5 rounded-lg border border-slate-700 bg-noir-900 px-3 py-1.5 text-xs font-semibold text-slate-200 hover:border-amber-400/60"
            >
              <BookOpen className="w-3.5 h-3.5" />
              <span className="hidden sm:inline">{t(UI.rulesBtn, lang)}</span>
            </button>
            <button
              type="button"
              onClick={() => setLang((l) => (l === 'en' ? 'fr' : 'en'))}
              className="inline-flex items-center gap-1 rounded-lg border border-amber-500/40 bg-amber-500/10 px-2.5 py-1.5 text-xs font-bold text-amber-300 hover:bg-amber-500/20"
            >
              <Globe className="w-3.5 h-3.5" />
              {lang.toUpperCase()}
            </button>
            <button
              type="button"
              onClick={() => setState(null)}
              title={t(UI.playAgain, lang)}
              className="rounded-lg border border-slate-700 bg-noir-900 p-1.5 text-slate-400 hover:border-rose-500/60 hover:text-rose-300"
            >
              <RotateCcw className="w-4 h-4" />
            </button>
          </div>
        </div>
      </header>

      {/* Main 3-Column Tabletop */}
      <main className="flex-1 max-w-[1600px] w-full mx-auto px-3 sm:px-4 py-4 grid grid-cols-1 lg:grid-cols-12 gap-4 items-start">
        {/* LEFT RAIL: Teams, Tracks, Roles, Round Symbols */}
        <aside className="lg:col-span-3 space-y-3 order-2 lg:order-1">
          {/* Round Symbol Counter */}
          <div className="rounded-xl border border-slate-800 card-surface p-3 space-y-2">
            <div className="flex items-center justify-between text-[11px] font-bold uppercase tracking-wider text-slate-400">
              <span>{t(UI.symbolsThisRound, lang)}</span>
              <span className="text-amber-400">
                {t(UI.triggerAt, lang)} {threshold}
              </span>
            </div>
            <div className="grid grid-cols-5 gap-1.5">
              {ALL_SYMBOLS.map((sym) => {
                const cnt = state.roundSymbolCounts[sym];
                const triggered = state.triggeredSymbolsThisRound.includes(sym);
                return (
                  <div
                    key={sym}
                    title={`${t(SYMBOL_LABELS[sym].name, lang)}: ${t(SYMBOL_LABELS[sym].desc, lang)}`}
                    className={`flex flex-col items-center rounded-lg border p-1.5 transition ${
                      triggered
                        ? 'border-amber-400 bg-amber-500/20 shadow-lamp'
                        : cnt > 0
                        ? 'border-slate-600 bg-noir-950'
                        : 'border-slate-800 bg-noir-950/60 opacity-65'
                    }`}
                  >
                    <SymbolPictogram symbol={sym} className="w-7 h-7" />
                    <span className="mt-1 font-mono text-[11px] font-bold text-slate-200">
                      {cnt}/{threshold}
                    </span>
                  </div>
                );
              })}
            </div>
          </div>

          {/* City Hall Roles */}
          <div className="rounded-xl border border-slate-800 card-surface p-3 space-y-2">
            <div className="text-[11px] font-bold uppercase tracking-wider text-slate-400">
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
                    title={t(meta.power, lang)}
                    className="relative overflow-hidden rounded-lg border border-slate-800 bg-noir-950 h-20"
                  >
                    <img
                      src={meta.art}
                      alt={meta.title.en}
                      className="w-full h-full object-cover object-top opacity-55"
                    />
                    <div className="absolute inset-0 bg-gradient-to-t from-noir-950 via-noir-950/50 to-transparent" />
                    <div className="absolute bottom-1.5 left-1.5 right-1.5">
                      <div className="text-[8.5px] font-extrabold uppercase tracking-tight text-amber-300 leading-tight">
                        {t(meta.title, lang).replace(/^(The |Le )/i, '')}
                      </div>
                      <div className="flex items-center gap-1 mt-0.5">
                        {holder ? (
                          <>
                            <span
                              className="h-2 w-2 rounded-full shrink-0"
                              style={{ backgroundColor: holder.color }}
                            />
                            <span className="text-[10px] font-semibold text-white truncate">
                              {holder.name}
                            </span>
                          </>
                        ) : (
                          <span className="text-[10px] text-slate-500">{t(UI.vacant, lang)}</span>
                        )}
                      </div>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>

          {/* Teams & Player Tracks */}
          <div className="space-y-2.5">
            {state.teams.map((tm) => {
              const members = state.players.filter((p) => p.teamId === tm.id);
              return (
                <div
                  key={tm.id}
                  className="rounded-xl border border-slate-800 card-surface p-3 space-y-2"
                >
                  <div className="flex items-center justify-between border-b border-slate-800 pb-1.5">
                    <span
                      className="font-display text-sm font-extrabold uppercase tracking-wider"
                      style={{ color: tm.accent }}
                    >
                      {t(tm.name, lang)}
                    </span>
                    <div className="flex items-center gap-2 text-[10px] font-mono text-slate-300">
                      <span title="Banks robbed">🏦 {tm.banksRobbed.length}</span>
                      <span title="Casinos controlled">♠ {tm.casinosControlled.length}</span>
                    </div>
                  </div>

                  {members.map((p) => {
                    const stock = getPlayerStock(state, p.id);
                    const isActive = interactiveId === p.id;
                    const banked = p.playedThisRound.some(
                      (pc) => pc.orientation === 'horizontal' && !pc.resolved
                    );
                    return (
                      <div
                        key={p.id}
                        className={`rounded-lg p-2 border transition ${
                          isActive
                            ? 'border-amber-400/70 bg-amber-500/10'
                            : 'border-slate-800/80 bg-noir-950/70'
                        }`}
                      >
                        <div className="flex items-center justify-between gap-1 mb-1.5">
                          <div className="flex items-center gap-1.5 min-w-0">
                            <span
                              className="h-2.5 w-2.5 rounded-full shrink-0"
                              style={{ backgroundColor: p.color }}
                            />
                            <span className="text-xs font-bold text-white truncate">{p.name}</span>
                            {p.completedObjectives && (
                              <span
                                title="Objectives complete!"
                                className="text-[10px] text-emerald-400 font-bold"
                              >
                                ✓
                              </span>
                            )}
                            {banked && (
                              <span className="text-[9px] font-mono uppercase bg-sky-500/20 text-sky-300 px-1 rounded">
                                B2
                              </span>
                            )}
                          </div>
                          <span className="inline-flex items-center gap-1 font-mono text-[11px] font-bold text-amber-300">
                            <TokenIcon type="corruption" className="w-4 h-4" /> {p.corruption}
                          </span>
                        </div>

                        {/* Compact Weapons & Drugs bars */}
                        <div className="grid grid-cols-2 gap-2 text-[10px] font-mono">
                          <div>
                            <div className="flex justify-between text-rose-300">
                              <span>{lang === 'en' ? 'WPN' : 'ARM'}</span>
                              <span>{p.weaponsTrack}/10</span>
                            </div>
                            <div className="h-1.5 rounded-full bg-noir-800 overflow-hidden mt-0.5">
                              <div
                                className="h-full bg-rose-500"
                                style={{ width: `${Math.min(100, (p.weaponsTrack / 10) * 100)}%` }}
                              />
                            </div>
                          </div>
                          <div>
                            <div className="flex justify-between text-sky-300">
                              <span>{lang === 'en' ? 'DRG' : 'DRG'}</span>
                              <span>{p.drugsTrack}/10</span>
                            </div>
                            <div className="h-1.5 rounded-full bg-noir-800 overflow-hidden mt-0.5">
                              <div
                                className="h-full bg-sky-400"
                                style={{ width: `${Math.min(100, (p.drugsTrack / 10) * 100)}%` }}
                              />
                            </div>
                          </div>
                        </div>

                        {/* Stock pips */}
                        <div className="mt-1.5 flex items-center gap-3 text-[10px] font-mono text-slate-400">
                          <span className="inline-flex items-center gap-1">
                            <ResourceDot type="drug" /> {stock.drug}
                          </span>
                          <span className="inline-flex items-center gap-1">
                            <ResourceDot type="weapon" /> {stock.weapon}
                          </span>
                          <span className="inline-flex items-center gap-1">
                            <ResourceDot type="hostage" /> {stock.hostage}
                          </span>
                        </div>
                      </div>
                    );
                  })}
                </div>
              );
            })}
          </div>
        </aside>

        {/* CENTER COLUMN: Active Prompt + Board + Player Hand */}
        <section className="lg:col-span-6 space-y-3 order-1 lg:order-2">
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
            onSubmitBid={(amt) => setState((prev) => (prev ? submitElectionBid(prev, amt) : prev))}
            onAssignRole={(pid) => setState((prev) => (prev ? assignElectionRole(prev, pid) : prev))}
            onResolvePower={(pl) => setState((prev) => (prev ? resolveElectionPower(prev, pl) : prev))}
            onDismissCurtain={() => setState((prev) => (prev ? dismissPrivacyCurtain(prev) : prev))}
            onNewGame={() => setState(null)}
            selectedBuildForBoom={selectedBuildForBoom}
            onSelectBuildForBoom={setSelectedBuildForBoom}
          />

          <GameBoard
            state={state}
            lang={lang}
            onCellClick={handleCellClick}
            onPawnClick={(pwId) => setState((prev) => (prev ? selectPawnToMove(prev, pwId) : prev))}
          />

          {/* Player Hand Drawer */}
          <div className="rounded-2xl border border-slate-800 card-surface p-3.5 space-y-2.5">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="flex items-center gap-2">
                <span
                  className="h-3 w-3 rounded-full"
                  style={{ backgroundColor: viewer.color }}
                />
                <span className="font-display text-base font-bold uppercase tracking-wider text-white">
                  {viewer.name} — {lang === 'en' ? 'Action Hand' : 'Cartes Action'} ({viewer.hand.length})
                </span>
                {canPlayCardNow && (
                  <span className="rounded-md bg-amber-500/20 border border-amber-400/50 px-2 py-0.5 text-[10px] font-bold uppercase text-amber-300">
                    {lang === 'en' ? 'Your Turn — Pick a Card' : 'Votre tour — Choisissez une carte'}
                  </span>
                )}
              </div>
              <span className="text-[11px] font-mono text-slate-400">
                {lang === 'en' ? 'Deck' : 'Pioche'}: {state.actionDeck.length}
              </span>
            </div>

            <div className="flex gap-2.5 overflow-x-auto pb-1 pt-2">
              {viewer.hand.map((card) => (
                <div key={card.id} className="shrink-0">
                  <ActionCardView
                    card={card}
                    lang={lang}
                    selected={selectedCardId === card.id}
                    canBank={state.beat === 1}
                    interactive={Boolean(canPlayCardNow)}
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
                    onPlayHorizontal={
                      canPlayCardNow && state.beat === 1
                        ? () => {
                            setSelectedCardId(null);
                            setState((prev) =>
                              prev ? playCard(prev, card.id, 'horizontal') : prev
                            );
                          }
                        : undefined
                    }
                  />
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* RIGHT RAIL: Secret Objectives & Live Operations Log */}
        <aside className="lg:col-span-3 space-y-3 order-3">
          {/* Secret Objectives */}
          <div className="rounded-xl border border-slate-800 card-surface p-3.5 space-y-3">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-1.5 text-xs font-bold uppercase tracking-wider text-amber-300">
                <Shield className="w-4 h-4" />
                {t(UI.secretObjectives, lang)}
              </div>
              <button
                type="button"
                onClick={() => setHideSecrets((h) => !h)}
                className="text-slate-400 hover:text-white"
                title="Toggle secret objectives visibility"
              >
                {hideSecrets ? <Eye className="w-4 h-4" /> : <EyeOff className="w-4 h-4" />}
              </button>
            </div>

            {hideSecrets ? (
              <div className="rounded-lg bg-noir-950 border border-slate-800 p-4 text-center text-xs text-slate-500">
                {lang === 'en' ? 'Objectives hidden' : 'Objectifs masqués'}
              </div>
            ) : (
              <div className="space-y-2.5">
                {viewer.objectives.map((oid) => {
                  const def = OBJECTIVES[oid];
                  const prog = getObjectiveProgress(state, viewer.id, oid);
                  const pct = Math.min(100, Math.round((prog.current / prog.target) * 100));
                  return (
                    <div
                      key={oid}
                      className={`rounded-xl border p-2.5 ${
                        prog.completed
                          ? 'border-emerald-400/60 bg-emerald-500/10'
                          : 'border-slate-800 bg-noir-950/80'
                      }`}
                    >
                      <div className="flex items-center justify-between gap-2">
                        <span className="text-[10px] font-bold uppercase tracking-wider text-amber-400">
                          Pile {def.pile}
                        </span>
                        <span
                          className={`font-mono text-xs font-bold ${
                            prog.completed ? 'text-emerald-300' : 'text-slate-300'
                          }`}
                        >
                          {prog.current}/{prog.target} {prog.completed ? '✓' : ''}
                        </span>
                      </div>
                      <div className="font-display text-base font-bold uppercase text-white mt-0.5">
                        {t(def.title, lang)}
                      </div>
                      <p className="text-[11px] text-slate-400 leading-snug">
                        {t(def.description, lang)}
                      </p>
                      <div className="h-1.5 rounded-full bg-noir-800 overflow-hidden mt-2">
                        <div
                          className={`h-full transition-all ${
                            prog.completed ? 'bg-emerald-400' : 'bg-amber-400'
                          }`}
                          style={{ width: `${pct}%` }}
                        />
                      </div>
                    </div>
                  );
                })}

                {/* Teammate Objectives (Unlocked when Viewer completes both) */}
                {teammate && (
                  <div className="border-t border-slate-800 pt-2.5">
                    {viewer.completedObjectives ? (
                      <div className="space-y-1.5">
                        <div className="text-[11px] font-bold uppercase text-emerald-300">
                          {t(UI.teammateObjectives, lang)} — {teammate.name}
                        </div>
                        {teammate.objectives.map((oid) => {
                          const prog = getObjectiveProgress(state, teammate.id, oid);
                          return (
                            <div
                              key={oid}
                              className="flex items-center justify-between text-xs bg-noir-950 rounded-lg px-2.5 py-1.5 border border-slate-800"
                            >
                              <span className="text-slate-200">{t(OBJECTIVES[oid].title, lang)}</span>
                              <span className="font-mono text-amber-300">
                                {prog.current}/{prog.target}
                              </span>
                            </div>
                          );
                        })}
                      </div>
                    ) : (
                      <p className="text-[11px] text-slate-500 italic">
                        {t(UI.teammateLocked, lang)}
                      </p>
                    )}
                  </div>
                )}
              </div>
            )}
          </div>

          {/* Live Operations Log */}
          <div className="rounded-xl border border-slate-800 card-surface p-3.5 space-y-2">
            <div className="text-xs font-bold uppercase tracking-wider text-slate-400">
              {t(UI.gameLog, lang)}
            </div>
            <div className="space-y-1.5 max-h-72 overflow-y-auto pr-1">
              {state.log.map((entry) => {
                const toneCls =
                  entry.tone === 'victory'
                    ? 'border-amber-400 bg-amber-500/15 text-amber-200'
                    : entry.tone === 'heist'
                    ? 'border-emerald-500/40 bg-emerald-500/10 text-emerald-200'
                    : entry.tone === 'symbol' || entry.tone === 'election'
                    ? 'border-rose-500/40 bg-rose-500/10 text-rose-200'
                    : entry.tone === 'event'
                    ? 'border-sky-500/40 bg-sky-500/10 text-sky-200'
                    : 'border-slate-800/90 bg-noir-950/70 text-slate-300';
                return (
                  <div
                    key={entry.id}
                    className={`rounded-lg border px-2.5 py-1.5 text-[11px] leading-snug ${toneCls}`}
                  >
                    <span className="font-mono text-[9px] text-slate-500 mr-1.5">
                      R{entry.round}·B{entry.beat}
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
