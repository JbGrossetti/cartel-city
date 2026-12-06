import React, { useState } from 'react';
import { BookOpen, Bot, Globe, Play, User, Users } from 'lucide-react';
import { PLAYER_PALETTE, TEAM_META } from '../game/data';
import { GameConfig, Language, TeamId } from '../game/types';
import { t, UI } from '../i18n/translations';

interface TitleSetupScreenProps {
  lang: Language;
  onToggleLang: () => void;
  onOpenRules: () => void;
  onStart: (config: GameConfig) => void;
}

const DEFAULT_NAMES = ['El Jefe', 'La Reina', 'Viper', 'Sombra', 'Toro', 'Mamba'];

export const TitleSetupScreen: React.FC<TitleSetupScreenProps> = ({
  lang,
  onToggleLang,
  onOpenRules,
  onStart,
}) => {
  const [playerCount, setPlayerCount] = useState<4 | 5 | 6>(4);
  const [seats, setSeats] = useState<{ name: string; isAI: boolean }[]>(
    DEFAULT_NAMES.map((name, idx) => ({ name, isAI: idx !== 0 }))
  );

  const teamOrder: TeamId[] =
    playerCount === 4
      ? [0, 1, 0, 1]
      : playerCount === 5
      ? [0, 1, 0, 1, 0]
      : [0, 1, 2, 0, 1, 2];

  const updateSeat = (idx: number, patch: Partial<{ name: string; isAI: boolean }>) => {
    setSeats((prev) => prev.map((s, i) => (i === idx ? { ...s, ...patch } : s)));
  };

  const applyPreset = (mode: 'solo' | 'hotseat') => {
    setSeats((prev) =>
      prev.map((s, idx) => ({ ...s, isAI: mode === 'solo' ? idx !== 0 : false }))
    );
  };

  return (
    <div className="min-h-screen riso-paper text-ink-900 flex flex-col">
      {/* Bold Risograph Header Strip */}
      <header className="w-full max-w-6xl mx-auto px-6 py-4 flex items-center justify-between border-b-2 border-ink-900">
        <div className="flex items-center gap-3">
          <img
            src="/art/logo_2a_riso.png"
            alt="CARTEL CITY"
            className="h-11 w-auto"
          />
          <span className="hidden sm:inline-block riso-stamp px-2 py-0.5 text-[10px] font-bold text-riso-coral bg-paper-50">
            {lang === 'en' ? 'RISO EDITION' : 'ÉDITION RISO'}
          </span>
        </div>
        <div className="flex items-center gap-2.5">
          <button
            type="button"
            onClick={onOpenRules}
            className="inline-flex items-center gap-2 rounded-lg border-2 border-ink-900 bg-paper-50 shadow-riso-sm px-3.5 py-2 text-xs font-bold uppercase tracking-wider text-ink-900 transition hover:bg-riso-mustard"
          >
            <BookOpen className="w-4 h-4" />
            {t(UI.rulesBtn, lang)}
          </button>
          <button
            type="button"
            onClick={onToggleLang}
            className="inline-flex items-center gap-1.5 rounded-lg border-2 border-ink-900 bg-riso-cobalt shadow-riso-sm px-3 py-2 text-xs font-bold uppercase tracking-wider text-paper-50 transition hover:bg-ink-900"
          >
            <Globe className="w-3.5 h-3.5" />
            {lang === 'en' ? 'EN → FR' : 'FR → EN'}
          </button>
        </div>
      </header>

      {/* Main Editorial Poster Layout */}
      <main className="flex-1 w-full max-w-6xl mx-auto px-6 pb-12 pt-6 grid grid-cols-1 lg:grid-cols-12 gap-8 items-center">
        {/* Left: Risograph Heist Poster + Logo 2A */}
        <div className="lg:col-span-6 space-y-5">
          <div className="relative overflow-hidden rounded-2xl border-2 border-ink-900 shadow-riso-lg bg-paper-50">
            {/* Diagonal Risograph Header Banner */}
            <div className="relative bg-paper-100 px-6 pt-5 pb-4 border-b-2 border-ink-900 flex items-center justify-between gap-4">
              <div>
                <h1 className="sr-only">CARTEL CITY</h1>
                <img
                  src="/art/logo_2a_riso.png"
                  alt="CARTEL CITY"
                  className="h-20 sm:h-24 w-auto"
                />
              </div>
              <div className="text-right">
                <span className="inline-block riso-stamp px-2.5 py-1 text-[10px] font-extrabold text-riso-coral bg-paper-50">
                  4–6P · 45 MIN
                </span>
              </div>
            </div>
            <div className="bg-[#F2EDE0] flex items-center justify-center">
              <img
                src="/art/riso_cover_art.webp"
                alt="Cartel City Cinematic Poster"
                className="w-full h-72 sm:h-80 object-contain"
              />
            </div>
          </div>

          <p className="text-sm sm:text-base font-medium text-ink-700 leading-relaxed">
            {t(UI.subtitle, lang)}
          </p>

          {/* 3 Saul Bass Risograph Role Cards */}
          <div className="grid grid-cols-3 gap-3">
            {[
              { img: '/art/riso_role_mayor.webp', en: 'Mayor', fr: 'Maire', badge: 'bg-riso-mustard text-ink-900' },
              { img: '/art/riso_role_commissioner.webp', en: 'Commissioner', fr: 'Commissaire', badge: 'bg-riso-cobalt text-paper-50' },
              { img: '/art/riso_role_godfather.webp', en: 'Godfather', fr: 'Parrain', badge: 'bg-riso-coral text-paper-50' },
            ].map((r) => (
              <div
                key={r.en}
                className="relative overflow-hidden rounded-xl border-2 border-ink-900 shadow-riso-sm bg-paper-50 h-32"
              >
                <img
                  src={r.img}
                  alt={r.en}
                  className="w-full h-full object-cover object-bottom"
                />
                <div
                  className={`absolute bottom-1.5 left-1.5 px-2 py-0.5 rounded border border-ink-900 font-display text-[11px] uppercase tracking-wide ${r.badge}`}
                >
                  {lang === 'en' ? r.en : r.fr}
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Right: Match Dossier Setup Card */}
        <div className="lg:col-span-6 rounded-2xl riso-card p-6 space-y-5">
          <div className="flex flex-wrap items-center justify-between gap-3 border-b-2 border-ink-900 pb-4">
            <div>
              <h2 className="font-display text-2xl uppercase tracking-tight text-ink-900">
                {t(UI.playersCount, lang)}
              </h2>
              <p className="text-xs font-semibold text-ink-500">
                {lang === 'en'
                  ? '4p (2v2) · 5p (3v2) · 6p (2v2v2)'
                  : '4j (2v2) · 5j (3v2) · 6j (2v2v2)'}
              </p>
            </div>
            <div className="flex items-center gap-1.5 bg-paper-100 p-1 rounded-xl border-2 border-ink-900">
              {([4, 5, 6] as const).map((cnt) => (
                <button
                  key={cnt}
                  type="button"
                  onClick={() => setPlayerCount(cnt)}
                  className={`px-4 py-1.5 rounded-lg font-display text-base transition ${
                    playerCount === cnt
                      ? 'bg-riso-coral text-paper-50 border-2 border-ink-900 shadow-riso-sm'
                      : 'text-ink-700 hover:text-ink-900'
                  }`}
                >
                  {cnt}P
                </button>
              ))}
            </div>
          </div>

          <div className="flex items-center justify-between gap-2">
            <span className="text-xs font-bold uppercase tracking-wider text-ink-700">
              {t(UI.seatConfig, lang)}
            </span>
            <div className="flex gap-2">
              <button
                type="button"
                onClick={() => applyPreset('solo')}
                className="rounded-lg border-2 border-ink-900 bg-riso-mustard px-2.5 py-1 text-[11px] font-bold text-ink-900 shadow-riso-sm hover:bg-paper-200"
              >
                {lang === 'en' ? 'Solo + AI' : 'Solo + IA'}
              </button>
              <button
                type="button"
                onClick={() => applyPreset('hotseat')}
                className="rounded-lg border-2 border-ink-900 bg-paper-100 px-2.5 py-1 text-[11px] font-bold text-ink-900 shadow-riso-sm hover:bg-riso-mustard"
              >
                {lang === 'en' ? 'All Human' : 'Tous Humains'}
              </button>
            </div>
          </div>

          <div className="space-y-2.5">
            {Array.from({ length: playerCount }).map((_, idx) => {
              const teamId = teamOrder[idx];
              const teamInfo = TEAM_META[teamId];
              const pal = PLAYER_PALETTE[idx];
              const seat = seats[idx];
              return (
                <div
                  key={idx}
                  className="flex items-center gap-3 rounded-xl bg-paper-100 border-2 border-ink-900 px-3 py-2"
                >
                  <span
                    className="h-4 w-4 rounded-full shrink-0 border-2 border-ink-900"
                    style={{ backgroundColor: pal.color }}
                  />
                  <input
                    type="text"
                    value={seat.name}
                    onChange={(e) => updateSeat(idx, { name: e.target.value })}
                    className="w-32 sm:w-40 bg-transparent text-sm font-bold text-ink-900 focus:outline-none focus:border-b-2 focus:border-riso-coral"
                    maxLength={16}
                  />
                  <span
                    className="ml-auto rounded-md px-2 py-0.5 text-[10px] font-extrabold uppercase tracking-wider border-2 border-ink-900 text-paper-50"
                    style={{ backgroundColor: teamInfo.accent }}
                  >
                    {t(teamInfo.name, lang)}
                  </span>
                  <button
                    type="button"
                    onClick={() => updateSeat(idx, { isAI: !seat.isAI })}
                    className={`inline-flex items-center gap-1 rounded-lg px-2.5 py-1 text-xs font-bold transition border-2 border-ink-900 ${
                      seat.isAI
                        ? 'bg-paper-50 text-ink-700 hover:bg-paper-200'
                        : 'bg-riso-mustard text-ink-900 shadow-riso-sm'
                    }`}
                  >
                    {seat.isAI ? <Bot className="w-3.5 h-3.5" /> : <User className="w-3.5 h-3.5" />}
                    {seat.isAI ? t(UI.aiBot, lang) : t(UI.human, lang)}
                  </button>
                </div>
              );
            })}
          </div>

          <button
            type="button"
            onClick={() =>
              onStart({
                playerCount,
                seats: seats.slice(0, playerCount),
              })
            }
            className="w-full inline-flex items-center justify-center gap-2.5 rounded-xl bg-riso-coral border-2 border-ink-900 shadow-riso py-3.5 font-display text-xl uppercase tracking-wider text-paper-50 transition hover:bg-ink-900 active:translate-y-0.5"
          >
            <Play className="w-5 h-5 fill-current" />
            {t(UI.startGame, lang)}
          </button>

          <div className="flex items-center justify-between text-[11px] font-semibold text-ink-500 pt-1">
            <span className="inline-flex items-center gap-1">
              <Users className="w-3.5 h-3.5" />
              {lang === 'en'
                ? 'Jean-Baptiste Grossetti & Gabriel Fernandez'
                : 'Un jeu de Jean-Baptiste Grossetti & Gabriel Fernandez'}
            </span>
            <span>CARTEL CITY · RISO POP</span>
          </div>
        </div>
      </main>
    </div>
  );
};
