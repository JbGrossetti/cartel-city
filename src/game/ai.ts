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

function wantsDrugs(objA: ObjectiveId | null, objB: ObjectiveId | null): boolean {
  return (
    objA === 'drugs_stock_6' ||
    objA === 'drugs_track_10' ||
    objA === 'balanced_stock_2each' ||
    objB === 'casinos_3' ||
    objB === 'big_jack_3star'
  );
}

function wantsWeapons(objA: ObjectiveId | null, objB: ObjectiveId | null): boolean {
  return (
    objA === 'weapons_stock_6' ||
    objA === 'weapons_track_10' ||
    objA === 'balanced_stock_2each' ||
    objB === 'banks_3' ||
    objB === 'big_bank_3star'
  );
}

function wantsHostagesOrCorruption(objA: ObjectiveId | null, objB: ObjectiveId | null): boolean {
  return (
    objA === 'hostages_7' ||
    objA === 'corruption_10' ||
    objA === 'balanced_stock_2each' ||
    objB === 'role_mayor' ||
    objB === 'role_commissioner' ||
    objB === 'role_godfather'
  );
}

/**
 * Returns the objective(s) the bot should actively pursue.
 * Strictly obeys the Silence Rule: only inspects partner's objectives AFTER completing both of its own!
 */
function getFocusObjectives(
  state: GameState,
  playerId: number
): { objA: ObjectiveId | null; objB: ObjectiveId | null; helpingPartner: boolean } {
  const player = state.players[playerId];
  const doneA = player.completedObjectiveSlots?.[0] ?? false;
  const doneB = player.completedObjectiveSlots?.[1] ?? false;

  if (!doneA || !doneB) {
    return {
      objA: doneA ? null : player.objectives[0],
      objB: doneB ? null : player.objectives[1],
      helpingPartner: false,
    };
  }

  // Own objectives are BOTH DONE -> legally peek at partner's remaining objective(s)!
  const partner = state.players.find(
    (p) => p.teamId === player.teamId && p.id !== playerId && !p.completedObjectives
  );
  if (!partner) return { objA: null, objB: null, helpingPartner: false };
  const pDoneA = partner.completedObjectiveSlots?.[0] ?? false;
  const pDoneB = partner.completedObjectiveSlots?.[1] ?? false;
  return {
    objA: pDoneA ? null : partner.objectives[0],
    objB: pDoneB ? null : partner.objectives[1],
    helpingPartner: true,
  };
}

/**
 * Public-board cooperative helper: detects Banks/Casinos where a partner is already standing
 * and our team can afford (or nearly afford) the resource cost, needing pawn reinforcement.
 */
function findPartnerVenueNeedingPawns(state: GameState, playerId: number): string | null {
  const player = state.players[playerId];
  const teamMembers = state.players.filter((p) => p.teamId === player.teamId);
  const partners = teamMembers.filter((p) => p.id !== playerId);
  if (partners.length === 0) return null;

  const teamWpn = teamMembers.reduce((sum, p) => sum + p.weaponsTrack, 0);
  const teamDrg = teamMembers.reduce((sum, p) => sum + p.drugsTrack, 0);
  const teamCorr = teamMembers.reduce((sum, p) => sum + p.corruption, 0);
  const teamWpnTok = teamMembers.reduce((sum, p) => sum + getPlayerStock(state, p.id).weapon, 0);
  const teamDrgTok = teamMembers.reduce((sum, p) => sum + getPlayerStock(state, p.id).drug, 0);

  const candidates = state.board
    .filter((c) => (c.kind === 'bank' || c.kind === 'casino') && c.venue)
    .map((c) => {
      const v = c.venue!;
      const partnerPawnsHere = state.pawns.filter(
        (pw) => pw.cellId === c.id && partners.some((pt) => pt.id === pw.ownerId)
      ).length;
      if (partnerPawnsHere === 0) return null;
      const totalPawnsHere = state.pawns.filter((pw) => pw.cellId === c.id).length;
      const myPawnsHere = state.pawns.filter(
        (pw) => pw.cellId === c.id && pw.ownerId === playerId
      ).length;
      const pawnsNeeded = Math.max(0, v.cost.pawns - totalPawnsHere);
      if (pawnsNeeded === 0) return null; // Already meets headcount!

      const trackOk =
        v.kind === 'bank'
          ? teamWpn >= (v.cost.weapons ?? 0) - 1
          : teamDrg >= (v.cost.drugs ?? 0) - 1;
      const corrOk = teamCorr >= (v.cost.corruption ?? 0) - 1;
      const tokOk =
        (!v.cost.weaponToken || teamWpnTok >= v.cost.weaponToken) &&
        (!v.cost.drugToken || teamDrgTok >= v.cost.drugToken);

      if (!trackOk || !corrOk || !tokOk) return null;
      const myFreePawns = state.pawns.filter((pw) => pw.ownerId === playerId).length - myPawnsHere;
      if (myFreePawns <= 0) return null;

      return { cellId: c.id, priority: v.tier * 20 + partnerPawnsHere * 10 - pawnsNeeded * 4 };
    })
    .filter((x): x is { cellId: string; priority: number } => x !== null)
    .sort((a, b) => b.priority - a.priority);

  return candidates[0]?.cellId ?? null;
}

function scoreAction(state: GameState, playerId: number, action: ActionType): number {
  const player = state.players[playerId];
  const { objA, objB, helpingPartner } = getFocusObjectives(state, playerId);
  const stock = getPlayerStock(state, playerId);
  const freeSlots = getPlayerFreeWarehouseSlots(state, playerId);
  const myPawns = state.pawns.filter((pw) => pw.ownerId === playerId);
  const partners = state.players.filter((p) => p.teamId === player.teamId && p.id !== playerId);
  const teamIds = new Set([playerId, ...partners.map((p) => p.id)]);

  // 1. BANK HEIST (Team shared — huge priority if partner set it up!)
  if (action === 'heist') {
    const elig = getEligibleVenueCells(state, player.teamId, 'bank');
    if (elig.length > 0) {
      const maxTier = Math.max(
        ...elig.map((cid) => state.board.find((c) => c.id === cid)?.venue?.tier ?? 1)
      );
      const partnerHelpingHere = elig.some((cid) =>
        state.pawns.some((pw) => pw.cellId === cid && partners.some((pt) => pt.id === pw.ownerId))
      );
      return (
        (wantsWeapons(objA, objB) ? 102 : 84) +
        (maxTier === 3 ? 24 : maxTier === 2 ? 10 : 0) +
        (partnerHelpingHere ? 18 : 0)
      );
    }
    return 2;
  }

  // 2. CASINO TAKEOVER (Team shared — huge priority if partner set it up!)
  if (action === 'casino') {
    const elig = getEligibleVenueCells(state, player.teamId, 'casino');
    if (elig.length > 0) {
      const maxTier = Math.max(
        ...elig.map((cid) => state.board.find((c) => c.id === cid)?.venue?.tier ?? 1)
      );
      const partnerHelpingHere = elig.some((cid) =>
        state.pawns.some((pw) => pw.cellId === cid && partners.some((pt) => pt.id === pw.ownerId))
      );
      return (
        (wantsDrugs(objA, objB) ? 102 : 84) +
        (maxTier === 3 ? 24 : maxTier === 2 ? 10 : 0) +
        (partnerHelpingHere ? 18 : 0)
      );
    }
    return 2;
  }

  // 3. PRODUCE (Team shared — count BOTH self AND partner ready Labs/Factories!)
  if (action === 'produce') {
    const myLabsReady = state.board.filter(
      (c) =>
        c.building &&
        c.building.ownerId === playerId &&
        (c.building.type === 'drug_lab' || c.building.type === 'weapons_factory') &&
        state.pawns.some((pw) => pw.cellId === c.id && pw.ownerId === playerId)
    ).length;

    let partnerLabsReady = 0;
    let partnerCanStore = 0;
    for (const pt of partners) {
      const ptLabs = state.board.filter(
        (c) =>
          c.building &&
          c.building.ownerId === pt.id &&
          (c.building.type === 'drug_lab' || c.building.type === 'weapons_factory') &&
          state.pawns.some((pw) => pw.cellId === c.id && pw.ownerId === pt.id)
      ).length;
      if (ptLabs > 0) {
        partnerLabsReady += ptLabs;
        if (getPlayerFreeWarehouseSlots(state, pt.id) > 0) partnerCanStore += ptLabs;
      }
    }

    const totalReady = myLabsReady + partnerLabsReady;
    if (totalReady === 0) return 3;

    let score = 0;
    if (myLabsReady > 0) {
      score += freeSlots > 0 ? 72 + myLabsReady * 10 : 42 + myLabsReady * 6;
    }
    if (partnerLabsReady > 0) {
      // Strong cooperative boost when partner positioned pawns on their Labs/Factories!
      score += partnerCanStore > 0 ? 54 + partnerLabsReady * 14 : 34 + partnerLabsReady * 8;
      if (helpingPartner) score += 20;
    }
    return Math.min(108, score);
  }

  // 4. KIDNAP (Team shared — count BOTH self AND partner pawns on Residences!)
  if (action === 'kidnap') {
    const resIds = new Set(state.board.filter((c) => c.kind === 'residence').map((c) => c.id));
    const myOnRes = myPawns.filter((pw) => resIds.has(pw.cellId)).length;
    let partnerOnRes = 0;
    let partnerResFree = 0;
    for (const pt of partners) {
      const cnt = state.pawns.filter((pw) => pw.ownerId === pt.id && resIds.has(pw.cellId)).length;
      if (cnt > 0) {
        partnerOnRes += cnt;
        if (getPlayerFreeWarehouseSlots(state, pt.id) > 0) partnerResFree += cnt;
      }
    }
    if (myOnRes === 0 && partnerOnRes === 0) return 3;

    let score = 0;
    if (myOnRes > 0) {
      score +=
        freeSlots > 0
          ? wantsHostagesOrCorruption(objA, objB)
            ? 80
            : 54
          : wantsHostagesOrCorruption(objA, objB)
          ? 56
          : 34;
    }
    if (partnerOnRes > 0) {
      score += partnerResFree > 0 ? 48 + partnerOnRes * 10 : 30 + partnerOnRes * 6;
      if (helpingPartner) score += 16;
    }
    return Math.min(100, score);
  }

  // 5. SELL (Team shared — trigger Sell when partner is on a Residence with stock!)
  if (action === 'sell') {
    const resIds = new Set(state.board.filter((c) => c.kind === 'residence').map((c) => c.id));
    const myOnRes = myPawns.some((pw) => resIds.has(pw.cellId));
    const totalStock = stock.drug + stock.weapon + stock.hostage;

    let partnerSellValue = 0;
    for (const pt of partners) {
      const ptOnRes = state.pawns.some((pw) => pw.ownerId === pt.id && resIds.has(pw.cellId));
      if (!ptOnRes) continue;
      const ptStock = getPlayerStock(state, pt.id);
      const ptTotal = ptStock.drug + ptStock.weapon + ptStock.hostage;
      if (ptTotal >= 2) {
        partnerSellValue += 58 + Math.min(24, ptTotal * 6);
      } else if (ptTotal === 1 && getPlayerFreeWarehouseSlots(state, pt.id) === 0) {
        partnerSellValue += 40;
      }
    }

    let mySellValue = 0;
    if (myOnRes && totalStock >= 2) {
      const keepStock =
        objA === 'hostages_7' || objA === 'drugs_stock_6' || objA === 'weapons_stock_6';
      mySellValue = keepStock ? 22 : 72;
    }

    const combined = mySellValue + partnerSellValue;
    if (combined > 0) return Math.min(98, combined);
    return 4;
  }

  // 6. BUILD (Team shared — trigger Build when partner moves pawns onto empty lots!)
  if (action === 'build') {
    const myOnEmpty = myPawns.filter((pw) => {
      const c = state.board.find((x) => x.id === pw.cellId);
      return c?.kind === 'empty' && !c.building;
    }).length;
    const partnerOnEmpty = state.pawns.filter((pw) => {
      if (!partners.some((pt) => pt.id === pw.ownerId)) return false;
      const c = state.board.find((x) => x.id === pw.cellId);
      return c?.kind === 'empty' && !c.building;
    }).length;

    if (myOnEmpty === 0 && partnerOnEmpty === 0) return 4;
    let score = 0;
    if (myOnEmpty > 0) score += 62 + myOnEmpty * 10;
    if (partnerOnEmpty > 0) {
      // Strongly honor teammate's open-lot setup!
      score += 56 + partnerOnEmpty * 14;
      if (helpingPartner) score += 16;
    }
    return Math.min(98, score);
  }

  // 7. MOVE (Solo — strongly boosted if partner needs pawn reinforcement on a Bank/Casino!)
  if (action === 'move') {
    const partnerNeedsReinforce = findPartnerVenueNeedingPawns(state, playerId);
    if (partnerNeedsReinforce) {
      return 88; // Rush to reinforce partner's Bank/Casino setup!
    }
    // Check if our pawns are currently stranded on useless tiles
    const resIds = new Set(state.board.filter((c) => c.kind === 'residence').map((c) => c.id));
    const usefulPawns = myPawns.filter((pw) => {
      const cell = state.board.find((c) => c.id === pw.cellId);
      if (!cell) return false;
      if (cell.kind === 'empty' && !cell.building) return true;
      if (resIds.has(cell.id)) return true;
      if (
        cell.building?.ownerId === playerId &&
        (cell.building.type === 'drug_lab' || cell.building.type === 'weapons_factory')
      ) {
        return true;
      }
      if ((cell.kind === 'bank' || cell.kind === 'casino') && cell.venue) return true;
      return false;
    }).length;
    if (usefulPawns === 0 && myPawns.length > 0) return 66;
    // Slight bonus if we have any team pawns on venues that need extra team bodies
    const anyTeamVenue = state.board.some(
      (c) =>
        (c.kind === 'bank' || c.kind === 'casino') &&
        c.venue &&
        state.pawns.some((pw) => pw.cellId === c.id && teamIds.has(pw.ownerId))
    );
    return anyTeamVenue ? 52 : 45;
  }

  return 10;
}

function chooseTargetCellsForPawns(state: GameState, playerId: number): string[] {
  const player = state.players[playerId];
  const { objA, objB } = getFocusObjectives(state, playerId);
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
  const partners = teamMembers.filter((p) => p.id !== playerId);

  const desired: string[] = [];

  // COOPERATIVE PRIORITY #1: Immediately reinforce a Bank/Casino where our partner is camping!
  const partnerVenueId = findPartnerVenueNeedingPawns(state, playerId);
  if (partnerVenueId) {
    const cell = state.board.find((c) => c.id === partnerVenueId);
    if (cell?.venue) {
      const otherPawnsHere = state.pawns.filter(
        (pw) => pw.cellId === partnerVenueId && pw.ownerId !== playerId
      ).length;
      const needFromMe = Math.max(1, cell.venue.cost.pawns - otherPawnsHere);
      for (let i = 0; i < Math.min(needFromMe, myPawns.length); i++) {
        desired.push(partnerVenueId);
      }
    }
  }

  const partnerOnBigBank =
    !!bigBank &&
    state.pawns.some(
      (pw) => pw.cellId === bigBank.id && partners.some((pt) => pt.id === pw.ownerId)
    );
  const partnerOnBigJack =
    !!bigJack &&
    state.pawns.some(
      (pw) => pw.cellId === bigJack.id && partners.some((pt) => pt.id === pw.ownerId)
    );

  const rushBigBank = objB === 'big_bank_3star' || partnerOnBigBank;
  const rushBigJack = objB === 'big_jack_3star' || partnerOnBigJack;
  const rush3Banks = objB === 'banks_3';
  const rush3Casinos = objB === 'casinos_3';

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
  if (wantsDrugs(objA, objB) && casinos.length > 0 && teamDrg >= 2) {
    desired.push(casinos[0].id);
  }
  if (wantsWeapons(objA, objB) && banks.length > 0 && teamWpn >= 2) {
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
  const { objA, objB } = getFocusObjectives(state, playerId);
  const warehouses = state.board.filter(
    (c) => c.building?.ownerId === playerId && c.building.type === 'warehouse'
  ).length;
  const drugLabs = state.board.filter(
    (c) => c.building?.ownerId === playerId && c.building.type === 'drug_lab'
  ).length;
  const weaponFacts = state.board.filter(
    (c) => c.building?.ownerId === playerId && c.building.type === 'weapons_factory'
  ).length;

  if (objB === 'big_bank_3star' && weaponFacts === 0) return 'weapons_factory';
  if (objB === 'big_jack_3star' && drugLabs === 0) return 'drug_lab';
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
      const { objB } = getFocusObjectives(state, pid);
      const wantsElection =
        objB === 'role_mayor' || objB === 'role_commissioner' || objB === 'role_godfather';
      let bestCard: ActionCard = player.hand[0];
      let bestScore = -1;
      for (const card of player.hand) {
        let s = Math.max(...card.actions.map((a) => scoreAction(state, pid, a)));
        // On Table Pass 1/2, slightly favor Move/Build setup cards so teammates and Pass 2/2 can capitalize!
        if (state.beat === 1 && (card.actions.includes('move') || card.actions.includes('build'))) {
          s += 8;
        }
        // Subtle symbol synergy: favor triggering Elections if focus wants a role and team has Corruption
        if (wantsElection && card.symbol === 'elections') {
          const teamCorr = state.players
            .filter((p) => p.teamId === player.teamId)
            .reduce((sum, p) => sum + p.corruption, 0);
          if (teamCorr >= 4) s += 12;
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
        const { objB } = getFocusObjectives(state, pid);
        if (objB === 'big_bank_3star' || objB === 'big_jack_3star') {
          return chooseVenueReplacementTier(state, 3);
        }
        if (objB === 'banks_3' || objB === 'casinos_3') {
          return chooseVenueReplacementTier(state, 1);
        }
        return chooseVenueReplacementTier(state, 2);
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
      const { objA, objB } = getFocusObjectives(state, pid);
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
      // Cooperatively destroy the highest-threat enemy building (loaded warehouse or active lab/factory)
      const enemyBuildings = state.board
        .filter((c) => c.building && state.players[c.building.ownerId].teamId !== player.teamId)
        .sort((a, b) => {
          const scoreBld = (c: typeof a) => {
            const bld = c.building!;
            const tokVal = bld.tokens.length * 15;
            const prodVal = bld.type === 'warehouse' ? 12 : 20;
            const occBonus = state.pawns.some((pw) => pw.cellId === c.id) ? 10 : 0;
            return tokVal + prodVal + occBonus;
          };
          return scoreBld(b) - scoreBld(a);
        });
      return resolveDynamite(state, enemyBuildings[0] ? enemyBuildings[0].id : 'skip');
    }

    case 'symbol_war': {
      const enemies = state.players
        .filter((p) => p.teamId !== player.teamId && p.corruption > 0)
        .sort((a, b) => b.corruption - a.corruption);
      return resolveWar(state, enemies[0] ? enemies[0].id : 'skip');
    }

    case 'symbol_reroll': {
      const scored = [...player.hand].sort(
        (a, b) =>
          Math.max(...a.actions.map((x) => scoreAction(state, pid, x))) -
          Math.max(...b.actions.map((x) => scoreAction(state, pid, x)))
      );
      const toDrop = scored.slice(0, Math.min(2, scored.length)).map((c) => c.id);
      return resolveReroll(state, toDrop);
    }

    case 'election_unlock': {
      const { objA, objB, helpingPartner } = getFocusObjectives(state, pid);
      const wantsAnyRole =
        objB === 'role_mayor' || objB === 'role_commissioner' || objB === 'role_godfather';
      const saveCorr = !helpingPartner && objA === 'corruption_10';
      const teamCorr = state.players
        .filter((p) => p.teamId === player.teamId)
        .reduce((sum, p) => sum + p.corruption, 0);

      let contrib = 0;
      if (wantsAnyRole && player.corruption >= 2) {
        // Contribute meaningfully toward the 5-Corruption table pot while keeping >=1 to contest the role
        contrib = Math.min(
          player.corruption - 1,
          Math.max(1, Math.ceil(ELECTION_UNLOCK_THRESHOLD * 0.45))
        );
      } else if (!saveCorr && teamCorr >= 6 && player.corruption >= 3) {
        // Team has strong Corruption advantage — chip in to help unlock City Hall!
        contrib = helpingPartner ? Math.min(2, player.corruption - 1) : 1;
      }
      return submitElectionUnlockBid(state, contrib);
    }

    case 'election_bid': {
      const roleIdx = state.pending.electionRoleIndex ?? 0;
      const { objA, objB, helpingPartner } = getFocusObjectives(state, pid);
      const wanted =
        (roleIdx === 0 && objB === 'role_mayor') ||
        (roleIdx === 1 && objB === 'role_commissioner') ||
        (roleIdx === 2 && objB === 'role_godfather');
      const savingForLaterRole =
        (roleIdx < 1 && objB === 'role_commissioner') ||
        (roleIdx < 2 && objB === 'role_godfather');
      const saveCorruption = !helpingPartner && objA === 'corruption_10';
      let bid = 0;
      if (wanted && player.corruption > 0) {
        bid = Math.min(player.corruption, Math.max(1, Math.ceil(player.corruption * 0.75)));
      } else if (helpingPartner && !savingForLaterRole && player.corruption > 0) {
        // Finished own objectives -> spend Corruption freely to help partner claim roles!
        bid = Math.min(player.corruption, Math.max(1, Math.ceil(player.corruption * 0.65)));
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
      // Prefer teammate who still needs this role objective (incomplete!), else prefer human/active partner if bot is done
      const needsRole = members.find(
        (m) => m.objectives[1] === roleObj && !(m.completedObjectiveSlots?.[1] ?? false)
      );
      const incompleteHuman = members.find((m) => !m.isAI && !m.completedObjectives);
      const pref = needsRole ?? incompleteHuman ?? members[0];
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
        const { objA } = getFocusObjectives(state, pid);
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
