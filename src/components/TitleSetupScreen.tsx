import React, { useState } from 'react';
import {
  ArrowRight,
  BookOpen,
  Bot,
  Globe,
  Layers,
  Play,
  Shield,
  User,
  Users,
  VolumeX,
} from 'lucide-react';
import { PLAYER_PALETTE, ROLE_META, TEAM_META } from '../game/data';
import { GameConfig, Language, TeamId } from '../game/types';
import { t, UI } from '../i18n/translations';

interface TitleSetupScreenProps {
  lang: Language;
  onToggleLang: () => void;
  onOpenRules: () => void;
  onStart: (config: GameConfig) => void;
}

const DEFAULT_NAMES = ['El Jefe', 'La Reina', 'Viper', 'Sombra', 'Toro', 'Mamba'];

const MODE_META: Record<4 | 5 | 6, { split: string; descEn: string; descFr: string }> = {
  4: { split: '2 vs 2', descEn: 'Classic 2 Syndicates', descFr: '2 Syndicats classiques' },
  5: { split: '3 vs 2', descEn: 'Asymmetric Duo Boost', descFr: 'Asymétrique (Duo boosté)' },
  6: { split: '2 vs 2 vs 2', descEn: '3-Way Cartel War', descFr: 'Guerre à 3 Syndicats' },
};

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

  const activePreset =
    seats.slice(0, playerCount).every((s) => !s.isAI)
      ? 'hotseat'
      : !seats[0].isAI && seats.slice(1, playerCount).every((s) => s.isAI)
      ? 'solo'
      : 'custom';

  return (
    <div className="min-h-screen riso-paper text-ink-900 flex flex-col">
      {/* Slim Architectural Top Navigation */}
      <header className="w-full border-b border-ink-900/20 bg-paper-50/75 backdrop-blur-sm">
        <div className="max-w-7xl mx-auto px-5 sm:px-8 h-16 flex items-center justify-between gap-4">
          <div className="flex items-center gap-3.5">
            <h1 className="sr-only">CARTEL CITY</h1>
            <img
              src="art/logo_2a_riso.png"
              alt="CARTEL CITY"
              className="h-10 sm:h-11 w-auto"
            />
            <span className="hidden md:inline-flex items-center gap-1.5 text-[11px] font-bold uppercase tracking-[0.14em] text-ink-500 border-l border-ink-900/20 pl-3.5">
              4–6 {lang === 'en' ? 'Players' : 'Joueurs'} · 45 min ·{' '}
              {lang === 'en' ? 'Barragán Edition' : 'Édition Barragán'}
            </span>
          </div>

          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={onOpenRules}
              className="btn-tactile inline-flex items-center gap-2 rounded-lg border-2 border-ink-900 bg-paper-50 shadow-riso-sm px-3.5 py-2 text-xs font-bold uppercase tracking-wider text-ink-900 hover:bg-riso-mustard"
            >
              <BookOpen className="w-3.5 h-3.5" />
              {t(UI.rulesBtn, lang)}
            </button>
            <button
              type="button"
              onClick={onToggleLang}
              className="btn-tactile inline-flex items-center gap-1.5 rounded-lg border-2 border-ink-900 bg-riso-cobalt shadow-riso-sm px-3 py-2 text-xs font-bold uppercase tracking-wider text-paper-50 hover:bg-ink-900"
            >
              <Globe className="w-3.5 h-3.5" />
              {lang === 'en' ? 'EN → FR' : 'FR → EN'}
            </button>
          </div>
        </div>
      </header>

      {/* Main Gallery Showcase + Setup Dossier */}
      <main className="flex-1 w-full max-w-7xl mx-auto px-5 sm:px-8 py-6 lg:py-8 grid grid-cols-1 lg:grid-cols-12 gap-7 items-start">
        {/* LEFT COLUMN: Full-Bleed v7 Atmospheric Cover + Uncropped Role Trio */}
        <div className="lg:col-span-6 space-y-5 animate-rise">
          <div className="relative overflow-hidden rounded-2xl riso-panel bg-[#F3EBDA]">
            {/* Top Subtle Color Bar (Barragán 4-Stripe Signature) */}
            <div className="grid grid-cols-4 h-1.5">
              <div className="bg-riso-pink" />
              <div className="bg-riso-cobalt" />
              <div className="bg-riso-mustard" />
              <div className="bg-riso-coral" />
            </div>

            <div className="relative bg-[#F3EBDA] px-4 pt-4 pb-2 flex items-center justify-center">
              <img
                src="art/riso_cover_art.webp"
                alt="Cartel City Atmospheric Ensemble"
                className="w-full max-h-[340px] object-contain"
              />
            </div>

            {/* Museum-Plate Caption Strip */}
            <div className="bg-paper-50 border-t border-ink-900/20 px-5 py-3.5 space-y-2.5">
              <p className="text-sm font-medium text-ink-700 leading-relaxed">
                {t(UI.subtitle, lang)}
              </p>
              <div className="flex flex-wrap items-center gap-x-4 gap-y-1.5 text-[11px] font-bold uppercase tracking-wider text-ink-700">
                <span className="inline-flex items-center gap-1.5 text-riso-coral">
                  <Layers className="w-3.5 h-3.5" />
                  {lang === 'en' ? '1 Card / Turn · 2 Passes' : '1 Carte / Tour · 2 Tours'}
                </span>
                <span className="inline-flex items-center gap-1.5 text-riso-cobalt">
                  <VolumeX className="w-3.5 h-3.5" />
                  {lang === 'en' ? 'Strict Silence' : 'Silence Absolu'}
                </span>
                <span className="inline-flex items-center gap-1.5 text-riso-teal">
                  <Shield className="w-3.5 h-3.5" />
                  {lang === 'en' ? '2 Secret Objectives' : '2 Objectifs Secrets'}
                </span>
              </div>
            </div>
          </div>

          {/* 3 Uncropped v7 City Hall Role Showcase Cards */}
          <div>
            <div className="flex items-center justify-between mb-2 px-0.5">
              <span className="text-[11px] font-bold uppercase tracking-[0.14em] text-ink-500">
                {lang === 'en' ? 'City Hall Elections · 3 Powers' : "Élections Mairie · 3 Pouvoirs"}
              </span>
              <span className="text-[10px] font-semibold text-ink-500">
                {lang === 'en' ? 'Hover to inspect power' : 'Survolez pour voir le pouvoir'}
              </span>
            </div>
            <div className="grid grid-cols-3 gap-3">
              {(['mayor', 'commissioner', 'godfather'] as const).map((roleKey) => {
                const meta = ROLE_META[roleKey];
                const badgeCls =
                  roleKey === 'mayor'
                    ? 'bg-riso-mustard text-ink-900'
                    : roleKey === 'commissioner'
                    ? 'bg-riso-cobalt text-paper-50'
                    : 'bg-riso-coral text-paper-50';
                return (
                  <div
                    key={roleKey}
                    className="group relative overflow-hidden rounded-xl border-2 border-ink-900 shadow-riso-sm bg-[#F3EBDA] aspect-[4/5] transition-transform duration-150 hover:-translate-y-1"
                  >
                    <img
                      src={meta.art}
                      alt={t(meta.title, lang)}
                      className="w-full h-full object-contain pt-1 pb-6"
                    />
                    <div className="absolute bottom-0 inset-x-0 bg-paper-50/95 border-t border-ink-900/80 px-2.5 py-1.5 transition-all duration-200">
                      <span
                        className={`inline-block px-1.5 py-0.5 rounded font-display text-[10px] uppercase tracking-wide ${badgeCls}`}
                      >
                        {t(meta.title, lang).replace(/^(The |La |Le )/i, '')}
                      </span>
                      <p className="mt-1 text-[10px] leading-snug text-ink-700 font-medium hidden group-hover:block animate-rise">
                        {t(meta.power, lang)}
                      </p>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        </div>

        {/* RIGHT COLUMN: Match Dossier Configuration */}
        <div className="lg:col-span-6 rounded-2xl riso-panel overflow-hidden animate-rise">
          <div className="px-6 py-4 bg-paper-100/70 border-b border-ink-900/20 flex flex-wrap items-center justify-between gap-3">
            <div>
              <div className="text-[10px] font-bold uppercase tracking-[0.16em] text-riso-coral">
                {lang === 'en' ? 'Match Setup' : 'Configuration'}
              </div>
              <h2 className="font-display text-2xl uppercase tracking-tight text-ink-900 leading-tight">
                {t(UI.playersCount, lang)}
              </h2>
            </div>

            {/* Segmented Player Count Selector */}
            <div className="flex items-center gap-1 bg-paper-200/70 p-1 rounded-xl border border-ink-900/25">
              {([4, 5, 6] as const).map((cnt) => {
                const active = playerCount === cnt;
                return (
                  <button
                    key={cnt}
                    type="button"
                    onClick={() => setPlayerCount(cnt)}
                    className={`px-3.5 py-1.5 rounded-lg transition text-center ${
                      active
                        ? 'bg-riso-coral text-paper-50 border-2 border-ink-900 shadow-riso-sm'
                        : 'text-ink-700 hover:text-ink-900 hover:bg-paper-50/60'
                    }`}
                  >
                    <div className="font-display text-sm leading-none">{cnt}P</div>
                    <div
                      className={`text-[9px] font-bold mt-0.5 leading-none ${
                        active ? 'text-paper-100' : 'text-ink-500'
                      }`}
                    >
                      {MODE_META[cnt].split}
                    </div>
                  </button>
                );
              })}
            </div>
          </div>

          <div className="p-6 space-y-5">
            {/* Mode Summary + Preset Controls */}
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="text-xs font-semibold text-ink-700">
                <span className="font-bold text-ink-900">{MODE_META[playerCount].split}</span>
                {' · '}
                {lang === 'en' ? MODE_META[playerCount].descEn : MODE_META[playerCount].descFr}
              </div>
              <div className="flex gap-1.5">
                <button
                  type="button"
                  onClick={() => applyPreset('solo')}
                  className={`btn-tactile rounded-lg border border-ink-900 px-2.5 py-1 text-[11px] font-bold transition ${
                    activePreset === 'solo'
                      ? 'bg-riso-mustard text-ink-900 shadow-riso-sm'
                      : 'bg-paper-100 text-ink-700 hover:bg-paper-200'
                  }`}
                >
                  {lang === 'en' ? 'Solo + AI' : 'Solo + IA'}
                </button>
                <button
                  type="button"
                  onClick={() => applyPreset('hotseat')}
                  className={`btn-tactile rounded-lg border border-ink-900 px-2.5 py-1 text-[11px] font-bold transition ${
                    activePreset === 'hotseat'
                      ? 'bg-riso-mustard text-ink-900 shadow-riso-sm'
                      : 'bg-paper-100 text-ink-700 hover:bg-paper-200'
                  }`}
                >
                  {lang === 'en' ? 'Pass & Play' : 'Tous Humains'}
                </button>
              </div>
            </div>

            {/* Clockwise Turn-Order Preview Ribbon */}
            <div className="rounded-xl riso-tray px-3.5 py-2.5 flex items-center gap-2 overflow-x-auto">
              <span className="text-[10px] font-extrabold uppercase tracking-wider text-ink-500 shrink-0">
                {lang === 'en' ? 'Table Order:' : 'Ordre :'}
              </span>
              {Array.from({ length: playerCount }).map((_, idx) => {
                const pal = PLAYER_PALETTE[idx];
                const teamInfo = TEAM_META[teamOrder[idx]];
                return (
                  <React.Fragment key={idx}>
                    <span className="inline-flex items-center gap-1.5 rounded-full bg-paper-50 border border-ink-900/40 px-2 py-0.5 text-[11px] font-bold text-ink-900 shrink-0">
                      <span
                        className="h-2.5 w-2.5 rounded-full border border-ink-900"
                        style={{ backgroundColor: pal.color }}
                      />
                      <span className="max-w-[74px] truncate">{seats[idx].name || `P${idx + 1}`}</span>
                      <span
                        className="h-2 w-2 rounded-sm"
                        style={{ backgroundColor: teamInfo.accent }}
                        title={t(teamInfo.name, lang)}
                      />
                    </span>
                    {idx < playerCount - 1 && (
                      <ArrowRight className="w-3 h-3 text-ink-500 shrink-0" />
                    )}
                  </React.Fragment>
                );
              })}
            </div>

            {/* Clean Seat List */}
            <div className="divide-y divide-ink-900/15 rounded-xl border border-ink-900/30 bg-paper-100/60 overflow-hidden">
              {Array.from({ length: playerCount }).map((_, idx) => {
                const teamId = teamOrder[idx];
                const teamInfo = TEAM_META[teamId];
                const pal = PLAYER_PALETTE[idx];
                const seat = seats[idx];
                return (
                  <div
                    key={idx}
                    className="flex items-center gap-3 px-3.5 py-2.5 hover:bg-paper-50/75 transition-colors"
                  >
                    <span className="font-mono text-[11px] font-bold text-ink-500 w-4">
                      {idx + 1}
                    </span>
                    <span
                      className="h-4 w-4 rounded-full shrink-0 border-2 border-ink-900 shadow-sm"
                      style={{ backgroundColor: pal.color }}
                    />
                    <input
                      type="text"
                      value={seat.name}
                      onChange={(e) => updateSeat(idx, { name: e.target.value })}
                      aria-label={`Player ${idx + 1} name`}
                      className="min-w-0 flex-1 bg-transparent text-sm font-bold text-ink-900 focus:outline-none focus:bg-paper-50 focus:px-1.5 rounded transition-all"
                      maxLength={16}
                    />
                    <span
                      className="rounded-md px-2 py-0.5 text-[10px] font-extrabold uppercase tracking-wider text-paper-50 shrink-0"
                      style={{ backgroundColor: teamInfo.accent }}
                    >
                      {t(teamInfo.name, lang).replace(/ Syndicate| Cartel| Mafia| Syndicat/gi, '')}
                    </span>
                    <button
                      type="button"
                      onClick={() => updateSeat(idx, { isAI: !seat.isAI })}
                      className={`btn-tactile inline-flex items-center gap-1 rounded-lg px-2.5 py-1 text-xs font-bold border border-ink-900 shrink-0 ${
                        seat.isAI
                          ? 'bg-paper-50 text-ink-700 hover:bg-paper-200'
                          : 'bg-riso-mustard text-ink-900 shadow-[1.5px_1.5px_0px_#1E1715]'
                      }`}
                    >
                      {seat.isAI ? <Bot className="w-3.5 h-3.5" /> : <User className="w-3.5 h-3.5" />}
                      {seat.isAI ? t(UI.aiBot, lang) : t(UI.human, lang)}
                    </button>
                  </div>
                );
              })}
            </div>

            {/* Hero Primary Launch CTA */}
            <button
              type="button"
              onClick={() =>
                onStart({
                  playerCount,
                  seats: seats.slice(0, playerCount),
                })
              }
              className="btn-tactile w-full inline-flex items-center justify-center gap-2.5 rounded-xl bg-riso-coral border-2 border-ink-900 shadow-riso py-3.5 font-display text-lg uppercase tracking-wider text-paper-50 hover:bg-ink-900"
            >
              <Play className="w-5 h-5 fill-current" />
              {t(UI.startGame, lang)}
            </button>

            <div className="flex items-center justify-between text-[11px] font-semibold text-ink-500 pt-0.5">
              <span className="inline-flex items-center gap-1.5">
                <Users className="w-3.5 h-3.5" />
                {lang === 'en'
                  ? 'Jean-Baptiste Grossetti & Gabriel Fernandez'
                  : 'Jean-Baptiste Grossetti & Gabriel Fernandez'}
              </span>
              <span className="font-mono text-[10px] tracking-wider uppercase">
                Cartel City · Modernist Edition
              </span>
            </div>
          </div>
        </div>
      </main>
    </div>
  );
};
