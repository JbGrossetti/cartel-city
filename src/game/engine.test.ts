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

  it('initializes opposite teams, 7 cards, 1 warehouse (3 slots), and 4 lvl-1 banks/casinos', () => {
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
      expect(p.hand).toHaveLength(7);
      expect(p.weaponsTrack).toBe(1);
      expect(p.drugsTrack).toBe(1);
      expect(p.corruption).toBe(1);
      expect(getPlayerFreeWarehouseSlots(state, p.id)).toBe(3);
    }
    const banksOnBoard = state.board.filter((c) => c.kind === 'bank' && c.venue?.tier === 1);
    const casinosOnBoard = state.board.filter((c) => c.kind === 'casino' && c.venue?.tier === 1);
    expect(banksOnBoard).toHaveLength(4);
    expect(casinosOnBoard).toHaveLength(4);
  });

  it('supports horizontal banking in Beat 1 and card-order choice in Beat 2', () => {
    let state = createInitialGameState({
      playerCount: 4,
      seats: [
        { name: 'P1', isAI: false },
        { name: 'P2', isAI: false },
        { name: 'P3', isAI: false },
        { name: 'P4', isAI: false },
      ],
    });
    // Place 8 setup pawns
    for (let i = 0; i < 8; i++) {
      state = placeSetupPawn(state, '0-0');
    }
    expect(state.phase).toBe('beat_play');
    expect(state.beat).toBe(1);

    // All 4 players bank horizontally in Beat 1
    for (let i = 0; i < 4; i++) {
      const pid = getInteractivePlayerId(state);
      const card = state.players[pid].hand[0];
      state = playCard(state, card.id, 'horizontal');
      // If a symbol triggered, skip/auto-advance for test simplicity
      let safety = 0;
      while (state.phase !== 'beat_play' && safety < 20) {
        state = {
          ...state,
          players: state.players.map((p) => ({ ...p, isAI: true })),
        };
        state = runAIStep(state);
        state = {
          ...state,
          players: state.players.map((p) => ({ ...p, isAI: false })),
        };
        safety++;
      }
    }
    expect(state.beat).toBe(2);
    // Player 0 plays 2nd card -> should enter choose_order (or symbol first)
    const card2 = state.players[0].hand[0];
    state = playCard(state, card2.id, 'vertical');
    expect(['choose_order', 'symbol_dynamite', 'symbol_vehicle', 'symbol_war', 'symbol_reroll', 'election_bid']).toContain(
      state.phase
    );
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
        state = next;
        steps++;
      }
      // Verify game progressed smoothly across multiple rounds (or finished cleanly)
      expect(state.round).toBeGreaterThanOrEqual(2);
    }
  });
});
