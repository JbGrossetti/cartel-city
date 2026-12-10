import { ActionType, BuildingType, EventSymbol, Language, LocalizedText, ResourceType } from '../game/types';

export function t(text: LocalizedText, lang: Language): string {
  return text[lang];
}

export const ACTION_LABELS: Record<
  ActionType,
  { name: LocalizedText; scope: LocalizedText; where: LocalizedText; desc: LocalizedText }
> = {
  move: {
    name: { en: 'Move', fr: 'Déplacement' },
    scope: { en: 'Player Only', fr: 'Joueur seul' },
    where: { en: 'Any tile', fr: 'Toute case' },
    desc: {
      en: 'Reposition all of your own pawns anywhere on the city grid.',
      fr: 'Positionnez au choix sur le plateau tous vos propres pions personnages.',
    },
  },
  build: {
    name: { en: 'Build', fr: 'Construction' },
    scope: { en: 'Team', fr: 'Équipe' },
    where: { en: 'Empty plot', fr: 'Case vide' },
    desc: {
      en: 'Each team pawn on an empty plot may construct a Warehouse, Drug Lab, or Weapons Factory for free.',
      fr: "Chaque pion de l'équipe sur une case vide peut construire gratuitement un Entrepôt, Labo de Drogue ou Usine d'Armes.",
    },
  },
  heist: {
    name: { en: 'Bank Heist', fr: 'Braquage' },
    scope: { en: 'Team', fr: 'Équipe' },
    where: { en: 'Bank', fr: 'Banque' },
    desc: {
      en: 'Rob Banks where your team has ≥1 pawn. All pawns there count toward headcount; team splits costs. Relocate all pawns after.',
      fr: "Braquez les Banques où votre équipe a ≥1 pion. Tous les pions présents comptent ; l'équipe partage les coûts. Tous les pions se déplacent ensuite.",
    },
  },
  casino: {
    name: { en: 'Casino', fr: 'Casino' },
    scope: { en: 'Team', fr: 'Équipe' },
    where: { en: 'Casino', fr: 'Casino' },
    desc: {
      en: 'Take over Casinos where your team has ≥1 pawn. All pawns there count toward headcount; team splits costs. Relocate all pawns after.',
      fr: "Prenez le contrôle des Casinos où votre équipe a ≥1 pion. Tous les pions présents comptent ; l'équipe partage les coûts. Tous les pions se déplacent ensuite.",
    },
  },
  produce: {
    name: { en: 'Produce', fr: 'Production' },
    scope: { en: 'Team', fr: 'Équipe' },
    where: { en: 'Own Lab / Factory', fr: 'Labo / Usine' },
    desc: {
      en: 'Each occupied Lab or Factory produces 1 token into a Warehouse + 1 point on its track (max 1 per building, needs Warehouse space).',
      fr: "Chaque Labo ou Usine occupé produit 1 jeton dans un entrepôt + 1 pt sur sa piste (1 fois max par bâtiment, selon l'espace disponible).",
    },
  },
  sell: {
    name: { en: 'Sell', fr: 'Vente' },
    scope: { en: 'Team', fr: 'Équipe' },
    where: { en: 'Residence', fr: 'Résidence' },
    desc: {
      en: 'With ≥1 pawn on a Residence, sell any stored tokens: +1 Weapons/Drugs per matching token; +1 chosen Weapons/Drugs/Corruption per Hostage.',
      fr: 'Avec ≥1 pion sur une Résidence, vendez autant de jetons que voulu : +1 Arme/Drogue par jeton associé ; +1 point au choix (Arme, Drogue ou Corruption) par Otage.',
    },
  },
  kidnap: {
    name: { en: 'Kidnap', fr: 'Enlèvement' },
    scope: { en: 'Team', fr: 'Équipe' },
    where: { en: 'Residence', fr: 'Résidence' },
    desc: {
      en: 'Each team pawn on a Residence takes 1 Hostage into a Warehouse (if space) and gains +1 Corruption token.',
      fr: 'Chaque pion sur une Résidence enlève 1 Otage (placé en entrepôt) et rapporte +1 jeton Corruption.',
    },
  },
};

export const SYMBOL_LABELS: Record<EventSymbol, { name: LocalizedText; desc: LocalizedText }> = {
  dynamite: {
    name: { en: 'Dynamite', fr: 'Dynamite' },
    desc: {
      en: 'Players who played Dynamite may destroy 1 opponent building.',
      fr: 'Les joueurs ayant joué ce symbole peuvent détruire 1 bâtiment adverse.',
    },
  },
  vehicle: {
    name: { en: 'Fast Vehicle', fr: 'Véhicule rapide' },
    desc: {
      en: 'Players who played Fast Vehicle immediately reposition their pawns.',
      fr: 'Les joueurs ayant joué ce symbole peuvent immédiatement déplacer leurs pions.',
    },
  },
  war: {
    name: { en: 'Cartel War', fr: 'Guerre' },
    desc: {
      en: 'Players who played War remove 2 Corruption tokens from an opponent.',
      fr: 'Les joueurs ayant joué ce symbole retirent 2 jetons Corruption à un adversaire.',
    },
  },
  elections: {
    name: { en: 'Elections', fr: 'Élections' },
    desc: {
      en: 'Triggers a full blind-bid Election phase for Mayor, Commissioner & Godfather.',
      fr: "Déclenche une phase complète d'élections à enchères secrètes.",
    },
  },
  reroll: {
    name: { en: 'Reroll', fr: 'Relance' },
    desc: {
      en: 'Players may discard and redraw as many cards as they wish.',
      fr: "Les joueurs peuvent défausser et repiocher autant de cartes qu'ils le souhaitent.",
    },
  },
};

export const BUILDING_LABELS: Record<BuildingType, LocalizedText> = {
  warehouse: { en: 'Warehouse', fr: 'Entrepôt' },
  drug_lab: { en: 'Drug Lab', fr: 'Labo Drogue' },
  weapons_factory: { en: 'Weapons Factory', fr: "Usine d'Armes" },
};

export const RESOURCE_LABELS: Record<ResourceType, LocalizedText> = {
  drug: { en: 'Drug', fr: 'Drogue' },
  weapon: { en: 'Weapon', fr: 'Arme' },
  hostage: { en: 'Hostage', fr: 'Otage' },
};

export const UI = {
  tagline: {
    en: 'Tactical Team Board Game · 4–6 Players · 45 Min',
    fr: 'Jeu de Plateau Stratégique en Équipe · 4–6 Joueurs · 45 Min',
  },
  subtitle: {
    en: 'Program your moves in silence. Share actions with your partner. Corrupt City Hall and fulfill your secret syndicate objectives.',
    fr: 'Programmez vos cartes en silence. Partagez vos actions en équipe. Corrompez la ville et remplissez vos objectifs secrets.',
  },
  startGame: { en: 'Launch Operation', fr: "Lancer l'Opération" },
  rulesBtn: { en: 'Rules & Aid', fr: 'Règles & Aide' },
  playersCount: { en: 'Player Count', fr: 'Nombre de joueurs' },
  seatConfig: { en: 'Seating & Teams (Teammates Sit Opposite)', fr: 'Équipes & Sièges (Coéquipiers face à face)' },
  human: { en: 'Human', fr: 'Humain' },
  aiBot: { en: 'AI Bot', fr: 'Bot IA' },
  round: { en: 'Round', fr: 'Manche' },
  beat: { en: 'Pass', fr: 'Tour' },
  silentWarning: {
    en: 'Silent Programming: Do not hint at cards, actions, or symbols!',
    fr: 'Silence tactique : ne révélez ni cartes, ni actions, ni symboles !',
  },
  playNow: { en: 'Play Card', fr: 'Jouer la carte' },
  bankForBeat2: { en: 'Play Card', fr: 'Jouer la carte' },
  playBeat2: { en: 'Play Card', fr: 'Jouer la carte' },
  chooseAction: { en: 'Choose Action to Resolve', fr: "Choisir l'action à résoudre" },
  chooseCardOrder: { en: 'Choose Which Card to Resolve First', fr: "Choisir l'ordre de résolution" },
  doneMoving: { en: 'Confirm Pawn Positions', fr: 'Valider les placements' },
  skipBuild: { en: 'Skip Building', fr: 'Ne rien construire' },
  skipAction: { en: 'Pass / Done', fr: 'Terminer' },
  secretObjectives: { en: 'Secret Objectives', fr: 'Objectifs Secrets' },
  teammateObjectives: { en: 'Teammate Objectives (Unlocked!)', fr: 'Objectifs Coéquipier (Débloqués !)' },
  teammateLocked: {
    en: 'Complete both of your objectives to reveal your teammate’s objectives.',
    fr: 'Complétez vos 2 objectifs pour voir ceux de votre coéquipier.',
  },
  weaponsTrack: { en: 'Weapons', fr: 'Armes' },
  drugsTrack: { en: 'Drugs', fr: 'Drogue' },
  corruption: { en: 'Corruption', fr: 'Corruption' },
  warehouses: { en: 'Warehouses', fr: 'Entrepôts' },
  roles: { en: 'City Hall Roles', fr: 'Rôles de la Ville' },
  vacant: { en: 'Vacant', fr: 'Vacant' },
  symbolsThisRound: { en: 'Round Symbols', fr: 'Symboles de la manche' },
  triggerAt: { en: 'Triggers at', fr: 'Déclenche à' },
  gameLog: { en: 'Operations Log', fr: 'Journal des Opérations' },
  passDeviceTitle: { en: 'Pass Device To', fr: "Passez l'écran à" },
  passDeviceSub: {
    en: 'Keep hands, secret objectives, and blind bids hidden from other players.',
    fr: 'Gardez les cartes, objectifs secrets et enchères cachés des autres joueurs.',
  },
  readyReveal: { en: 'I’m Ready — Reveal Turn', fr: 'Je suis prêt — Afficher' },
  setupPawnPrompt: {
    en: 'Initial Deployment: Click any tile on the board to deploy your Gangster pawn',
    fr: 'Déploiement initial : cliquez sur une case du plateau pour placer votre pion malfrat',
  },
  movePrompt: {
    en: 'Select one of your pawns below or on the board, then click a tile to move it.',
    fr: 'Sélectionnez un de vos pions puis cliquez sur une case pour le déplacer.',
  },
  buildPrompt: {
    en: 'Choose what to construct on highlighted empty plot',
    fr: 'Choisissez le bâtiment à construire sur la case vide indiquée',
  },
  sellPrompt: {
    en: 'Residence Sale: Sell stored tokens for track points or hostage bonuses',
    fr: 'Vente en Résidence : vendez vos jetons stockés',
  },
  dynamitePrompt: {
    en: 'DYNAMITE! Click any opponent building on the board to destroy it (or skip).',
    fr: 'DYNAMITE ! Cliquez sur un bâtiment adverse pour le détruire (ou passez).',
  },
  warPrompt: {
    en: 'CARTEL WAR! Choose an opponent to lose 2 Corruption tokens.',
    fr: 'GUERRE ! Choisissez un adversaire qui perdra 2 jetons Corruption.',
  },
  rerollPrompt: {
    en: 'REROLL! Select cards from your hand to discard and replace.',
    fr: 'RELANCE ! Sélectionnez les cartes à défausser et repiocher.',
  },
  electionTitle: { en: 'City Hall Elections', fr: 'Élections Municipales' },
  electionUnlockTitle: {
    en: 'Secret Unlock Vote · Corrupt City Hall',
    fr: 'Vote Secret · Corrompre la Mairie',
  },
  electionUnlockPrompt: {
    en: 'Hide 0+ Corruption in your fist! If the COMBINED TABLE POT reaches ≥ 5, all 3 role auctions unlock. ALL revealed tokens are discarded — even if the vote fails!',
    fr: 'Cachez 0+ Corruption dans votre poing ! Si le POT TOTAL DE LA TABLE atteint ≥ 5, les 3 rôles s’ouvrent. TOUS les jetons révélés sont défaussés — même en cas d’échec !',
  },
  confirmUnlockBid: { en: 'Lock Secret Unlock Contribution', fr: 'Valider la mise de déblocage' },
  blindBidPrompt: {
    en: 'Secretly commit Corruption tokens (all committed tokens are spent even if you lose!).',
    fr: 'Misez secrètement vos jetons Corruption (tous les jetons misés sont défaussés).',
  },
  confirmBid: { en: 'Lock Secret Bid', fr: "Verrouiller l'enchère" },
  assignRolePrompt: {
    en: 'Your team won the auction! Choose which teammate receives the role:',
    fr: "Votre équipe remporte l'enchère ! Choisissez qui reçoit le rôle :",
  },
  mayorPowerPrompt: {
    en: 'MAYOR POWER: Choose any player & an INCOMPLETE objective pile to randomly replace (or skip).',
    fr: "POUVOIR DE LA MAIRE : choisissez un joueur et un objectif NON ACCOMPLI à remplacer aléatoirement (ou passez).",
  },
  commissionerPowerPrompt: {
    en: 'COMMISSIONER POWER: Pick 3 tokens & click any empty open lot to build a new filled Warehouse!',
    fr: 'POUVOIR DE LA COMMISSAIRE : choisissez 3 jetons puis cliquez sur une case vide pour bâtir un nouvel Entrepôt rempli !',
  },
  replaceVenuePrompt: {
    en: 'Choose the difficulty tier of the replacement card for this slot:',
    fr: 'Choisissez le niveau de la carte de remplacement pour cet emplacement :',
  },
  victoryTitle: { en: 'Cartel City Conquered!', fr: 'Cartel City Conquise !' },
  playAgain: { en: 'New Operation', fr: 'Nouvelle Partie' },
  residence: { en: 'Residence', fr: 'Résidence' },
  bank: { en: 'Bank', fr: 'Banque' },
  casino: { en: 'Casino', fr: 'Casino' },
  emptyPlot: { en: 'Empty Plot', fr: 'Terrain vide' },
  pawnsNeeded: { en: 'Pawns', fr: 'Pions' },
  executeHeist: { en: 'Execute Heist', fr: 'Lancer le Braquage' },
  takeCasino: { en: 'Take Over Casino', fr: 'Prendre le Casino' },
  finishVenues: { en: 'Finish Heist Phase', fr: 'Terminer la phase' },
  aiThinking: { en: 'AI Syndicate acting...', fr: 'Le Bot IA joue...' },
};
