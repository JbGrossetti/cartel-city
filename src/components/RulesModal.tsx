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
    <div className="fixed inset-0 z-50 bg-ink-900/75 backdrop-blur-sm flex items-center justify-center p-4">
      <div className="max-w-3xl w-full max-h-[88vh] overflow-y-auto rounded-2xl riso-card p-6 space-y-6 bg-paper-50 text-ink-900">
        <div className="flex items-center justify-between border-b-2 border-ink-900 pb-4">
          <div className="flex items-center gap-3">
            <img src="/art/logo_2a_riso.png" alt="CARTEL CITY" className="h-10 w-auto" />
            <div>
              <h2 className="font-display text-xl uppercase tracking-tight text-riso-coral">
                {lang === 'en' ? 'Field Manual' : 'Règles du Jeu'}
              </h2>
              <p className="text-xs font-semibold text-ink-500">
                {lang === 'en' ? '4–6 Players · 45 Min' : '4–6 Joueurs · 45 Min'}
              </p>
            </div>
          </div>
          <button
            type="button"
            onClick={onClose}
            className="rounded-lg border-2 border-ink-900 bg-paper-100 p-2 text-ink-900 hover:bg-riso-coral hover:text-paper-50"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        <section className="space-y-2 text-sm text-ink-700 leading-relaxed">
          <h3 className="font-display text-lg uppercase text-ink-900">
            {lang === 'en' ? '1. Victory & Two-Beat Turn' : '1. Victoire & Tour en 2 Temps'}
          </h3>
          <p>
            {lang === 'en'
              ? 'Each player secretly draws 1 Objective A and 1 Objective B. Once you fulfill both, you may peek at your teammate’s objectives. First team where EVERY member fulfills both objectives wins.'
              : 'Chaque joueur pioche secrètement 1 Objectif A et 1 Objectif B. Dès que vous remplissez vos 2 objectifs, vous pouvez voir ceux de votre partenaire. La première équipe dont TOUS les membres remplissent leurs objectifs gagne.'}
          </p>
          <ul className="list-disc pl-5 space-y-1 text-xs sm:text-sm">
            <li>
              <strong>{lang === 'en' ? 'Beat 1:' : 'Tour 1 :'}</strong>{' '}
              {lang === 'en'
                ? 'Play 1 card Vertically (resolve immediately) OR Horizontally (bank it to combo on Beat 2).'
                : 'Jouez 1 carte Verticalement (immédiat) OU Horizontalement (stockée pour le Tour 2).'}
            </li>
            <li>
              <strong>{lang === 'en' ? 'Beat 2:' : 'Tour 2 :'}</strong>{' '}
              {lang === 'en'
                ? 'Play a 2nd card and resolve it (plus any banked card in whichever order you choose).'
                : 'Jouez une 2e carte et résolvez-la (plus votre carte stockée dans l’ordre de votre choix).'}
            </li>
            <li>
              <strong>{lang === 'en' ? 'Warehouses:' : 'Entrepôts :'}</strong>{' '}
              {lang === 'en' ? 'Each Warehouse holds up to 3 tokens.' : 'Chaque Entrepôt stocke jusqu’à 3 jetons.'}
            </li>
          </ul>
        </section>

        <section className="space-y-2.5">
          <h3 className="font-display text-lg uppercase text-ink-900">
            {lang === 'en' ? '2. The 7 Actions' : '2. Les 7 Actions'}
          </h3>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
            {ALL_ACTIONS.map((act) => {
              const meta = ACTION_LABELS[act];
              return (
                <div
                  key={act}
                  className="flex items-start gap-2.5 rounded-xl bg-paper-100 border-2 border-ink-900 p-3"
                >
                  <ActionPictogram action={act} className="w-9 h-9" />
                  <div>
                    <div className="font-display text-xs uppercase text-ink-900">
                      {t(meta.name, lang)}{' '}
                      <span className="text-riso-coral font-sans font-bold">({t(meta.scope, lang)})</span>
                    </div>
                    <p className="text-[11px] text-ink-700 mt-0.5">{t(meta.desc, lang)}</p>
                  </div>
                </div>
              );
            })}
          </div>
        </section>

        <section className="space-y-2.5">
          <h3 className="font-display text-lg uppercase text-ink-900">
            {lang === 'en'
              ? '3. Event Symbols (3 in 4p · 4 in 5p · 5 in 6p)'
              : '3. Symboles (3 à 4j · 4 à 5j · 5 à 6j)'}
          </h3>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
            {ALL_SYMBOLS.map((sym) => {
              const meta = SYMBOL_LABELS[sym];
              return (
                <div
                  key={sym}
                  className="flex items-center gap-2.5 rounded-xl bg-paper-100 border-2 border-ink-900 p-2.5"
                >
                  <SymbolPictogram symbol={sym} className="w-8 h-8" />
                  <div>
                    <div className="font-display text-xs uppercase text-ink-900">{t(meta.name, lang)}</div>
                    <div className="text-[11px] text-ink-700">{t(meta.desc, lang)}</div>
                  </div>
                </div>
              );
            })}
          </div>
        </section>
      </div>
    </div>
  );
};
