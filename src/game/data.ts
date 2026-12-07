import {
  ActionCard,
  ActionType,
  BoardCell,
  EventCardDef,
  EventCardId,
  EventSymbol,
  LocalizedText,
  ObjectiveDef,
  ObjectiveId,
  RoleType,
  TeamId,
  VenueCard,
} from './types';

export const BOARD_COLS = 10;
export const BOARD_ROWS = 7;
export const WAREHOUSE_CAPACITY = 3;

export const PLAYER_PALETTE: { color: string; name: LocalizedText }[] = [
  { color: '#8E1E29', name: { en: 'Oxblood', fr: 'Bordeaux' } },
  { color: '#E2528F', name: { en: 'Bougainvillea', fr: 'Bougainvillier' } },
  { color: '#E9A63B', name: { en: 'Apricot', fr: 'Abricot' } },
  { color: '#4E9AA8', name: { en: 'Azul Pool', fr: 'Bleu Piscine' } },
  { color: '#324A54', name: { en: 'Mineral Slate', fr: 'Ardoise' } },
  { color: '#B86B43', name: { en: 'Terracotta', fr: 'Terre Cuite' } },
];

export const TEAM_META: Record<TeamId, { name: LocalizedText; accent: string }> = {
  0: { name: { en: 'Sinaloa Syndicate', fr: 'Syndicat Sinaloa' }, accent: '#8E1E29' },
  1: { name: { en: 'Medellín Cartel', fr: 'Cartel de Medellín' }, accent: '#E2528F' },
  2: { name: { en: 'Juárez Brotherhood', fr: 'Confrérie Juárez' }, accent: '#4E9AA8' },
};

export const ROLE_ORDER: RoleType[] = ['mayor', 'commissioner', 'godfather'];

export const ROLE_META: Record<
  RoleType,
  { title: LocalizedText; power: LocalizedText; art: string }
> = {
  mayor: {
    title: { en: 'The Mayor', fr: 'Le Maire' },
    power: {
      en: 'Randomly replace 1 objective of any player (same pile A or B).',
      fr: "Change aléatoirement 1 objectif d'un joueur au choix (même pile A ou B).",
    },
    art: '/art/riso_role_mayor.webp',
  },
  commissioner: {
    title: { en: 'The Commissioner', fr: 'Le Commissaire' },
    power: {
      en: 'Fill 1 Warehouse (up to 3 tokens of your choice: Drugs, Weapons, or Hostages) for free.',
      fr: 'Remplissez gratuitement 1 Entrepôt (jusqu’à 3 jetons au choix : Drogue, Armes ou Otages).',
    },
    art: '/art/riso_role_commissioner.webp',
  },
  godfather: {
    title: { en: 'The Godfather', fr: 'Le Parrain' },
    power: {
      en: 'Gain 1 bonus Gangster pawn (up to 5 max) while holding this role.',
      fr: 'Reçoit 1 pion malfrat supplémentaire (max 5) tant que vous détenez ce rôle.',
    },
    art: '/art/riso_role_godfather.webp',
  },
};

export const OBJECTIVES: Record<ObjectiveId, ObjectiveDef> = {
  hostages_7: {
    id: 'hostages_7',
    pile: 'A',
    title: { en: 'Ransom Empire', fr: 'Empire des Otages' },
    description: {
      en: 'Store 7 Hostage tokens in your warehouses.',
      fr: 'Avoir 7 jetons Otage stockés dans vos entrepôts.',
    },
    target: 7,
    art: '/art/riso_obj_hostages.webp',
  },
  drugs_stock_6: {
    id: 'drugs_stock_6',
    pile: 'A',
    title: { en: 'White Gold Stash', fr: 'Stock de Drogue' },
    description: {
      en: 'Store 6 Drug tokens in your warehouses.',
      fr: 'Avoir 6 jetons Drogue stockés dans vos entrepôts.',
    },
    target: 6,
    art: '/art/riso_obj_drug_stash.webp',
  },
  weapons_stock_6: {
    id: 'weapons_stock_6',
    pile: 'A',
    title: { en: 'Secret Armory', fr: 'Arsenal Secret' },
    description: {
      en: 'Store 6 Weapon tokens in your warehouses.',
      fr: 'Avoir 6 jetons Arme stockés dans vos entrepôts.',
    },
    target: 6,
    art: '/art/riso_obj_armory.webp',
  },
  corruption_10: {
    id: 'corruption_10',
    pile: 'A',
    title: { en: 'Untouchable', fr: 'Intouchable' },
    description: {
      en: 'Hold 10 Corruption tokens in your reserve.',
      fr: 'Réunir 10 jetons Corruption.',
    },
    target: 10,
    art: '/art/riso_role_godfather.webp',
  },
  drugs_track_10: {
    id: 'drugs_track_10',
    pile: 'A',
    title: { en: 'Kingpin of Narco', fr: 'Baron de la Drogue' },
    description: {
      en: 'Reach level 10 on the Drugs track.',
      fr: 'Atteindre 10 sur la piste de Drogue.',
    },
    target: 10,
    art: '/art/riso_obj_narco_kingpin.webp',
  },
  weapons_track_10: {
    id: 'weapons_track_10',
    pile: 'A',
    title: { en: 'Warlord', fr: 'Seigneur de Guerre' },
    description: {
      en: 'Reach level 10 on the Weapons track.',
      fr: 'Atteindre 10 sur la piste des Armes.',
    },
    target: 10,
    art: '/art/riso_obj_warlord.webp',
  },
  balanced_stock_2each: {
    id: 'balanced_stock_2each',
    pile: 'A',
    title: { en: 'Full Supply Chain', fr: 'Trafic Diversifié' },
    description: {
      en: 'Store at least 2 Drugs, 2 Weapons, and 1 Hostage in your warehouses.',
      fr: 'Stocker au moins 2 Drogues, 2 Armes et 1 Otage dans vos entrepôts.',
    },
    target: 5,
    art: '/art/riso_obj_supply_chain.webp',
  },
  role_mayor: {
    id: 'role_mayor',
    pile: 'B',
    title: { en: 'City Hall', fr: 'Devenir le Maire' },
    description: {
      en: 'Hold the Mayor role.',
      fr: 'Détenir le rôle du Maire.',
    },
    target: 1,
    art: '/art/riso_role_mayor.webp',
  },
  role_commissioner: {
    id: 'role_commissioner',
    pile: 'B',
    title: { en: 'Dirty Badge', fr: 'Devenir le Commissaire' },
    description: {
      en: 'Hold the Commissioner role.',
      fr: 'Détenir le rôle du Commissaire.',
    },
    target: 1,
    art: '/art/riso_role_commissioner.webp',
  },
  role_godfather: {
    id: 'role_godfather',
    pile: 'B',
    title: { en: 'Crown of Steel', fr: 'Devenir le Parrain' },
    description: {
      en: 'Hold the Godfather role.',
      fr: 'Détenir le rôle du Parrain.',
    },
    target: 1,
    art: '/art/riso_role_godfather.webp',
  },
  casinos_3: {
    id: 'casinos_3',
    pile: 'B',
    title: { en: 'Neon Strip Monopoly', fr: 'Contrôler 3 Casinos' },
    description: {
      en: 'Your team controls 3 Casinos of any tier.',
      fr: 'Contrôler 3 casinos (en équipe).',
    },
    target: 3,
    art: '/art/riso_casino_caper.webp',
  },
  big_jack_3star: {
    id: 'big_jack_3star',
    pile: 'B',
    title: { en: 'Take the Big Jack', fr: 'Contrôler un Big Jack' },
    description: {
      en: 'Your team controls a 3★ Big Jack Casino.',
      fr: 'Contrôler un Big Jack — casino de niveau 3 (en équipe).',
    },
    target: 1,
    art: '/art/riso_venue_big_jack.webp',
  },
  big_bank_3star: {
    id: 'big_bank_3star',
    pile: 'B',
    title: { en: 'Crack the Big Bank', fr: 'Braquer une Big Bank' },
    description: {
      en: 'Your team robs a 3★ Big Bank.',
      fr: 'Braquer une Big Bank — banque de niveau 3 (en équipe).',
    },
    target: 1,
    art: '/art/riso_venue_big_bank.webp',
  },
  banks_3: {
    id: 'banks_3',
    pile: 'B',
    title: { en: 'Vault Breakers', fr: 'Braquer 3 Banques' },
    description: {
      en: 'Your team robs 3 Banks of any tier.',
      fr: 'Braquer 3 banques (en équipe).',
    },
    target: 3,
    art: '/art/riso_bank_heist.webp',
  },
};

export const OBJECTIVES_A_IDS: ObjectiveId[] = Object.values(OBJECTIVES)
  .filter((o) => o.pile === 'A')
  .map((o) => o.id);

export const OBJECTIVES_B_IDS: ObjectiveId[] = Object.values(OBJECTIVES)
  .filter((o) => o.pile === 'B')
  .map((o) => o.id);

export const EVENT_CARDS: Record<EventCardId, EventCardDef> = {
  economic_crisis: {
    id: 'economic_crisis',
    title: { en: 'Economic Crisis', fr: 'Crise économique' },
    description: {
      en: 'Desperate recruits flood the streets. Every player gains +1 pawn (max 4, or 5 for Godfather).',
      fr: 'Chaque joueur gagne 1 pion malfrat supplémentaire (maximum 4, ou 5 pour le Parrain).',
    },
    art: '/art/riso_evt_economic_crisis.webp',
  },
  construction_boom: {
    id: 'construction_boom',
    title: { en: 'Construction Boom', fr: 'Vague de construction' },
    description: {
      en: 'Every player builds 1 building of their choice for free on any empty plot.',
      fr: 'Chaque joueur construit gratuitement 1 bâtiment de son choix sur une case vide.',
    },
    art: '/art/riso_evt_construction_boom.webp',
  },
  friendly_negotiation: {
    id: 'friendly_negotiation',
    title: { en: 'Friendly Negotiation', fr: "Négociation à l'amiable" },
    description: {
      en: 'Each player may discard any number of cards from hand and draw back to 7.',
      fr: "Chaque joueur peut défausser puis repiocher autant de cartes qu'il le souhaite.",
    },
    art: '/art/riso_evt_negotiation.webp',
  },
  season_change: {
    id: 'season_change',
    title: { en: 'Change of Season', fr: 'Changement de saison' },
    description: {
      en: 'Shuffle the entire Event discard pile back into the Event deck.',
      fr: "Mélangez toute la défausse d'événements dans la pioche d'événements.",
    },
    art: '/art/riso_evt_season_change.webp',
  },
  weekend: {
    id: 'weekend',
    title: { en: 'Cartel Weekend', fr: 'Week-end' },
    description: {
      en: 'All players immediately reposition all of their pawns anywhere on the board.',
      fr: 'Tous les joueurs peuvent immédiatement déplacer tous leurs personnages.',
    },
    art: '/art/riso_evt_weekend.webp',
  },
  elections_event: {
    id: 'elections_event',
    title: { en: 'Snap Elections', fr: 'Élections' },
    description: {
      en: 'City Hall is up for grabs! Immediately trigger a full Election phase.',
      fr: "Une phase d'élections complète se déclenche immédiatement.",
    },
    art: '/art/riso_evt_snap_elections.webp',
  },
};

export function createBankDecks(): Record<1 | 2 | 3, VenueCard[]> {
  return {
    1: [
      {
        id: 'bank-1a',
        kind: 'bank',
        tier: 1,
        name: { en: 'Corner Credit Union', fr: 'Caisse de Quartier' },
        cost: { pawns: 2, weapons: 2 },
        rewardText: { en: '+2 Drugs · +2 Corruption', fr: '+2 Drogue · +2 Corruption' },
        reward: { type: 'tracks', drugs: 2, corruption: 2 },
      },
      {
        id: 'bank-1b',
        kind: 'bank',
        tier: 1,
        name: { en: 'Harbor Savings', fr: 'Banque du Port' },
        cost: { pawns: 2, weapons: 2 },
        rewardText: { en: 'Free Warehouse · +2 Drugs', fr: '1 Entrepôt gratuit · +2 Drogue' },
        reward: { type: 'free_building', buildings: ['warehouse'], drugs: 2 },
      },
      {
        id: 'bank-1c',
        kind: 'bank',
        tier: 1,
        name: { en: 'Metro Trust', fr: 'Crédit Métro' },
        cost: { pawns: 2, weapons: 2 },
        rewardText: { en: 'Free Drug Lab · +2 Corruption', fr: '1 Labo de Drogue gratuit · +2 Corruption' },
        reward: { type: 'free_building', buildings: ['drug_lab'], corruption: 2 },
      },
      {
        id: 'bank-1d',
        kind: 'bank',
        tier: 1,
        name: { en: 'Municipal Vault', fr: 'Coffre Municipal' },
        cost: { pawns: 2, weapons: 2 },
        rewardText: { en: '+4 Corruption', fr: '+4 Corruption' },
        reward: { type: 'tracks', corruption: 4 },
      },
    ],
    2: [
      {
        id: 'bank-2a',
        kind: 'bank',
        tier: 2,
        name: { en: 'Banco Central', fr: 'Banco Central' },
        cost: { pawns: 3, weapons: 4, corruption: 2 },
        rewardText: { en: '+5 Drugs · +2 Corruption', fr: '+5 Drogue · +2 Corruption' },
        reward: { type: 'tracks', drugs: 5, corruption: 2 },
      },
      {
        id: 'bank-2b',
        kind: 'bank',
        tier: 2,
        name: { en: 'Armored Clearinghouse', fr: 'Banque Blindée' },
        cost: { pawns: 3, weapons: 4, corruption: 2 },
        rewardText: { en: '1 Warehouse + 1 Weapons Factory · +3 Drugs', fr: '1 Entrepôt + 1 Usine Armes · +3 Drogue' },
        reward: { type: 'free_building', buildings: ['warehouse', 'weapons_factory'], drugs: 3 },
      },
      {
        id: 'bank-2c',
        kind: 'bank',
        tier: 2,
        name: { en: 'Pacific Bullion', fr: 'Réserve Pacifique' },
        cost: { pawns: 3, weapons: 4, corruption: 2 },
        rewardText: { en: '2 Free Buildings of Choice · +2 Drugs', fr: '2 Bâtiments au choix · +2 Drogue' },
        reward: { type: 'free_building', buildings: ['any', 'any'], drugs: 2 },
      },
      {
        id: 'bank-2d',
        kind: 'bank',
        tier: 2,
        name: { en: 'Offshore Exchange', fr: 'Banque Offshore' },
        cost: { pawns: 3, weapons: 4, corruption: 2 },
        rewardText: { en: '+6 Corruption · +2 Drugs', fr: '+6 Corruption · +2 Drogue' },
        reward: { type: 'tracks', corruption: 6, drugs: 2 },
      },
    ],
    3: [
      {
        id: 'bank-3a',
        kind: 'bank',
        tier: 3,
        name: { en: 'Big Bank — Federal Reserve', fr: 'Big Bank — Réserve Fédérale' },
        cost: { pawns: 4, weapons: 7, corruption: 4, weaponToken: 1 },
        rewardText: { en: 'Jump to 10 on Drugs Track · +6 Corruption', fr: 'Passez à 10 sur la piste Drogue · +6 Corruption' },
        reward: { type: 'set_tracks_10', track: 'drugs', corruption: 6 },
      },
      {
        id: 'bank-3b',
        kind: 'bank',
        tier: 3,
        name: { en: 'Big Bank — Sovereign Vault', fr: 'Big Bank — Coffre Souverain' },
        cost: { pawns: 4, weapons: 7, corruption: 4, weaponToken: 1 },
        rewardText: { en: 'Claim any 1 Election Role · +4 Drugs', fr: 'Prenez 1 Rôle au choix · +4 Drogue' },
        reward: { type: 'claim_role', drugs: 4 },
      },
      {
        id: 'bank-3c',
        kind: 'bank',
        tier: 3,
        name: { en: 'Big Bank — Gold Depository', fr: "Big Bank — Dépôt d'Or" },
        cost: { pawns: 4, weapons: 7, corruption: 4, weaponToken: 1 },
        rewardText: { en: 'Fill all your Warehouses with tokens (+bonuses)', fr: 'Remplissez tous vos entrepôts (+bonus associés)' },
        reward: { type: 'fill_warehouses' },
      },
      {
        id: 'bank-3d',
        kind: 'bank',
        tier: 3,
        name: { en: 'Big Bank — Cartel Treasury', fr: 'Big Bank — Trésor du Cartel' },
        cost: { pawns: 4, weapons: 7, corruption: 4, weaponToken: 1 },
        rewardText: { en: 'Instantly claim 1 extra Bank/Casino (≤2★) · +3 Corruption', fr: 'Braquez 1 Banque/Casino (≤2★) gratuitement · +3 Corruption' },
        reward: { type: 'free_heist_or_casino', maxTier: 2, corruption: 3 },
      },
    ],
  };
}

export function createCasinoDecks(): Record<1 | 2 | 3, VenueCard[]> {
  return {
    1: [
      {
        id: 'casino-1a',
        kind: 'casino',
        tier: 1,
        name: { en: 'El Dorado Lounge', fr: 'Salon El Dorado' },
        cost: { pawns: 2, drugs: 2 },
        rewardText: { en: '+2 Weapons · +2 Corruption', fr: '+2 Armes · +2 Corruption' },
        reward: { type: 'tracks', weapons: 2, corruption: 2 },
      },
      {
        id: 'casino-1b',
        kind: 'casino',
        tier: 1,
        name: { en: 'Velvet Dice Club', fr: 'Club Velours' },
        cost: { pawns: 2, drugs: 2 },
        rewardText: { en: 'Free Warehouse · +2 Weapons', fr: '1 Entrepôt gratuit · +2 Armes' },
        reward: { type: 'free_building', buildings: ['warehouse'], weapons: 2 },
      },
      {
        id: 'casino-1c',
        kind: 'casino',
        tier: 1,
        name: { en: 'Neon Roulette', fr: 'Roulette Néon' },
        cost: { pawns: 2, drugs: 2 },
        rewardText: { en: 'Free Weapons Factory · +2 Corruption', fr: '1 Usine Armes gratuite · +2 Corruption' },
        reward: { type: 'free_building', buildings: ['weapons_factory'], corruption: 2 },
      },
      {
        id: 'casino-1d',
        kind: 'casino',
        tier: 1,
        name: { en: 'Midnight Poker Den', fr: 'Cercle de Minuit' },
        cost: { pawns: 2, drugs: 2 },
        rewardText: { en: '+4 Corruption', fr: '+4 Corruption' },
        reward: { type: 'tracks', corruption: 4 },
      },
    ],
    2: [
      {
        id: 'casino-2a',
        kind: 'casino',
        tier: 2,
        name: { en: 'Grand Mirage Palace', fr: 'Palais Grand Mirage' },
        cost: { pawns: 3, drugs: 4, corruption: 2 },
        rewardText: { en: '+5 Weapons · +2 Corruption', fr: '+5 Armes · +2 Corruption' },
        reward: { type: 'tracks', weapons: 5, corruption: 2 },
      },
      {
        id: 'casino-2b',
        kind: 'casino',
        tier: 2,
        name: { en: 'Aztec Crown Resort', fr: 'Resort Couronne Aztèque' },
        cost: { pawns: 3, drugs: 4, corruption: 2 },
        rewardText: { en: '1 Warehouse + 1 Drug Lab · +3 Weapons', fr: '1 Entrepôt + 1 Labo Drogue · +3 Armes' },
        reward: { type: 'free_building', buildings: ['warehouse', 'drug_lab'], weapons: 3 },
      },
      {
        id: 'casino-2c',
        kind: 'casino',
        tier: 2,
        name: { en: 'La Santa Royale', fr: 'La Santa Royale' },
        cost: { pawns: 3, drugs: 4, corruption: 2 },
        rewardText: { en: '2 Free Buildings of Choice · +2 Weapons', fr: '2 Bâtiments au choix · +2 Armes' },
        reward: { type: 'free_building', buildings: ['any', 'any'], weapons: 2 },
      },
      {
        id: 'casino-2d',
        kind: 'casino',
        tier: 2,
        name: { en: 'Golden Flamingo', fr: "Flamant d'Or" },
        cost: { pawns: 3, drugs: 4, corruption: 2 },
        rewardText: { en: '+6 Corruption · +2 Weapons', fr: '+6 Corruption · +2 Armes' },
        reward: { type: 'tracks', corruption: 6, weapons: 2 },
      },
    ],
    3: [
      {
        id: 'casino-3a',
        kind: 'casino',
        tier: 3,
        name: { en: 'Big Jack — Imperial Strip', fr: 'Big Jack — Impérial' },
        cost: { pawns: 4, drugs: 7, corruption: 4, drugToken: 1 },
        rewardText: { en: 'Jump to 10 on Weapons Track · +6 Corruption', fr: 'Passez à 10 sur la piste Armes · +6 Corruption' },
        reward: { type: 'set_tracks_10', track: 'weapons', corruption: 6 },
      },
      {
        id: 'casino-3b',
        kind: 'casino',
        tier: 3,
        name: { en: 'Big Jack — Diamond Bellagio', fr: 'Big Jack — Diamant' },
        cost: { pawns: 4, drugs: 7, corruption: 4, drugToken: 1 },
        rewardText: { en: 'Claim any 1 Election Role · +4 Weapons', fr: 'Prenez 1 Rôle au choix · +4 Armes' },
        reward: { type: 'claim_role', weapons: 4 },
      },
      {
        id: 'casino-3c',
        kind: 'casino',
        tier: 3,
        name: { en: 'Big Jack — Syndicate Penthouse', fr: 'Big Jack — Penthouse' },
        cost: { pawns: 4, drugs: 7, corruption: 4, drugToken: 1 },
        rewardText: { en: 'Sell all team stock immediately at +2 pts/token', fr: 'Vendez tout le stock équipe à +2 pts/jeton' },
        reward: { type: 'team_sell_bonus' },
      },
      {
        id: 'casino-3d',
        kind: 'casino',
        tier: 3,
        name: { en: 'Big Jack — High Roller Citadel', fr: 'Big Jack — Citadelle' },
        cost: { pawns: 4, drugs: 7, corruption: 4, drugToken: 1 },
        rewardText: { en: 'Instantly claim 1 extra Casino/Bank (≤2★) · +3 Corruption', fr: 'Prenez 1 Casino/Banque (≤2★) gratuitement · +3 Corruption' },
        reward: { type: 'free_heist_or_casino', maxTier: 2, corruption: 3 },
      },
    ],
  };
}

/**
 * Generates the exact 82-card Action Deck across the 5 modern Event Symbols:
 * - 6 Move pairs x 7 copies = 42 cards
 * - 9 Non-Move pairs x 4 copies = 36 cards
 * - 4 Bonus Versatile pairs = 4 cards
 * Total = 82 cards (17, 17, 16, 16, 16 symbol distribution)
 */
export function createActionDeck(): ActionCard[] {
  const symbols: EventSymbol[] = ['dynamite', 'vehicle', 'war', 'elections', 'reroll'];
  const movePairs: [ActionType, ActionType][] = [
    ['move', 'build'],
    ['move', 'sell'],
    ['move', 'casino'],
    ['move', 'produce'],
    ['move', 'heist'],
    ['move', 'kidnap'],
  ];
  const tacticalPairs: [ActionType, ActionType][] = [
    ['produce', 'casino'],
    ['produce', 'heist'],
    ['produce', 'kidnap'],
    ['casino', 'kidnap'],
    ['casino', 'build'],
    ['heist', 'build'],
    ['heist', 'sell'],
    ['kidnap', 'sell'],
    ['sell', 'build'],
  ];
  const bonusPairs: [ActionType, ActionType][] = [
    ['move', 'produce'],
    ['move', 'heist'],
    ['move', 'casino'],
    ['move', 'build'],
  ];

  const cards: ActionCard[] = [];
  let idx = 0;

  // 42 Move-paired cards
  for (const pair of movePairs) {
    for (let copy = 0; copy < 7; copy++) {
      cards.push({
        id: `act-${idx + 1}`,
        actions: pair,
        symbol: symbols[idx % symbols.length],
      });
      idx++;
    }
  }

  // 36 Tactical non-move pairs
  for (const pair of tacticalPairs) {
    for (let copy = 0; copy < 4; copy++) {
      cards.push({
        id: `act-${idx + 1}`,
        actions: pair,
        symbol: symbols[idx % symbols.length],
      });
      idx++;
    }
  }

  // 4 Bonus Move-paired cards -> exact 82 cards
  for (const pair of bonusPairs) {
    cards.push({
      id: `act-${idx + 1}`,
      actions: pair,
      symbol: symbols[idx % symbols.length],
    });
    idx++;
  }

  return cards;
}

export function createInitialBoard(
  bank1Deck: VenueCard[],
  casino1Deck: VenueCard[]
): { board: BoardCell[]; remainingBank1: VenueCard[]; remainingCasino1: VenueCard[] } {
  // 10x7 Grand Metropolis (70 cells): 3 dry-land Haciendas, 4 Banks, 4 Plaza Casinos, 3 Coastal Sea cells, 56 empty buildable lots
  const residences = new Set(['0-0', '0-9', '6-0']);
  const waterCells = new Set(['5-9', '6-8', '6-9']);
  const bankSlots = ['1-3', '1-6', '5-3', '5-6'];
  const casinoSlots = ['2-4', '2-5', '3-4', '3-5'];

  const bDeck = [...bank1Deck];
  const cDeck = [...casino1Deck];
  const board: BoardCell[] = [];

  for (let row = 0; row < BOARD_ROWS; row++) {
    for (let col = 0; col < BOARD_COLS; col++) {
      const id = `${row}-${col}`;
      if (residences.has(id)) {
        board.push({ id, row, col, kind: 'residence', building: null, venue: null });
      } else if (waterCells.has(id)) {
        board.push({ id, row, col, kind: 'water', building: null, venue: null });
      } else if (bankSlots.includes(id)) {
        const venue = bDeck.shift() ?? null;
        board.push({
          id,
          row,
          col,
          kind: 'bank',
          building: null,
          venue,
          venueSlotIndex: bankSlots.indexOf(id),
        });
      } else if (casinoSlots.includes(id)) {
        const venue = cDeck.shift() ?? null;
        board.push({
          id,
          row,
          col,
          kind: 'casino',
          building: null,
          venue,
          venueSlotIndex: casinoSlots.indexOf(id),
        });
      } else {
        board.push({ id, row, col, kind: 'empty', building: null, venue: null });
      }
    }
  }

  return { board, remainingBank1: bDeck, remainingCasino1: cDeck };
}

export function createInitialEventDeck(): EventCardId[] {
  return [
    'economic_crisis',
    'construction_boom',
    'friendly_negotiation',
    'season_change',
    'weekend',
    'elections_event',
  ];
}
