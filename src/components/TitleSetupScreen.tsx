import React, { useState } from 'react';
import { BookOpen, Bot, Globe, Play, Users, User } from 'lucide-react';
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
    <div className="min-h-screen bg-noir-950 text-slate-100 cartel-grain flex flex-col">
      {/* Top Bar */}
      <header className="w-full max-w-6xl mx-auto px-6 py-4 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <span className="h-2.5 w-2.5 rounded-full bg-amber-400 shadow-lamp" />
          <span className="font-logo text-2xl tracking-[0.12em] text-slate-100">
            CARTEL <span className="text-amber-400">CITY</span>
          </span>
        </div>
        <div className="flex items-center gap-2.5">
          <button
            type="button"
            onClick={onOpenRules}
            className="inline-flex items-center gap-2 rounded-lg border border-slate-700 bg-noir-900 px-3.5 py-2 text-xs font-semibold text-slate-200 transition hover:border-amber-400/60 hover:text-amber-300"
          >
            <BookOpen className="w-4 h-4" />
            {t(UI.rulesBtn, lang)}
          </button>
          <button
            type="button"
            onClick={onToggleLang}
            className="inline-flex items-center gap-1.5 rounded-lg border border-amber-500/40 bg-amber-500/10 px-3 py-2 text-xs font-bold uppercase tracking-wider text-amber-300 transition hover:bg-amber-500/20"
          >
            <Globe className="w-3.5 h-3.5" />
            {lang === 'en' ? 'EN → FR' : 'FR → EN'}
          </button>
        </div>
      </header>

      {/* Main Split Hero */}
      <main className="flex-1 w-full max-w-6xl mx-auto px-6 pb-12 pt-2 grid grid-cols-1 lg:grid-cols-12 gap-8 items-center">
        {/* Left: Cover Art & Lore */}
        <div className="lg:col-span-6 space-y-5">
          <div className="relative overflow-hidden rounded-2xl border border-slate-800 shadow-card">
            <img
              src="/art/cover_hero.webp"
              alt="Cartel City Cover"
              className="w-full h-72 sm:h-80 object-cover object-top"
            />
            <div className="absolute inset-0 bg-gradient-to-t from-noir-950 via-noir-950/40 to-transparent" />
            <div className="absolute bottom-5 left-5 right-5">
              <div className="text-xs font-bold uppercase tracking-[0.2em] text-amber-400 mb-1.5">
                {t(UI.tagline, lang)}
              </div>
              <h1 className="sr-only">CARTEL CITY</h1>
              <img
                src="/art/logo_cartel_city_white_amber.png"
                alt="CARTEL CITY"
                className="h-14 sm:h-16 w-auto drop-shadow-[0_4px_16px_rgba(0,0,0,0.9)]"
              />
            </div>
          </div>

          <p className="text-sm sm:text-base text-slate-300 leading-relaxed">
            {t(UI.subtitle, lang)}
          </p>

          {/* 3 Role Previews */}
          <div className="grid grid-cols-3 gap-3">
            {[
              { img: '/art/role_mayor.webp', en: 'Mayor', fr: 'Maire' },
              { img: '/art/role_commissioner.webp', en: 'Commissioner', fr: 'Commissaire' },
              { img: '/art/role_godfather.webp', en: 'Godfather', fr: 'Parrain' },
            ].map((r) => (
              <div
                key={r.en}
                className="relative overflow-hidden rounded-xl border border-slate-800 bg-noir-900 h-28"
              >
                <img
                  src={r.img}
                  alt={r.en}
                  className="w-full h-full object-cover object-top opacity-85"
                />
                <div className="absolute inset-0 bg-gradient-to-t from-noir-950 via-transparent to-transparent" />
                <div className="absolute bottom-2 left-2.5 font-display text-sm font-bold uppercase tracking-wider text-amber-300">
                  {lang === 'en' ? r.en : r.fr}
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Right: Match Setup Card */}
        <div className="lg:col-span-6 rounded-2xl border border-slate-800 card-surface p-6 space-y-6">
          <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-800 pb-4">
            <div>
              <h2 className="font-display text-2xl font-bold uppercase tracking-wider text-white">
                {t(UI.playersCount, lang)}
              </h2>
              <p className="text-xs text-slate-400">
                {lang === 'en'
                  ? '4p (2v2) · 5p (3v2) · 6p (2v2v2)'
                  : '4j (2v2) · 5j (3v2) · 6j (2v2v2)'}
              </p>
            </div>
            <div className="flex items-center gap-1.5 bg-noir-950 p-1 rounded-xl border border-slate-800">
              {([4, 5, 6] as const).map((cnt) => (
                <button
                  key={cnt}
                  type="button"
                  onClick={() => setPlayerCount(cnt)}
                  className={`px-4 py-1.5 rounded-lg font-display text-lg font-bold transition ${
                    playerCount === cnt
                      ? 'bg-amber-500 text-noir-950'
                      : 'text-slate-400 hover:text-white'
                  }`}
                >
                  {cnt}P
                </button>
              ))}
            </div>
          </div>

          {/* Quick Mode Presets */}
          <div className="flex items-center justify-between gap-2">
            <span className="text-xs font-semibold uppercase tracking-wider text-slate-400">
              {t(UI.seatConfig, lang)}
            </span>
            <div className="flex gap-2">
              <button
                type="button"
                onClick={() => applyPreset('solo')}
                className="rounded-lg border border-slate-700 bg-noir-950 px-2.5 py-1 text-[11px] font-semibold text-slate-300 hover:border-amber-400/60"
              >
                {lang === 'en' ? 'Solo + AI' : 'Solo + IA'}
              </button>
              <button
                type="button"
                onClick={() => applyPreset('hotseat')}
                className="rounded-lg border border-slate-700 bg-noir-950 px-2.5 py-1 text-[11px] font-semibold text-slate-300 hover:border-amber-400/60"
              >
                {lang === 'en' ? 'All Human' : 'Tous Humains'}
              </button>
            </div>
          </div>

          {/* Seat Rows */}
          <div className="space-y-2.5">
            {Array.from({ length: playerCount }).map((_, idx) => {
              const teamId = teamOrder[idx];
              const teamInfo = TEAM_META[teamId];
              const pal = PLAYER_PALETTE[idx];
              const seat = seats[idx];
              return (
                <div
                  key={idx}
                  className="flex items-center gap-3 rounded-xl bg-noir-950/80 border border-slate-800 px-3 py-2"
                >
                  <span
                    className="h-3.5 w-3.5 rounded-full shrink-0 ring-2 ring-white/20"
                    style={{ backgroundColor: pal.color }}
                  />
                  <input
                    type="text"
                    value={seat.name}
                    onChange={(e) => updateSeat(idx, { name: e.target.value })}
                    className="w-32 sm:w-40 bg-transparent text-sm font-semibold text-slate-100 focus:outline-none focus:border-b focus:border-amber-400"
                    maxLength={16}
                  />
                  <span
                    className="ml-auto rounded-md px-2 py-0.5 text-[10px] font-bold uppercase tracking-wider border"
                    style={{
                      color: teamInfo.accent,
                      borderColor: `${teamInfo.accent}44`,
                      backgroundColor: `${teamInfo.accent}15`,
                    }}
                  >
                    {t(teamInfo.name, lang)}
                  </span>
                  <button
                    type="button"
                    onClick={() => updateSeat(idx, { isAI: !seat.isAI })}
                    className={`inline-flex items-center gap-1 rounded-lg px-2.5 py-1 text-xs font-semibold transition border ${
                      seat.isAI
                        ? 'border-slate-700 bg-noir-800 text-slate-300 hover:border-slate-500'
                        : 'border-amber-500/50 bg-amber-500/15 text-amber-300 hover:bg-amber-500/25'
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
            className="w-full inline-flex items-center justify-center gap-2.5 rounded-xl bg-amber-500 py-3.5 font-display text-xl font-extrabold uppercase tracking-wider text-noir-950 shadow-lamp transition hover:bg-amber-400 active:scale-[0.99]"
          >
            <Play className="w-5 h-5 fill-current" />
            {t(UI.startGame, lang)}
          </button>

          <div className="flex items-center justify-between text-[11px] text-slate-500 pt-1">
            <span className="inline-flex items-center gap-1">
              <Users className="w-3.5 h-3.5" />
              {lang === 'en'
                ? 'Original game by Jean-Baptiste Grossetti & Gabriel Fernandez'
                : 'Un jeu de Jean-Baptiste Grossetti & Gabriel Fernandez'}
            </span>
            <span>v2.0 · 2025 Rules</span>
          </div>
        </div>
      </main>
    </div>
  );
};
