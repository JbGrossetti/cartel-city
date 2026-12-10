import { describe, expect, it } from 'vitest';
import { createActionDeck, createBankDecks, createCasinoDecks, OBJECTIVES_A_IDS, OBJECTIVES_B_IDS } from './data';
import {
  createInitialGameState,
  getInteractivePlayerId,
  getPlayerFreeWarehouseSlots,
  placeSetupPawn,
  playCard,
} from './engine';
import { runAIStep } from './ai';

describe('Cartel City Rules Engine & Data Integrity', () => {
  it('generates exact 82 action cards, 12 banks, 12 casinos, and 14 objectives', () => {
    const deck = createActionDeck();
    expect(deck).toHaveLength(82);

    const banks = createBankDecks();
    expect(banks[1].length + banks[2].length + banks[3].length).toBe(12);

    const casinos = createCasinoDecks();
    expect(casinos[1].length + casinos[2].length + casinos[3].length).toBe(12);

    expect(OBJECTIVES_A_IDS).toHaveLength(7);
    expect(OBJECTIVES_B_IDS).toHaveLength(7);
  });

  it('initializes opposite teams, 6 cards, 1 warehouse (3 slots), and mixed-tier banks/casinos (2x1★, 1x2★, 1x3★)', () => {
    const state = createInitialGameState({
      playerCount: 4,
      seats: [
        { name: 'P1', isAI: false },
        { name: 'P2', isAI: true },
        { name: 'P3', isAI: true },
        { name: 'P4', isAI: true },
      ],
    });
    expect(state.players.map((p) => p.teamId)).toEqual([0, 1, 0, 1]);
    for (const p of state.players) {
      expect(p.hand).toHaveLength(6);
      expect(p.weaponsTrack).toBe(1);
      expect(p.drugsTrack).toBe(1);
      expect(p.corruption).toBe(1);
      expect(getPlayerFreeWarehouseSlots(state, p.id)).toBe(3);
    }
    const bankTiers = state.board
      .filter((c) => c.kind === 'bank' && c.venue)
      .map((c) => c.venue!.tier)
      .sort();
    const casinoTiers = state.board
      .filter((c) => c.kind === 'casino' && c.venue)
      .map((c) => c.venue!.tier)
      .sort();
    expect(bankTiers).toEqual([1, 1, 2, 3]);
    expect(casinoTiers).toEqual([1, 1, 2, 3]);
  });

  it('plays 1 card per turn across 2 clockwise table passes before End of Round', () => {
    let state = createInitialGameState({
      playerCount: 4,
      seats: [
        { name: 'P1', isAI: false },
        { name: 'P2', isAI: false },
        { name: 'P3', isAI: false },
        { name: 'P4', isAI: false },
      ],
    });
    for (let i = 0; i < 8; i++) {
      state = placeSetupPawn(state, '0-0');
    }
    expect(state.phase).toBe('beat_play');
    expect(state.beat).toBe(1);
    const p0 = getInteractivePlayerId(state);

    // Helper: active player plays 1 card and resolves all resulting modals/triggers until next beat_play or end-of-round/game_over
    const playOneTurn = (st: typeof state) => {
      const pid = getInteractivePlayerId(st);
      const card = st.players[pid].hand[0];
      let next = playCard(st, card.id, 'vertical');
      let safety = 0;
      while (next.phase !== 'beat_play' && next.phase !== 'game_over' && safety < 40) {
        next = { ...next, players: next.players.map((p) => ({ ...p, isAI: true })) };
        next = runAIStep(next);
        next = { ...next, players: next.players.map((p) => ({ ...p, isAI: false })) };
        safety++;
      }
      return next;
    };

    // Pass 1 (1er tour de table): P0 plays 1 card -> 5 cards remain (played card removed!) & advances clockwise
    const p0Card1Id = state.players[p0].hand[0].id;
    expect(state.players[p0].hand).toHaveLength(6);
    state = playOneTurn(state);
    expect(state.players[p0].hand).toHaveLength(5);
    expect(state.players[p0].hand.some((c) => c.id === p0Card1Id)).toBe(false);
    expect(state.phase).toBe('beat_play');
    expect(state.round).toBe(1);
    expect(state.beat).toBe(1);
    expect(getInteractivePlayerId(state)).toBe((p0 + 1) % 4);

    // Remaining 3 players each play 1 card to finish Pass 1 -> loops back to P0 for Pass 2 (still Round 1, no Event yet!)
    state = playOneTurn(state);
    expect(state.beat).toBe(1);
    expect(getInteractivePlayerId(state)).toBe((p0 + 2) % 4);
    state = playOneTurn(state);
    expect(state.beat).toBe(1);
    expect(getInteractivePlayerId(state)).toBe((p0 + 3) % 4);
    state = playOneTurn(state);
    expect(state.round).toBe(1);
    expect(state.beat).toBe(2);
    expect(getInteractivePlayerId(state)).toBe(p0);
    expect(state.players[p0].hand).toHaveLength(5);

    // Pass 2 (2e tour de table): P0 plays 2nd card -> 4 left before End of Round; all 4 play -> Round 2 Pass 1 with 6 cards each!
    state = playOneTurn(state);
    expect(state.players[p0].hand).toHaveLength(4);
    for (let i = 0; i < 3; i++) {
      state = playOneTurn(state);
    }
    expect(state.round).toBe(2);
    expect(state.beat).toBe(1);
    for (const p of state.players) {
      expect(p.hand).toHaveLength(6);
    }
  });

  it('simulates full 4p, 5p, and 6p all-AI games without softlocks', () => {
    for (const count of [4, 5, 6] as const) {
      let state = createInitialGameState({
        playerCount: count,
        seats: Array.from({ length: count }, (_, i) => ({ name: `Bot ${i + 1}`, isAI: true })),
      });
      let steps = 0;
      const maxSteps = 1200;
      while (state.phase !== 'game_over' && steps < maxSteps) {
        const next = runAIStep(state);
        expect(next).not.toBe(state);
        for (const p of next.players) {
          expect(p.hand.length).toBeLessThanOrEqual(6);
        }
        state = next;
        steps++;
      }
      // Verify game progressed smoothly across multiple rounds (or finished cleanly)
      expect(state.round).toBeGreaterThanOrEqual(2);
    }
  });

  it('enforces all 5 v13 balance patches (3/4/4 threshold, 5P 3v2 boost, 2·2·1 Supply Chain, 3a rewards, Commissioner 1B)', async () => {
    const { getSymbolThreshold, getObjectiveProgress, resolveElectionPower } = await import('./engine');
    const { OBJECTIVES } = await import('./data');

    // 1. Event Symbol Thresholds: 3 (4P), 4 (5P), 4 (6P)
    expect(getSymbolThreshold(4)).toBe(3);
    expect(getSymbolThreshold(5)).toBe(4);
    expect(getSymbolThreshold(6)).toBe(4);

    // 2. 5P 3v2 underdog team starts with 3 pawns & 2 Corruption each
    const s5 = createInitialGameState({
      playerCount: 5,
      seats: Array.from({ length: 5 }, (_, i) => ({ name: `P${i + 1}`, isAI: true })),
    });
    const team0 = s5.players.filter((p) => p.teamId === 0);
    const team1 = s5.players.filter((p) => p.teamId === 1);
    expect(team0).toHaveLength(3);
    expect(team1).toHaveLength(2);
    for (const p of team0) {
      expect(p.maxPawns).toBe(2);
      expect(p.corruption).toBe(1);
    }
    for (const p of team1) {
      expect(p.maxPawns).toBe(3);
      expect(p.corruption).toBe(2);
    }

    // 3. Full Supply Chain requires 2 Drugs + 2 Weapons + 1 Hostage (5 tokens)
    expect(OBJECTIVES['balanced_stock_2each'].target).toBe(5);
    const whCell = s5.board.find((c) => c.building?.type === 'warehouse' && c.building.ownerId === 0)!;
    const whCell2 = s5.board.find((c) => c.kind === 'empty' && !c.building)!;
    const testState = {
      ...s5,
      board: s5.board.map((c) => {
        if (c.id === whCell.id) {
          return { ...c, building: { ...c.building!, tokens: ['drug', 'drug', 'weapon'] as const } };
        }
        if (c.id === whCell2.id) {
          return { ...c, building: { type: 'warehouse' as const, ownerId: 0, tokens: ['weapon', 'hostage'] as const } };
        }
        return c;
      }),
    };
    const prog = getObjectiveProgress(testState as typeof s5, 0, 'balanced_stock_2each');
    expect(prog.completed).toBe(true);
    expect(prog.current).toBe(5);
    expect(prog.target).toBe(5);

    // 4. Tier-3 3a venues: bank-3a = Drugs 10 + 6 Corr; casino-3a = Weapons 10 + 6 Corr
    const bank3a = createBankDecks()[3].find((v) => v.id === 'bank-3a')!;
    const casino3a = createCasinoDecks()[3].find((v) => v.id === 'casino-3a')!;
    expect(bank3a.reward).toEqual({ type: 'set_tracks_10', track: 'drugs', corruption: 6 });
    expect(casino3a.reward).toEqual({ type: 'set_tracks_10', track: 'weapons', corruption: 6 });

    // 5. Commissioner builds 1 brand-new Warehouse on any empty lot, filled with 3 chosen tokens
    const emptyTarget = s5.board.find((c) => c.kind === 'empty' && !c.building)!;
    const whCountBefore = s5.board.filter(
      (c) => c.building?.ownerId === 0 && c.building.type === 'warehouse'
    ).length;
    const commState = {
      ...s5,
      phase: 'election_power' as const,
      pending: {
        ...s5.pending,
        electionRoleIndex: 1,
        electionRoleRecipient: 0,
      },
    };
    const afterComm = resolveElectionPower(commState as typeof s5, {
      kind: 'commissioner',
      tokens: ['drug', 'weapon', 'hostage'],
      cellId: emptyTarget.id,
    });
    const whCountAfter = afterComm.board.filter(
      (c) => c.building?.ownerId === 0 && c.building.type === 'warehouse'
    ).length;
    expect(whCountAfter).toBe(whCountBefore + 1);
    const newWh = afterComm.board.find((c) => c.id === emptyTarget.id)!.building!;
    expect(newWh.ownerId).toBe(0);
    expect(newWh.type).toBe('warehouse');
    expect(newWh.tokens).toEqual(['drug', 'weapon', 'hostage']);

    // 6. Option B Mayor Guardrail: Mayor cannot replace an already-completed objective
    const mayorState = {
      ...s5,
      phase: 'election_power' as const,
      unusedObjectivesB: s5.unusedObjectivesB.filter((id) => id !== 'banks_3'),
      players: s5.players.map((p) =>
        p.id === 1 ? { ...p, objectives: ['drugs_track_10', 'banks_3'] as const, drugsTrack: 10 } : p
      ),
      pending: {
        ...s5.pending,
        electionRoleIndex: 0,
        electionRoleRecipient: 0,
      },
    };
    const afterMayorOnDone = resolveElectionPower(mayorState as typeof s5, {
      kind: 'mayor',
      targetPlayerId: 1,
      pile: 'A',
    });
    expect(afterMayorOnDone.players[1].objectives[0]).toBe('drugs_track_10');
    const afterMayorOnIncomplete = resolveElectionPower(mayorState as typeof s5, {
      kind: 'mayor',
      targetPlayerId: 1,
      pile: 'B',
    });
    expect(afterMayorOnIncomplete.players[1].objectives[1]).not.toBe('banks_3');
  });

  it('strictly enforces pawn ownership on Move and pawn-on-correct-tile rules for Build, Produce, Sell & Kidnap', async () => {
    const {
      resolveChosenAction,
      selectPawnToMove,
      moveSelectedPawnToCell,
      resolveBuildChoice,
    } = await import('./engine');

    let st = createInitialGameState({
      playerCount: 4,
      seats: [
        { name: 'P0', isAI: false },
        { name: 'P1', isAI: true },
        { name: 'P2', isAI: false }, // teammate of P0 (team 0)
        { name: 'P3', isAI: true },
      ],
    });
    // Deploy pawns: P0 on Hacienda (0-0) & Bank (1-3) -> NO empty lots!
    // P2 (teammate) on empty lot (0-2) & Hacienda (0-0)
    st = {
      ...st,
      phase: 'choose_action',
      pawns: [
        { id: 'pw-0a', ownerId: 0, cellId: '0-0' },
        { id: 'pw-0b', ownerId: 0, cellId: '1-3' },
        { id: 'pw-2a', ownerId: 2, cellId: '0-2' },
        { id: 'pw-2b', ownerId: 2, cellId: '0-0' },
      ],
      pending: { actorId: 0, remainingCards: [] },
    };

    // 1. MOVE: P0 can ONLY select/move P0's own pawns, NEVER teammate P2's pawns
    const moveState = resolveChosenAction(st, 'move');
    expect(moveState.phase).toBe('action_move');
    expect(moveState.pending.movingPlayerQueue).toEqual([0]);
    const triedSelectPartner = selectPawnToMove(moveState, 'pw-2a');
    expect(triedSelectPartner.pending.selectedPawnId).toBe('pw-0a'); // unchanged!
    const movedPartnerCell = moveSelectedPawnToCell(
      { ...moveState, pending: { ...moveState.pending, selectedPawnId: 'pw-2a' } },
      '0-5'
    );
    expect(movedPartnerCell.pawns.find((pw) => pw.id === 'pw-2a')?.cellId).toBe('0-2'); // untouched!

    // 2. BUILD: Teammate P2 plays Build while P0 has NO pawn on an empty tile -> P0 is NOT queued and CANNOT build!
    const partnerBuildState = resolveChosenAction(
      { ...st, pending: { actorId: 2, remainingCards: [] } },
      'build'
    );
    expect(partnerBuildState.phase).toBe('action_build');
    expect(partnerBuildState.pending.buildQueue).toEqual([{ playerId: 2, cellId: '0-2' }]);
    const afterP2Build = resolveBuildChoice(partnerBuildState, 'drug_lab');
    expect(afterP2Build.board.find((c) => c.id === '0-2')?.building?.ownerId).toBe(2);
    expect(afterP2Build.phase).not.toBe('action_build'); // P0 was NEVER prompted to build!

    // 3. PRODUCE: Teammate P0 standing on P2's Drug Lab (0-2) must NOT trigger P2's Lab unless P2's own pawn is there
    const prodCheckState = {
      ...afterP2Build,
      phase: 'choose_action' as const,
      pawns: [
        { id: 'pw-0a', ownerId: 0, cellId: '0-2' }, // P0 stands on P2's lab
        { id: 'pw-2a', ownerId: 2, cellId: '0-0' }, // P2 is NOT on their own lab
      ],
      pending: { actorId: 0, remainingCards: [] },
    };
    const p2DrugsBefore = prodCheckState.players[2].drugsTrack;
    const afterProd = resolveChosenAction(prodCheckState, 'produce');
    expect(afterProd.players[2].drugsTrack).toBe(p2DrugsBefore); // did NOT produce without owner pawn!
  });

  it('lets each player pick where their pawns move after completing a Bank or Casino', async () => {
    const {
      executeVenueAction,
      chooseVenueReplacementTier,
      selectPawnToMove,
      moveSelectedPawnToCell,
      finishMovingPawns,
    } = await import('./engine');

    const base = createInitialGameState({
      playerCount: 4,
      seats: [
        { name: 'P0', isAI: false },
        { name: 'P1', isAI: false },
        { name: 'P2', isAI: false },
        { name: 'P3', isAI: false },
      ],
    });

    const bankCell = base.board.find((c) => c.kind === 'bank' && c.venue && c.venue.tier === 1)!;
    const targetP0 = '1-1';
    const targetP1 = '1-2';
    const otherP0Cell = '0-0';

    const ready = {
      ...base,
      phase: 'action_venue' as const,
      players: base.players.map((p) =>
        p.id === 0 ? { ...p, weaponsTrack: 5 } : p
      ),
      pawns: [
        { id: 'pw-0-bank', ownerId: 0, cellId: bankCell.id },
        { id: 'pw-0-other', ownerId: 0, cellId: otherP0Cell },
        { id: 'pw-1-bank', ownerId: 1, cellId: bankCell.id },
      ],
      pending: {
        actorId: 0,
        remainingCards: [],
        venueKind: 'bank' as const,
        eligibleVenueCells: [bankCell.id],
      },
    };

    // 1. Complete the Bank Heist -> pawns stay on tile until replacement & player choice
    const afterHeist = executeVenueAction(ready, bankCell.id);
    expect(afterHeist.pending.awaitingReplacementSlot?.cellId).toBe(bankCell.id);
    expect(afterHeist.pawns.find((pw) => pw.id === 'pw-0-bank')?.cellId).toBe(bankCell.id);
    expect(afterHeist.pawns.find((pw) => pw.id === 'pw-1-bank')?.cellId).toBe(bankCell.id);

    // 2. Choose replacement tier -> enters action_venue_relocate starting with P0
    const relocP0 = chooseVenueReplacementTier(afterHeist, 2);
    expect(relocP0.phase).toBe('action_venue_relocate');
    expect(relocP0.pending.movingPlayerQueue).toEqual([0, 1]);
    expect(relocP0.pending.selectedPawnId).toBe('pw-0-bank');

    // P0 CANNOT select or move their unrelated pawn ('pw-0-other') or rival pawn ('pw-1-bank')
    const triedOther = selectPawnToMove(relocP0, 'pw-0-other');
    expect(triedOther.pending.selectedPawnId).toBe('pw-0-bank');
    const triedRival = selectPawnToMove(relocP0, 'pw-1-bank');
    expect(triedRival.pending.selectedPawnId).toBe('pw-0-bank');

    // P0 picks where their pawn from the Bank moves
    const movedP0 = moveSelectedPawnToCell(relocP0, targetP0);
    expect(movedP0.pawns.find((pw) => pw.id === 'pw-0-bank')?.cellId).toBe(targetP0);
    expect(movedP0.pawns.find((pw) => pw.id === 'pw-0-other')?.cellId).toBe(otherP0Cell);

    // 3. P0 finishes -> P1 (who also had a pawn on that Bank) picks where their pawn moves
    const relocP1 = finishMovingPawns(movedP0);
    expect(relocP1.phase).toBe('action_venue_relocate');
    expect(relocP1.pending.movingPlayerQueue).toEqual([1]);
    expect(relocP1.pending.selectedPawnId).toBe('pw-1-bank');

    const movedP1 = moveSelectedPawnToCell(relocP1, targetP1);
    expect(movedP1.pawns.find((pw) => pw.id === 'pw-1-bank')?.cellId).toBe(targetP1);

    // 4. P1 finishes -> relocation phase cleanly ends and flow resumes
    const done = finishMovingPawns(movedP1);
    expect(done.phase).not.toBe('action_venue_relocate');
    expect(done.pending.movablePawnIds).toBeUndefined();
    expect(done.pawns.find((pw) => pw.id === 'pw-0-bank')?.cellId).toBe(targetP0);
    expect(done.pawns.find((pw) => pw.id === 'pw-1-bank')?.cellId).toBe(targetP1);
  });

  it('permanently completes and removes an objective once achieved (never reverts, Mayor cannot swap)', async () => {
    const {
      evaluateObjectivesAndVictory,
      getObjectiveProgress,
      resolveElectionPower,
    } = await import('./engine');

    const base = createInitialGameState({
      playerCount: 4,
      seats: [
        { name: 'P0', isAI: false },
        { name: 'P1', isAI: false },
        { name: 'P2', isAI: false },
        { name: 'P3', isAI: false },
      ],
    });

    // Give P0 corruption_10 (Pile A) and role_mayor (Pile B)
    const testState = {
      ...base,
      phase: 'beat_play' as const,
      players: base.players.map((p) =>
        p.id === 0
          ? {
              ...p,
              objectives: ['corruption_10', 'role_mayor'] as ['corruption_10', 'role_mayor'],
              completedObjectiveSlots: [false, false] as [boolean, boolean],
              completedObjectives: false,
              corruption: 10,
            }
          : p
      ),
    };

    // 1. P0 hits 10 Corruption -> Pile A objective is permanently DONE & removed!
    const afterDoneA = evaluateObjectivesAndVictory(testState);
    expect(afterDoneA.players[0].completedObjectiveSlots).toEqual([true, false]);
    expect(afterDoneA.players[0].completedObjectives).toBe(false);

    // 2. Even if P0 later spends all Corruption down to 0, Pile A stays permanently DONE & removed!
    const afterSpend = evaluateObjectivesAndVictory({
      ...afterDoneA,
      players: afterDoneA.players.map((p) => (p.id === 0 ? { ...p, corruption: 0 } : p)),
    });
    expect(afterSpend.players[0].completedObjectiveSlots).toEqual([true, false]);
    const progA = getObjectiveProgress(afterSpend, 0, 'corruption_10');
    expect(progA.completed).toBe(true);
    expect(progA.removed).toBe(true);

    // 3. Mayor cannot replace P0's DONE & removed Pile A objective
    const mayorTry = resolveElectionPower(
      {
        ...afterSpend,
        phase: 'election_power',
        pending: { ...afterSpend.pending, electionRoleIndex: 0, electionRoleRecipient: 1 },
      },
      { kind: 'mayor', targetPlayerId: 0, pile: 'A' }
    );
    expect(mayorTry.players[0].objectives[0]).toBe('corruption_10');
    expect(mayorTry.players[0].completedObjectiveSlots[0]).toBe(true);

    // 4. P0 becomes Mayor -> Pile B is DONE & removed, unlocking completedObjectives even if later unseated!
    const afterMayor = evaluateObjectivesAndVictory({
      ...afterSpend,
      roles: { ...afterSpend.roles, mayor: 0 },
    });
    expect(afterMayor.players[0].completedObjectiveSlots).toEqual([true, true]);
    expect(afterMayor.players[0].completedObjectives).toBe(true);

    const afterLostMayor = evaluateObjectivesAndVictory({
      ...afterMayor,
      roles: { ...afterMayor.roles, mayor: 1 },
    });
    expect(afterLostMayor.players[0].completedObjectiveSlots).toEqual([true, true]);
    expect(afterLostMayor.players[0].completedObjectives).toBe(true);
  });

  it('starts the board with mixed tiers (2x 1★, 1x 2★, 1x 3★) for both Banks and Casinos', () => {
    const s = createInitialGameState({
      playerCount: 4,
      seats: [
        { name: 'P0', isAI: false },
        { name: 'P1', isAI: false },
        { name: 'P2', isAI: false },
        { name: 'P3', isAI: false },
      ],
    });
    const bankTiers = s.board
      .filter((c) => c.kind === 'bank' && c.venue)
      .map((c) => c.venue!.tier)
      .sort();
    const casinoTiers = s.board
      .filter((c) => c.kind === 'casino' && c.venue)
      .map((c) => c.venue!.tier)
      .sort();
    expect(bankTiers).toEqual([1, 1, 2, 3]);
    expect(casinoTiers).toEqual([1, 1, 2, 3]);
  });

  it('requires a 1-time secret table pot >= 5 Corruption to unlock Elections and discards all tokens pass or fail', async () => {
    const { submitElectionUnlockBid } = await import('./engine');

    const base = createInitialGameState({
      playerCount: 4,
      seats: [
        { name: 'P0', isAI: false },
        { name: 'P1', isAI: false },
        { name: 'P2', isAI: false },
        { name: 'P3', isAI: false },
      ],
    });

    const unlockStart = {
      ...base,
      phase: 'election_unlock' as const,
      players: base.players.map((p) => ({ ...p, corruption: 3 })),
      pending: {
        actorId: 0,
        remainingCards: [],
        electionRoleIndex: 0,
        electionBids: {},
        electionBidderQueue: [0, 1, 2, 3],
        electionReturnPhase: 'beat_play' as const,
      },
    };

    // Case 1: Table pot = 4 (< 5) -> Elections CANCELLED, ALL 4 tokens STILL discarded!
    let sFail = submitElectionUnlockBid(unlockStart, 2);
    sFail = submitElectionUnlockBid(sFail, 1);
    sFail = submitElectionUnlockBid(sFail, 1);
    sFail = submitElectionUnlockBid(sFail, 0);
    expect(sFail.phase).not.toBe('election_bid');
    expect(sFail.phase).not.toBe('election_unlock');
    expect(sFail.players[0].corruption).toBe(1); // 3 - 2 = 1 (spent!)
    expect(sFail.players[1].corruption).toBe(2); // 3 - 1 = 2 (spent!)
    expect(sFail.players[2].corruption).toBe(2); // 3 - 1 = 2 (spent!)
    expect(sFail.players[3].corruption).toBe(3); // 3 - 0 = 3

    // Case 2: Table pot = 5 (>= 5) -> Elections UNLOCKED into election_bid (Mayor), all 5 tokens spent!
    let sPass = submitElectionUnlockBid(unlockStart, 2);
    sPass = submitElectionUnlockBid(sPass, 2);
    sPass = submitElectionUnlockBid(sPass, 1);
    sPass = submitElectionUnlockBid(sPass, 0);
    expect(sPass.phase).toBe('election_bid');
    expect(sPass.pending.electionRoleIndex).toBe(0);
    expect(sPass.players[0].corruption).toBe(1);
    expect(sPass.players[1].corruption).toBe(1);
    expect(sPass.players[2].corruption).toBe(2);
    expect(sPass.players[3].corruption).toBe(3);
  });

  it('spends and loses required Weapons/Drugs track points, Corruption, and stored tokens on Banks and Casinos', async () => {
    const { executeVenueAction, getPlayerStock } = await import('./engine');
    const { createBankDecks } = await import('./data');

    const base = createInitialGameState({
      playerCount: 4,
      seats: [
        { name: 'P0', isAI: false },
        { name: 'P1', isAI: false },
        { name: 'P2', isAI: false },
        { name: 'P3', isAI: false },
      ],
    });

    // Test Tier-3 Big Bank (pin bank-3b: costs 4 pawns, 7 Weapons track, 4 Corruption, 1 Weapon token; reward: Role + 4 Drugs)
    const bigBankCell = base.board.find((c) => c.kind === 'bank' && c.venue?.tier === 3)!;
    const bank3b = createBankDecks()[3].find((v) => v.id === 'bank-3b')!;
    const p0Wh = base.board.find((c) => c.building?.ownerId === 0 && c.building.type === 'warehouse')!;

    const readyBank = {
      ...base,
      phase: 'action_venue' as const,
      board: base.board.map((c) => {
        if (c.id === bigBankCell.id) return { ...c, venue: bank3b };
        if (c.id === p0Wh.id && c.building) {
          return { ...c, building: { ...c.building, tokens: ['weapon' as const] } };
        }
        return c;
      }),
      players: base.players.map((p) =>
        p.id === 0
          ? { ...p, weaponsTrack: 5, corruption: 3 }
          : p.id === 2
          ? { ...p, weaponsTrack: 4, corruption: 3 }
          : p
      ),
      pawns: [
        { id: 'pw-0a', ownerId: 0, cellId: bigBankCell.id },
        { id: 'pw-0b', ownerId: 0, cellId: bigBankCell.id },
        { id: 'pw-2a', ownerId: 2, cellId: bigBankCell.id },
        { id: 'pw-2b', ownerId: 2, cellId: bigBankCell.id },
      ],
      pending: {
        actorId: 0,
        remainingCards: [],
        venueKind: 'bank' as const,
        eligibleVenueCells: [bigBankCell.id],
      },
    };

    const afterBank = executeVenueAction(readyBank, bigBankCell.id);
    // Team started with 5 + 4 = 9 Weapons -> spent 7 -> must have 2 Weapons left (P0: 0, P2: 2)!
    expect(afterBank.players[0].weaponsTrack + afterBank.players[2].weaponsTrack).toBe(2);
    expect(afterBank.players[0].weaponsTrack).toBe(0);
    expect(afterBank.players[2].weaponsTrack).toBe(2);
    // Team started with 3 + 3 = 6 Corruption -> spent 4 -> must have 2 Corruption left (P0: 0, P2: 2)!
    expect(afterBank.players[0].corruption + afterBank.players[2].corruption).toBe(2);
    expect(afterBank.players[0].corruption).toBe(0);
    expect(afterBank.players[2].corruption).toBe(2);
    // Stored Weapon token was spent & lost!
    expect(getPlayerStock(afterBank, 0).weapon).toBe(0);

    // Test Tier-1 Casino (costs 2 pawns, 2 Drugs track; reward never grants Drugs)
    const tier1Casino = base.board.find((c) => c.kind === 'casino' && c.venue?.tier === 1)!;
    const readyCasino = {
      ...base,
      phase: 'action_venue' as const,
      players: base.players.map((p) =>
        p.id === 0 ? { ...p, drugsTrack: 3 } : p
      ),
      pawns: [
        { id: 'pw-0a', ownerId: 0, cellId: tier1Casino.id },
        { id: 'pw-2a', ownerId: 2, cellId: tier1Casino.id },
      ],
      pending: {
        actorId: 0,
        remainingCards: [],
        venueKind: 'casino' as const,
        eligibleVenueCells: [tier1Casino.id],
      },
    };
    const afterCasino = executeVenueAction(readyCasino, tier1Casino.id);
    // P0 started with 3 Drugs -> paid 2 -> must have 1 Drug left!
    expect(afterCasino.players[0].drugsTrack).toBe(1);
  });

  it('tracks playedCardsThisRound in exact chronological order with chosen actions and bots cooperate with teammates', async () => {
    const { playCard, resolveChosenAction } = await import('./engine');
    const { runAIStep } = await import('./ai');

    const base = createInitialGameState({
      playerCount: 4,
      seats: [
        { name: 'Human0', isAI: false },
        { name: 'Bot1', isAI: true },
        { name: 'AllyBot2', isAI: true },
        { name: 'Bot3', isAI: true },
      ],
    });

    // Place Human0 on a Tier-1 Bank (needs 2 pawns, 2 Weapons) and give team 3 Weapons; give AllyBot2 a Move card
    const bank1 = base.board.find((c) => c.kind === 'bank' && c.venue?.tier === 1)!;
    const empty1 = base.board.find((c) => c.kind === 'empty' && !c.building)!;
    const setupState = {
      ...base,
      phase: 'beat_play' as const,
      firstPlayerIndex: 0,
      currentTurnOffset: 0,
      pawns: [
        { id: 'pw-0a', ownerId: 0, cellId: bank1.id },
        { id: 'pw-2a', ownerId: 2, cellId: empty1.id },
      ],
      players: base.players.map((p) => {
        if (p.id === 0) {
          return {
            ...p,
            weaponsTrack: 3,
            hand: [{ id: 'c-p0', actions: ['build', 'sell'] as ['build', 'sell'], symbol: 'reroll' as const }],
          };
        }
        if (p.id === 2) {
          return {
            ...p,
            weaponsTrack: 1,
            hand: [
              { id: 'c-p2-move', actions: ['move', 'kidnap'] as ['move', 'kidnap'], symbol: 'dynamite' as const },
              { id: 'c-p2-sell', actions: ['sell', 'produce'] as ['sell', 'produce'], symbol: 'war' as const },
            ],
          };
        }
        return p;
      }),
    };

    // Human0 plays c-p0 -> recorded as seq #1 -> chooses 'build' -> chosenAction stamped!
    const afterP0Play = playCard(setupState, 'c-p0', 'vertical');
    expect(afterP0Play.playedCardsThisRound).toHaveLength(1);
    expect(afterP0Play.playedCardsThisRound[0].seq).toBe(1);
    expect(afterP0Play.playedCardsThisRound[0].playerId).toBe(0);

    const afterP0Act = resolveChosenAction(afterP0Play, 'build');
    expect(afterP0Act.playedCardsThisRound[0].chosenAction).toBe('build');

    // Now simulate AllyBot2's turn directly: should choose c-p2-move -> 'move' -> reinforce Human0's Bank!
    const allyTurn = {
      ...setupState,
      currentTurnOffset: 2,
      playedCardsThisRound: afterP0Act.playedCardsThisRound,
    };
    let s = runAIStep(allyTurn); // plays c-p2-move
    expect(s.playedCardsThisRound).toHaveLength(2);
    expect(s.playedCardsThisRound[1].seq).toBe(2);
    expect(s.playedCardsThisRound[1].playerId).toBe(2);
    expect(s.playedCardsThisRound[1].card.id).toBe('c-p2-move');

    s = runAIStep(s); // chooses 'move'
    expect(s.playedCardsThisRound[1].chosenAction).toBe('move');

    s = runAIStep(s); // executes move -> AllyBot2's pawn moves onto bank1.id to reinforce Human0!
    expect(s.pawns.some((pw) => pw.ownerId === 2 && pw.cellId === bank1.id)).toBe(true);
  });
});



