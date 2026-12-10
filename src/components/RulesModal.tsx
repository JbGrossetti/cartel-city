import React, { useEffect, useState } from 'react';
import { X } from 'lucide-react';
import { ActionType, EventSymbol, Language } from '../game/types';
import { ACTION_LABELS, SYMBOL_LABELS, t } from '../i18n/translations';
import { ActionPictogram, SymbolPictogram } from './Pictogram';

interface RulesModalProps {
  open: boolean;
  lang: Language;
  onClose: () => void;
}

type ChapterId = 'goal' | 'round' | 'actions' | 'heists' | 'chaos';

const ALL_ACTIONS: ActionType[] = ['move', 'build', 'produce', 'sell', 'kidnap', 'heist', 'casino'];
const ALL_SYMBOLS: EventSymbol[] = ['dynamite', 'vehicle', 'war', 'elections', 'reroll'];

export const RulesModal: React.FC<RulesModalProps> = ({ open, lang, onClose }) => {
  const [chapter, setChapter] = useState<ChapterId>('goal');

  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') onClose();
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [open, onClose]);

  if (!open) return null;
  const en = lang === 'en';

  const tabs: { id: ChapterId; num: string; label: string }[] = [
    { id: 'goal', num: '01', label: en ? 'Goal & Zones' : 'But & Zones' },
    { id: 'round', num: '02', label: en ? 'Round & Silence' : 'Manche & Silence' },
    { id: 'actions', num: '03', label: en ? '7 Actions' : '7 Actions' },
    { id: 'heists', num: '04', label: en ? 'Heists & Casinos' : 'Braquages' },
    { id: 'chaos', num: '05', label: en ? 'Symbols & Elections' : 'Symboles & Élections' },
  ];

  return (
    <div
      onClick={onClose}
      className="fixed inset-0 z-50 bg-ink-900/75 backdrop-blur-sm flex items-center justify-center p-4"
    >
      <div
        onClick={(e) => e.stopPropagation()}
        className="max-w-3xl w-full max-h-[88vh] flex flex-col rounded-2xl riso-panel bg-paper-50 text-ink-900 overflow-hidden animate-rise"
      >
        <div className="grid grid-cols-4 h-1.5 shrink-0">
          <div className="bg-riso-pink" />
          <div className="bg-riso-cobalt" />
          <div className="bg-riso-mustard" />
          <div className="bg-riso-coral" />
        </div>
        {/* Swiss Editorial Masthead */}
        <div className="flex items-center justify-between px-6 py-4 border-b border-ink-900/20 bg-paper-100/80">
          <div className="flex items-center gap-3">
            <img src="art/logo_2a_riso.png" alt="CARTEL CITY" className="h-9 w-auto" />
            <div className="border-l border-ink-900/20 pl-3">
              <h2 className="font-display text-lg uppercase tracking-tight text-ink-900 leading-none">
                {en ? 'Official Field Manual' : 'Livret de Règles'}
              </h2>
              <p className="text-[11px] font-bold text-ink-500 mt-0.5 uppercase tracking-wider">
                {en ? '4–6 Players · 45 Min · Barragán Edition' : '4–6 Joueurs · 45 Min · Édition Barragán'}
              </p>
            </div>
          </div>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close rules"
            className="btn-tactile rounded-lg border border-ink-900 bg-paper-50 p-1.5 text-ink-900 hover:bg-riso-coral hover:text-paper-50 transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Chemin de Fer Chapter Tabs */}
        <div className="flex items-center gap-1 px-4 pt-2.5 border-b border-ink-900/20 bg-paper-50 overflow-x-auto">
          {tabs.map((tb) => {
            const active = chapter === tb.id;
            return (
              <button
                key={tb.id}
                type="button"
                onClick={() => setChapter(tb.id)}
                className={`px-3 py-2 text-xs font-bold whitespace-nowrap border-b-2 transition-colors ${
                  active
                    ? 'border-riso-coral text-ink-900'
                    : 'border-transparent text-ink-500 hover:text-ink-900'
                }`}
              >
                <span className="font-display text-riso-coral mr-1">{tb.num}</span>
                {tb.label}
              </button>
            );
          })}
        </div>

        {/* Open Swiss Editorial Content Body */}
        <div className="p-6 overflow-y-auto space-y-5 text-sm leading-relaxed">
          {chapter === 'goal' && (
            <div className="space-y-5">
              <div className="border-l-4 border-riso-mustard pl-4">
                <div className="font-display text-xs uppercase tracking-wider text-ink-900 mb-1">
                  {en ? 'How Your Syndicate Wins' : 'Comment votre gang l’emporte'}
                </div>
                <p className="text-ink-700 text-sm">
                  {en
                    ? 'Every player holds 2 secret objectives (1 Pile A + 1 Pile B). The moment you complete an objective, it is permanently DONE — remove it! Once YOU finish both of yours, you may silently peek at your teammate’s remaining objective(s). The first team where EVERY member has completed & removed both objectives wins immediately!'
                    : 'Chaque joueur reçoit 2 objectifs secrets (1 Pile A + 1 Pile B). Dès que vous validez un objectif, il est définitivement acquis — défaussez-le ! Une fois vos 2 objectifs accomplis, vous pouvez consulter en silence ceux de votre partenaire. Le premier gang dont TOUS les membres ont validé et retiré leurs 2 objectifs remporte aussitôt la partie !'}
                </p>
              </div>

              <div>
                <div className="font-display text-xs uppercase tracking-wider text-riso-coral border-t-2 border-ink-900 pt-2 mb-3">
                  {en ? 'The 4 City Board Zones' : 'Les 4 Quartiers du Plateau'}
                </div>
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs">
                  <div className="border-t-2 border-riso-mustard pt-2">
                    <div className="font-display uppercase mb-0.5">{en ? 'Haciendas (3 Dry-Land Corners)' : 'Haciendas (3 Coins Terrestres)'}</div>
                    <p className="text-ink-700">{en ? 'Sell stored contraband for track points, or Kidnap hostages for Corruption (SE sea bay is scenic).' : 'Vendez votre marchandise pour avancer sur les pistes, ou Enlevez des otages (+Corruption ; la baie SE est maritime).'}</p>
                  </div>
                  <div className="border-t-2 border-riso-coral pt-2">
                    <div className="font-display uppercase mb-0.5">{en ? 'Banks (Oxblood Ring)' : 'Banques (Anneau Bordeaux)'}</div>
                    <p className="text-ink-700">{en ? 'Fortified vaults paid using the Oxblood Weapons Track.' : 'Coffres fortifiés dont le braquage se paie sur la piste Armes Bordeaux.'}</p>
                  </div>
                  <div className="border-t-2 border-riso-pink pt-2">
                    <div className="font-display uppercase mb-0.5">{en ? 'Casinos (Plaza Central)' : 'Casinos (Plaza Central)'}</div>
                    <p className="text-ink-700">{en ? 'Central 2×2 downtown strip paid using the Bougainvillea Drugs Track.' : 'Cœur 2×2 de la ville dont le contrôle se paie sur la piste Drogue Bougainvillier.'}</p>
                  </div>
                  <div className="border-t-2 border-riso-teal pt-2">
                    <div className="font-display uppercase mb-0.5">{en ? 'Open Lots (56 Parcels)' : 'Terrains Libres (56 Cases)'}</div>
                    <p className="text-ink-700">{en ? 'Construct your Warehouses (capacity 3), Drug Labs, and Arms Factories.' : 'Bâtissez les Entrepôts (capacité 3), Labos et Usines de votre gang.'}</p>
                  </div>
                </div>
              </div>
            </div>
          )}

          {chapter === 'round' && (
            <div className="space-y-5">
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 text-xs">
                <div className="border-t-4 border-riso-coral pt-2">
                  <div className="font-display text-riso-coral uppercase mb-1">{en ? '1. Table Pass 1/2' : '1. 1er Tour de Table'}</div>
                  <p className="text-ink-700">{en ? 'Clockwise from the Pizza Boss, each player plays 1 Action card face-up, checks its Event Symbol, and resolves 1 of its 2 actions.' : 'En sens horaire depuis le Roi Pizza, chacun pose 1 carte Action face visible, vérifie son Symbole et applique 1 de ses 2 actions.'}</p>
                </div>
                <div className="border-t-4 border-riso-pink pt-2">
                  <div className="font-display text-riso-pink uppercase mb-1">{en ? '2. Table Pass 2/2' : '2. 2e Tour de Table'}</div>
                  <p className="text-ink-700">{en ? 'Go around the table a 2nd time clockwise: each player again plays 1 Action card and resolves 1 of its 2 actions.' : 'Second tour de table en sens horaire : chaque joueur pose à nouveau 1 carte Action et applique 1 de ses 2 actions.'}</p>
                </div>
                <div className="border-t-4 border-riso-teal pt-2">
                  <div className="font-display text-riso-teal uppercase mb-1">{en ? '3. End of Round' : '3. Fin de manche'}</div>
                  <p className="text-ink-700">{en ? 'After both table passes (2 cards each): discard played cards, draw 2 each (max 6 in hand), refill empty venues, and flip 1 City Event.' : 'À l’issue des 2 tours (2 cartes chacun) : défaussez, piochez 2 cartes (6 max en main), complétez les cases vides et révélez 1 Événement.'}</p>
                </div>
              </div>

              <div className="bg-ink-900 text-paper-50 rounded-xl p-4">
                <div className="font-display text-xs uppercase tracking-wider text-riso-mustard mb-1">
                  {en ? 'The Strict Silence Rule' : 'La Règle du Silence Strict'}
                </div>
                <p className="text-xs text-paper-100 leading-relaxed">
                  {en
                    ? 'You may banter about the board state, but you may NEVER tell or hint at cards in your hand, which action you plan to resolve, or ask anyone to trigger an Event Symbol.'
                    : 'Vous pouvez bluffer et commenter la situation publique du plateau, mais il est strictement interdit d’évoquer vos cartes en main, vos intentions ou de demander le déclenchement d’un Symbole d’Événement.'}
                </p>
              </div>
            </div>
          )}

          {chapter === 'actions' && (
            <div className="space-y-3">
              <div className="divide-y divide-ink-900/15">
                {ALL_ACTIONS.map((act) => {
                  const meta = ACTION_LABELS[act];
                  const isSolo = act === 'move';
                  return (
                    <div key={act} className="flex items-start gap-3 py-2.5">
                      <ActionPictogram action={act} className="w-9 h-9 shrink-0" />
                      <div className="min-w-0">
                        <div className="flex items-center gap-2">
                          <span className="font-display text-xs uppercase text-ink-900">{t(meta.name, lang)}</span>
                          <span
                            className={`text-[10px] font-bold uppercase px-1.5 py-0.5 rounded ${
                              isSolo ? 'bg-riso-mustard text-ink-900' : 'bg-riso-teal text-paper-50'
                            }`}
                          >
                            {t(meta.scope, lang)}
                          </span>
                        </div>
                        <p className="text-xs text-ink-700 mt-0.5">{t(meta.desc, lang)}</p>
                      </div>
                    </div>
                  );
                })}
              </div>
              <div className="border-t-2 border-ink-900 pt-3 text-xs text-ink-700">
                <strong className="font-display uppercase text-ink-900">{en ? 'Warehouse Capacity (3): ' : 'Capacité des Entrepôts (3) : '}</strong>
                {en
                  ? 'Each Warehouse stores up to 3 tokens (Drugs, Weapons, or Hostages). If full, you still gain track points or Corruption.'
                  : 'Chaque Entrepôt contient jusqu’à 3 jetons (Drogue, Armes ou Otages). S’ils sont tous pleins, vous gagnez malgré tout les points de piste ou la Corruption.'}
              </div>
            </div>
          )}

          {chapter === 'heists' && (
            <div className="space-y-4 text-xs">
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div className="border-t-4 border-riso-coral pt-2">
                  <div className="font-display text-riso-coral uppercase mb-1">{en ? 'Bank Heist (Weapons)' : 'Braquage (Armes)'}</div>
                  <p className="text-ink-700">{en ? 'Requires ≥1 team pawn on an Oxblood Bank. Paid with the Weapons Track.' : 'Exige au moins 1 pion du gang sur une Banque Bordeaux. Se paie sur la piste Armes.'}</p>
                </div>
                <div className="border-t-4 border-riso-pink pt-2">
                  <div className="font-display text-riso-pink uppercase mb-1">{en ? 'Casino Takeover (Drugs)' : 'Prise de Casino (Drogue)'}</div>
                  <p className="text-ink-700">{en ? 'Requires ≥1 team pawn on a Plaza Casino. Paid with the Drugs Track.' : 'Exige au moins 1 pion du gang sur un Casino Plaza. Se paie sur la piste Drogue.'}</p>
                </div>
              </div>
              <div className="divide-y divide-ink-900/15 border-t border-ink-900/20">
                <p className="py-2"><strong>{en ? '1. Headcount: ' : '1. Effectif : '}</strong>{en ? 'ALL pawns on the tile (including rivals!) count toward the pawn icon requirement.' : 'TOUS les pions présents sur la case (même adverses !) comptent pour atteindre l’effectif requis.'}</p>
                <p className="py-2"><strong>{en ? '2. Team Cost Split (Spent & Lost): ' : '2. Coûts partagés (Dépensés & perdus) : '}</strong>{en ? 'Teammates freely split and SPEND (lose) Weapons/Drugs track points, Corruption tokens, and stored tokens to pay all costs.' : 'Les membres du gang répartissent librement et DÉPENSENT (perdent) leurs points de piste Armes/Drogue, jetons Corruption et jetons stockés.'}</p>
                <p className="py-2"><strong>{en ? '3. Reward, Refill & Pick Pawn Moves: ' : '3. Récompense & Redéploiement : '}</strong>{en ? 'Flip to claim reward, choose replacement Tier (1–3), and each player with pawns on that tile picks where their own pawns move on the board!' : 'Retournez la tuile pour appliquer la récompense, choisissez le niveau (1 à 3) de la tuile suivante, puis chaque joueur présent choisit où replacer ses propres pions !'}</p>
              </div>
              <div className="border-t-2 border-ink-900 pt-2 text-[11px] font-semibold text-ink-700">
                {en
                  ? 'Tier 1: 2 Pawns · 2 Track  |  Tier 2: 3 Pawns · 4 Track · 2 Corr  |  Tier 3: 4 Pawns · 7 Track · 4 Corr · 1 Stored Token'
                  : 'Niv. 1 : 2 Pions · 2 Piste  |  Niv. 2 : 3 Pions · 4 Piste · 2 Corr.  |  Niv. 3 : 4 Pions · 7 Piste · 4 Corr. · 1 Jeton'}
              </div>
            </div>
          )}

          {chapter === 'chaos' && (
            <div className="space-y-4">
              <div>
                <div className="font-display text-xs uppercase tracking-wider text-riso-pink border-t-2 border-ink-900 pt-2 mb-2">
                  {en ? 'Event Symbols — Trigger at 3 (4P) · 4 (5P) · 4 (6P)' : 'Symboles — Déclenche à 3 (4J) · 4 (5J) · 4 (6J)'}
                </div>
                <div className="divide-y divide-ink-900/15">
                  {ALL_SYMBOLS.map((sym) => {
                    const meta = SYMBOL_LABELS[sym];
                    return (
                      <div key={sym} className="flex items-center gap-3 py-2">
                        <SymbolPictogram symbol={sym} className="w-8 h-8 shrink-0" />
                        <div>
                          <div className="font-display text-xs uppercase">{t(meta.name, lang)}</div>
                          <div className="text-xs text-ink-700">{t(meta.desc, lang)}</div>
                        </div>
                      </div>
                    );
                  })}
                </div>
              </div>

              <div className="border-t-2 border-ink-900 pt-3 text-xs space-y-1.5">
                <div className="font-display uppercase text-ink-900">
                  {en
                    ? 'Blind-Bid Elections (Unlock Pot ≥ 5 → 1. Mayor · 2. Commissioner · 3. Godfather)'
                    : 'Élections secrètes (Cagnotte ≥ 5 → 1. Maire · 2. Commissaire · 3. Parrain)'}
                </div>
                <p className="text-ink-700">
                  {en
                    ? 'First, run a 1-time Secret Unlock Vote: every player hides 0+ Corruption in their fist and reveals simultaneously (ALL tokens are discarded, pass or fail!). If the combined table pot is < 5, honest citizens keep City Hall clean and Elections are cancelled. If ≥ 5, all 3 role auctions unlock in order (blind-bid remaining Corruption; all bids discarded; highest team total wins, tie = vacant). Mayor swaps 1 incomplete rival objective; Commissioner builds 1 new Warehouse on any empty lot filled with 3 chosen tokens; Godfather grants +1 bonus pawn.'
                    : 'Commencez par un Vote secret de déblocage : chacun cache 0+ jeton Corruption en poing fermé puis révèle simultanément (TOUS les jetons sont défaussés, réussite ou échec !). Si le total de la table est < 5, les citoyens honnêtes gardent la mairie et les Élections sont annulées. À 5+, les 3 rôles s’ouvrent dans l’ordre (enchères secrètes avec la Corruption restante ; le gang au total le plus élevé attribue le poste, égalité = vacant). Maire : remplace 1 objectif rival non validé ; Commissaire : bâtit 1 nouvel Entrepôt sur un terrain libre rempli de 3 jetons au choix ; Parrain : +1 pion bonus.'}
                </p>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
