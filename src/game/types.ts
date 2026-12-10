export type Language = 'en' | 'fr';

export type ActionType =
  | 'move'
  | 'build'
  | 'heist'
  | 'casino'
  | 'produce'
  | 'sell'
  | 'kidnap';

export type EventSymbol =
  | 'dynamite'
  | 'vehicle'
  | 'war'
  | 'elections'
  | 'reroll';

export type BuildingType = 'warehouse' | 'drug_lab' | 'weapons_factory';

export type ResourceType = 'drug' | 'weapon' | 'hostage';

export type RoleType = 'mayor' | 'commissioner' | 'godfather';

export type TeamId = 0 | 1 | 2;

export type CellKind = 'empty' | 'residence' | 'bank' | 'casino' | 'water';

export type ObjectivePile = 'A' | 'B';

export type ObjectiveId =
  // Pile A (7 personal economy/stock/track objectives)
  | 'hostages_7'
  | 'drugs_stock_6'
  | 'weapons_stock_6'
  | 'corruption_10'
  | 'drugs_track_10'
  | 'weapons_track_10'
  | 'balanced_stock_2each'
  // Pile B (7 role & team heist objectives)
  | 'role_mayor'
  | 'role_commissioner'
  | 'role_godfather'
  | 'casinos_3'
  | 'big_jack_3star'
  | 'big_bank_3star'
  | 'banks_3';

export type EventCardId =
  | 'economic_crisis'
  | 'construction_boom'
  | 'friendly_negotiation'
  | 'season_change'
  | 'weekend'
  | 'elections_event';

export interface LocalizedText {
  en: string;
  fr: string;
}

export interface ActionCard {
  id: string;
  actions: [ActionType, ActionType] | [ActionType];
  symbol: EventSymbol;
}

export interface PlayedCard {
  card: ActionCard;
  orientation: 'vertical' | 'horizontal';
  resolved: boolean;
  beatPlayed: 1 | 2;
}

export interface PlayedTableEntry {
  seq: number;
  playerId: number;
  beat: 1 | 2;
  card: ActionCard;
  chosenAction?: ActionType;
  triggeredSymbol?: boolean;
}

export interface ObjectiveDef {
  id: ObjectiveId;
  pile: ObjectivePile;
  title: LocalizedText;
  description: LocalizedText;
  target: number;
  art: string;
}

export type RewardEffect =
  | { type: 'tracks'; drugs?: number; weapons?: number; corruption?: number }
  | { type: 'set_tracks_10'; track: 'drugs' | 'weapons' | 'both'; corruption?: number }
  | { type: 'free_building'; buildings: (BuildingType | 'any')[]; drugs?: number; weapons?: number; corruption?: number }
  | { type: 'claim_role'; drugs?: number; weapons?: number }
  | { type: 'fill_warehouses' }
  | { type: 'team_sell_bonus' }
  | { type: 'free_heist_or_casino'; maxTier: 2; corruption?: number };

export interface VenueCard {
  id: string;
  kind: 'bank' | 'casino';
  tier: 1 | 2 | 3;
  name: LocalizedText;
  cost: {
    pawns: number;
    weapons?: number;
    drugs?: number;
    corruption?: number;
    weaponToken?: number;
    drugToken?: number;
  };
  rewardText: LocalizedText;
  reward: RewardEffect;
}

export interface EventCardDef {
  id: EventCardId;
  title: LocalizedText;
  description: LocalizedText;
  art: string;
}

export interface Building {
  id: string;
  ownerId: number;
  type: BuildingType;
  tokens: ResourceType[]; // Only used when type === 'warehouse', max capacity = 3
}

export interface Pawn {
  id: string;
  ownerId: number;
  cellId: string;
  isGodfatherBonus?: boolean;
}

export interface BoardCell {
  id: string;
  row: number;
  col: number;
  kind: CellKind;
  building: Building | null;
  venue: VenueCard | null;
  venueSlotIndex?: number;
}

export interface Player {
  id: number;
  name: string;
  teamId: TeamId;
  color: string;
  colorName: LocalizedText;
  isAI: boolean;
  weaponsTrack: number;
  drugsTrack: number;
  corruption: number;
  hand: ActionCard[];
  playedThisRound: PlayedCard[];
  objectives: [ObjectiveId, ObjectiveId];
  completedObjectiveSlots: [boolean, boolean]; // Once an objective is completed, it is permanently DONE and removed
  completedObjectives: boolean; // True once BOTH objectives are permanently DONE (unlocks teammate peek)
  maxPawns: number; // Starts 2, up to 4 (+1 if Godfather)
}

export interface TeamState {
  id: TeamId;
  name: LocalizedText;
  accent: string;
  banksRobbed: VenueCard[];
  casinosControlled: VenueCard[];
}

export type GamePhase =
  | 'setup_pawns'       // Initial alternating placement of 2 pawns per player
  | 'beat_play'         // Beat 1 or Beat 2: active player plays a card (vertical/horizontal in Beat 1, immediate in Beat 2)
  | 'choose_order'      // Beat 2 with a banked card: choose which of the 2 cards to resolve first
  | 'choose_action'     // Choose which action on the resolving card to perform
  | 'action_move'       // Reposition all of active player's pawns
  | 'action_build'      // Team pawns on empty cells choose buildings to construct
  | 'action_venue'      // Resolve Bank Heist or Casino Takeover + choose replacement tier
  | 'action_venue_relocate' // After completing a Bank or Casino, each player with pawns there picks where their pawns move
  | 'action_sell'       // Sell stored tokens & pick hostage reward bonuses
  | 'symbol_dynamite'   // Destroy an enemy building
  | 'symbol_vehicle'    // Free move of pawns
  | 'symbol_war'        // Remove 2 corruption from an enemy
  | 'symbol_reroll'     // Discard & redraw any cards
  | 'election_unlock'   // 1-time secret table pot vote (>= 5 Corruption total, all discarded) to corrupt City Hall & unlock all 3 role auctions
  | 'election_bid'      // Blind-bid corruption for current election role
  | 'election_assign'   // Winning team chooses which member takes the role + executes role power
  | 'election_power'    // Execute Mayor (reroll target objective) or Commissioner (steal all buildings of target)
  | 'event_resolve'     // End-of-round Event card interactive resolution (Construction Boom / Friendly Negotiation / Weekend)
  | 'game_over';

export interface PendingResolution {
  actorId: number;
  remainingCards: ActionCard[]; // Cards still to resolve for this player's turn
  activeCard?: ActionCard;
  chosenAction?: ActionType;
  // For move / vehicle / weekend / post-venue relocation: which player's pawns are being positioned
  movingPlayerQueue?: number[];
  selectedPawnId?: string | null;
  movablePawnIds?: string[]; // When set (e.g. post-venue relocation), only these pawn IDs may be moved
  // For build / construction boom
  buildQueue?: { playerId: number; cellId: string }[];
  // For venue (bank/casino)
  venueKind?: 'bank' | 'casino';
  eligibleVenueCells?: string[];
  awaitingReplacementSlot?: { cellId: string; kind: 'bank' | 'casino'; winnerId: number };
  venueRelocateOwnerQueue?: number[];
  venueRelocateCellId?: string;
  venueRelocateName?: LocalizedText;
  remainingVenueCandidates?: string[];
  // For sell
  sellQueue?: number[];
  // For symbol triggers queued during a card play
  symbolQueue?: { symbol: EventSymbol; playerId: number }[];
  // For elections
  electionRoleIndex?: number; // 0=mayor, 1=commissioner, 2=godfather
  electionBids?: Record<number, number>; // playerId -> bid
  electionBidderQueue?: number[];
  electionWinnerTeam?: TeamId | null;
  electionRoleRecipient?: number;
  electionReturnPhase?: 'beat_play' | 'end_of_round';
  // For end-of-round event
  currentEvent?: EventCardId;
  eventPlayerQueue?: number[];
  // For role claim reward from 3-star Bank/Casino
  pendingClaimRolePlayerId?: number;
}

export interface LogEntry {
  id: string;
  round: number;
  beat: 1 | 2;
  text: LocalizedText;
  tone: 'info' | 'action' | 'symbol' | 'heist' | 'election' | 'event' | 'victory';
}

export interface GameConfig {
  playerCount: 4 | 5 | 6;
  seats: { name: string; isAI: boolean }[];
}

export interface GameState {
  round: number;
  beat: 1 | 2;
  firstPlayerIndex: number;
  currentTurnOffset: number; // 0..players.length-1 relative to firstPlayerIndex
  phase: GamePhase;
  players: Player[];
  teams: TeamState[];
  board: BoardCell[];
  pawns: Pawn[];
  roles: Record<RoleType, number | null>;
  actionDeck: ActionCard[];
  actionDiscard: ActionCard[];
  bankDecks: Record<1 | 2 | 3, VenueCard[]>;
  casinoDecks: Record<1 | 2 | 3, VenueCard[]>;
  eventDeck: EventCardId[];
  eventDiscard: EventCardId[];
  unusedObjectivesA: ObjectiveId[];
  unusedObjectivesB: ObjectiveId[];
  roundSymbolCounts: Record<EventSymbol, number>;
  triggeredSymbolsThisRound: EventSymbol[];
  playedCardsThisRound: PlayedTableEntry[];
  supply: {
    corruption: number;
    drugs: number;
    weapons: number;
    hostages: number;
  };
  pending: PendingResolution;
  winnerTeamId: TeamId | null;
  log: LogEntry[];
  // Pass-and-play privacy helper
  needsPrivacyCurtainForPlayerId: number | null;
}
