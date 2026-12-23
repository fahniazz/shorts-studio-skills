// LyricMc: a McShort with a lyric layer on top. Words blur into focus on their sung time, emphasis words glow warm,
// each card drifts up and dissolves out; a warm light sweep rides every shot dissolve, fireflies drift, a vignette
// and fades frame the whole piece. Data: <base>/lyrics.json (demo/build_lyric.py).
import React, { useEffect, useState } from "react";
import { AbsoluteFill, Easing, continueRender, delayRender, interpolate, staticFile, useCurrentFrame, useVideoConfig, type CalculateMetadataFunction } from "remotion";
import { McShort, McShortDefaults, mcShortMetadata, type McShortProps } from "../minecraft/McShort";

type Word = { w: string; s: number; e: number; emph: boolean };
type Card = { start: number; end: number; out: number; words: Word[] };
type Lyrics = { fps: number; cards: Card[]; shots: { id: string; start: number; end: number }[]; dissolve: Record<string, number> };
export type LyricMcProps = { base: string; mc: McShortProps | null; lyrics: Lyrics | null };
export const LyricMcDefaults: LyricMcProps = { base: "mc-preview/lyric/short", mc: null, lyrics: null };

export const lyricMcMetadata: CalculateMetadataFunction<LyricMcProps> = async (args) => {
  const inner = await mcShortMetadata({ ...args, props: { ...McShortDefaults, base: args.props.base, tail: 0 }, defaultProps: { ...McShortDefaults } } as Parameters<typeof mcShortMetadata>[0]);
  const lyrics = (await (await fetch(staticFile(`${args.props.base}/lyrics.json`))).json()) as Lyrics;
  return { durationInFrames: inner.durationInFrames, fps: inner.fps, props: { ...args.props, mc: inner.props as McShortProps, lyrics } };
};

const FONT = "LyricSerif";
const useFont = () => {
  const [handle] = useState(() => delayRender("lyric font"));
  useEffect(() => {
    const face = new FontFace(FONT, `url(${staticFile("fonts/CormorantGaramond-Italic.ttf")})`, { style: "italic", weight: "300 700" });
    face.load().then((f) => { document.fonts.add(f); continueRender(handle); }).catch(() => continueRender(handle));
  }, [handle]);
};

const ease = Easing.bezier(0.22, 1, 0.36, 1);

const WordSpan: React.FC<{ word: Word; t: number; fps: number; exit: number }> = ({ word, t, fps, exit }) => {
  const lead = 0.12;
  const k = interpolate(t, [word.s - lead, word.s - lead + 10 / fps], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: ease });
  const sung = interpolate(t, [word.s - lead, word.s + 0.08, word.e + 0.25], [0, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const glow = word.emph ? 0.55 + 0.45 * sung : 0.25 * sung;
  const color = word.emph ? "#ffe3a3" : "#fbf6ee";
  const size = word.emph ? 1.22 : 1;
  return (
    <span style={{
      display: "inline-block", margin: "0 0.16em", opacity: k * (1 - exit), color,
      fontSize: `${size}em`, fontWeight: word.emph ? 600 : 500,
      transform: `translateY(${(1 - k) * 26 - exit * 22}px) scale(${1 + 0.05 * sung})`,
      filter: `blur(${(1 - k) * 12 + exit * 10}px)`,
      textShadow: `0 3px 18px rgba(8,10,30,0.85), 0 0 ${10 + 26 * glow}px rgba(255,${word.emph ? 196 : 236},${word.emph ? 120 : 210},${0.35 + 0.55 * glow})`,
    }}>{word.w}</span>
  );
};

const CardView: React.FC<{ card: Card; t: number; fps: number }> = ({ card, t, fps }) => {
  if (t < card.start - 0.3 || t > card.out + 0.5) return null;
  const exit = interpolate(t, [card.out - 6 / fps, card.out + 8 / fps], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.in(Easing.quad) });
  return (
    <div style={{ position: "absolute", left: "7%", right: "7%", top: "22%", display: "flex", flexWrap: "wrap", justifyContent: "center", alignItems: "baseline",
      fontFamily: `${FONT}, Georgia, serif`, fontStyle: "italic", fontSize: 92, lineHeight: 1.12, letterSpacing: "0.01em", textAlign: "center" }}>
      {card.words.map((w, i) => <WordSpan key={i} word={w} t={t} fps={fps} exit={exit} />)}
    </div>
  );
};

/** deterministic fireflies: warm dots drifting up, twinkling */
const FLIES = Array.from({ length: 46 }, (_, i) => {
  const r = (n: number) => { const x = Math.sin(i * 127.1 + n * 311.7) * 43758.5453; return x - Math.floor(x); };
  return { x: r(1), y: r(2), sp: 0.004 + r(3) * 0.01, drift: r(4) * 6.28, size: 3 + r(5) * 6, tw: 0.6 + r(6) * 1.6, ph: r(7) * 6.28 };
});
const Fireflies: React.FC<{ t: number }> = ({ t }) => (
  <AbsoluteFill style={{ mixBlendMode: "screen" }}>
    {FLIES.map((f, i) => {
      const y = ((f.y - t * f.sp) % 1 + 1) % 1;
      const x = f.x + Math.sin(t * 0.5 + f.drift) * 0.025;
      const a = 0.25 + 0.55 * Math.max(0, Math.sin(t * f.tw + f.ph));
      return <div key={i} style={{ position: "absolute", left: `${x * 100}%`, top: `${(0.18 + y * 0.8) * 100}%`, width: f.size, height: f.size, borderRadius: "50%",
        background: "radial-gradient(circle, rgba(255,236,170,1) 0%, rgba(255,200,90,0.6) 40%, rgba(255,180,60,0) 75%)", opacity: a,
        boxShadow: `0 0 ${f.size * 3}px rgba(255,210,120,${a * 0.6})` }} />;
    })}
  </AbsoluteFill>
);

/** a warm light sweep across each dissolve */
const Sweeps: React.FC<{ frame: number; lyrics: Lyrics }> = ({ frame, lyrics }) => (
  <>
    {lyrics.shots.filter((s) => lyrics.dissolve[s.id]).map((s) => {
      const len = lyrics.dissolve[s.id] + 14, a = s.start - 6, b = a + len;
      if (frame < a || frame > b) return null;
      const k = (frame - a) / len;
      const op = Math.sin(k * Math.PI) * 0.3;
      return <AbsoluteFill key={s.id} style={{ mixBlendMode: "screen", opacity: op,
        background: `linear-gradient(115deg, rgba(0,0,0,0) ${k * 120 - 45}%, rgba(255,196,128,0.9) ${k * 120 - 18}%, rgba(255,240,210,1) ${k * 120 - 8}%, rgba(255,170,110,0.7) ${k * 120 + 4}%, rgba(0,0,0,0) ${k * 120 + 30}%)` }} />;
    })}
  </>
);

export const LyricMc: React.FC<LyricMcProps> = ({ mc, lyrics }) => {
  useFont();
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const t = frame / fps;
  if (!mc || !lyrics) return <AbsoluteFill style={{ background: "#000" }} />;
  const fade = interpolate(frame, [0, 20, durationInFrames - 45, durationInFrames - 1], [1, 0, 0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <McShort {...mc} />
      <Sweeps frame={frame} lyrics={lyrics} />
      <Fireflies t={t} />
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 85% 70% at 50% 48%, rgba(0,0,0,0) 55%, rgba(4,6,20,0.55) 100%)" }} />
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(6,8,26,0.35) 0%, rgba(6,8,26,0) 42%)" }} />
      {lyrics.cards.map((c, i) => <CardView key={i} card={c} t={t} fps={fps} />)}
      <AbsoluteFill style={{ background: "#000", opacity: fade }} />
    </AbsoluteFill>
  );
};
