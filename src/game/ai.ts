import {
  assignElectionRole,
  chooseCardOrder,
  chooseVenueReplacementTier,
  executeVenueAction,
  finishMovingPawns,
  finishVenuePhase,
  getEligibleVenueCells,
  getInteractivePlayerId,
  getObjectiveProgress,
  getPlayerFreeWarehouseSlots,
  getPlayerStock,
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
} from './engine';
import { ELECTION_UNLOCK_THRESHOLD } from './data';
import { ActionCard, ActionType, BuildingType, GameState, ObjectiveId } from './types';

function wantsDrugs(objA: ObjectiveId, objB: ObjectiveId): boolean {
  return (
    objA === 'drugs_stock_6' ||
    objA === 'drugs_track_10' ||
    objA === 'balanced_stock_2each' ||
    objB === 'casinos_3' ||
    objB === 'big_jack_3star'
  );
}

function wantsWeapons(objA: ObjectiveId, objB: ObjectiveId): boolean {
  return (
    objA === 'weapons_stock_6' ||
    objA === 'weapons_track_10' ||
    objA === 'balanced_stock_2each' ||
    objB === 'banks_3' ||
    objB === 'big_bank_3star'
  );
}

function wantsHostagesOrCorruption(objA: ObjectiveId, objB: ObjectiveId): boolean {
  return (
    objA === 'hostages_7' ||
    objA === 'corruption_10' ||
    objA === 'balanced_stock_2each' ||
    objB === 'role_mayor' ||
    objB === 'role_commissioner' ||
    objB === 'role_godfather'
  );
}

function scoreAction(state: GameState, playerId: number, action: ActionType): number {
  const player = state.players[playerId];
  const [objA, objB] = player.objectives;
  const stock = getPlayerStock(state, playerId);
  const freeSlots = getPlayerFreeWarehouseSlots(state, playerId);
  const myPawns = state.pawns.filter((pw) => pw.ownerId === playerId);
  const teamIds = new Set(
    state.players.filter((p) => p.teamId === player.teamId).map((p) => p.id)
  );

  if (action === 'heist') {
    const elig = getEligibleVenueCells(state, player.teamId, 'bank');
    if (elig.length > 0) return wantsWeapons(objA, objB) ? 100 : 80;
    return 2;
  }
  if (action === 'casino') {
    const elig = getEligibleVenueCells(state, player.teamId, 'casino');
    if (elig.length > 0) return wantsDrugs(objA, objB) ? 100 : 80;
    return 2;
  }
  if (action === 'produce') {
    const labsReady = state.board.filter(
      (c) =>
        c.building &&
        teamIds.has(c.building.ownerId) &&
        (c.building.type === 'drug_lab' || c.building.type === 'weapons_factory') &&
        state.pawns.some((pw) => pw.cellId === c.id && pw.ownerId === c.building!.ownerId)
    ).length;
    if (labsReady > 0 && freeSlots > 0) return 75 + labsReady * 10;
    return 4;
  }
  if (action === 'kidnap') {
    const resIds = new Set(state.board.filter((c) => c.kind === 'residence').map((c) => c.id));
    const onRes = state.pawns.filter((pw) => teamIds.has(pw.ownerId) && resIds.has(pw.cellId)).length;
    if (onRes > 0 && freeSlots > 0) {
      return wantsHostagesOrCorruption(objA, objB) ? 82 : 52;
    }
    return 4;
  }
  if (action === 'sell') {
    const resIds = new Set(state.board.filter((c) => c.kind === 'residence').map((c) => c.id));
    const myOnRes = myPawns.some((pw) => resIds.has(pw.cellId));
    const totalStock = stock.drug + stock.weapon + stock.hostage;
    if (myOnRes && totalStock >= 2) {
      const keepStock =
        objA === 'hostages_7' || objA === 'drugs_stock_6' || objA === 'weapons_stock_6';
      return keepStock ? 20 : 72;
    }
    return 5;
  }
  if (action === 'build') {
    const onEmpty = myPawns.some((pw) => {
      const c = state.board.find((x) => x.id === pw.cellId);
      return c?.kind === 'empty' && !c.building;
    });
    if (onEmpty) return 68;
    return 5;
  }
  if (action === 'move') {
    return 45;
  }
  return 10;
}

function chooseTargetCellsForPawns(state: GameState, playerId: number): string[] {
  const player = state.players[playerId];
  const [objA, objB] = player.objectives;
  const doneB = player.completedObjectiveSlots?.[1] ?? false;
  const myPawns = state.pawns.filter((pw) => pw.ownerId === playerId);
  const freeSlots = getPlayerFreeWarehouseSlots(state, playerId);
  const stock = getPlayerStock(state, playerId);
  const myWarehouses = state.board.filter(
    (c) => c.building?.ownerId === playerId && c.building.type === 'warehouse'
  ).length;
  const myLabs = state.board.filter(
    (c) =>
      c.building?.ownerId === playerId &&
      (c.building.type === 'drug_lab' || c.building.type === 'weapons_factory')
  );

  const residences = state.board.filter((c) => c.kind === 'residence');
  const emptyPlots = state.board.filter((c) => c.kind === 'empty' && !c.building);
  const banks = state.board
    .filter((c) => c.kind === 'bank' && c.venue)
    .sort((a, b) => a.venue!.tier - b.venue!.tier);
  const casinos = state.board
    .filter((c) => c.kind === 'casino' && c.venue)
    .sort((a, b) => a.venue!.tier - b.venue!.tier);
  const bigBank = banks.find((c) => c.venue?.tier === 3);
  const bigJack = casinos.find((c) => c.venue?.tier === 3);

  const teamMembers = state.players.filter((p) => p.teamId === player.teamId);
  const teamWpn = teamMembers.reduce((sum, p) => sum + p.weaponsTrack, 0);
  const teamDrg = teamMembers.reduce((sum, p) => sum + p.drugsTrack, 0);
  const teamCorr = teamMembers.reduce((sum, p) => sum + p.corruption, 0);
  const partner = teamMembers.find((p) => p.id !== playerId);
  const partnerOnBigBank =
    !!partner &&
    !!bigBank &&
    state.pawns.some((pw) => pw.ownerId === partner.id && pw.cellId === bigBank.id);
  const partnerOnBigJack =
    !!partner &&
    !!bigJack &&
    state.pawns.some((pw) => pw.ownerId === partner.id && pw.cellId === bigJack.id);

  const rushBigBank = (!doneB && objB === 'big_bank_3star') || partnerOnBigBank;
  const rushBigJack = (!doneB && objB === 'big_jack_3star') || partnerOnBigJack;
  const rush3Banks = !doneB && objB === 'banks_3';
  const rush3Casinos = !doneB && objB === 'casinos_3';

  const desired: string[] = [];

  // Big Bank / Big Jack 2-in-1 rush strategy (with teammate signal reading!)
  if (rushBigBank && bigBank) {
    const teamWpnStock = teamMembers.reduce((sum, p) => sum + getPlayerStock(state, p.id).weapon, 0);
    if (teamWpn >= 7 && teamCorr >= 4 && teamWpnStock >= 1) {
      for (let i = 0; i < myPawns.length; i++) desired.push(bigBank.id);
      return myPawns.map((_, i) => desired[i % desired.length] ?? '0-0');
    }
    if (teamWpn >= 5 && teamCorr >= 2) desired.push(bigBank.id);
    const myWpnFact = myLabs.find((c) => c.building?.type === 'weapons_factory');
    if (!myWpnFact && emptyPlots.length > 0) desired.push(emptyPlots[0].id);
    else if (myWpnFact && freeSlots > 0) desired.push(myWpnFact.id);
    if ((teamCorr < 4 || stock.weapon >= 2) && residences.length > 0) {
      desired.push(residences[playerId % residences.length].id);
    }
    if (banks[0] && teamWpn >= 2) desired.push(banks[0].id);
  } else if (rushBigJack && bigJack) {
    const teamDrgStock = teamMembers.reduce((sum, p) => sum + getPlayerStock(state, p.id).drug, 0);
    if (teamDrg >= 7 && teamCorr >= 4 && teamDrgStock >= 1) {
      for (let i = 0; i < myPawns.length; i++) desired.push(bigJack.id);
      return myPawns.map((_, i) => desired[i % desired.length] ?? '0-0');
    }
    if (teamDrg >= 5 && teamCorr >= 2) desired.push(bigJack.id);
    const myDrgLab = myLabs.find((c) => c.building?.type === 'drug_lab');
    if (!myDrgLab && emptyPlots.length > 0) desired.push(emptyPlots[0].id);
    else if (myDrgLab && freeSlots > 0) desired.push(myDrgLab.id);
    if ((teamCorr < 4 || stock.drug >= 2) && residences.length > 0) {
      desired.push(residences[playerId % residences.length].id);
    }
    if (casinos[0] && teamDrg >= 2) desired.push(casinos[0].id);
  } else if (rush3Casinos && casinos.length > 0 && teamDrg >= 2) {
    desired.push(casinos[0].id);
    if (myPawns.length >= 2) desired.push(casinos[0].id);
  } else if (rush3Banks && banks.length > 0 && teamWpn >= 2) {
    desired.push(banks[0].id);
    if (myPawns.length >= 2) desired.push(banks[0].id);
  }

  // Prioritize building warehouses/labs early if short on capacity or producers
  if ((myWarehouses < 2 || freeSlots === 0) && emptyPlots.length > 0) {
    desired.push(emptyPlots[0].id);
  }
  if ((wantsDrugs(objA, objB) || wantsWeapons(objA, objB)) && myLabs.length < 2 && emptyPlots.length > 1) {
    desired.push(emptyPlots[1].id);
  }

  // Occupy own Labs/Factories if space exists
  if (freeSlots > 0) {
    for (const lab of myLabs) desired.push(lab.id);
  }

  // Send pawns to Bank / Casino if objective calls for it and tracks are strong
  if (wantsDrugs(objA, objB) && casinos.length > 0 && player.drugsTrack >= 2) {
    desired.push(casinos[0].id);
  }
  if (wantsWeapons(objA, objB) && banks.length > 0 && player.weaponsTrack >= 2) {
    desired.push(banks[0].id);
  }

  // Residences for kidnap/sell
  if (residences.length > 0) {
    desired.push(residences[playerId % residences.length].id);
    desired.push(residences[(playerId + 1) % residences.length].id);
  }

  // Fallback empty plots
  for (const ep of emptyPlots) desired.push(ep.id);

  return myPawns.map((_, i) => desired[i % desired.length] ?? '0-0');
}

function chooseBuildingType(state: GameState, playerId: number): BuildingType {
  const player = state.players[playerId];
  const [objA, objB] = player.objectives;
  const doneB = player.completedObjectiveSlots?.[1] ?? false;
  const warehouses = state.board.filter(
    (c) => c.building?.ownerId === playerId && c.building.type === 'warehouse'
  ).length;
  const drugLabs = state.board.filter(
    (c) => c.building?.ownerId === playerId && c.building.type === 'drug_lab'
  ).length;
  const weaponFacts = state.board.filter(
    (c) => c.building?.ownerId === playerId && c.building.type === 'weapons_factory'
  ).length;

  if (!doneB && objB === 'big_bank_3star' && weaponFacts === 0) return 'weapons_factory';
  if (!doneB && objB === 'big_jack_3star' && drugLabs === 0) return 'drug_lab';
  if (warehouses < 2) return 'warehouse';
  if ((objA === 'hostages_7' || objA === 'drugs_stock_6' || objA === 'weapons_stock_6') && warehouses < 3) {
    return 'warehouse';
  }
  if (wantsWeapons(objA, objB) && weaponFacts <= drugLabs) return 'weapons_factory';
  if (wantsDrugs(objA, objB)) return 'drug_lab';
  return drugLabs <= weaponFacts ? 'drug_lab' : 'weapons_factory';
}

/**
 * Executes a single atomic AI step for whichever AI player currently has priority.
 */
export function runAIStep(state: GameState): GameState {
  if (state.phase === 'game_over') return state;
  const pid = getInteractivePlayerId(state);
  const player = state.players[pid];
  if (!player || !player.isAI) return state;

  switch (state.phase) {
    case 'setup_pawns': {
      const existing = state.pawns.filter((pw) => pw.ownerId === pid).length;
      const residences = state.board.filter((c) => c.kind === 'residence');
      const emptyPlots = state.board.filter((c) => c.kind === 'empty' && !c.building);
      const cell =
        existing === 0
          ? emptyPlots[pid % emptyPlots.length]
          : residences[pid % residences.length];
      return placeSetupPawn(state, cell?.id ?? '0-0');
    }

    case 'beat_play': {
      if (player.hand.length === 0) return state;
      let bestCard: ActionCard = player.hand[0];
      let bestScore = -1;
      for (const card of player.hand) {
        let s = Math.max(...card.actions.map((a) => scoreAction(state, pid, a)));
        // On Table Pass 1/2, slightly favor Move/Build setup cards so teammates and Pass 2/2 can capitalize!
        if (state.beat === 1 && (card.actions.includes('move') || card.actions.includes('build'))) {
          s += 8;
        }
        if (s > bestScore) {
          bestScore = s;
          bestCard = card;
        }
      }
      return playCard(state, bestCard.id, 'vertical');
    }

    case 'choose_order': {
      const [c1, c2] = state.pending.remainingCards;
      if (!c1 || !c2) return state;
      // Prefer moving/building before producing/heisting
      const c1Move = c1.actions.includes('move') || c1.actions.includes('build');
      return chooseCardOrder(state, c1Move ? c1.id : c2.id);
    }

    case 'choose_action': {
      const card = state.pending.activeCard;
      if (!card) return state;
      let bestAction: ActionType = card.actions[0];
      let bestScore = -1;
      for (const a of card.actions) {
        const s = scoreAction(state, pid, a);
        if (s > bestScore) {
          bestScore = s;
          bestAction = a;
        }
      }
      return resolveChosenAction(state, bestAction);
    }

    case 'action_move':
    case 'symbol_vehicle': {
      const targets = chooseTargetCellsForPawns(state, pid);
      const myPawns = state.pawns.filter((pw) => pw.ownerId === pid);
      let next = state;
      myPawns.forEach((pw, idx) => {
        next = selectPawnToMove(next, pw.id);
        next = moveSelectedPawnToCell(next, targets[idx] ?? pw.cellId);
      });
      return finishMovingPawns(next);
    }

    case 'action_venue_relocate': {
      const movableIds = state.pending.movablePawnIds;
      const avoidCellId = state.pending.venueRelocateCellId;
      const myMovablePawns = state.pawns.filter(
        (pw) => pw.ownerId === pid && (!movableIds || movableIds.includes(pw.id))
      );
      const allTargets = chooseTargetCellsForPawns(state, pid);
      const preferredTargets = allTargets.filter((cid) => cid !== avoidCellId);
      const fallbackCell =
        state.board.find((c) => c.kind === 'residence')?.id ??
        state.board.find((c) => c.kind !== 'water' && c.id !== avoidCellId)?.id ??
        '0-0';

      let next = state;
      myMovablePawns.forEach((pw, idx) => {
        const dest = preferredTargets[idx] ?? allTargets[idx] ?? fallbackCell;
        next = selectPawnToMove(next, pw.id);
        next = moveSelectedPawnToCell(next, dest);
      });
      return finishMovingPawns(next);
    }

    case 'action_build': {
      return resolveBuildChoice(state, chooseBuildingType(state, pid));
    }

    case 'action_venue': {
      if (state.pending.awaitingReplacementSlot) {
        const objB = player.objectives[1];
        const wantBig =
          !player.completedObjectiveSlots?.[1] &&
          (objB === 'big_bank_3star' || objB === 'big_jack_3star');
        return chooseVenueReplacementTier(state, wantBig ? 3 : 2);
      }
      const elig = state.pending.eligibleVenueCells ?? [];
      if (elig.length > 0) {
        // Prefer highest-tier eligible venue (e.g., 3★ Big Bank / Big Jack first!)
        const sorted = [...elig].sort((a, b) => {
          const va = state.board.find((c) => c.id === a)?.venue?.tier ?? 1;
          const vb = state.board.find((c) => c.id === b)?.venue?.tier ?? 1;
          return vb - va;
        });
        return executeVenueAction(state, sorted[0]);
      }
      return finishVenuePhase(state);
    }

    case 'action_sell': {
      const stock = getPlayerStock(state, pid);
      const [objA, objB] = player.objectives;
      const doneA = player.completedObjectiveSlots?.[0] ?? false;
      const keepDrugs = !doneA && (objA === 'drugs_stock_6' || objA === 'balanced_stock_2each');
      const keepWeapons = !doneA && (objA === 'weapons_stock_6' || objA === 'balanced_stock_2each');
      const keepHostages = !doneA && (objA === 'hostages_7' || objA === 'balanced_stock_2each');

      const sellD = keepDrugs ? Math.max(0, stock.drug - 2) : stock.drug;
      const sellW = keepWeapons ? Math.max(0, stock.weapon - 2) : stock.weapon;
      const sellH = keepHostages ? 0 : stock.hostage;

      const hostageBonus: 'drug' | 'weapon' | 'corruption' = wantsHostagesOrCorruption(objA, objB)
        ? 'corruption'
        : wantsWeapons(objA, objB)
        ? 'weapon'
        : 'drug';
      const choices = Array.from({ length: sellH }, () => hostageBonus);
      return resolveSellTokens(state, sellD, sellW, choices);
    }

    case 'symbol_dynamite': {
      const target = state.board.find(
        (c) => c.building && state.players[c.building.ownerId].teamId !== player.teamId
      );
      return resolveDynamite(state, target ? target.id : 'skip');
    }

    case 'symbol_war': {
      const enemies = state.players
        .filter((p) => p.teamId !== player.teamId && p.corruption > 0)
        .sort((a, b) => b.corruption - a.corruption);
      return resolveWar(state, enemies[0] ? enemies[0].id : 'skip');
    }

    case 'symbol_reroll': {
      // Discard up to 2 lowest-scoring cards
      const scored = [...player.hand].sort(
        (a, b) =>
          Math.max(...a.actions.map((x) => scoreAction(state, pid, x))) -
          Math.max(...b.actions.map((x) => scoreAction(state, pid, x)))
      );
      const toDrop = scored.slice(0, Math.min(2, scored.length)).map((c) => c.id);
      return resolveReroll(state, toDrop);
    }

    case 'election_unlock': {
      const doneA = player.completedObjectiveSlots?.[0] ?? false;
      const doneB = player.completedObjectiveSlots?.[1] ?? false;
      const wantsAnyRole =
        !doneB &&
        (player.objectives[1] === 'role_mayor' ||
          player.objectives[1] === 'role_commissioner' ||
          player.objectives[1] === 'role_godfather');
      const saveCorr = !doneA && player.objectives[0] === 'corruption_10';
      let contrib = 0;
      if (wantsAnyRole && player.corruption >= 2) {
        // Contribute meaningfully toward the 5-Corruption table pot while keeping >=1 to contest the role
        contrib = Math.min(
          player.corruption - 1,
          Math.max(1, Math.ceil(ELECTION_UNLOCK_THRESHOLD * 0.45))
        );
      } else if (!saveCorr && player.corruption >= 4) {
        contrib = 1;
      }
      return submitElectionUnlockBid(state, contrib);
    }

    case 'election_bid': {
      const roleIdx = state.pending.electionRoleIndex ?? 0;
      const doneA = player.completedObjectiveSlots?.[0] ?? false;
      const doneB = player.completedObjectiveSlots?.[1] ?? false;
      const wanted =
        !doneB &&
        ((roleIdx === 0 && player.objectives[1] === 'role_mayor') ||
          (roleIdx === 1 && player.objectives[1] === 'role_commissioner') ||
          (roleIdx === 2 && player.objectives[1] === 'role_godfather'));
      const savingForLaterRole =
        !doneB &&
        ((roleIdx < 1 && player.objectives[1] === 'role_commissioner') ||
          (roleIdx < 2 && player.objectives[1] === 'role_godfather'));
      const saveCorruption = !doneA && player.objectives[0] === 'corruption_10';
      let bid = 0;
      if (wanted && player.corruption > 0) {
        bid = Math.min(player.corruption, Math.max(1, Math.ceil(player.corruption * 0.75)));
      } else if (!savingForLaterRole && !saveCorruption && player.corruption >= 2) {
        bid = Math.min(2, Math.max(1, Math.floor(player.corruption * 0.45)));
      }
      return submitElectionBid(state, bid);
    }

    case 'election_assign': {
      const team = state.pending.electionWinnerTeam ?? player.teamId;
      const members = state.players.filter((p) => p.teamId === team);
      const roleIdx = state.pending.electionRoleIndex ?? 0;
      const roleObj: ObjectiveId =
        roleIdx === 0 ? 'role_mayor' : roleIdx === 1 ? 'role_commissioner' : 'role_godfather';
      const pref = members.find((m) => m.objectives[1] === roleObj) ?? members[0];
      return assignElectionRole(state, pref.id);
    }

    case 'election_power': {
      const roleIdx = state.pending.electionRoleIndex ?? 0;
      const enemies = state.players.filter((p) => p.teamId !== player.teamId);
      if (roleIdx === 0) {
        // Mayor (Option B): disrupt enemy with an INCOMPLETE objective closest to finishing
        const candidates: { targetPlayerId: number; pile: 'A' | 'B'; score: number }[] = [];
        for (const enemy of enemies) {
          const pA = getObjectiveProgress(state, enemy.id, enemy.objectives[0]);
          if (!pA.completed) {
            candidates.push({ targetPlayerId: enemy.id, pile: 'A', score: pA.current / Math.max(1, pA.target) });
          }
          const pB = getObjectiveProgress(state, enemy.id, enemy.objectives[1]);
          if (!pB.completed) {
            candidates.push({ targetPlayerId: enemy.id, pile: 'B', score: pB.current / Math.max(1, pB.target) });
          }
        }
        candidates.sort((a, b) => b.score - a.score);
        const best = candidates[0];
        return resolveElectionPower(
          state,
          best ? { kind: 'mayor', targetPlayerId: best.targetPlayerId, pile: best.pile } : { kind: 'skip' }
        );
      }
      if (roleIdx === 1) {
        // Commissioner: Build 1 brand-new Warehouse on an empty lot, filled with 3 tokens of choice
        const objA = player.objectives[0];
        let tokens: ('drug' | 'weapon' | 'hostage')[] = ['hostage', 'hostage', 'hostage'];
        if (objA === 'drugs_stock_6' || objA === 'drugs_track_10') {
          tokens = ['drug', 'drug', 'drug'];
        } else if (objA === 'weapons_stock_6' || objA === 'weapons_track_10') {
          tokens = ['weapon', 'weapon', 'weapon'];
        } else if (objA === 'balanced_stock_2each') {
          const st = getPlayerStock(state, pid);
          const pick: ('drug' | 'weapon' | 'hostage')[] = [];
          const cur = { ...st };
          for (let k = 0; k < 3; k++) {
            if (cur.drug < 2) { pick.push('drug'); cur.drug++; }
            else if (cur.weapon < 2) { pick.push('weapon'); cur.weapon++; }
            else if (cur.hostage < 1) { pick.push('hostage'); cur.hostage++; }
            else { pick.push('hostage'); cur.hostage++; }
          }
          tokens = pick;
        }
        const emptyPlot = state.board.find((c) => c.kind === 'empty' && !c.building);
        return resolveElectionPower(state, { kind: 'commissioner', tokens, cellId: emptyPlot?.id });
      }
      return resolveElectionPower(state, { kind: 'skip' });
    }

    case 'event_resolve': {
      const ev = state.pending.currentEvent;
      if (ev === 'construction_boom') {
        const emptyPlot = state.board.find((c) => c.kind === 'empty' && !c.building);
        return resolveBuildChoice(
          state,
          emptyPlot ? chooseBuildingType(state, pid) : 'skip',
          emptyPlot?.id
        );
      }
      if (ev === 'friendly_negotiation') {
        return resolveReroll(state, player.hand.slice(0, 2).map((c) => c.id));
      }
      if (ev === 'weekend') {
        const targets = chooseTargetCellsForPawns(state, pid);
        const myPawns = state.pawns.filter((pw) => pw.ownerId === pid);
        let next = state;
        myPawns.forEach((pw, idx) => {
          next = selectPawnToMove(next, pw.id);
          next = moveSelectedPawnToCell(next, targets[idx] ?? pw.cellId);
        });
        return finishMovingPawns(next);
      }
      return state;
    }

    default:
      return state;
  }
}
