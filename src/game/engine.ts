import {
  BOARD_COLS,
  BOARD_ROWS,
  createActionDeck,
  createBankDecks,
  createCasinoDecks,
  createInitialBoard,
  createInitialEventDeck,
  ELECTION_UNLOCK_THRESHOLD,
  EVENT_CARDS,
  MAX_HAND_SIZE,
  OBJECTIVES,
  OBJECTIVES_A_IDS,
  OBJECTIVES_B_IDS,
  PLAYER_PALETTE,
  ROLE_META,
  ROLE_ORDER,
  TEAM_META,
  WAREHOUSE_CAPACITY,
} from './data';
import {
  ActionCard,
  ActionType,
  BoardCell,
  Building,
  BuildingType,
  EventCardId,
  EventSymbol,
  GameConfig,
  GameState,
  LocalizedText,
  LogEntry,
  ObjectiveId,
  Pawn,
  Player,
  ResourceType,
  RoleType,
  TeamId,
  VenueCard,
} from './types';

let logSeq = 1;
let entitySeq = 1;

export function shuffle<T>(arr: T[], rng: () => number = Math.random): T[] {
  const copy = [...arr];
  for (let i = copy.length - 1; i > 0; i--) {
    const j = Math.floor(rng() * (i + 1));
    [copy[i], copy[j]] = [copy[j], copy[i]];
  }
  return copy;
}

export function getSymbolThreshold(playerCount: number): number {
  if (playerCount <= 4) return 3;
  return 4;
}

export function getActiveTurnPlayerId(state: GameState): number {
  return (state.firstPlayerIndex + state.currentTurnOffset) % state.players.length;
}

export function getInteractivePlayerId(state: GameState): number {
  const p = state.pending;
  switch (state.phase) {
    case 'setup_pawns':
    case 'beat_play':
      return getActiveTurnPlayerId(state);
    case 'choose_order':
    case 'choose_action':
    case 'action_venue':
      return p.actorId;
    case 'action_move':
    case 'action_venue_relocate':
    case 'symbol_vehicle':
      return p.movingPlayerQueue?.[0] ?? p.actorId;
    case 'action_build':
      return p.buildQueue?.[0]?.playerId ?? p.actorId;
    case 'action_sell':
      return p.sellQueue?.[0] ?? p.actorId;
    case 'symbol_dynamite':
    case 'symbol_war':
    case 'symbol_reroll':
      return p.symbolQueue?.[0]?.playerId ?? p.actorId;
    case 'election_unlock':
    case 'election_bid':
      return p.electionBidderQueue?.[0] ?? 0;
    case 'election_assign': {
      const team = p.electionWinnerTeam ?? 0;
      const member = state.players.find((pl) => pl.teamId === team && !pl.isAI) ??
        state.players.find((pl) => pl.teamId === team);
      return member?.id ?? 0;
    }
    case 'election_power':
      return p.electionRoleRecipient ?? 0;
    case 'event_resolve':
      return p.eventPlayerQueue?.[0] ?? 0;
    default:
      return 0;
  }
}

export function getPlayerWarehouses(state: GameState, playerId: number): BoardCell[] {
  return state.board.filter(
    (c) => c.building?.ownerId === playerId && c.building.type === 'warehouse'
  );
}

export function getPlayerStock(
  state: GameState,
  playerId: number
): Record<ResourceType, number> {
  const counts: Record<ResourceType, number> = { drug: 0, weapon: 0, hostage: 0 };
  for (const cell of state.board) {
    if (cell.building?.ownerId === playerId && cell.building.type === 'warehouse') {
      for (const tok of cell.building.tokens) {
        counts[tok]++;
      }
    }
  }
  return counts;
}

export function getPlayerFreeWarehouseSlots(state: GameState, playerId: number): number {
  let free = 0;
  for (const cell of state.board) {
    if (cell.building?.ownerId === playerId && cell.building.type === 'warehouse') {
      free += Math.max(0, WAREHOUSE_CAPACITY - cell.building.tokens.length);
    }
  }
  return free;
}

export function getObjectiveProgress(
  state: GameState,
  playerId: number,
  objectiveId: ObjectiveId
): { current: number; target: number; completed: boolean; removed: boolean } {
  const player = state.players[playerId];
  const team = state.teams.find((tm) => tm.id === player.teamId)!;
  const stock = getPlayerStock(state, playerId);
  const def = OBJECTIVES[objectiveId];

  // Once an objective is completed, it is permanently DONE and removed — never reverts!
  const slotIdx =
    player.objectives[0] === objectiveId ? 0 : player.objectives[1] === objectiveId ? 1 : -1;
  if (slotIdx !== -1 && player.completedObjectiveSlots?.[slotIdx]) {
    return { current: def.target, target: def.target, completed: true, removed: true };
  }

  let current = 0;
  switch (objectiveId) {
    case 'hostages_7':
      current = stock.hostage;
      break;
    case 'drugs_stock_6':
      current = stock.drug;
      break;
    case 'weapons_stock_6':
      current = stock.weapon;
      break;
    case 'corruption_10':
      current = player.corruption;
      break;
    case 'drugs_track_10':
      current = player.drugsTrack;
      break;
    case 'weapons_track_10':
      current = player.weaponsTrack;
      break;
    case 'balanced_stock_2each':
      current = Math.min(2, stock.drug) + Math.min(2, stock.weapon) + Math.min(1, stock.hostage);
      break;
    case 'role_mayor':
      current = state.roles.mayor === playerId ? 1 : 0;
      break;
    case 'role_commissioner':
      current = state.roles.commissioner === playerId ? 1 : 0;
      break;
    case 'role_godfather':
      current = state.roles.godfather === playerId ? 1 : 0;
      break;
    case 'casinos_3':
      current = team.casinosControlled.length;
      break;
    case 'big_jack_3star':
      current = team.casinosControlled.some((c) => c.tier === 3) ? 1 : 0;
      break;
    case 'big_bank_3star':
      current = team.banksRobbed.some((b) => b.tier === 3) ? 1 : 0;
      break;
    case 'banks_3':
      current = team.banksRobbed.length;
      break;
  }
  return { current, target: def.target, completed: current >= def.target, removed: false };
}

function addLog(
  state: GameState,
  text: LocalizedText,
  tone: LogEntry['tone'] = 'info'
): GameState {
  const entry: LogEntry = {
    id: `log-${logSeq++}`,
    round: state.round,
    beat: state.beat,
    text,
    tone,
  };
  return { ...state, log: [entry, ...state.log].slice(0, 80) };
}

function addTokenToPlayerWarehouse(
  state: GameState,
  playerId: number,
  token: ResourceType
): { state: GameState; added: boolean } {
  const supplyKey = token === 'drug' ? 'drugs' : token === 'weapon' ? 'weapons' : 'hostages';
  if (state.supply[supplyKey] <= 0) return { state, added: false };

  const whIdx = state.board.findIndex(
    (c) =>
      c.building?.ownerId === playerId &&
      c.building.type === 'warehouse' &&
      c.building.tokens.length < WAREHOUSE_CAPACITY
  );
  if (whIdx === -1) return { state, added: false };

  const board = state.board.map((c, idx) =>
    idx === whIdx && c.building
      ? { ...c, building: { ...c.building, tokens: [...c.building.tokens, token] } }
      : c
  );
  return {
    state: {
      ...state,
      board,
      supply: { ...state.supply, [supplyKey]: state.supply[supplyKey] - 1 },
    },
    added: true,
  };
}

function removeTokenFromPlayerWarehouse(
  state: GameState,
  playerId: number,
  token: ResourceType
): { state: GameState; removed: boolean } {
  const whIdx = state.board.findIndex(
    (c) =>
      c.building?.ownerId === playerId &&
      c.building.type === 'warehouse' &&
      c.building.tokens.includes(token)
  );
  if (whIdx === -1) return { state, removed: false };

  const supplyKey = token === 'drug' ? 'drugs' : token === 'weapon' ? 'weapons' : 'hostages';
  const board = state.board.map((c, idx) => {
    if (idx !== whIdx || !c.building) return c;
    const tokIdx = c.building.tokens.indexOf(token);
    const nextTokens = [...c.building.tokens];
    nextTokens.splice(tokIdx, 1);
    return { ...c, building: { ...c.building, tokens: nextTokens } };
  });
  return {
    state: {
      ...state,
      board,
      supply: { ...state.supply, [supplyKey]: state.supply[supplyKey] + 1 },
    },
    removed: true,
  };
}

function drawActionCards(
  state: GameState,
  count: number
): { state: GameState; drawn: ActionCard[] } {
  let deck = [...state.actionDeck];
  let discard = [...state.actionDiscard];
  const drawn: ActionCard[] = [];

  for (let i = 0; i < count; i++) {
    if (deck.length === 0) {
      if (discard.length === 0) break;
      deck = shuffle(discard);
      discard = [];
    }
    const top = deck.shift();
    if (top) drawn.push(top);
  }
  return { state: { ...state, actionDeck: deck, actionDiscard: discard }, drawn };
}

function grantCorruption(state: GameState, playerId: number, amount: number): GameState {
  const actual = Math.min(amount, state.supply.corruption);
  if (actual <= 0) return state;
  return {
    ...state,
    supply: { ...state.supply, corruption: state.supply.corruption - actual },
    players: state.players.map((p) =>
      p.id === playerId ? { ...p, corruption: p.corruption + actual } : p
    ),
  };
}

function removeCorruption(state: GameState, playerId: number, amount: number): GameState {
  const player = state.players[playerId];
  const actual = Math.min(amount, player.corruption);
  if (actual <= 0) return state;
  return {
    ...state,
    supply: { ...state.supply, corruption: state.supply.corruption + actual },
    players: state.players.map((p) =>
      p.id === playerId ? { ...p, corruption: p.corruption - actual } : p
    ),
  };
}

export function evaluateObjectivesAndVictory(state: GameState): GameState {
  if (state.phase === 'game_over') return state;

  const newlyDoneLogs: LocalizedText[] = [];
  const updatedPlayers = state.players.map((p) => {
    const prevSlots: [boolean, boolean] = p.completedObjectiveSlots ?? [false, false];
    const done0 = prevSlots[0] || getObjectiveProgress(state, p.id, p.objectives[0]).completed;
    const done1 = prevSlots[1] || getObjectiveProgress(state, p.id, p.objectives[1]).completed;

    if (!prevSlots[0] && done0) {
      const def = OBJECTIVES[p.objectives[0]];
      newlyDoneLogs.push({
        en: `${p.name} completed & removed Pile A objective (${def.title.en}) — DONE!`,
        fr: `${p.name} a validé et retiré son objectif Pile A (${def.title.fr}) — TERMINÉ !`,
      });
    }
    if (!prevSlots[1] && done1) {
      const def = OBJECTIVES[p.objectives[1]];
      newlyDoneLogs.push({
        en: `${p.name} completed & removed Pile B objective (${def.title.en}) — DONE!`,
        fr: `${p.name} a validé et retiré son objectif Pile B (${def.title.fr}) — TERMINÉ !`,
      });
    }

    return {
      ...p,
      completedObjectiveSlots: [done0, done1] as [boolean, boolean],
      completedObjectives: done0 && done1,
    };
  });

  let nextState: GameState = { ...state, players: updatedPlayers };
  for (const logText of newlyDoneLogs) {
    nextState = addLog(nextState, logText, 'victory');
  }

  for (const team of nextState.teams) {
    const members = nextState.players.filter((p) => p.teamId === team.id);
    if (members.length > 0 && members.every((m) => m.completedObjectives)) {
      return addLog(
        {
          ...nextState,
          phase: 'game_over',
          winnerTeamId: team.id,
          needsPrivacyCurtainForPlayerId: null,
        },
        {
          en: `${team.name.en} completed & removed every team objective and conquered Cartel City!`,
          fr: `${team.name.fr} a validé et retiré tous ses objectifs et conquis Cartel City !`,
        },
        'victory'
      );
    }
  }
  return nextState;
}

function maybeSetPrivacyCurtain(prevState: GameState, nextState: GameState): GameState {
  if (nextState.phase === 'game_over') {
    return { ...nextState, needsPrivacyCurtainForPlayerId: null };
  }
  const humanPlayers = nextState.players.filter((p) => !p.isAI);
  if (humanPlayers.length <= 1) {
    return { ...nextState, needsPrivacyCurtainForPlayerId: null };
  }
  const prevInteractive = getInteractivePlayerId(prevState);
  const nextInteractive = getInteractivePlayerId(nextState);
  const nextPlayer = nextState.players[nextInteractive];
  if (nextPlayer && !nextPlayer.isAI && nextInteractive !== prevInteractive) {
    return { ...nextState, needsPrivacyCurtainForPlayerId: nextInteractive };
  }
  return nextState;
}

export function dismissPrivacyCurtain(state: GameState): GameState {
  return { ...state, needsPrivacyCurtainForPlayerId: null };
}

export function createInitialGameState(
  config: GameConfig,
  rng: () => number = Math.random
): GameState {
  const count = config.playerCount;
  const teamAssignments: TeamId[] =
    count === 4
      ? [0, 1, 0, 1]
      : count === 5
      ? [0, 1, 0, 1, 0]
      : [0, 1, 2, 0, 1, 2];

  const teamIds: TeamId[] = count === 6 ? [0, 1, 2] : [0, 1];
  const teams = teamIds.map((id) => ({
    id,
    name: TEAM_META[id].name,
    accent: TEAM_META[id].accent,
    banksRobbed: [] as VenueCard[],
    casinosControlled: [] as VenueCard[],
  }));

  const rawBanks = createBankDecks();
  const rawCasinos = createCasinoDecks();
  const bankDecks: Record<1 | 2 | 3, VenueCard[]> = {
    1: shuffle(rawBanks[1], rng),
    2: shuffle(rawBanks[2], rng),
    3: shuffle(rawBanks[3], rng),
  };
  const casinoDecks: Record<1 | 2 | 3, VenueCard[]> = {
    1: shuffle(rawCasinos[1], rng),
    2: shuffle(rawCasinos[2], rng),
    3: shuffle(rawCasinos[3], rng),
  };

  // Mixed-tier setup: 2× Tier 1 (1★), 1× Tier 2 (2★), and 1× Tier 3 (3★ Big Bank / Big Jack) on the board from Turn 1!
  const startingBanks = [
    bankDecks[1].shift()!,
    bankDecks[1].shift()!,
    bankDecks[2].shift()!,
    bankDecks[3].shift()!,
  ];
  const startingCasinos = [
    casinoDecks[1].shift()!,
    casinoDecks[1].shift()!,
    casinoDecks[2].shift()!,
    casinoDecks[3].shift()!,
  ];
  const { board } = createInitialBoard(startingBanks, startingCasinos);

  let actionDeck = shuffle(createActionDeck(), rng);
  const objA = shuffle(OBJECTIVES_A_IDS, rng);
  const objB = shuffle(OBJECTIVES_B_IDS, rng);

  // Starting warehouses placed on distinct outer empty dry-land plots (10x7 grid)
  const starterPlotIds = ['0-1', '0-8', '6-1', '4-8', '3-0', '2-9'];

  const players: Player[] = [];
  for (let i = 0; i < count; i++) {
    const seat = config.seats[i] ?? { name: `Boss ${i + 1}`, isAI: i > 0 };
    const hand = actionDeck.splice(0, MAX_HAND_SIZE);
    const assignedA = objA.shift()!;
    const assignedB = objB.shift()!;
    const pal = PLAYER_PALETTE[i % PLAYER_PALETTE.length];

    const is5pUnderdog = count === 5 && teamAssignments[i] === 1;
    players.push({
      id: i,
      name: seat.name.trim() || `Boss ${i + 1}`,
      teamId: teamAssignments[i],
      color: pal.color,
      colorName: pal.name,
      isAI: seat.isAI,
      weaponsTrack: 1,
      drugsTrack: 1,
      corruption: is5pUnderdog ? 2 : 1,
      hand,
      playedThisRound: [],
      objectives: [assignedA, assignedB],
      completedObjectiveSlots: [false, false],
      completedObjectives: false,
      maxPawns: is5pUnderdog ? 3 : 2,
    });

    const cellIdx = board.findIndex((c) => c.id === starterPlotIds[i]);
    if (cellIdx !== -1) {
      board[cellIdx] = {
        ...board[cellIdx],
        building: {
          id: `bld-start-${i}`,
          ownerId: i,
          type: 'warehouse',
          tokens: [],
        },
      };
    }
  }

  const state: GameState = {
    round: 1,
    beat: 1,
    firstPlayerIndex: 0,
    currentTurnOffset: 0,
    phase: 'setup_pawns',
    players,
    teams,
    board,
    pawns: [],
    roles: { mayor: null, commissioner: null, godfather: null },
    actionDeck,
    actionDiscard: [],
    bankDecks,
    casinoDecks,
    eventDeck: shuffle(createInitialEventDeck(), rng),
    eventDiscard: [],
    unusedObjectivesA: objA,
    unusedObjectivesB: objB,
    roundSymbolCounts: { dynamite: 0, vehicle: 0, war: 0, elections: 0, reroll: 0 },
    triggeredSymbolsThisRound: [],
    playedCardsThisRound: [],
    supply: {
      corruption: 45 - count,
      drugs: 20,
      weapons: 20,
      hostages: 20,
    },
    pending: { actorId: 0, remainingCards: [] },
    winnerTeamId: null,
    log: [],
    needsPrivacyCurtainForPlayerId: null,
  };

  return addLog(
    state,
    {
      en: `Operation started with ${count} bosses. Place 2 starting Gangster pawns each.`,
      fr: `Opération lancée à ${count} joueurs. Placez 2 pions malfrats chacun sur le plateau.`,
    },
    'info'
  );
}

/**
 * Setup phase: active player places 1 starting pawn on any tile.
 */
export function placeSetupPawn(state: GameState, cellId: string): GameState {
  if (state.phase !== 'setup_pawns') return state;
  const targetCell = state.board.find((c) => c.id === cellId);
  if (!targetCell || targetCell.kind === 'water') return state;
  const playerId = getActiveTurnPlayerId(state);
  const player = state.players[playerId];
  const pawn: Pawn = {
    id: `pawn-${entitySeq++}`,
    ownerId: playerId,
    cellId,
  };
  let next: GameState = {
    ...state,
    pawns: [...state.pawns, pawn],
  };
  next = addLog(next, {
    en: `${player.name} deployed a gangster at (${cellId}).`,
    fr: `${player.name} déploie un malfrat en (${cellId}).`,
  });

  const totalNeeded = next.players.reduce((s, p) => s + p.maxPawns, 0);
  if (next.pawns.length >= totalNeeded) {
    next = {
      ...next,
      phase: 'beat_play',
      beat: 1,
      currentTurnOffset: 0,
      pending: { actorId: next.firstPlayerIndex, remainingCards: [] },
    };
    next = addLog(
      next,
      {
        en: `All gangsters deployed! Round 1 begins (1 card per turn, 2 table passes before Events).`,
        fr: `Tous les malfrats sont en place ! Manche 1 — 1 carte par tour, 2 tours de table avant l'Événement.`,
      },
      'action'
    );
  } else {
    let offset = (next.currentTurnOffset + 1) % next.players.length;
    for (let k = 0; k < next.players.length; k++) {
      const pid = (next.firstPlayerIndex + offset) % next.players.length;
      const owned = next.pawns.filter((pw) => pw.ownerId === pid).length;
      if (owned < next.players[pid].maxPawns) break;
      offset = (offset + 1) % next.players.length;
    }
    next = {
      ...next,
      currentTurnOffset: offset,
    };
  }
  return maybeSetPrivacyCurtain(state, next);
}

/**
 * Player Turn (1 card per turn, 2 clockwise table passes per round before End-of-Round Events):
 * Active player plays 1 card face-up, checks symbol triggers, resolves 1 of its 2 actions, then passes clockwise.
 */
export function playCard(
  state: GameState,
  cardId: string,
  _orientation: 'vertical' | 'horizontal' = 'vertical'
): GameState {
  if (state.phase !== 'beat_play') return state;
  const playerId = getActiveTurnPlayerId(state);
  const player = state.players[playerId];
  const card = player.hand.find((c) => c.id === cardId);
  if (!card) return state;

  const updatedHand = player.hand.filter((c) => c.id !== cardId);
  const playedEntry = {
    card,
    orientation: 'vertical' as const,
    resolved: false,
    beatPlayed: state.beat,
  };

  const tableEntry = {
    seq: (state.playedCardsThisRound?.length ?? 0) + 1,
    playerId,
    beat: state.beat,
    card,
    triggeredSymbol: false,
  };

  let next: GameState = {
    ...state,
    players: state.players.map((p) =>
      p.id === playerId
        ? { ...p, hand: updatedHand, playedThisRound: [...p.playedThisRound, playedEntry] }
        : p
    ),
    roundSymbolCounts: {
      ...state.roundSymbolCounts,
      [card.symbol]: state.roundSymbolCounts[card.symbol] + 1,
    },
    playedCardsThisRound: [...(state.playedCardsThisRound ?? []), tableEntry],
  };

  next = addLog(
    next,
    {
      en: `${player.name} played 1 card (Pass ${state.beat}/2 · ${card.symbol.toUpperCase()}).`,
      fr: `${player.name} joue 1 carte (Tour ${state.beat}/2 · ${card.symbol.toUpperCase()}).`,
    },
    'action'
  );

  const remainingCards: ActionCard[] = [card];

  // Check if symbol triggered!
  const threshold = getSymbolThreshold(next.players.length);
  const sym = card.symbol;
  const symCount = next.roundSymbolCounts[sym];
  const alreadyTriggered = next.triggeredSymbolsThisRound.includes(sym);
  const symbolQueue: { symbol: EventSymbol; playerId: number }[] = [];

  if (!alreadyTriggered && symCount >= threshold) {
    next = {
      ...next,
      triggeredSymbolsThisRound: [...next.triggeredSymbolsThisRound, sym],
      playedCardsThisRound: next.playedCardsThisRound.map((e) =>
        e.seq === tableEntry.seq ? { ...e, triggeredSymbol: true } : e
      ),
    };
    next = addLog(
      next,
      {
        en: `SYMBOL TRIGGERED: ${sym.toUpperCase()} (${symCount}/${threshold})!`,
        fr: `SYMBOLE DÉCLENCHÉ : ${sym.toUpperCase()} (${symCount}/${threshold}) !`,
      },
      'symbol'
    );

    if (sym === 'elections') {
      symbolQueue.push({ symbol: 'elections', playerId });
    } else if (sym === 'reroll') {
      // All players in clockwise order from firstPlayerIndex
      for (let off = 0; off < next.players.length; off++) {
        const pid = (next.firstPlayerIndex + off) % next.players.length;
        symbolQueue.push({ symbol: 'reroll', playerId: pid });
      }
    } else {
      // Players who played this symbol in clockwise order from firstPlayerIndex
      for (let off = 0; off < next.players.length; off++) {
        const pid = (next.firstPlayerIndex + off) % next.players.length;
        const times = next.players[pid].playedThisRound.filter(
          (pc) => pc.card.symbol === sym
        ).length;
        if (times > 0) {
          symbolQueue.push({ symbol: sym, playerId: pid });
        }
      }
    }
  } else if (alreadyTriggered && sym !== 'elections' && sym !== 'reroll') {
    next = addLog(
      next,
      {
        en: `${player.name} also applies already-triggered ${sym.toUpperCase()}!`,
        fr: `${player.name} applique aussi l'effet déjà déclenché : ${sym.toUpperCase()} !`,
      },
      'symbol'
    );
    symbolQueue.push({ symbol: sym, playerId });
  }

  next = {
    ...next,
    pending: {
      actorId: playerId,
      remainingCards,
      symbolQueue,
    },
  };

  return maybeSetPrivacyCurtain(state, continuePendingFlow(next));
}

/**
 * Central state-machine router: drains symbolQueue -> remainingCards -> next player/beat/end-of-round.
 */
export function continuePendingFlow(rawState: GameState): GameState {
  let state = evaluateObjectivesAndVictory(rawState);
  if (state.phase === 'game_over') return state;

  // 1. Drain any triggered symbol queue first
  if (state.pending.symbolQueue && state.pending.symbolQueue.length > 0) {
    const nextSym = state.pending.symbolQueue[0];
    if (nextSym.symbol === 'elections') {
      const rest = state.pending.symbolQueue.slice(1);
      return startElectionPhase(
        { ...state, pending: { ...state.pending, symbolQueue: rest } },
        'beat_play'
      );
    }
    if (nextSym.symbol === 'dynamite') {
      // Check if any enemy building exists
      const actorTeam = state.players[nextSym.playerId].teamId;
      const hasEnemyBld = state.board.some(
        (c) => c.building && state.players[c.building.ownerId].teamId !== actorTeam
      );
      if (!hasEnemyBld) {
        return continuePendingFlow({
          ...state,
          pending: { ...state.pending, symbolQueue: state.pending.symbolQueue.slice(1) },
        });
      }
      return { ...state, phase: 'symbol_dynamite' };
    }
    if (nextSym.symbol === 'vehicle') {
      const firstPawn = state.pawns.find((pw) => pw.ownerId === nextSym.playerId);
      return {
        ...state,
        phase: 'symbol_vehicle',
        pending: {
          ...state.pending,
          movingPlayerQueue: [nextSym.playerId],
          selectedPawnId: firstPawn?.id ?? null,
        },
      };
    }
    if (nextSym.symbol === 'war') {
      const actorTeam = state.players[nextSym.playerId].teamId;
      const hasEnemyCorr = state.players.some(
        (p) => p.teamId !== actorTeam && p.corruption > 0
      );
      if (!hasEnemyCorr) {
        return continuePendingFlow({
          ...state,
          pending: { ...state.pending, symbolQueue: state.pending.symbolQueue.slice(1) },
        });
      }
      return { ...state, phase: 'symbol_war' };
    }
    if (nextSym.symbol === 'reroll') {
      return { ...state, phase: 'symbol_reroll' };
    }
  }

  // 2. Drain remaining cards for current player's turn
  if (state.pending.remainingCards.length === 2) {
    return { ...state, phase: 'choose_order' };
  }
  if (state.pending.remainingCards.length === 1) {
    const card = state.pending.remainingCards[0];
    return startCardActionChoice(state, card);
  }

  // 3. Card resolved — advance clockwise to the next player with cards in the current table pass (Pass 1 or Pass 2)
  for (let nextOffset = state.currentTurnOffset + 1; nextOffset < state.players.length; nextOffset++) {
    const nextPid = (state.firstPlayerIndex + nextOffset) % state.players.length;
    if (state.players[nextPid].hand.length > 0) {
      return {
        ...state,
        phase: 'beat_play',
        currentTurnOffset: nextOffset,
        pending: {
          actorId: nextPid,
          remainingCards: [],
        },
      };
    }
  }

  // Completed Pass 1 (1er tour de table) -> start Pass 2 (2e tour de table) clockwise from First Player!
  if (state.beat === 1) {
    for (let nextOffset = 0; nextOffset < state.players.length; nextOffset++) {
      const nextPid = (state.firstPlayerIndex + nextOffset) % state.players.length;
      if (state.players[nextPid].hand.length > 0) {
        let nextPass: GameState = {
          ...state,
          beat: 2,
          phase: 'beat_play',
          currentTurnOffset: nextOffset,
          pending: {
            actorId: nextPid,
            remainingCards: [],
          },
        };
        nextPass = addLog(
          nextPass,
          {
            en: `Round ${state.round} — Table Pass 2/2 begins.`,
            fr: `Manche ${state.round} — 2e tour de table.`,
          },
          'action'
        );
        return nextPass;
      }
    }
  }

  // Completed both table passes (2 tours de table) -> End of Round (City Event, Venue Refill & Draw)!
  return runEndOfRound(state);
}

export function chooseCardOrder(state: GameState, firstCardId: string): GameState {
  if (state.phase !== 'choose_order') return state;
  const first = state.pending.remainingCards.find((c) => c.id === firstCardId);
  const second = state.pending.remainingCards.find((c) => c.id !== firstCardId);
  if (!first || !second) return state;

  const next: GameState = {
    ...state,
    pending: {
      ...state.pending,
      remainingCards: [first, second],
    },
  };
  return startCardActionChoice(next, first);
}

function startCardActionChoice(state: GameState, card: ActionCard): GameState {
  const remainingAfter = state.pending.remainingCards.filter((c) => c.id !== card.id);
  const markedPlayers = state.players.map((p) =>
    p.id === state.pending.actorId
      ? {
          ...p,
          playedThisRound: p.playedThisRound.map((pc) =>
            pc.card.id === card.id ? { ...pc, resolved: true } : pc
          ),
        }
      : p
  );

  const next: GameState = {
    ...state,
    players: markedPlayers,
    pending: {
      ...state.pending,
      remainingCards: remainingAfter,
      activeCard: card,
    },
  };

  if (card.actions.length === 1) {
    return resolveChosenAction(next, card.actions[0]);
  }
  return { ...next, phase: 'choose_action' };
}

export function resolveChosenAction(state: GameState, action: ActionType): GameState {
  const actorId = state.pending.actorId;
  const actor = state.players[actorId];
  const activeCardId = state.pending.activeCard?.id;
  let next: GameState = {
    ...state,
    playedCardsThisRound: (state.playedCardsThisRound ?? []).map((entry) =>
      activeCardId && entry.card.id === activeCardId && entry.playerId === actorId && !entry.chosenAction
        ? { ...entry, chosenAction: action }
        : entry
    ),
    pending: { ...state.pending, chosenAction: action },
  };

  // 1. MOVE (player only)
  if (action === 'move') {
    const firstPawn = next.pawns.find((pw) => pw.ownerId === actorId);
    next = {
      ...next,
      phase: 'action_move',
      pending: {
        ...next.pending,
        movingPlayerQueue: [actorId],
        selectedPawnId: firstPawn?.id ?? null,
        movablePawnIds: undefined,
      },
    };
    return maybeSetPrivacyCurtain(state, next);
  }

  // 2. BUILD (team shared)
  if (action === 'build') {
    const teamPlayerIds = next.players
      .filter((p) => p.teamId === actor.teamId)
      .map((p) => p.id);
    const seen = new Set<string>();
    const buildQueue: { playerId: number; cellId: string }[] = [];

    // Order: actor first, then teammates
    const orderedPlayers = [actorId, ...teamPlayerIds.filter((id) => id !== actorId)];
    for (const pid of orderedPlayers) {
      const myPawns = next.pawns.filter((pw) => pw.ownerId === pid);
      for (const pw of myPawns) {
        const cell = next.board.find((c) => c.id === pw.cellId);
        if (cell && cell.kind === 'empty' && !cell.building && !seen.has(cell.id)) {
          seen.add(cell.id);
          buildQueue.push({ playerId: pid, cellId: cell.id });
        }
      }
    }

    if (buildQueue.length === 0) {
      next = addLog(next, {
        en: `${actor.name} chose Build, but no team pawns stand on empty plots.`,
        fr: `${actor.name} choisit Construction, mais aucun pion de l'équipe n'est sur une case vide.`,
      });
      return maybeSetPrivacyCurtain(state, continuePendingFlow(next));
    }

    next = {
      ...next,
      phase: 'action_build',
      pending: { ...next.pending, buildQueue },
    };
    return maybeSetPrivacyCurtain(state, next);
  }

  // 3. PRODUCE (team shared, instant)
  if (action === 'produce') {
    const teamIds = new Set(
      next.players.filter((p) => p.teamId === actor.teamId).map((p) => p.id)
    );
    let producedTotal = 0;

    for (const cell of next.board) {
      const bld = cell.building;
      if (!bld) continue;
      if (!teamIds.has(bld.ownerId)) continue;
      if (bld.type !== 'drug_lab' && bld.type !== 'weapons_factory') continue;

      const hasOwnerPawn = next.pawns.some(
        (pw) => pw.cellId === cell.id && pw.ownerId === bld.ownerId
      );
      if (!hasOwnerPawn) continue;

      const tokenType: ResourceType = bld.type === 'drug_lab' ? 'drug' : 'weapon';
      const res = addTokenToPlayerWarehouse(next, bld.ownerId, tokenType);
      if (res.added) {
        producedTotal++;
        next = {
          ...res.state,
          players: res.state.players.map((p) =>
            p.id === bld.ownerId
              ? {
                  ...p,
                  drugsTrack: tokenType === 'drug' ? Math.min(15, p.drugsTrack + 1) : p.drugsTrack,
                  weaponsTrack:
                    tokenType === 'weapon' ? Math.min(15, p.weaponsTrack + 1) : p.weaponsTrack,
                }
              : p
          ),
        };
      }
    }

    next = addLog(
      next,
      producedTotal > 0
        ? {
            en: `${actor.name}'s team produced ${producedTotal} illicit resource(s) and advanced tracks!`,
            fr: `L'équipe de ${actor.name} a produit ${producedTotal} ressource(s) et progressé sur ses pistes !`,
          }
        : {
            en: `${actor.name} chose Production, but no occupied Lab/Factory had warehouse space.`,
            fr: `${actor.name} choisit Production, mais aucun Labo/Usine occupé n'avait de place en entrepôt.`,
          },
      'action'
    );
    return maybeSetPrivacyCurtain(state, continuePendingFlow(next));
  }

  // 4. KIDNAP (team shared, instant)
  if (action === 'kidnap') {
    const teamIds = new Set(
      next.players.filter((p) => p.teamId === actor.teamId).map((p) => p.id)
    );
    let kidnapped = 0;
    const residenceIds = new Set(
      next.board.filter((c) => c.kind === 'residence').map((c) => c.id)
    );

    for (const pw of next.pawns) {
      if (!teamIds.has(pw.ownerId)) continue;
      if (!residenceIds.has(pw.cellId)) continue;
      const res = addTokenToPlayerWarehouse(next, pw.ownerId, 'hostage');
      if (res.added) {
        kidnapped++;
        next = grantCorruption(res.state, pw.ownerId, 1);
      }
    }

    next = addLog(
      next,
      kidnapped > 0
        ? {
            en: `${actor.name}'s team kidnapped ${kidnapped} hostage(s) (+${kidnapped} Corruption)!`,
            fr: `L'équipe de ${actor.name} a enlevé ${kidnapped} otage(s) (+${kidnapped} Corruption) !`,
          }
        : {
            en: `${actor.name} chose Kidnap, but no team pawn on a Residence had warehouse space.`,
            fr: `${actor.name} choisit Enlèvement, mais aucun pion en Résidence n'avait de place en entrepôt.`,
          },
      'action'
    );
    return maybeSetPrivacyCurtain(state, continuePendingFlow(next));
  }

  // 5. SELL (team shared)
  if (action === 'sell') {
    const teamPlayerIds = [
      actorId,
      ...next.players
        .filter((p) => p.teamId === actor.teamId && p.id !== actorId)
        .map((p) => p.id),
    ];
    const residenceIds = new Set(
      next.board.filter((c) => c.kind === 'residence').map((c) => c.id)
    );
    const sellQueue = teamPlayerIds.filter((pid) => {
      const onRes = next.pawns.some((pw) => pw.ownerId === pid && residenceIds.has(pw.cellId));
      const stock = getPlayerStock(next, pid);
      return onRes && stock.drug + stock.weapon + stock.hostage > 0;
    });

    if (sellQueue.length === 0) {
      next = addLog(next, {
        en: `${actor.name} chose Sell, but no team member on a Residence had stored tokens.`,
        fr: `${actor.name} choisit Vente, mais aucun coéquipier en Résidence n'a de stock à vendre.`,
      });
      return maybeSetPrivacyCurtain(state, continuePendingFlow(next));
    }

    next = {
      ...next,
      phase: 'action_sell',
      pending: { ...next.pending, sellQueue },
    };
    return maybeSetPrivacyCurtain(state, next);
  }

  // 6. HEIST / CASINO (team shared)
  if (action === 'heist' || action === 'casino') {
    const venueKind = action === 'heist' ? 'bank' : 'casino';
    const eligible = getEligibleVenueCells(next, actor.teamId, venueKind);
    if (eligible.length === 0) {
      next = addLog(next, {
        en: `${actor.name} chose ${venueKind === 'bank' ? 'Bank Heist' : 'Casino'}, but no venue met headcount & cost requirements.`,
        fr: `${actor.name} choisit ${venueKind === 'bank' ? 'Braquage' : 'Casino'}, mais aucune cible ne remplit les conditions.`,
      });
      return maybeSetPrivacyCurtain(state, continuePendingFlow(next));
    }

    next = {
      ...next,
      phase: 'action_venue',
      pending: {
        ...next.pending,
        venueKind,
        eligibleVenueCells: eligible,
        awaitingReplacementSlot: undefined,
      },
    };
    return maybeSetPrivacyCurtain(state, next);
  }

  return continuePendingFlow(next);
}

/**
 * Checks which Bank or Casino cells the team can currently hit.
 */
export function getEligibleVenueCells(
  state: GameState,
  teamId: TeamId,
  kind: 'bank' | 'casino'
): string[] {
  const teamMembers = state.players.filter((p) => p.teamId === teamId);
  const teamIds = new Set(teamMembers.map((m) => m.id));
  const totalWeapons = teamMembers.reduce((sum, m) => sum + m.weaponsTrack, 0);
  const totalDrugs = teamMembers.reduce((sum, m) => sum + m.drugsTrack, 0);
  const totalCorruption = teamMembers.reduce((sum, m) => sum + m.corruption, 0);
  const totalWeaponTokens = teamMembers.reduce(
    (sum, m) => sum + getPlayerStock(state, m.id).weapon,
    0
  );
  const totalDrugTokens = teamMembers.reduce(
    (sum, m) => sum + getPlayerStock(state, m.id).drug,
    0
  );

  const eligible: string[] = [];
  for (const cell of state.board) {
    if (cell.kind !== kind || !cell.venue) continue;
    const pawnsHere = state.pawns.filter((pw) => pw.cellId === cell.id);
    const hasTeamPawn = pawnsHere.some((pw) => teamIds.has(pw.ownerId));
    if (!hasTeamPawn) continue;
    if (pawnsHere.length < cell.venue.cost.pawns) continue;

    const c = cell.venue.cost;
    if ((c.weapons ?? 0) > totalWeapons) continue;
    if ((c.drugs ?? 0) > totalDrugs) continue;
    if ((c.corruption ?? 0) > totalCorruption) continue;
    if ((c.weaponToken ?? 0) > totalWeaponTokens) continue;
    if ((c.drugToken ?? 0) > totalDrugTokens) continue;

    eligible.push(cell.id);
  }
  return eligible;
}

export interface ActionEligibility {
  canTrigger: boolean;
  selfCount: number;
  partnerCount: number;
  summary: { en: string; fr: string };
}

/**
 * Pure UI/rules helper showing whether an action will actually trigger for the actor
 * and/or teammates based on their pawns currently standing on valid tiles.
 */
export function getActionEligibility(
  state: GameState,
  actorId: number,
  action: ActionType
): ActionEligibility {
  const actor = state.players[actorId];
  const teammates = state.players.filter((p) => p.teamId === actor.teamId && p.id !== actorId);
  const teammateIds = new Set(teammates.map((p) => p.id));

  if (action === 'move') {
    const ownPawns = state.pawns.filter((pw) => pw.ownerId === actorId).length;
    return {
      canTrigger: ownPawns > 0,
      selfCount: ownPawns,
      partnerCount: 0,
      summary: {
        en: `Move your ${ownPawns} pawn(s) only (never teammates')`,
        fr: `Déplacez uniquement vos ${ownPawns} pion(s) (jamais ceux du partenaire)`,
      },
    };
  }

  if (action === 'build') {
    const emptyIds = new Set(
      state.board.filter((c) => c.kind === 'empty' && !c.building).map((c) => c.id)
    );
    const selfCells = new Set(
      state.pawns
        .filter((pw) => pw.ownerId === actorId && emptyIds.has(pw.cellId))
        .map((pw) => pw.cellId)
    );
    const partnerCells = new Set(
      state.pawns
        .filter((pw) => teammateIds.has(pw.ownerId) && emptyIds.has(pw.cellId) && !selfCells.has(pw.cellId))
        .map((pw) => pw.cellId)
    );
    const total = selfCells.size + partnerCells.size;
    return {
      canTrigger: total > 0,
      selfCount: selfCells.size,
      partnerCount: partnerCells.size,
      summary:
        selfCells.size > 0 && partnerCells.size > 0
          ? {
              en: `Ready: you (${selfCells.size} empty lot) + partner (${partnerCells.size})`,
              fr: `Prêt : vous (${selfCells.size} terrain vide) + partenaire (${partnerCells.size})`,
            }
          : selfCells.size > 0
          ? {
              en: `Ready: your pawn(s) on ${selfCells.size} empty lot(s)`,
              fr: `Prêt : vos pion(s) sur ${selfCells.size} terrain(s) vide(s)`,
            }
          : partnerCells.size > 0
          ? {
              en: `Partner only (${partnerCells.size} empty lot) — you have no pawn on an empty lot`,
              fr: `Partenaire seul (${partnerCells.size} terrain vide) — aucun de vos pions sur case vide`,
            }
          : {
              en: 'No team pawns on empty lots (no effect)',
              fr: "Aucun pion de l'équipe sur un terrain vide (aucun effet)",
            },
    };
  }

  if (action === 'produce') {
    const countFor = (pid: number) => {
      if (getPlayerFreeWarehouseSlots(state, pid) <= 0) return 0;
      return state.board.filter(
        (c) =>
          c.building &&
          c.building.ownerId === pid &&
          (c.building.type === 'drug_lab' || c.building.type === 'weapons_factory') &&
          state.pawns.some((pw) => pw.cellId === c.id && pw.ownerId === pid)
      ).length;
    };
    const selfCount = countFor(actorId);
    const partnerCount = teammates.reduce((s, tm) => s + countFor(tm.id), 0);
    const total = selfCount + partnerCount;
    return {
      canTrigger: total > 0,
      selfCount,
      partnerCount,
      summary:
        total > 0
          ? {
              en: `Ready: ${total} occupied Lab/Factory with Warehouse space`,
              fr: `Prêt : ${total} Labo/Usine occupé(s) avec place en entrepôt`,
            }
          : {
              en: 'No pawn on own Lab/Factory with Warehouse space',
              fr: 'Aucun pion sur votre Labo/Usine avec place en entrepôt',
            },
    };
  }

  if (action === 'kidnap') {
    const resIds = new Set(state.board.filter((c) => c.kind === 'residence').map((c) => c.id));
    const countFor = (pid: number) => {
      const free = getPlayerFreeWarehouseSlots(state, pid);
      const onRes = state.pawns.filter((pw) => pw.ownerId === pid && resIds.has(pw.cellId)).length;
      return Math.min(free, onRes);
    };
    const selfCount = countFor(actorId);
    const partnerCount = teammates.reduce((s, tm) => s + countFor(tm.id), 0);
    const total = selfCount + partnerCount;
    return {
      canTrigger: total > 0,
      selfCount,
      partnerCount,
      summary:
        total > 0
          ? {
              en: `Ready: ${total} hostage(s) from pawns on Haciendas`,
              fr: `Prêt : ${total} otage(s) via les pions sur Haciendas`,
            }
          : {
              en: 'No team pawn on a Hacienda with Warehouse space',
              fr: 'Aucun pion sur une Hacienda avec place en entrepôt',
            },
    };
  }

  if (action === 'sell') {
    const resIds = new Set(state.board.filter((c) => c.kind === 'residence').map((c) => c.id));
    const canSell = (pid: number) => {
      const onRes = state.pawns.some((pw) => pw.ownerId === pid && resIds.has(pw.cellId));
      const st = getPlayerStock(state, pid);
      return onRes && st.drug + st.weapon + st.hostage > 0 ? 1 : 0;
    };
    const selfCount = canSell(actorId);
    const partnerCount = teammates.reduce((s, tm) => s + canSell(tm.id), 0);
    const total = selfCount + partnerCount;
    return {
      canTrigger: total > 0,
      selfCount,
      partnerCount,
      summary:
        total > 0
          ? {
              en: `Ready: ${total} player(s) on a Hacienda with stock to sell`,
              fr: `Prêt : ${total} joueur(s) en Hacienda avec du stock`,
            }
          : {
              en: 'Requires a pawn on a Hacienda AND stored stock',
              fr: 'Requiert un pion sur une Hacienda ET du stock en entrepôt',
            },
    };
  }

  // heist / casino
  const kind = action === 'heist' ? 'bank' : 'casino';
  const eligible = getEligibleVenueCells(state, actor.teamId, kind);
  return {
    canTrigger: eligible.length > 0,
    selfCount: eligible.length,
    partnerCount: 0,
    summary:
      eligible.length > 0
        ? {
            en: `Ready: ${eligible.length} eligible ${kind === 'bank' ? 'Bank(s)' : 'Casino(s)'}`,
            fr: `Prêt : ${eligible.length} ${kind === 'bank' ? 'Banque(s)' : 'Casino(s)'} éligible(s)`,
          }
        : {
            en: `Need team pawn on a ${kind === 'bank' ? 'Bank' : 'Casino'} + required pawns & cost`,
            fr: `Requiert un pion sur ${kind === 'bank' ? 'une Banque' : 'un Casino'} + pions & coût`,
          },
  };
}

/**
 * MOVE / POST-VENUE RELOCATION / SYMBOL_VEHICLE / WEEKEND pawn repositioning
 * Strictly enforces that a player may ONLY select and move their OWN pawns, never teammates'.
 * During post-venue relocation (action_venue_relocate), only the pawns that were on the completed Bank/Casino tile may be moved.
 */
export function selectPawnToMove(state: GameState, pawnId: string): GameState {
  if (
    state.phase !== 'action_move' &&
    state.phase !== 'action_venue_relocate' &&
    state.phase !== 'symbol_vehicle' &&
    state.phase !== 'event_resolve'
  ) {
    return state;
  }
  const moverId =
    state.phase === 'event_resolve'
      ? state.pending.eventPlayerQueue?.[0]
      : state.pending.movingPlayerQueue?.[0];
  const movableIds = state.pending.movablePawnIds;
  const pawn = state.pawns.find(
    (pw) =>
      pw.id === pawnId &&
      pw.ownerId === moverId &&
      (!movableIds || movableIds.includes(pw.id))
  );
  if (!pawn) return state;

  return {
    ...state,
    pending: { ...state.pending, selectedPawnId: pawnId },
  };
}

export function moveSelectedPawnToCell(state: GameState, cellId: string): GameState {
  if (
    state.phase !== 'action_move' &&
    state.phase !== 'action_venue_relocate' &&
    state.phase !== 'symbol_vehicle' &&
    state.phase !== 'event_resolve'
  ) {
    return state;
  }
  const targetCell = state.board.find((c) => c.id === cellId);
  if (!targetCell || targetCell.kind === 'water') return state;
  const pawnId = state.pending.selectedPawnId;
  if (!pawnId) return state;

  const moverId =
    state.phase === 'event_resolve'
      ? state.pending.eventPlayerQueue?.[0]
      : state.pending.movingPlayerQueue?.[0];
  const movableIds = state.pending.movablePawnIds;
  const pawn = state.pawns.find(
    (pw) =>
      pw.id === pawnId &&
      pw.ownerId === moverId &&
      (!movableIds || movableIds.includes(pw.id))
  );
  if (!pawn) return state;

  const updatedPawns = state.pawns.map((pw) =>
    pw.id === pawnId ? { ...pw, cellId } : pw
  );

  // Auto-select next movable pawn belonging to this mover for smooth UX
  const myPawns = updatedPawns.filter(
    (pw) => pw.ownerId === moverId && (!movableIds || movableIds.includes(pw.id))
  );
  const curIdx = myPawns.findIndex((pw) => pw.id === pawnId);
  const nextPawn = myPawns[(curIdx + 1) % myPawns.length];

  return {
    ...state,
    pawns: updatedPawns,
    pending: { ...state.pending, selectedPawnId: nextPawn?.id ?? pawnId },
  };
}

export function finishMovingPawns(state: GameState): GameState {
  if (state.phase === 'action_move') {
    const mover = state.players[state.pending.movingPlayerQueue?.[0] ?? state.pending.actorId];
    const next = addLog(state, {
      en: `${mover.name} repositioned their gangsters.`,
      fr: `${mover.name} a redéployé ses malfrats.`,
    });
    return maybeSetPrivacyCurtain(state, continuePendingFlow(next));
  }
  if (state.phase === 'action_venue_relocate') {
    const moverId = state.pending.movingPlayerQueue?.[0] ?? state.pending.actorId;
    const mover = state.players[moverId];
    const vName = state.pending.venueRelocateName;
    let next = addLog(state, {
      en: `${mover.name} moved their gangster(s) after completing ${vName?.en ?? 'the venue'}.`,
      fr: `${mover.name} a déplacé ses malfrats après avoir conquis ${vName?.fr ?? 'le lieu'}.`,
    });

    const movableIds = next.pending.movablePawnIds ?? [];
    const rest = (next.pending.movingPlayerQueue ?? []).slice(1);
    if (rest.length > 0) {
      const nextMoverId = rest[0];
      const firstPawn = next.pawns.find(
        (pw) => pw.ownerId === nextMoverId && movableIds.includes(pw.id)
      );
      return maybeSetPrivacyCurtain(state, {
        ...next,
        pending: {
          ...next.pending,
          movingPlayerQueue: rest,
          selectedPawnId: firstPawn?.id ?? null,
        },
      });
    }

    // All players with pawns on the completed venue have chosen their new positions.
    // Check if any OTHER originally eligible venues remain affordable for this action (never re-triggering newly entered venues).
    const kind = next.pending.venueKind;
    const actorTeam = next.players[next.pending.actorId].teamId;
    const candidateSet = new Set(next.pending.remainingVenueCandidates ?? []);
    const remainingEligible =
      kind && candidateSet.size > 0
        ? getEligibleVenueCells(next, actorTeam, kind).filter((id) => candidateSet.has(id))
        : [];

    const clearedPending = {
      ...next.pending,
      movingPlayerQueue: undefined,
      selectedPawnId: null,
      movablePawnIds: undefined,
      venueRelocateOwnerQueue: undefined,
      venueRelocateCellId: undefined,
      venueRelocateName: undefined,
      remainingVenueCandidates: undefined,
      awaitingReplacementSlot: undefined,
    };

    if (remainingEligible.length > 0) {
      return maybeSetPrivacyCurtain(state, {
        ...next,
        phase: 'action_venue',
        pending: {
          ...clearedPending,
          eligibleVenueCells: remainingEligible,
        },
      });
    }

    return maybeSetPrivacyCurtain(
      state,
      continuePendingFlow({
        ...next,
        pending: { ...clearedPending, eligibleVenueCells: [] },
      })
    );
  }
  if (state.phase === 'symbol_vehicle') {
    const nextSymQueue = (state.pending.symbolQueue ?? []).slice(1);
    const next: GameState = {
      ...state,
      pending: { ...state.pending, symbolQueue: nextSymQueue, movingPlayerQueue: undefined },
    };
    return maybeSetPrivacyCurtain(state, continuePendingFlow(next));
  }
  if (state.phase === 'event_resolve' && state.pending.currentEvent === 'weekend') {
    const rest = (state.pending.eventPlayerQueue ?? []).slice(1);
    if (rest.length > 0) {
      const firstPawn = state.pawns.find((pw) => pw.ownerId === rest[0]);
      return maybeSetPrivacyCurtain(state, {
        ...state,
        pending: {
          ...state.pending,
          eventPlayerQueue: rest,
          selectedPawnId: firstPawn?.id ?? null,
        },
      });
    }
    return maybeSetPrivacyCurtain(state, finishEndOfRound(state));
  }
  return state;
}

/**
 * BUILD action (or Construction Boom event)
 */
export function resolveBuildChoice(
  state: GameState,
  buildingType: BuildingType | 'skip',
  customCellId?: string
): GameState {
  if (state.phase === 'event_resolve' && state.pending.currentEvent === 'construction_boom') {
    const playerId = state.pending.eventPlayerQueue?.[0];
    if (playerId === undefined) return finishEndOfRound(state);
    let next = state;
    if (buildingType !== 'skip' && customCellId) {
      const cell = next.board.find((c) => c.id === customCellId);
      if (cell && cell.kind === 'empty' && !cell.building) {
        const bld: Building = {
          id: `bld-${entitySeq++}`,
          ownerId: playerId,
          type: buildingType,
          tokens: [],
        };
        next = {
          ...next,
          board: next.board.map((c) => (c.id === customCellId ? { ...c, building: bld } : c)),
        };
        next = addLog(next, {
          en: `${next.players[playerId].name} built a free ${buildingType.replace('_', ' ')} (Construction Boom).`,
          fr: `${next.players[playerId].name} construit gratuitement (${buildingType}) via Vague de construction.`,
        });
      }
    }
    const rest = (next.pending.eventPlayerQueue ?? []).slice(1);
    if (rest.length > 0) {
      return maybeSetPrivacyCurtain(state, {
        ...next,
        pending: { ...next.pending, eventPlayerQueue: rest },
      });
    }
    return maybeSetPrivacyCurtain(state, finishEndOfRound(next));
  }

  if (state.phase !== 'action_build') return state;
  const current = state.pending.buildQueue?.[0];
  if (!current) return continuePendingFlow(state);

  let next = state;
  if (buildingType !== 'skip') {
    const targetCell = next.board.find((c) => c.id === current.cellId);
    const hasOwnPawnOnEmpty =
      Boolean(targetCell && targetCell.kind === 'empty' && !targetCell.building) &&
      next.pawns.some((pw) => pw.ownerId === current.playerId && pw.cellId === current.cellId);

    if (hasOwnPawnOnEmpty) {
      const bld: Building = {
        id: `bld-${entitySeq++}`,
        ownerId: current.playerId,
        type: buildingType,
        tokens: [],
      };
      next = {
        ...next,
        board: next.board.map((c) =>
          c.id === current.cellId ? { ...c, building: bld } : c
        ),
      };
      next = addLog(
        next,
        {
          en: `${next.players[current.playerId].name} built a ${buildingType.replace('_', ' ')} at (${current.cellId}).`,
          fr: `${next.players[current.playerId].name} construit (${buildingType}) en (${current.cellId}).`,
        },
        'action'
      );
    }
  }

  const rest = (next.pending.buildQueue ?? []).slice(1);
  if (rest.length > 0) {
    return maybeSetPrivacyCurtain(state, {
      ...next,
      pending: { ...next.pending, buildQueue: rest },
    });
  }
  return maybeSetPrivacyCurtain(state, continuePendingFlow(next));
}

/**
 * SELL action
 */
export function resolveSellTokens(
  state: GameState,
  sellDrugs: number,
  sellWeapons: number,
  hostageChoices: ('drug' | 'weapon' | 'corruption')[]
): GameState {
  if (state.phase !== 'action_sell') return state;
  const playerId = state.pending.sellQueue?.[0];
  if (playerId === undefined) return continuePendingFlow(state);

  let next = state;
  let actualDrugs = 0;
  let actualWeapons = 0;
  let actualHostages = 0;

  for (let i = 0; i < sellDrugs; i++) {
    const res = removeTokenFromPlayerWarehouse(next, playerId, 'drug');
    if (res.removed) {
      next = res.state;
      actualDrugs++;
    }
  }
  for (let i = 0; i < sellWeapons; i++) {
    const res = removeTokenFromPlayerWarehouse(next, playerId, 'weapon');
    if (res.removed) {
      next = res.state;
      actualWeapons++;
    }
  }

  let bonusDrugs = actualDrugs;
  let bonusWeapons = actualWeapons;
  let bonusCorruption = 0;

  for (const choice of hostageChoices) {
    const res = removeTokenFromPlayerWarehouse(next, playerId, 'hostage');
    if (res.removed) {
      next = res.state;
      actualHostages++;
      if (choice === 'drug') bonusDrugs++;
      else if (choice === 'weapon') bonusWeapons++;
      else bonusCorruption++;
    }
  }

  next = {
    ...next,
    players: next.players.map((p) =>
      p.id === playerId
        ? {
            ...p,
            drugsTrack: Math.min(15, p.drugsTrack + bonusDrugs),
            weaponsTrack: Math.min(15, p.weaponsTrack + bonusWeapons),
          }
        : p
    ),
  };
  if (bonusCorruption > 0) {
    next = grantCorruption(next, playerId, bonusCorruption);
  }

  if (actualDrugs + actualWeapons + actualHostages > 0) {
    next = addLog(
      next,
      {
        en: `${next.players[playerId].name} sold ${actualDrugs}D/${actualWeapons}W/${actualHostages}H (+${bonusDrugs}D, +${bonusWeapons}W, +${bonusCorruption}C).`,
        fr: `${next.players[playerId].name} a vendu ${actualDrugs}D/${actualWeapons}A/${actualHostages}O (+${bonusDrugs}D, +${bonusWeapons}A, +${bonusCorruption}C).`,
      },
      'action'
    );
  }

  next = evaluateObjectivesAndVictory(next);
  if (next.phase === 'game_over') return next;

  const rest = (next.pending.sellQueue ?? []).slice(1);
  if (rest.length > 0) {
    return maybeSetPrivacyCurtain(state, {
      ...next,
      pending: { ...next.pending, sellQueue: rest },
    });
  }
  return maybeSetPrivacyCurtain(state, continuePendingFlow(next));
}

/**
 * BANK HEIST / CASINO TAKEOVER
 */
export function executeVenueAction(state: GameState, cellId: string): GameState {
  if (state.phase !== 'action_venue') return state;
  const actorId = state.pending.actorId;
  const actor = state.players[actorId];
  const cell = state.board.find((c) => c.id === cellId);
  if (!cell || !cell.venue) return state;
  if (!(state.pending.eligibleVenueCells ?? []).includes(cellId)) return state;

  const venue = cell.venue;
  let next = state;

  // Deduct team costs (actor first, then teammates)
  const teamOrder = [
    actorId,
    ...next.players
      .filter((p) => p.teamId === actor.teamId && p.id !== actorId)
      .map((p) => p.id),
  ];

  // Pay Weapons track points (spent & lost!)
  let remWeapons = venue.cost.weapons ?? 0;
  for (const pid of teamOrder) {
    if (remWeapons <= 0) break;
    const avail = next.players[pid].weaponsTrack;
    const pay = Math.min(remWeapons, avail);
    if (pay > 0) {
      next = {
        ...next,
        players: next.players.map((p) =>
          p.id === pid ? { ...p, weaponsTrack: Math.max(0, p.weaponsTrack - pay) } : p
        ),
      };
      remWeapons -= pay;
    }
  }

  // Pay Drugs track points (spent & lost!)
  let remDrugs = venue.cost.drugs ?? 0;
  for (const pid of teamOrder) {
    if (remDrugs <= 0) break;
    const avail = next.players[pid].drugsTrack;
    const pay = Math.min(remDrugs, avail);
    if (pay > 0) {
      next = {
        ...next,
        players: next.players.map((p) =>
          p.id === pid ? { ...p, drugsTrack: Math.max(0, p.drugsTrack - pay) } : p
        ),
      };
      remDrugs -= pay;
    }
  }

  // Pay corruption cost (tokens return to supply)
  let remCorr = venue.cost.corruption ?? 0;
  for (const pid of teamOrder) {
    if (remCorr <= 0) break;
    const pay = Math.min(remCorr, next.players[pid].corruption);
    if (pay > 0) {
      next = removeCorruption(next, pid, pay);
      remCorr -= pay;
    }
  }

  // Pay weapon/drug tokens if required (3-star)
  let remWToken = venue.cost.weaponToken ?? 0;
  for (const pid of teamOrder) {
    while (remWToken > 0) {
      const r = removeTokenFromPlayerWarehouse(next, pid, 'weapon');
      if (!r.removed) break;
      next = r.state;
      remWToken--;
    }
  }
  let remDToken = venue.cost.drugToken ?? 0;
  for (const pid of teamOrder) {
    while (remDToken > 0) {
      const r = removeTokenFromPlayerWarehouse(next, pid, 'drug');
      if (!r.removed) break;
      next = r.state;
      remDToken--;
    }
  }

  // Award venue card to team and clear completed venue tile
  next = {
    ...next,
    teams: next.teams.map((tm) =>
      tm.id === actor.teamId
        ? {
            ...tm,
            banksRobbed: venue.kind === 'bank' ? [...tm.banksRobbed, venue] : tm.banksRobbed,
            casinosControlled:
              venue.kind === 'casino'
                ? [...tm.casinosControlled, venue]
                : tm.casinosControlled,
          }
        : tm
    ),
    board: next.board.map((c) => (c.id === cellId ? { ...c, venue: null } : c)),
  };

  // Capture all pawns standing on this completed Bank/Casino tile:
  // Each owner will pick where their own pawn(s) move after the replacement venue is placed!
  const pawnsOnVenue = next.pawns.filter((pw) => pw.cellId === cellId);
  const movablePawnIds = pawnsOnVenue.map((pw) => pw.id);
  const relocOwners: number[] = [];
  for (const pid of teamOrder) {
    if (pawnsOnVenue.some((pw) => pw.ownerId === pid)) relocOwners.push(pid);
  }
  for (const pl of next.players) {
    if (!relocOwners.includes(pl.id) && pawnsOnVenue.some((pw) => pw.ownerId === pl.id)) {
      relocOwners.push(pl.id);
    }
  }

  // Apply Venue Reward!
  next = applyVenueReward(next, actorId, venue);

  const spentEn: string[] = [];
  const spentFr: string[] = [];
  if (venue.cost.weapons) {
    spentEn.push(`-${venue.cost.weapons} Wpn`);
    spentFr.push(`-${venue.cost.weapons} Arm`);
  }
  if (venue.cost.drugs) {
    spentEn.push(`-${venue.cost.drugs} Drg`);
    spentFr.push(`-${venue.cost.drugs} Drg`);
  }
  if (venue.cost.corruption) {
    spentEn.push(`-${venue.cost.corruption} Corr`);
    spentFr.push(`-${venue.cost.corruption} Corr`);
  }
  if (venue.cost.weaponToken) {
    spentEn.push(`-${venue.cost.weaponToken} Wpn Tok`);
    spentFr.push(`-${venue.cost.weaponToken} Jeton Arm`);
  }
  if (venue.cost.drugToken) {
    spentEn.push(`-${venue.cost.drugToken} Drg Tok`);
    spentFr.push(`-${venue.cost.drugToken} Jeton Drg`);
  }

  next = addLog(
    next,
    {
      en: `${actor.name} hit ${venue.name.en} (${venue.tier}★, paid ${spentEn.join(', ')})! Reward: ${venue.rewardText.en}`,
      fr: `${actor.name} réussit ${venue.name.fr} (${venue.tier}★, payé ${spentFr.join(', ')}) ! Récompense : ${venue.rewardText.fr}`,
    },
    'heist'
  );

  // Ask actor to pick replacement tier (1, 2, or 3), then each player on the tile picks where their pawns move
  next = {
    ...next,
    pending: {
      ...next.pending,
      awaitingReplacementSlot: { cellId, kind: venue.kind, winnerId: actorId },
      movablePawnIds,
      venueRelocateOwnerQueue: relocOwners,
      venueRelocateCellId: cellId,
      venueRelocateName: venue.name,
      remainingVenueCandidates: (state.pending.eligibleVenueCells ?? []).filter(
        (id) => id !== cellId
      ),
    },
  };
  return maybeSetPrivacyCurtain(state, evaluateObjectivesAndVictory(next));
}

function applyVenueReward(state: GameState, playerId: number, venue: VenueCard): GameState {
  let next = state;
  const r = venue.reward;

  if (r.type === 'tracks') {
    next = {
      ...next,
      players: next.players.map((p) =>
        p.id === playerId
          ? {
              ...p,
              drugsTrack: Math.min(15, p.drugsTrack + (r.drugs ?? 0)),
              weaponsTrack: Math.min(15, p.weaponsTrack + (r.weapons ?? 0)),
            }
          : p
      ),
    };
    if (r.corruption) next = grantCorruption(next, playerId, r.corruption);
  } else if (r.type === 'set_tracks_10') {
    next = {
      ...next,
      players: next.players.map((p) =>
        p.id === playerId
          ? {
              ...p,
              drugsTrack: r.track === 'drugs' || r.track === 'both' ? Math.max(10, p.drugsTrack) : p.drugsTrack,
              weaponsTrack: r.track === 'weapons' || r.track === 'both' ? Math.max(10, p.weaponsTrack) : p.weaponsTrack,
            }
          : p
      ),
    };
    if (r.corruption) next = grantCorruption(next, playerId, r.corruption);
  } else if (r.type === 'free_building') {
    for (const b of r.buildings) {
      const emptyCell = next.board.find((c) => c.kind === 'empty' && !c.building);
      if (emptyCell) {
        const bType: BuildingType = b === 'any' ? 'warehouse' : b;
        next = {
          ...next,
          board: next.board.map((c) =>
            c.id === emptyCell.id
              ? {
                  ...c,
                  building: {
                    id: `bld-${entitySeq++}`,
                    ownerId: playerId,
                    type: bType,
                    tokens: [],
                  },
                }
              : c
          ),
        };
      }
    }
    next = {
      ...next,
      players: next.players.map((p) =>
        p.id === playerId
          ? {
              ...p,
              drugsTrack: Math.min(15, p.drugsTrack + (r.drugs ?? 0)),
              weaponsTrack: Math.min(15, p.weaponsTrack + (r.weapons ?? 0)),
            }
          : p
      ),
    };
    if (r.corruption) next = grantCorruption(next, playerId, r.corruption);
  } else if (r.type === 'claim_role') {
    // Award a vacant role or one matching player's objective
    const p = next.players[playerId];
    const wantedRole: RoleType =
      p.objectives[1] === 'role_mayor'
        ? 'mayor'
        : p.objectives[1] === 'role_commissioner'
        ? 'commissioner'
        : 'godfather';
    next = assignRoleDirect(next, wantedRole, playerId);
    next = {
      ...next,
      players: next.players.map((pl) =>
        pl.id === playerId
          ? {
              ...pl,
              drugsTrack: Math.min(15, pl.drugsTrack + (r.drugs ?? 0)),
              weaponsTrack: Math.min(15, pl.weaponsTrack + (r.weapons ?? 0)),
            }
          : pl
      ),
    };
  } else if (r.type === 'fill_warehouses') {
    const p = next.players[playerId];
    const prefToken: ResourceType =
      p.objectives[0] === 'hostages_7'
        ? 'hostage'
        : p.objectives[0] === 'weapons_stock_6'
        ? 'weapon'
        : 'drug';
    while (getPlayerFreeWarehouseSlots(next, playerId) > 0) {
      const res = addTokenToPlayerWarehouse(next, playerId, prefToken);
      if (!res.added) break;
      next = res.state;
      if (prefToken === 'hostage') next = grantCorruption(next, playerId, 1);
      else if (prefToken === 'drug') {
        next = {
          ...next,
          players: next.players.map((pl) =>
            pl.id === playerId ? { ...pl, drugsTrack: Math.min(15, pl.drugsTrack + 1) } : pl
          ),
        };
      } else {
        next = {
          ...next,
          players: next.players.map((pl) =>
            pl.id === playerId ? { ...pl, weaponsTrack: Math.min(15, pl.weaponsTrack + 1) } : pl
          ),
        };
      }
    }
  } else if (r.type === 'team_sell_bonus') {
    const teamId = next.players[playerId].teamId;
    for (const pl of next.players) {
      if (pl.teamId !== teamId) continue;
      const stock = getPlayerStock(next, pl.id);
      for (let i = 0; i < stock.drug; i++) {
        next = removeTokenFromPlayerWarehouse(next, pl.id, 'drug').state;
      }
      for (let i = 0; i < stock.weapon; i++) {
        next = removeTokenFromPlayerWarehouse(next, pl.id, 'weapon').state;
      }
      for (let i = 0; i < stock.hostage; i++) {
        next = removeTokenFromPlayerWarehouse(next, pl.id, 'hostage').state;
      }
      next = {
        ...next,
        players: next.players.map((m) =>
          m.id === pl.id
            ? {
                ...m,
                drugsTrack: Math.min(15, m.drugsTrack + stock.drug * 2),
                weaponsTrack: Math.min(15, m.weaponsTrack + stock.weapon * 2),
              }
            : m
        ),
      };
      if (stock.hostage > 0) next = grantCorruption(next, pl.id, stock.hostage * 2);
    }
  } else if (r.type === 'free_heist_or_casino') {
    if (r.corruption) next = grantCorruption(next, playerId, r.corruption);
    const bonusCell = next.board.find((c) => c.venue && c.venue.tier <= r.maxTier);
    if (bonusCell && bonusCell.venue) {
      const bv = bonusCell.venue;
      const teamId = next.players[playerId].teamId;
      next = {
        ...next,
        teams: next.teams.map((tm) =>
          tm.id === teamId
            ? {
                ...tm,
                banksRobbed: bv.kind === 'bank' ? [...tm.banksRobbed, bv] : tm.banksRobbed,
                casinosControlled:
                  bv.kind === 'casino' ? [...tm.casinosControlled, bv] : tm.casinosControlled,
              }
            : tm
        ),
        board: next.board.map((c) => (c.id === bonusCell.id ? { ...c, venue: null } : c)),
      };
      // Refill bonus slot with tier 2 or 1
      const deckMap = bv.kind === 'bank' ? next.bankDecks : next.casinoDecks;
      const refill = deckMap[2][0] ?? deckMap[1][0] ?? null;
      if (refill) {
        const tier = refill.tier;
        const updatedDeck = deckMap[tier].slice(1);
        next = {
          ...next,
          bankDecks: bv.kind === 'bank' ? { ...next.bankDecks, [tier]: updatedDeck } : next.bankDecks,
          casinoDecks:
            bv.kind === 'casino' ? { ...next.casinoDecks, [tier]: updatedDeck } : next.casinoDecks,
          board: next.board.map((c) => (c.id === bonusCell.id ? { ...c, venue: refill } : c)),
        };
      }
    }
  }

  return next;
}

export function chooseVenueReplacementTier(state: GameState, tier: 1 | 2 | 3): GameState {
  if (state.phase !== 'action_venue' || !state.pending.awaitingReplacementSlot) return state;
  const { cellId, kind } = state.pending.awaitingReplacementSlot;
  const decks = kind === 'bank' ? state.bankDecks : state.casinoDecks;
  const chosenTier: 1 | 2 | 3 =
    decks[tier].length > 0 ? tier : decks[2].length > 0 ? 2 : decks[1].length > 0 ? 1 : 3;
  const replacement = decks[chosenTier][0] ?? null;

  const next: GameState = {
    ...state,
    bankDecks:
      kind === 'bank' && replacement
        ? { ...state.bankDecks, [chosenTier]: state.bankDecks[chosenTier].slice(1) }
        : state.bankDecks,
    casinoDecks:
      kind === 'casino' && replacement
        ? { ...state.casinoDecks, [chosenTier]: state.casinoDecks[chosenTier].slice(1) }
        : state.casinoDecks,
    board: state.board.map((c) => (c.id === cellId ? { ...c, venue: replacement } : c)),
  };

  // Now let each player who had pawns on this completed Bank/Casino pick where their pawns move!
  const relocOwners = next.pending.venueRelocateOwnerQueue ?? [];
  const movablePawnIds = next.pending.movablePawnIds ?? [];
  if (relocOwners.length > 0 && movablePawnIds.length > 0) {
    const firstMoverId = relocOwners[0];
    const firstPawn = next.pawns.find(
      (pw) => pw.ownerId === firstMoverId && movablePawnIds.includes(pw.id)
    );
    return maybeSetPrivacyCurtain(state, {
      ...next,
      phase: 'action_venue_relocate',
      pending: {
        ...next.pending,
        awaitingReplacementSlot: undefined,
        movingPlayerQueue: relocOwners,
        selectedPawnId: firstPawn?.id ?? null,
      },
    });
  }

  // Fallback if somehow no pawns were on the tile: check remaining originally eligible venues
  const actorTeam = next.players[next.pending.actorId].teamId;
  const candidateSet = new Set(next.pending.remainingVenueCandidates ?? []);
  const remainingEligible =
    candidateSet.size > 0
      ? getEligibleVenueCells(next, actorTeam, kind).filter((id) => candidateSet.has(id))
      : [];

  if (remainingEligible.length > 0) {
    return maybeSetPrivacyCurtain(state, {
      ...next,
      pending: {
        ...next.pending,
        awaitingReplacementSlot: undefined,
        movablePawnIds: undefined,
        venueRelocateOwnerQueue: undefined,
        venueRelocateCellId: undefined,
        venueRelocateName: undefined,
        remainingVenueCandidates: undefined,
        eligibleVenueCells: remainingEligible,
      },
    });
  }

  return maybeSetPrivacyCurtain(
    state,
    continuePendingFlow({
      ...next,
      pending: {
        ...next.pending,
        awaitingReplacementSlot: undefined,
        movablePawnIds: undefined,
        venueRelocateOwnerQueue: undefined,
        venueRelocateCellId: undefined,
        venueRelocateName: undefined,
        remainingVenueCandidates: undefined,
        eligibleVenueCells: [],
      },
    })
  );
}

export function finishVenuePhase(state: GameState): GameState {
  if (state.phase !== 'action_venue') return state;
  return maybeSetPrivacyCurtain(
    state,
    continuePendingFlow({
      ...state,
      pending: {
        ...state.pending,
        eligibleVenueCells: [],
        awaitingReplacementSlot: undefined,
        movablePawnIds: undefined,
        venueRelocateOwnerQueue: undefined,
        venueRelocateCellId: undefined,
        venueRelocateName: undefined,
        remainingVenueCandidates: undefined,
      },
    })
  );
}

/**
 * SYMBOL RESOLVERS: Dynamite, War, Reroll
 */
export function resolveDynamite(state: GameState, targetCellId: string | 'skip'): GameState {
  if (state.phase !== 'symbol_dynamite') return state;
  const cur = state.pending.symbolQueue?.[0];
  if (!cur) return continuePendingFlow(state);

  let next = state;
  if (targetCellId !== 'skip') {
    const cell = next.board.find((c) => c.id === targetCellId);
    if (
      cell?.building &&
      next.players[cell.building.ownerId].teamId !== next.players[cur.playerId].teamId
    ) {
      const lostTokens = cell.building.tokens;
      const supply = { ...next.supply };
      for (const tok of lostTokens) {
        if (tok === 'drug') supply.drugs++;
        else if (tok === 'weapon') supply.weapons++;
        else supply.hostages++;
      }
      const victimName = next.players[cell.building.ownerId].name;
      next = {
        ...next,
        supply,
        board: next.board.map((c) => (c.id === targetCellId ? { ...c, building: null } : c)),
      };
      next = addLog(
        next,
        {
          en: `DYNAMITE! ${next.players[cur.playerId].name} blew up ${victimName}'s building at (${targetCellId})!`,
          fr: `DYNAMITE ! ${next.players[cur.playerId].name} détruit le bâtiment de ${victimName} en (${targetCellId}) !`,
        },
        'symbol'
      );
    }
  }

  return maybeSetPrivacyCurtain(
    state,
    continuePendingFlow({
      ...next,
      pending: { ...next.pending, symbolQueue: (next.pending.symbolQueue ?? []).slice(1) },
    })
  );
}

export function resolveWar(state: GameState, targetPlayerId: number | 'skip'): GameState {
  if (state.phase !== 'symbol_war') return state;
  const cur = state.pending.symbolQueue?.[0];
  if (!cur) return continuePendingFlow(state);

  let next = state;
  if (targetPlayerId !== 'skip') {
    next = removeCorruption(next, targetPlayerId, 2);
    next = addLog(
      next,
      {
        en: `WAR! ${next.players[cur.playerId].name} stripped 2 Corruption from ${next.players[targetPlayerId].name}.`,
        fr: `GUERRE ! ${next.players[cur.playerId].name} retire 2 Corruption à ${next.players[targetPlayerId].name}.`,
      },
      'symbol'
    );
  }

  return maybeSetPrivacyCurtain(
    state,
    continuePendingFlow({
      ...next,
      pending: { ...next.pending, symbolQueue: (next.pending.symbolQueue ?? []).slice(1) },
    })
  );
}

export function resolveReroll(state: GameState, discardCardIds: string[]): GameState {
  const isEvent =
    state.phase === 'event_resolve' && state.pending.currentEvent === 'friendly_negotiation';
  if (state.phase !== 'symbol_reroll' && !isEvent) return state;

  const playerId = isEvent
    ? state.pending.eventPlayerQueue?.[0]
    : state.pending.symbolQueue?.[0]?.playerId;
  if (playerId === undefined) return isEvent ? finishEndOfRound(state) : continuePendingFlow(state);

  let next = state;
  const player = next.players[playerId];
  const toDiscard = player.hand.filter((c) => discardCardIds.includes(c.id));
  const kept = player.hand.filter((c) => !discardCardIds.includes(c.id));

  const drawCount = isEvent
    ? Math.max(0, MAX_HAND_SIZE - kept.length)
    : Math.min(toDiscard.length, Math.max(0, MAX_HAND_SIZE - kept.length));

  if (toDiscard.length > 0 || drawCount > 0) {
    next = {
      ...next,
      actionDiscard: [...next.actionDiscard, ...toDiscard],
    };
    const drawRes = drawActionCards(next, drawCount);
    next = {
      ...drawRes.state,
      players: drawRes.state.players.map((p) =>
        p.id === playerId ? { ...p, hand: [...kept, ...drawRes.drawn] } : p
      ),
    };
    next = addLog(next, {
      en: `${player.name} cycled ${toDiscard.length} card(s).`,
      fr: `${player.name} a défaussé et repioché ${toDiscard.length} carte(s).`,
    });
  }

  if (isEvent) {
    const rest = (next.pending.eventPlayerQueue ?? []).slice(1);
    if (rest.length > 0) {
      return maybeSetPrivacyCurtain(state, {
        ...next,
        pending: { ...next.pending, eventPlayerQueue: rest },
      });
    }
    return maybeSetPrivacyCurtain(state, finishEndOfRound(next));
  }

  return maybeSetPrivacyCurtain(
    state,
    continuePendingFlow({
      ...next,
      pending: { ...next.pending, symbolQueue: (next.pending.symbolQueue ?? []).slice(1) },
    })
  );
}

/**
 * BLIND-BID ELECTIONS
 * Stage 0 (election_unlock): 1-time secret table pot vote (>= 5 Corruption combined across table; ALL tokens discarded pass or fail!).
 * Stage 1..3 (election_bid): If unlocked, contest Mayor -> Commissioner -> Godfather with remaining Corruption.
 */
function startElectionPhase(
  state: GameState,
  returnPhase: 'beat_play' | 'end_of_round'
): GameState {
  const queue = state.players.map((p) => p.id);
  const next: GameState = {
    ...state,
    phase: 'election_unlock',
    pending: {
      ...state.pending,
      electionRoleIndex: 0,
      electionBids: {},
      electionBidderQueue: queue,
      electionWinnerTeam: null,
      electionRoleRecipient: undefined,
      electionReturnPhase: returnPhase,
    },
  };
  return addLog(
    next,
    {
      en: `ELECTIONS TRIGGERED! Secret Unlock Vote: combined table pot must reach ≥ ${ELECTION_UNLOCK_THRESHOLD} Corruption (all tokens discarded) to corrupt City Hall!`,
      fr: `ÉLECTIONS DÉCLENCHÉES ! Vote secret de déblocage : le pot total de la table doit atteindre ≥ ${ELECTION_UNLOCK_THRESHOLD} Corruption (tous les jetons défaussés) !`,
    },
    'election'
  );
}

export function submitElectionUnlockBid(state: GameState, amount: number): GameState {
  if (state.phase !== 'election_unlock') return state;
  const bidderId = state.pending.electionBidderQueue?.[0];
  if (bidderId === undefined) return state;

  const player = state.players[bidderId];
  const clamped = Math.max(0, Math.min(player.corruption, Math.floor(amount)));
  const bids = { ...(state.pending.electionBids ?? {}), [bidderId]: clamped };
  const rest = (state.pending.electionBidderQueue ?? []).slice(1);

  if (rest.length > 0) {
    return maybeSetPrivacyCurtain(state, {
      ...state,
      pending: { ...state.pending, electionBids: bids, electionBidderQueue: rest },
    });
  }

  // All unlock contributions revealed! Discard EVERY committed Corruption token (pass or fail!).
  let next = state;
  let tablePot = 0;
  for (const [pidStr, bid] of Object.entries(bids)) {
    const pid = Number(pidStr);
    if (bid > 0) {
      next = removeCorruption(next, pid, bid);
      tablePot += bid;
    }
  }

  if (tablePot < ELECTION_UNLOCK_THRESHOLD) {
    next = addLog(
      next,
      {
        en: `ELECTION CANCELLED! Table pot only reached ${tablePot}/${ELECTION_UNLOCK_THRESHOLD} Corruption — honest citizens kept City Hall clean (all ${tablePot} token(s) lost).`,
        fr: `ÉLECTIONS ANNULÉES ! Le pot n'a atteint que ${tablePot}/${ELECTION_UNLOCK_THRESHOLD} Corruption — les citoyens honnêtes gardent la Mairie (${tablePot} jeton(s) perdu(s)).`,
      },
      'election'
    );
    const cleaned: GameState = {
      ...next,
      pending: {
        ...next.pending,
        electionBids: {},
        electionBidderQueue: undefined,
        electionWinnerTeam: null,
        electionRoleRecipient: undefined,
      },
    };
    if (cleaned.pending.electionReturnPhase === 'end_of_round') {
      return maybeSetPrivacyCurtain(state, finishEndOfRound(cleaned));
    }
    return maybeSetPrivacyCurtain(state, continuePendingFlow(cleaned));
  }

  // Table pot >= 5! City Hall is corrupted -> unlock all 3 role auctions (Mayor -> Commissioner -> Godfather)!
  next = addLog(
    next,
    {
      en: `CITY HALL CORRUPTED! Table pot hit ${tablePot}/${ELECTION_UNLOCK_THRESHOLD} Corruption — Elections unlocked for Mayor, Commissioner & Godfather!`,
      fr: `MAIRIE CORROMPUE ! Le pot atteint ${tablePot}/${ELECTION_UNLOCK_THRESHOLD} Corruption — les Élections s'ouvrent pour Maire, Commissaire et Parrain !`,
    },
    'election'
  );
  return maybeSetPrivacyCurtain(state, {
    ...next,
    phase: 'election_bid',
    pending: {
      ...next.pending,
      electionRoleIndex: 0,
      electionBids: {},
      electionBidderQueue: next.players.map((p) => p.id),
      electionWinnerTeam: null,
      electionRoleRecipient: undefined,
    },
  });
}

export function submitElectionBid(state: GameState, amount: number): GameState {
  if (state.phase !== 'election_bid') return state;
  const bidderId = state.pending.electionBidderQueue?.[0];
  if (bidderId === undefined) return state;

  const player = state.players[bidderId];
  const clamped = Math.max(0, Math.min(player.corruption, Math.floor(amount)));
  const bids = { ...(state.pending.electionBids ?? {}), [bidderId]: clamped };
  const rest = (state.pending.electionBidderQueue ?? []).slice(1);

  if (rest.length > 0) {
    return maybeSetPrivacyCurtain(state, {
      ...state,
      pending: { ...state.pending, electionBids: bids, electionBidderQueue: rest },
    });
  }

  // All bids submitted! Spend all committed corruption tokens and tally by team.
  let next = state;
  const teamTotals: Record<number, number> = {};
  for (const tm of next.teams) teamTotals[tm.id] = 0;

  for (const [pidStr, bid] of Object.entries(bids)) {
    const pid = Number(pidStr);
    if (bid > 0) {
      next = removeCorruption(next, pid, bid);
      teamTotals[next.players[pid].teamId] += bid;
    }
  }

  const roleIdx = next.pending.electionRoleIndex ?? 0;
  const role = ROLE_ORDER[roleIdx];

  // Determine unique highest bidder team
  const sorted = Object.entries(teamTotals).sort((a, b) => b[1] - a[1]);
  const topScore = sorted[0]?.[1] ?? 0;
  const isTie = sorted.length > 1 && sorted[0][1] === sorted[1][1];

  if (topScore === 0 || isTie) {
    next = addLog(
      next,
      {
        en: `${ROLE_META[role].title.en} election ended in a tie (${topScore}) — role remains unchanged/unassigned.`,
        fr: `Élection (${ROLE_META[role].title.fr}) : égalité (${topScore}) — le rôle n'est pas attribué.`,
      },
      'election'
    );
    return maybeSetPrivacyCurtain(state, advanceElectionRole(next));
  }

  const winnerTeamId = Number(sorted[0][0]) as TeamId;
  const winnerTeam = next.teams.find((tm) => tm.id === winnerTeamId)!;

  next = addLog(
    next,
    {
      en: `${winnerTeam.name.en} won ${ROLE_META[role].title.en} with ${topScore} Corruption!`,
      fr: `${winnerTeam.name.fr} remporte ${ROLE_META[role].title.fr} avec ${topScore} Corruption !`,
    },
    'election'
  );

  return maybeSetPrivacyCurtain(state, {
    ...next,
    phase: 'election_assign',
    pending: {
      ...next.pending,
      electionBids: bids,
      electionWinnerTeam: winnerTeamId,
    },
  });
}

function assignRoleDirect(state: GameState, role: RoleType, playerId: number): GameState {
  const prevHolder = state.roles[role];
  let next: GameState = {
    ...state,
    roles: { ...state.roles, [role]: playerId },
  };

  if (role === 'godfather') {
    if (prevHolder !== null && prevHolder !== playerId) {
      // Previous Godfather loses bonus pawn
      const bonusPawn = next.pawns.find((pw) => pw.ownerId === prevHolder && pw.isGodfatherBonus);
      if (bonusPawn) {
        next = { ...next, pawns: next.pawns.filter((pw) => pw.id !== bonusPawn.id) };
      }
    }
    const alreadyHasBonus = next.pawns.some((pw) => pw.ownerId === playerId && pw.isGodfatherBonus);
    if (!alreadyHasBonus) {
      next = {
        ...next,
        pawns: [
          ...next.pawns,
          { id: `pawn-gf-${entitySeq++}`, ownerId: playerId, cellId: '0-0', isGodfatherBonus: true },
        ],
      };
    }
  }
  return next;
}

export function assignElectionRole(state: GameState, recipientPlayerId: number): GameState {
  if (state.phase !== 'election_assign') return state;
  const roleIdx = state.pending.electionRoleIndex ?? 0;
  const role = ROLE_ORDER[roleIdx];

  let next = assignRoleDirect(state, role, recipientPlayerId);
  next = addLog(
    next,
    {
      en: `${next.players[recipientPlayerId].name} is now ${ROLE_META[role].title.en}!`,
      fr: `${next.players[recipientPlayerId].name} devient ${ROLE_META[role].title.fr} !`,
    },
    'election'
  );

  next = evaluateObjectivesAndVictory(next);
  if (next.phase === 'game_over') return next;

  if (role === 'godfather') {
    // Godfather bonus pawn already granted; move on to end of elections
    return maybeSetPrivacyCurtain(state, advanceElectionRole(next));
  }

  // Mayor or Commissioner gets to use their immediate power!
  return maybeSetPrivacyCurtain(state, {
    ...next,
    phase: 'election_power',
    pending: {
      ...next.pending,
      electionRoleRecipient: recipientPlayerId,
    },
  });
}

export function resolveElectionPower(
  state: GameState,
  payload:
    | { kind: 'skip' }
    | { kind: 'mayor'; targetPlayerId: number; pile: 'A' | 'B' }
    | { kind: 'commissioner'; tokens: ResourceType[]; cellId?: string }
): GameState {
  if (state.phase !== 'election_power') return state;
  const roleIdx = state.pending.electionRoleIndex ?? 0;
  const role = ROLE_ORDER[roleIdx];
  const actorId = state.pending.electionRoleRecipient ?? 0;
  let next = state;

  if (payload.kind === 'mayor' && role === 'mayor') {
    const pool = payload.pile === 'A' ? [...next.unusedObjectivesA] : [...next.unusedObjectivesB];
    const target = next.players[payload.targetPlayerId];
    const slot = payload.pile === 'A' ? 0 : 1;
    const oldObj = target.objectives[slot];
    const alreadyDone =
      (target.completedObjectiveSlots?.[slot] ?? false) ||
      getObjectiveProgress(next, target.id, oldObj).completed;
    if (pool.length > 0 && !alreadyDone) {
      const newObj = pool.shift()!;
      pool.push(oldObj);
      const updatedObjs: [ObjectiveId, ObjectiveId] =
        slot === 0 ? [newObj, target.objectives[1]] : [target.objectives[0], newObj];

      next = {
        ...next,
        unusedObjectivesA: payload.pile === 'A' ? pool : next.unusedObjectivesA,
        unusedObjectivesB: payload.pile === 'B' ? pool : next.unusedObjectivesB,
        players: next.players.map((p) =>
          p.id === payload.targetPlayerId ? { ...p, objectives: updatedObjs } : p
        ),
      };
      next = addLog(
        next,
        {
          en: `Mayor ${next.players[actorId].name} replaced ${target.name}'s incomplete Pile ${payload.pile} objective!`,
          fr: `La Maire ${next.players[actorId].name} a remplacé l'objectif non accompli (Pile ${payload.pile}) de ${target.name} !`,
        },
        'election'
      );
    }
  } else if (payload.kind === 'commissioner' && role === 'commissioner') {
    const chosen = payload.tokens.slice(0, WAREHOUSE_CAPACITY);
    const requestedCell = payload.cellId
      ? next.board.find((c) => c.id === payload.cellId && c.kind === 'empty' && !c.building)
      : undefined;
    const targetEmpty =
      requestedCell ?? next.board.find((c) => c.kind === 'empty' && !c.building);

    if (targetEmpty) {
      const nextSupply = { ...next.supply };
      const stocked: ResourceType[] = [];
      for (const tok of chosen) {
        const key = tok === 'drug' ? 'drugs' : tok === 'weapon' ? 'weapons' : 'hostages';
        if (nextSupply[key] > 0) nextSupply[key] -= 1;
        stocked.push(tok);
      }
      const newWh: Building = {
        id: `bld-${entitySeq++}`,
        ownerId: actorId,
        type: 'warehouse',
        tokens: stocked,
      };
      next = {
        ...next,
        supply: nextSupply,
        board: next.board.map((c) =>
          c.id === targetEmpty.id ? { ...c, building: newWh } : c
        ),
      };
      next = addLog(
        next,
        {
          en: `Commissioner ${next.players[actorId].name} built a brand-new Warehouse at (${targetEmpty.id}) filled with ${stocked.length} chosen token(s)!`,
          fr: `La Commissaire ${next.players[actorId].name} a bâti un nouvel Entrepôt en (${targetEmpty.id}) rempli de ${stocked.length} jeton(s) au choix !`,
        },
        'election'
      );
    } else {
      // Rare fallback if zero empty lots remain on the entire board: fill emptiest existing Warehouse
      let added = 0;
      const queue = [...chosen];
      const whCells = next.board
        .filter((c) => c.building && c.building.ownerId === actorId && c.building.type === 'warehouse')
        .sort((a, b) => a.building!.tokens.length - b.building!.tokens.length);
      const targetWhId = whCells[0]?.id;
      if (targetWhId) {
        next = {
          ...next,
          board: next.board.map((c) => {
            if (c.id === targetWhId && c.building) {
              const toks = [...c.building.tokens];
              while (toks.length < WAREHOUSE_CAPACITY && queue.length > 0) {
                toks.push(queue.shift()!);
                added++;
              }
              return { ...c, building: { ...c.building, tokens: toks } };
            }
            return c;
          }),
        };
      }
      next = addLog(
        next,
        {
          en: `Commissioner ${next.players[actorId].name} stocked ${added} free contraband token(s) into a Warehouse!`,
          fr: `La Commissaire ${next.players[actorId].name} a rempli 1 Entrepôt avec ${added} jeton(s) gratuits !`,
        },
        'election'
      );
    }
  }

  next = evaluateObjectivesAndVictory(next);
  if (next.phase === 'game_over') return next;
  return maybeSetPrivacyCurtain(state, advanceElectionRole(next));
}

function advanceElectionRole(state: GameState): GameState {
  const nextRoleIdx = (state.pending.electionRoleIndex ?? 0) + 1;
  if (nextRoleIdx < ROLE_ORDER.length) {
    return {
      ...state,
      phase: 'election_bid',
      pending: {
        ...state.pending,
        electionRoleIndex: nextRoleIdx,
        electionBids: {},
        electionBidderQueue: state.players.map((p) => p.id),
        electionWinnerTeam: null,
        electionRoleRecipient: undefined,
      },
    };
  }

  // Election finished! Return to caller
  if (state.pending.electionReturnPhase === 'end_of_round') {
    return finishEndOfRound(state);
  }
  return continuePendingFlow(state);
}

/**
 * END OF ROUND & EVENT CARDS
 */
function runEndOfRound(state: GameState): GameState {
  let next = state;

  // Discard all played cards & draw 2 per player
  const playedCards: ActionCard[] = [];
  for (const p of next.players) {
    for (const pc of p.playedThisRound) playedCards.push(pc.card);
  }
  next = {
    ...next,
    actionDiscard: [...next.actionDiscard, ...playedCards],
    players: next.players.map((p) => ({ ...p, playedThisRound: [] })),
    roundSymbolCounts: { dynamite: 0, vehicle: 0, war: 0, elections: 0, reroll: 0 },
    triggeredSymbolsThisRound: [],
    playedCardsThisRound: [],
  };

  for (let i = 0; i < next.players.length; i++) {
    const canDraw = Math.min(2, Math.max(0, MAX_HAND_SIZE - next.players[i].hand.length));
    if (canDraw > 0) {
      const drawRes = drawActionCards(next, canDraw);
      next = {
        ...drawRes.state,
        players: drawRes.state.players.map((p) =>
          p.id === i ? { ...p, hand: [...p.hand, ...drawRes.drawn] } : p
        ),
      };
    }
  }

  // Draw 1 Event card
  let eDeck = [...next.eventDeck];
  let eDiscard = [...next.eventDiscard];
  if (eDeck.length === 0) {
    eDeck = shuffle(eDiscard.length > 0 ? eDiscard : createInitialEventDeck());
    eDiscard = [];
  }
  const eventId = eDeck.shift()!;
  eDiscard.push(eventId);
  next = { ...next, eventDeck: eDeck, eventDiscard: eDiscard };

  const evDef = EVENT_CARDS[eventId];
  next = addLog(
    next,
    {
      en: `EVENT: ${evDef.title.en} — ${evDef.description.en}`,
      fr: `ÉVÉNEMENT : ${evDef.title.fr} — ${evDef.description.fr}`,
    },
    'event'
  );

  // Instant Events
  if (eventId === 'economic_crisis') {
    const newPawns: Pawn[] = [];
    const updatedPlayers = next.players.map((p) => {
      const basePawns = next.pawns.filter((pw) => pw.ownerId === p.id && !pw.isGodfatherBonus).length;
      if (basePawns < 4) {
        newPawns.push({ id: `pawn-ev-${entitySeq++}`, ownerId: p.id, cellId: '0-0' });
        return { ...p, maxPawns: Math.min(4, p.maxPawns + 1) };
      }
      return p;
    });
    next = { ...next, players: updatedPlayers, pawns: [...next.pawns, ...newPawns] };
    return finishEndOfRound(next);
  }

  if (eventId === 'season_change') {
    next = {
      ...next,
      eventDeck: shuffle([...next.eventDeck, ...next.eventDiscard]),
      eventDiscard: [],
    };
    return finishEndOfRound(next);
  }

  if (eventId === 'elections_event') {
    return startElectionPhase(next, 'end_of_round');
  }

  // Interactive Events (construction_boom, friendly_negotiation, weekend)
  const queue: number[] = [];
  for (let off = 0; off < next.players.length; off++) {
    queue.push((next.firstPlayerIndex + off) % next.players.length);
  }
  const firstPawn = next.pawns.find((pw) => pw.ownerId === queue[0]);

  return {
    ...next,
    phase: 'event_resolve',
    pending: {
      actorId: queue[0],
      remainingCards: [],
      currentEvent: eventId,
      eventPlayerQueue: queue,
      selectedPawnId: eventId === 'weekend' ? firstPawn?.id ?? null : null,
    },
  };
}

function finishEndOfRound(rawState: GameState): GameState {
  const state = evaluateObjectivesAndVictory(rawState);
  if (state.phase === 'game_over') return state;

  const nextFirst = (state.firstPlayerIndex + 1) % state.players.length;
  const next: GameState = {
    ...state,
    round: state.round + 1,
    beat: 1,
    firstPlayerIndex: nextFirst,
    currentTurnOffset: 0,
    phase: 'beat_play',
    pending: { actorId: nextFirst, remainingCards: [] },
  };
  return addLog(
    next,
    {
      en: `Round ${next.round} begins! First player: ${next.players[nextFirst].name}.`,
      fr: `Début de la manche ${next.round} ! Premier joueur : ${next.players[nextFirst].name}.`,
    },
    'info'
  );
}
