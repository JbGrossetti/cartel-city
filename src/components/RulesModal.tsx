import React from 'react';
import { X } from 'lucide-react';
import { ActionType, EventSymbol, Language } from '../game/types';
import { ACTION_LABELS, SYMBOL_LABELS, t } from '../i18n/translations';
import { ActionPictogram, SymbolPictogram } from './Pictogram';

interface RulesModalProps {
  open: boolean;
  lang: Language;
  onClose: () => void;
}

const ALL_ACTIONS: ActionType[] = ['move', 'build', 'heist', 'casino', 'produce', 'sell', 'kidnap'];
const ALL_SYMBOLS: EventSymbol[] = ['dynamite', 'vehicle', 'war', 'elections', 'reroll'];

export const RulesModal: React.FC<RulesModalProps> = ({ open, lang, onClose }) => {
  if (!open) return null;

  return (
    <div className="fixed inset-0 z-50 bg-noir-950/85 backdrop-blur-sm flex items-center justify-center p-4">
      <div className="max-w-3xl w-full max-h-[88vh] overflow-y-auto rounded-2xl border border-slate-700 card-surface p-6 space-y-6">
        <div className="flex items-center justify-between border-b border-slate-800 pb-4">
          <div>
            <h2 className="font-display text-3xl font-extrabold uppercase tracking-wider text-amber-400">
              {lang === 'en' ? 'Cartel City — Field Manual' : 'Cartel City — Règles du Jeu'}
            </h2>
            <p className="text-xs text-slate-400">
              {lang === 'en'
                ? 'Streamlined 2025 Edition · 4–6 Players · 45 Min'
                : 'Édition 2025 · 4–6 Joueurs · 45 Min'}
            </p>
          </div>
          <button
            type="button"
            onClick={onClose}
            className="rounded-lg border border-slate-700 p-2 text-slate-300 hover:border-amber-400 hover:text-white"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Core Loop */}
        <section className="space-y-2 text-sm text-slate-300 leading-relaxed">
          <h3 className="font-display text-xl font-bold uppercase text-white">
            {lang === 'en' ? '1. Victory & Two-Beat Turn Structure' : '1. Victoire & Tour en 2 Temps'}
          </h3>
          <p>
            {lang === 'en'
              ? 'Each player secretly draws 1 Objective A (personal economy/stock/track) and 1 Objective B (role or team heist). Once you fulfill both of your objectives, you may peek at your teammate’s objectives. The first team where EVERY member fulfills both objectives simultaneously wins.'
              : 'Chaque joueur pioche secrètement 1 Objectif A (piste/stock/corruption) et 1 Objectif B (rôle ou braquage en équipe). Dès que vous remplissez vos 2 objectifs, vous pouvez voir ceux de votre coéquipier. La première équipe dont TOUS les membres remplissent leurs objectifs remporte la partie.'}
          </p>
          <ul className="list-disc pl-5 space-y-1 text-xs sm:text-sm text-slate-300">
            <li>
              <strong>{lang === 'en' ? 'Beat 1:' : 'Tour 1 :'}</strong>{' '}
              {lang === 'en'
                ? 'Play 1 card face-up vertically (resolve immediately) OR horizontally (bank it to combo on Beat 2).'
                : 'Jouez 1 carte face visible verticalement (résolution immédiate) OU horizontalement (stockée pour le Tour 2).'}
            </li>
            <li>
              <strong>{lang === 'en' ? 'Beat 2:' : 'Tour 2 :'}</strong>{' '}
              {lang === 'en'
                ? 'Play 1 more card and resolve it (plus any banked Beat 1 card in whichever order you choose).'
                : 'Jouez une 2e carte et résolvez-la (ainsi que votre carte stockée, dans l’ordre de votre choix).'}
            </li>
            <li>
              <strong>{lang === 'en' ? 'Silence Rule:' : 'Silence tactique :'}</strong>{' '}
              {lang === 'en'
                ? 'Never hint at which action, order, or event symbol you or your teammate should play.'
                : 'Interdiction de commenter les cartes jouées ou de suggérer une action, un ordre ou un symbole.'}
            </li>
            <li>
              <strong>{lang === 'en' ? 'Warehouses:' : 'Entrepôts :'}</strong>{' '}
              {lang === 'en'
                ? 'Each Warehouse holds up to 3 resource/hostage tokens. You cannot produce or kidnap beyond available warehouse slots.'
                : 'Chaque Entrepôt stocke jusqu’à 3 jetons (Drogue, Arme ou Otage).'}
            </li>
          </ul>
        </section>

        {/* Actions */}
        <section className="space-y-2.5">
          <h3 className="font-display text-xl font-bold uppercase text-white">
            {lang === 'en' ? '2. The 7 Actions' : '2. Les 7 Actions'}
          </h3>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
            {ALL_ACTIONS.map((act) => {
              const meta = ACTION_LABELS[act];
              return (
                <div
                  key={act}
                  className="flex items-start gap-2.5 rounded-xl bg-noir-950 border border-slate-800 p-3"
                >
                  <span className="rounded-lg bg-amber-500/15 p-1.5 text-amber-300 shrink-0">
                    <ActionPictogram action={act} className="w-5 h-5" />
                  </span>
                  <div>
                    <div className="font-bold text-xs uppercase text-white">
                      {t(meta.name, lang)}{' '}
                      <span className="text-amber-400 font-normal">({t(meta.scope, lang)})</span>
                    </div>
                    <p className="text-[11px] text-slate-400 mt-0.5">{t(meta.desc, lang)}</p>
                  </div>
                </div>
              );
            })}
          </div>
        </section>

        {/* Event Symbols */}
        <section className="space-y-2.5">
          <h3 className="font-display text-xl font-bold uppercase text-white">
            {lang === 'en'
              ? '3. Card Symbols (Trigger at 3 in 4p · 4 in 5p · 5 in 6p)'
              : '3. Symboles (Déclenchent à 3 à 4j · 4 à 5j · 5 à 6j)'}
          </h3>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
            {ALL_SYMBOLS.map((sym) => {
              const meta = SYMBOL_LABELS[sym];
              return (
                <div
                  key={sym}
                  className="flex items-center gap-2.5 rounded-xl bg-noir-950 border border-slate-800 p-2.5"
                >
                  <span className="flex h-8 w-8 items-center justify-center rounded-full bg-noir-800 shrink-0">
                    <SymbolPictogram symbol={sym} className="w-5 h-5" />
                  </span>
                  <div>
                    <div className="text-xs font-bold uppercase text-white">{t(meta.name, lang)}</div>
                    <div className="text-[11px] text-slate-400">{t(meta.desc, lang)}</div>
                  </div>
                </div>
              );
            })}
          </div>
        </section>

        {/* Elections */}
        <section className="space-y-1.5 text-xs sm:text-sm text-slate-300">
          <h3 className="font-display text-xl font-bold uppercase text-white">
            {lang === 'en' ? '4. Blind-Bid Elections' : '4. Élections à Enchères Secrètes'}
          </h3>
          <p>
            {lang === 'en'
              ? 'Players secretly commit Corruption tokens for Mayor, then Commissioner, then Godfather. All bid tokens are spent! Highest team total awards the role to a chosen teammate (ties leave role vacant).'
              : 'Les joueurs misent secrètement leurs jetons Corruption pour le Maire, le Commissaire puis le Parrain. Tous les jetons misés sont défaussés ! L’équipe la plus offrante attribue le rôle (égalité = non attribué).'}
          </p>
        </section>
      </div>
    </div>
  );
};
