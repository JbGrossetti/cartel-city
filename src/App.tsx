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

    const delay = fastAI ? 200 : 650;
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
    <div className="min-h-screen riso-paper text-ink-900 flex flex-col">
      {/* Top Risograph Header Bar */}
      <header className="sticky top-0 z-30 border-b-2 border-ink-900 bg-paper-50/95 backdrop-blur-md">
        <div className="max-w-[1600px] mx-auto px-4 py-2 flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-3">
            <img
              src="/art/logo_2a_riso.png"
              alt="CARTEL CITY"
              className="h-9 w-auto"
            />
            <div className="flex items-center gap-1.5 rounded-lg bg-riso-mustard border-2 border-ink-900 shadow-riso-sm px-3 py-1 text-xs font-mono font-bold text-ink-900">
              <span>
                {t(UI.round, lang)} {state.round}
              </span>
              <span>·</span>
              <span>
                {t(UI.beat, lang)} {state.beat}/2
              </span>
            </div>
            <div className="hidden xl:flex items-center gap-1.5 text-[11px] font-bold text-riso-coral bg-paper-100 border-2 border-ink-900 rounded-lg px-2.5 py-1">
              <VolumeX className="w-3.5 h-3.5" />
              {t(UI.silentWarning, lang)}
            </div>
          </div>

          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={() => setFastAI((f) => !f)}
              className={`inline-flex items-center gap-1 rounded-lg border-2 border-ink-900 px-2.5 py-1.5 text-xs font-bold transition shadow-riso-sm ${
                fastAI ? 'bg-riso-mustard text-ink-900' : 'bg-paper-50 text-ink-700 hover:bg-paper-100'
              }`}
            >
              <FastForward className="w-3.5 h-3.5" />
              AI {fastAI ? '2×' : '1×'}
            </button>
            <button
              type="button"
              onClick={() => setRulesOpen(true)}
              className="inline-flex items-center gap-1.5 rounded-lg border-2 border-ink-900 bg-paper-50 shadow-riso-sm px-3 py-1.5 text-xs font-bold text-ink-900 hover:bg-riso-mustard"
            >
              <BookOpen className="w-3.5 h-3.5" />
              <span className="hidden sm:inline">{t(UI.rulesBtn, lang)}</span>
            </button>
            <button
              type="button"
              onClick={() => setLang((l) => (l === 'en' ? 'fr' : 'en'))}
              className="inline-flex items-center gap-1 rounded-lg border-2 border-ink-900 bg-riso-cobalt shadow-riso-sm px-2.5 py-1.5 text-xs font-bold text-paper-50 hover:bg-ink-900"
            >
              <Globe className="w-3.5 h-3.5" />
              {lang.toUpperCase()}
            </button>
            <button
              type="button"
              onClick={() => setState(null)}
              title={t(UI.playAgain, lang)}
              className="rounded-lg border-2 border-ink-900 bg-paper-50 shadow-riso-sm p-1.5 text-ink-900 hover:bg-riso-coral hover:text-paper-50"
            >
              <RotateCcw className="w-4 h-4" />
            </button>
          </div>
        </div>
      </header>

      {/* Main 3-Column Risograph Tabletop */}
      <main className="flex-1 max-w-[1600px] w-full mx-auto px-3 sm:px-4 py-4 grid grid-cols-1 lg:grid-cols-12 gap-4 items-start">
        {/* LEFT RAIL */}
        <aside className="lg:col-span-3 space-y-3 order-2 lg:order-1">
          {/* Round Symbol Counter */}
          <div className="rounded-xl riso-card p-3 space-y-2">
            <div className="flex items-center justify-between text-[11px] font-bold uppercase tracking-wider text-ink-700">
              <span>{t(UI.symbolsThisRound, lang)}</span>
              <span className="bg-riso-coral text-paper-50 px-1.5 py-0.5 rounded border border-ink-900 text-[10px]">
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
                    className={`flex flex-col items-center rounded-lg border-2 border-ink-900 p-1.5 transition ${
                      triggered
                        ? 'bg-riso-mustard shadow-riso-sm'
                        : cnt > 0
                        ? 'bg-paper-50'
                        : 'bg-paper-100 opacity-75'
                    }`}
                  >
                    <SymbolPictogram symbol={sym} className="w-7 h-7" />
                    <span className="mt-1 font-mono text-[10px] font-extrabold text-ink-900">
                      {cnt}/{threshold}
                    </span>
                  </div>
                );
              })}
            </div>
          </div>

          {/* City Hall Roles */}
          <div className="rounded-xl riso-card p-3 space-y-2">
            <div className="text-[11px] font-bold uppercase tracking-wider text-ink-700">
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
                    className="relative overflow-hidden rounded-lg border-2 border-ink-900 bg-paper-100 h-24"
                  >
                    <img
                      src={meta.art}
                      alt={meta.title.en}
                      className="w-full h-full object-cover object-bottom"
                    />
                    <div className="absolute bottom-0 inset-x-0 bg-paper-50/95 border-t-2 border-ink-900 px-1 py-0.5">
                      <div className="font-display text-[8px] uppercase text-ink-900 leading-tight truncate">
                        {t(meta.title, lang).replace(/^(The |Le )/i, '')}
                      </div>
                      <div className="flex items-center gap-1">
                        {holder ? (
                          <>
                            <span
                              className="h-2 w-2 rounded-full border border-ink-900 shrink-0"
                              style={{ backgroundColor: holder.color }}
                            />
                            <span className="text-[9px] font-bold text-ink-900 truncate">
                              {holder.name}
                            </span>
                          </>
                        ) : (
                          <span className="text-[9px] font-semibold text-ink-500">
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

          {/* Syndicates & Score Tracks */}
          <div className="space-y-2.5">
            {state.teams.map((tm) => {
              const members = state.players.filter((p) => p.teamId === tm.id);
              return (
                <div key={tm.id} className="rounded-xl riso-card p-3 space-y-2">
                  <div className="flex items-center justify-between border-b-2 border-ink-900 pb-1.5">
                    <span
                      className="font-display text-xs uppercase tracking-wider px-2 py-0.5 rounded border border-ink-900 text-paper-50"
                      style={{ backgroundColor: tm.accent }}
                    >
                      {t(tm.name, lang)}
                    </span>
                    <div className="flex items-center gap-2 text-[11px] font-mono font-bold text-ink-900">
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
                        className={`rounded-lg p-2 border-2 transition ${
                          isActive
                            ? 'border-ink-900 bg-riso-mustard/40 shadow-riso-sm'
                            : 'border-ink-900/25 bg-paper-100'
                        }`}
                      >
                        <div className="flex items-center justify-between gap-1 mb-1.5">
                          <div className="flex items-center gap-1.5 min-w-0">
                            <span
                              className="h-3 w-3 rounded-full border border-ink-900 shrink-0"
                              style={{ backgroundColor: p.color }}
                            />
                            <span className="text-xs font-extrabold text-ink-900 truncate">{p.name}</span>
                            {p.completedObjectives && (
                              <span className="text-[11px] text-riso-teal font-black">✓</span>
                            )}
                            {banked && (
                              <span className="text-[9px] font-mono font-bold uppercase bg-riso-cobalt text-paper-50 px-1 rounded">
                                B2
                              </span>
                            )}
                          </div>
                          <span className="inline-flex items-center gap-1 font-mono text-xs font-extrabold text-ink-900">
                            <TokenIcon type="corruption" className="w-4 h-4" /> {p.corruption}
                          </span>
                        </div>

                        <div className="grid grid-cols-2 gap-2 text-[10px] font-mono font-bold">
                          <div>
                            <div className="flex justify-between text-riso-coral">
                              <span>{lang === 'en' ? 'WPN' : 'ARM'}</span>
                              <span>{p.weaponsTrack}/10</span>
                            </div>
                            <div className="h-2 rounded-full bg-paper-50 border border-ink-900 overflow-hidden mt-0.5">
                              <div
                                className="h-full bg-riso-coral"
                                style={{ width: `${Math.min(100, (p.weaponsTrack / 10) * 100)}%` }}
                              />
                            </div>
                          </div>
                          <div>
                            <div className="flex justify-between text-riso-cobalt">
                              <span>DRG</span>
                              <span>{p.drugsTrack}/10</span>
                            </div>
                            <div className="h-2 rounded-full bg-paper-50 border border-ink-900 overflow-hidden mt-0.5">
                              <div
                                className="h-full bg-riso-cobalt"
                                style={{ width: `${Math.min(100, (p.drugsTrack / 10) * 100)}%` }}
                              />
                            </div>
                          </div>
                        </div>

                        <div className="mt-1.5 flex items-center gap-3 text-[10px] font-mono font-bold text-ink-700">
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

        {/* CENTER COLUMN */}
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

          {/* Player Hand Tray */}
          <div className="rounded-2xl riso-card p-3.5 space-y-2.5">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="flex items-center gap-2">
                <span
                  className="h-3.5 w-3.5 rounded-full border-2 border-ink-900"
                  style={{ backgroundColor: viewer.color }}
                />
                <span className="font-display text-sm uppercase tracking-wide text-ink-900">
                  {viewer.name} — {lang === 'en' ? 'Action Hand' : 'Cartes Action'} ({viewer.hand.length})
                </span>
                {canPlayCardNow && (
                  <span className="rounded-md bg-riso-coral border border-ink-900 px-2 py-0.5 text-[10px] font-extrabold uppercase text-paper-50">
                    {lang === 'en' ? 'Your Turn — Pick a Card' : 'Votre tour'}
                  </span>
                )}
              </div>
              <span className="text-[11px] font-mono font-bold text-ink-500">
                {lang === 'en' ? 'Deck' : 'Pioche'}: {state.actionDeck.length}
              </span>
            </div>

            <div className="flex gap-3 overflow-x-auto pb-2 pt-2">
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

        {/* RIGHT RAIL */}
        <aside className="lg:col-span-3 space-y-3 order-3">
          {/* Secret Mission Dossier */}
          <div className="rounded-xl riso-card p-3.5 space-y-3">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-1.5 font-display text-xs uppercase text-riso-coral">
                <Shield className="w-4 h-4" />
                {t(UI.secretObjectives, lang)}
              </div>
              <button
                type="button"
                onClick={() => setHideSecrets((h) => !h)}
                className="text-ink-700 hover:text-riso-coral"
              >
                {hideSecrets ? <Eye className="w-4 h-4" /> : <EyeOff className="w-4 h-4" />}
              </button>
            </div>

            {hideSecrets ? (
              <div className="rounded-lg bg-paper-100 border-2 border-dashed border-ink-900 p-4 text-center text-xs font-bold text-ink-500">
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
                      className={`rounded-xl border-2 border-ink-900 p-2.5 ${
                        prog.completed ? 'bg-riso-teal/20 shadow-riso-sm' : 'bg-paper-100'
                      }`}
                    >
                      <div className="flex items-center justify-between gap-2">
                        <span
                          className={`text-[9px] font-extrabold uppercase px-1.5 py-0.5 rounded border border-ink-900 ${
                            def.pile === 'A' ? 'bg-riso-cobalt text-paper-50' : 'bg-riso-coral text-paper-50'
                          }`}
                        >
                          Pile {def.pile}
                        </span>
                        <span className="font-mono text-xs font-extrabold text-ink-900">
                          {prog.current}/{prog.target} {prog.completed ? '✓' : ''}
                        </span>
                      </div>
                      <div className="font-display text-sm uppercase text-ink-900 mt-1">
                        {t(def.title, lang)}
                      </div>
                      <p className="text-[11px] font-medium text-ink-700 leading-snug">
                        {t(def.description, lang)}
                      </p>
                      <div className="h-2 rounded-full bg-paper-50 border border-ink-900 overflow-hidden mt-2">
                        <div
                          className={`h-full transition-all ${
                            prog.completed ? 'bg-riso-teal' : 'bg-riso-coral'
                          }`}
                          style={{ width: `${pct}%` }}
                        />
                      </div>
                    </div>
                  );
                })}

                {teammate && (
                  <div className="riso-perforated pt-2.5">
                    {viewer.completedObjectives ? (
                      <div className="space-y-1.5">
                        <div className="text-[11px] font-extrabold uppercase text-riso-teal">
                          {t(UI.teammateObjectives, lang)} — {teammate.name}
                        </div>
                        {teammate.objectives.map((oid) => {
                          const prog = getObjectiveProgress(state, teammate.id, oid);
                          return (
                            <div
                              key={oid}
                              className="flex items-center justify-between text-xs bg-paper-100 rounded-lg px-2.5 py-1.5 border border-ink-900"
                            >
                              <span className="font-bold text-ink-900">{t(OBJECTIVES[oid].title, lang)}</span>
                              <span className="font-mono font-bold text-riso-coral">
                                {prog.current}/{prog.target}
                              </span>
                            </div>
                          );
                        })}
                      </div>
                    ) : (
                      <p className="text-[11px] font-medium text-ink-500 italic">
                        {t(UI.teammateLocked, lang)}
                      </p>
                    )}
                  </div>
                )}
              </div>
            )}
          </div>

          {/* Operations Log */}
          <div className="rounded-xl riso-card p-3.5 space-y-2">
            <div className="font-display text-xs uppercase tracking-wider text-ink-700">
              {t(UI.gameLog, lang)}
            </div>
            <div className="space-y-1.5 max-h-72 overflow-y-auto pr-1">
              {state.log.map((entry) => {
                const toneCls =
                  entry.tone === 'victory'
                    ? 'bg-riso-mustard border-ink-900 text-ink-900 font-bold'
                    : entry.tone === 'heist'
                    ? 'bg-riso-teal/20 border-ink-900 text-ink-900'
                    : entry.tone === 'symbol' || entry.tone === 'election'
                    ? 'bg-riso-coral/15 border-riso-coral text-ink-900'
                    : entry.tone === 'event'
                    ? 'bg-riso-cobalt/15 border-riso-cobalt text-ink-900'
                    : 'bg-paper-100 border-ink-900/25 text-ink-700';
                return (
                  <div
                    key={entry.id}
                    className={`rounded-lg border px-2.5 py-1.5 text-[11px] leading-snug ${toneCls}`}
                  >
                    <span className="font-mono text-[9px] font-bold text-ink-500 mr-1.5">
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
