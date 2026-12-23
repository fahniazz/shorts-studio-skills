// DreamMc: the dream lyric short. A McShort under kinetic typography: every lyric card has its own choreography
// (slams, letter drops, a scramble that decodes, a word that hides itself, script that writes on, echoes, a heartbeat),
// every cut has its own transition (flash, zoom punch, whip streaks, a blink to black, a bloom), plus dream sparkles
// and light leaks. Data: <base>/lyrics.json from demo/build_dream.py.
import React, { useEffect, useState } from "react";
import { AbsoluteFill, Easing, continueRender, delayRender, interpolate, staticFile, useCurrentFrame, useVideoConfig, type CalculateMetadataFunction } from "remotion";
import { McShort, McShortDefaults, mcShortMetadata, type McShortProps } from "../minecraft/McShort";

type Word = { w: string; s: number; e: number };
type Card = { start: number; end: number; out: number; words: Word[] };
type Shot = { id: string; start: number; end: number; fx: string };
type Lyrics = { fps: number; cards: Card[]; shots: Shot[] };
export type DreamMcProps = { base: string; mc: McShortProps | null; lyrics: Lyrics | null };
export const DreamMcDefaults: DreamMcProps = { base: "mc-preview/dream/short", mc: null, lyrics: null };

export const dreamMcMetadata: CalculateMetadataFunction<DreamMcProps> = async (args) => {
  const inner = await mcShortMetadata({ ...args, props: { ...McShortDefaults, base: args.props.base, tail: 0 }, defaultProps: { ...McShortDefaults } } as Parameters<typeof mcShortMetadata>[0]);
  const lyrics = (await (await fetch(staticFile(`${args.props.base}/lyrics.json`))).json()) as Lyrics;
  return { durationInFrames: inner.durationInFrames, fps: inner.fps, props: { ...args.props, mc: inner.props as McShortProps, lyrics } };
};

// ------------------------------------------------------------------ fonts
const FONTS: [string, string, FontFaceDescriptors][] = [
  ["DSerif", "fonts/CormorantGaramond-Italic.ttf", { style: "italic", weight: "300 700" }],
  ["DAnton", "fonts/Anton-Regular.ttf", {}],
  ["DScript", "fonts/DancingScript.ttf", { weight: "400 700" }],
  ["DPixel", "fonts/PressStart2P-Regular.ttf", {}],
];
const useFonts = () => {
  const [handle] = useState(() => delayRender("dream fonts"));
  useEffect(() => {
    Promise.all(FONTS.map(([n, f, d]) => new FontFace(n, `url(${staticFile(f)})`, d).load().then((ff) => document.fonts.add(ff))))
      .then(() => continueRender(handle)).catch(() => continueRender(handle));
  }, [handle]);
};

// ------------------------------------------------------------------ choreography
type Font = "serif" | "anton" | "script" | "pixel";
type Anim = "rise" | "slam" | "fly" | "drop" | "type" | "scramble" | "wipe" | "pulse" | "vanish" | "echo" | "stretch" | "heat";
type St = { font: Font; size: number; anim: Anim; color?: string; grad?: string; glow?: string; upper?: boolean; rot?: number; stroke?: string; flash?: boolean };
type Row = { words: number[]; st: St };
type Layout = { top: number; rot?: number; rows: Row[]; shake?: number[] };

const SERIF = (size = 66, anim: Anim = "rise"): St => ({ font: "serif", size, anim, color: "#fff8f0", glow: "rgba(255,190,230,0.7)" });
const GOLD = "linear-gradient(180deg, #fff6cf 0%, #ffd36e 45%, #ff9a5c 100%)";
const PINK = "linear-gradient(180deg, #ffe0f0 0%, #ff7eb6 55%, #c43c8c 100%)";
const COFFEE = "linear-gradient(180deg, #fff1d6 0%, #e8b07a 50%, #8a5530 100%)";

const LAYOUTS: Layout[] = [
  { top: 11, rows: [{ words: [0, 1, 2, 3], st: SERIF(64) },
    { words: [4], st: { font: "anton", size: 196, anim: "slam", grad: COFFEE, glow: "rgba(255,180,110,0.8)", upper: true, flash: true } },
    { words: [5], st: { font: "script", size: 150, anim: "heat", color: "#ffb35c", glow: "rgba(255,120,40,0.95)", rot: -6 } }], shake: [4] },
  { top: 10, rows: [{ words: [0, 1, 2, 3], st: SERIF(62) },
    { words: [4, 5], st: { font: "pixel", size: 66, anim: "drop", color: "#fff1d6", glow: "rgba(255,200,140,0.9)", upper: true } }] },
  { top: 10, rot: -3, rows: [{ words: [0, 1, 2], st: { font: "anton", size: 104, anim: "fly", color: "#ffffff", glow: "rgba(255,126,182,0.9)", upper: true } },
    { words: [3], st: { font: "anton", size: 236, anim: "slam", grad: PINK, glow: "rgba(255,80,160,0.95)", upper: true, rot: -5, flash: true } },
    { words: [4], st: { font: "script", size: 124, anim: "rise", color: "#ffc2e2", glow: "rgba(255,126,182,0.9)", rot: -4 } }], shake: [3] },
  { top: 12, rows: [{ words: [0, 1, 2, 3], st: SERIF(70) },
    { words: [4], st: { font: "script", size: 250, anim: "wipe", grad: GOLD, glow: "rgba(255,200,100,1)" } }] },
  { top: 11, rows: [{ words: [0], st: { font: "pixel", size: 74, anim: "scramble", color: "#d9b8ff", glow: "rgba(170,110,255,1)", upper: true } },
    { words: [1, 2, 3, 4, 5], st: SERIF(60) },
    { words: [6], st: { font: "script", size: 190, anim: "pulse", color: "#ff4d6d", glow: "rgba(255,60,110,1)" } }] },
  { top: 10, rows: [{ words: [0, 1, 2], st: SERIF(66) },
    { words: [3], st: { font: "anton", size: 240, anim: "vanish", color: "#ffffff", glow: "rgba(200,160,255,0.9)", upper: true, stroke: "#ffc2e2" } },
    { words: [4, 5, 6], st: SERIF(64, "type") }] },
  { top: 10, rot: -4, rows: [{ words: [0], st: { font: "script", size: 150, anim: "fly", color: "#ffd9ec", glow: "rgba(255,126,182,0.9)", rot: -6 } },
    { words: [1, 2, 3, 4], st: { font: "anton", size: 108, anim: "fly", color: "#ffffff", glow: "rgba(126,224,255,0.9)", upper: true } },
    { words: [5], st: { font: "script", size: 220, anim: "wipe", grad: GOLD, glow: "rgba(255,200,100,1)" } }] },
  { top: 12, rot: 4, rows: [{ words: [0, 1, 2], st: SERIF(72) },
    { words: [3], st: { font: "anton", size: 220, anim: "stretch", color: "transparent", stroke: "#ffffff", glow: "rgba(126,224,255,1)", upper: true } }] },
  { top: 11, rot: -4, rows: [{ words: [0, 1, 2], st: SERIF(72) },
    { words: [3], st: { font: "script", size: 260, anim: "echo", grad: PINK, glow: "rgba(255,126,182,1)" } }] },
  { top: 9, rows: [{ words: [0], st: { font: "anton", size: 160, anim: "slam", color: "#ffffff", glow: "rgba(255,126,182,0.9)", upper: true } },
    { words: [1], st: { font: "anton", size: 130, anim: "slam", color: "#ffd9ec", glow: "rgba(255,126,182,0.9)", upper: true } },
    { words: [2], st: { font: "anton", size: 270, anim: "slam", grad: GOLD, glow: "rgba(255,200,100,1)", upper: true, flash: true } }], shake: [0, 1, 2] },
  { top: 14, rows: [{ words: [0, 1, 2], st: { font: "script", size: 168, anim: "wipe", color: "#ffffff", glow: "rgba(255,200,240,1)" } }] },
];

const FAMILY: Record<Font, string> = { serif: "DSerif, Georgia, serif", anton: "DAnton, Impact, sans-serif", script: "DScript, cursive", pixel: "DPixel, monospace" };
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const easeOut = Easing.bezier(0.16, 1, 0.3, 1);
const backOut = Easing.out(Easing.back(2.4));
const hash = (a: number, b: number) => { const x = Math.sin(a * 12.9898 + b * 78.233) * 43758.5453; return x - Math.floor(x); };
const GLYPHS = "#%&@$*+=?/<>{}[]XZ0123456789";

const textPaint = (st: St, extraShadow = ""): React.CSSProperties => {
  const shadow = `0 4px 22px rgba(30,10,50,0.75)${st.glow ? `, 0 0 28px ${st.glow}` : ""}${extraShadow}`;
  if (st.grad) return { backgroundImage: st.grad, WebkitBackgroundClip: "text", backgroundClip: "text", color: "transparent", filter: `drop-shadow(0 0 18px ${st.glow ?? "transparent"}) drop-shadow(0 4px 10px rgba(30,10,50,0.7))` };
  return { color: st.color, textShadow: shadow, ...(st.stroke ? { WebkitTextStroke: `3px ${st.stroke}` } : {}) };
};

const Letters: React.FC<{ text: string; render: (ch: string, i: number) => React.ReactNode }> = ({ text, render }) => (
  <>{[...text].map((ch, i) => <span key={i} style={{ display: "inline-block", whiteSpace: "pre" }}>{render(ch, i)}</span>)}</>
);

const WordView: React.FC<{ word: Word; st: St; t: number; fps: number; frame: number; exit: number }> = ({ word, st, t, fps, frame, exit }) => {
  const text = st.upper ? word.w.toUpperCase() : word.w;
  const a = word.s - 0.08;
  const k = interpolate(t, [a, a + 9 / fps], [0, 1], { ...clamp, easing: easeOut });
  const base: React.CSSProperties = { display: "inline-block", fontFamily: FAMILY[st.font], fontSize: st.size, margin: "0 0.14em",
    lineHeight: st.font === "pixel" ? 1.5 : 1.02, fontStyle: st.font === "serif" ? "italic" : "normal", fontWeight: st.font === "serif" ? 600 : st.font === "script" ? 700 : 400,
    letterSpacing: st.font === "anton" ? "0.02em" : st.font === "pixel" ? "0.04em" : "0", position: "relative" };
  const rot = st.rot ?? 0;
  const out = { opacity: 1 - exit, filter: `blur(${exit * 10}px)` };
  if (t < a - 0.02 && !["type", "drop", "scramble"].includes(st.anim)) return <span style={{ ...base, opacity: 0, ...textPaint(st) }}>{text}</span>;

  switch (st.anim) {
    case "slam": {
      const kk = interpolate(t, [a, a + 7 / fps], [0, 1], clamp);
      const sc = 2.8 - 1.8 * backOut(kk);
      const ring = interpolate(t, [a + 5 / fps, a + 16 / fps], [0, 1], clamp);
      return (
        <span style={{ ...base, transform: `rotate(${rot}deg) scale(${sc})`, opacity: Math.min(1, kk * 3) * out.opacity, filter: `blur(${(1 - kk) * 5 + exit * 10}px)` }}>
          {st.flash && ring > 0 && ring < 1 && <span style={{ position: "absolute", left: "50%", top: "50%", width: st.size * 2.2, height: st.size * 2.2, marginLeft: -st.size * 1.1, marginTop: -st.size * 1.1,
            borderRadius: "50%", border: `${10 * (1 - ring)}px solid rgba(255,255,255,${0.9 * (1 - ring)})`, transform: `scale(${0.3 + ring * 1.4})`, boxShadow: `0 0 60px rgba(255,255,255,${0.6 * (1 - ring)})` }} />}
          <span style={textPaint(st)}>{text}</span>
        </span>);
    }
    case "fly": {
      const kk = interpolate(t, [a - 0.05, a + 7 / fps], [0, 1], { ...clamp, easing: easeOut });
      return <span style={{ ...base, ...textPaint(st), transform: `translateX(${(1 - kk) * -520}px) skewX(${(1 - kk) * -28}deg) rotate(${rot}deg)`, opacity: Math.min(1, kk * 2) * out.opacity, filter: `blur(${(1 - kk) * 14 + exit * 10}px)` }}>{text}</span>;
    }
    case "drop":
      return (
        <span style={{ ...base, ...out, transform: `rotate(${rot}deg)` }}>
          <Letters text={text} render={(ch, i) => {
            const la = a + (i * 1.6) / fps;
            const kk = interpolate(t, [la, la + 8 / fps], [0, 1], clamp);
            const y = -110 * (1 - Easing.bounce(kk));
            return <span style={{ ...textPaint(st, ", 6px 6px 0 rgba(90,40,20,0.9)"), display: "inline-block", transform: `translateY(${y}px)`, opacity: kk > 0 ? 1 : 0 }}>{ch}</span>;
          }} />
        </span>);
    case "type": {
      const n = text.length, dur = Math.max(word.e - word.s, n * 1.2 / fps);
      const shown = Math.floor(interpolate(t, [a, a + dur], [0, n], clamp));
      const caret = t > a && t < word.e + 0.3 && Math.floor(frame / 8) % 2 === 0;
      return <span style={{ ...base, ...textPaint(st), ...out }}>{text.slice(0, shown)}<span style={{ opacity: caret ? 1 : 0 }}>|</span><span style={{ opacity: 0 }}>{text.slice(shown)}</span></span>;
    }
    case "scramble":
      return (
        <span style={{ ...base, ...out, transform: `rotate(${rot}deg)` }}>
          <Letters text={text} render={(ch, i) => {
            const settle = a + (i * 2.4 + 6) / fps;
            const vis = t >= a + (i * 1.2) / fps;
            const g = t < settle ? GLYPHS[Math.floor(hash(Math.floor(frame / 2), i) * GLYPHS.length)] : ch;
            const lit = interpolate(t, [settle, settle + 6 / fps], [1, 0], clamp);
            return <span style={{ ...textPaint(st), opacity: vis ? 1 : 0, color: t < settle ? "#7ee0ff" : st.color, textShadow: `0 0 ${12 + 30 * lit}px rgba(170,110,255,1), 0 4px 18px rgba(30,10,50,0.8)` }}>{g}</span>;
          }} />
        </span>);
    case "wipe":
    case "echo": {
      const dur = Math.max(12 / fps, Math.min(0.9, word.e - word.s + 0.15));
      const kk = interpolate(t, [a, a + dur], [0, 1], { ...clamp, easing: Easing.inOut(Easing.cubic) });
      const sparkle = interpolate(t, [a + dur - 0.1, a + dur + 0.5], [0, 1], clamp);
      const ghosts = st.anim === "echo" ? [3, 2, 1] : [];
      return (
        <span style={{ ...base, transform: `rotate(${rot}deg)`, ...out }}>
          {ghosts.map((g) => { const off = g * 22 * kk; return <span key={g} style={{ position: "absolute", left: 0, top: 0, ...textPaint(st), opacity: 0.22 * kk, transform: `translate(${off}px, ${-off * 0.6}px) scale(${1 + g * 0.04})`, clipPath: `inset(-20% ${100 - kk * 100}% -20% -10%)` }}>{text}</span>; })}
          <span style={{ ...textPaint(st), display: "inline-block", clipPath: `inset(-20% ${100 - kk * 108}% -30% -10%)`, paddingRight: "0.1em" }}>{text}</span>
          {sparkle > 0 && sparkle < 1 && <Star x="100%" y="20%" size={st.size * 0.5 * Math.sin(sparkle * Math.PI)} rot={sparkle * 90} />}
        </span>);
    }
    case "pulse": {
      const beat = t > word.s ? Math.pow(Math.max(0, Math.sin(((t - word.s) / 0.62) * Math.PI * 2)), 8) : 0;
      return <span style={{ ...base, ...textPaint(st, `, 0 0 ${40 + 60 * beat}px rgba(255,60,110,${0.5 + 0.5 * beat})`), transform: `rotate(${rot}deg) translateY(${(1 - k) * 30}px) scale(${1 + 0.14 * beat})`, opacity: k * out.opacity, filter: `blur(${(1 - k) * 10 + exit * 10}px)` }}>{text}</span>;
    }
    case "vanish": {
      const hide = interpolate(t, [word.e + 0.05, word.e + 0.55], [0, 1], { ...clamp, easing: Easing.in(Easing.quad) });
      return <span style={{ ...base, color: `rgba(255,255,255,${(1 - hide) * k})`, WebkitTextStroke: `${2 + 2 * hide}px rgba(255,194,226,${k * (0.4 + 0.6 * hide) * (1 - exit)})`,
        textShadow: `0 0 ${30 * (1 - hide)}px rgba(200,160,255,0.9)`, transform: `translateY(${(1 - k) * 30}px) scale(${1 + 0.12 * hide})`, letterSpacing: `${0.02 + 0.12 * hide}em`,
        opacity: out.opacity, filter: `blur(${(1 - k) * 10 + hide * 3 + exit * 10}px)` }}>{text}</span>;
    }
    case "stretch": {
      const kk = interpolate(t, [a, a + 12 / fps], [0, 1], clamp);
      const sy = kk < 1 ? Easing.out(Easing.elastic(1.4))(kk) : 1;
      return <span style={{ ...base, ...textPaint(st), transform: `rotate(${rot}deg) scaleY(${sy}) scaleX(${1.3 - 0.3 * kk})`, opacity: Math.min(1, kk * 3) * out.opacity, filter: `blur(${exit * 10}px)` }}>{text}</span>;
    }
    case "heat": {
      const wob = Math.sin(t * 14) * 3 * k;
      return (
        <span style={{ ...base, transform: `rotate(${rot}deg) translateY(${(1 - k) * 30}px) skewX(${wob}deg)`, opacity: k * out.opacity, filter: `blur(${(1 - k) * 10 + exit * 10}px)` }}>
          {[0, 1, 2].map((i) => { const p = ((t - a) * 0.9 + i / 3) % 1; return t > a && <span key={i} style={{ position: "absolute", left: `${25 + i * 25}%`, top: `${-10 - p * 90}%`, width: 46, height: 46, borderRadius: "50%",
            background: "radial-gradient(circle, rgba(255,255,255,0.55) 0%, rgba(255,255,255,0) 70%)", opacity: Math.sin(p * Math.PI) * 0.9, transform: `scale(${0.6 + p})`, filter: "blur(6px)" }} />; })}
          <span style={textPaint(st)}>{text}</span>
        </span>);
    }
    default:
      return <span style={{ ...base, ...textPaint(st), transform: `rotate(${rot}deg) translateY(${(1 - k) * 30}px)`, opacity: k * out.opacity, filter: `blur(${(1 - k) * 12 + exit * 10}px)` }}>{text}</span>;
  }
};

const Star: React.FC<{ x: string | number; y: string | number; size: number; rot?: number; color?: string }> = ({ x, y, size, rot = 0, color = "#fffbe8" }) => (
  <svg style={{ position: "absolute", left: x, top: y, width: size, height: size, marginLeft: -size / 2, marginTop: -size / 2, transform: `rotate(${rot}deg)`, overflow: "visible", filter: `drop-shadow(0 0 ${size * 0.25}px ${color})` }} viewBox="-10 -10 20 20">
    <path d="M0,-10 C1,-2 2,-1 10,0 C2,1 1,2 0,10 C-1,2 -2,1 -10,0 C-2,-1 -1,-2 0,-10 Z" fill={color} />
  </svg>
);

const CardView: React.FC<{ card: Card; layout: Layout; t: number; fps: number; frame: number }> = ({ card, layout, t, fps, frame }) => {
  if (t < card.start - 0.4 || t > card.out + 0.4) return null;
  const exit = interpolate(t, [card.out - 4 / fps, card.out + 6 / fps], [0, 1], { ...clamp, easing: Easing.in(Easing.quad) });
  let sx = 0, sy = 0;
  for (const wi of layout.shake ?? []) {
    const hit = card.words[wi].s - 0.08 + 6 / fps, d = t - hit;
    if (d > 0 && d < 0.22) { const amp = 14 * (1 - d / 0.22); sx += (hash(frame, wi) - 0.5) * 2 * amp; sy += (hash(wi, frame) - 0.5) * 2 * amp; }
  }
  return (
    <div style={{ position: "absolute", left: "5%", right: "5%", top: `${layout.top}%`, display: "flex", flexDirection: "column", alignItems: "center", gap: 6,
      transform: `translate(${sx}px, ${sy}px) rotate(${layout.rot ?? 0}deg) scale(${1 + exit * 0.08})`, textAlign: "center" }}>
      {layout.rows.map((row, ri) => (
        <div key={ri} style={{ display: "flex", flexWrap: "wrap", justifyContent: "center", alignItems: "baseline" }}>
          {row.words.map((wi) => <WordView key={wi} word={card.words[wi]} st={row.st} t={t} fps={fps} frame={frame} exit={exit} />)}
        </div>))}
    </div>
  );
};

// ------------------------------------------------------------------ cuts, dream dressing
const cutLook = (frame: number, shots: Shot[]) => {
  let scale = 1, blur = 0, flash = 0, black = 0, streak = 0, bloom = 0;
  for (const s of shots) {
    const d = frame - s.start;
    if (d < 0 || d > 20) continue;
    if (s.fx === "flash") flash = Math.max(flash, interpolate(d, [0, 6], [0.85, 0], clamp));
    if (s.fx === "zoom") { scale = interpolate(d, [0, 9], [1.35, 1], { ...clamp, easing: easeOut }); blur = interpolate(d, [0, 7], [10, 0], clamp); flash = Math.max(flash, interpolate(d, [0, 4], [0.5, 0], clamp)); }
    if (s.fx === "whip") { streak = interpolate(d, [0, 7], [1, 0], clamp); blur = Math.max(blur, interpolate(d, [0, 6], [8, 0], clamp)); }
    if (s.fx === "dark") black = interpolate(d, [0, 10], [1, 0], clamp);
    if (s.fx === "bloom") bloom = interpolate(d, [0, 10, 20], [0, 0.55, 0], clamp);
    if (s.fx === "fade") black = interpolate(d, [0, 12], [1, 0], clamp);
  }
  return { scale, blur, flash, black, streak, bloom };
};

const SPARKS = Array.from({ length: 60 }, (_, i) => ({ x: hash(i, 1), y: hash(i, 2), sz: 10 + hash(i, 3) * 26, sp: 0.01 + hash(i, 4) * 0.02, tw: 1 + hash(i, 5) * 2.5, ph: hash(i, 6) * 6.28,
  c: ["#fffbe8", "#ffd9ec", "#d9c2ff", "#c2f2ff"][Math.floor(hash(i, 7) * 4)] }));

const Dressing: React.FC<{ t: number }> = ({ t }) => (
  <>
    <AbsoluteFill style={{ mixBlendMode: "screen", opacity: 0.18,
      background: `radial-gradient(ellipse 60% 40% at ${20 + Math.sin(t * 0.4) * 15}% ${15 + Math.cos(t * 0.3) * 8}%, rgba(255,140,200,0.9), rgba(0,0,0,0) 70%), radial-gradient(ellipse 50% 35% at ${80 + Math.cos(t * 0.35) * 12}% ${85 + Math.sin(t * 0.5) * 6}%, rgba(150,120,255,0.8), rgba(0,0,0,0) 70%)` }} />
    {SPARKS.map((s, i) => {
      const y = ((s.y - t * s.sp) % 1 + 1) % 1, a = Math.max(0, Math.sin(t * s.tw + s.ph));
      return <Star key={i} x={`${(s.x + Math.sin(t * 0.3 + i) * 0.02) * 100}%`} y={`${y * 100}%`} size={s.sz * (0.4 + 0.6 * a)} rot={t * 40 + i * 20} color={s.c} />;
    }).filter((_, i) => i % 1 === 0)}
    <AbsoluteFill style={{ background: "radial-gradient(ellipse 90% 75% at 50% 50%, rgba(0,0,0,0) 50%, rgba(50,14,80,0.62) 100%)" }} />
  </>
);

export const DreamMc: React.FC<DreamMcProps> = ({ mc, lyrics }) => {
  useFonts();
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const t = frame / fps;
  if (!mc || !lyrics) return <AbsoluteFill style={{ background: "#000" }} />;
  const cut = cutLook(frame, lyrics.shots);
  const end = interpolate(frame, [durationInFrames - 40, durationInFrames - 1], [0, 1], clamp);
  return (
    <AbsoluteFill style={{ background: "#1a0f2e", overflow: "hidden" }}>
      <AbsoluteFill style={{ transform: `scale(${cut.scale})`, filter: cut.blur > 0.05 ? `blur(${cut.blur}px)` : undefined }}>
        <McShort {...mc} />
      </AbsoluteFill>
      <Dressing t={t} />
      {cut.streak > 0 && <AbsoluteFill style={{ opacity: cut.streak * 0.8, mixBlendMode: "screen",
        background: "repeating-linear-gradient(0deg, rgba(255,255,255,0) 0px, rgba(255,255,255,0) 18px, rgba(255,220,240,0.55) 20px, rgba(255,255,255,0) 26px)", filter: "blur(2px)" }} />}
      {cut.bloom > 0 && <AbsoluteFill style={{ mixBlendMode: "screen", opacity: cut.bloom, background: "radial-gradient(circle at 50% 45%, rgba(255,230,245,1), rgba(255,150,210,0.4) 45%, rgba(0,0,0,0) 75%)" }} />}
      {cut.flash > 0 && <AbsoluteFill style={{ background: "#fff4fb", opacity: cut.flash }} />}
      {lyrics.cards.map((c, i) => LAYOUTS[i] ? <CardView key={i} card={c} layout={LAYOUTS[i]} t={t} fps={fps} frame={frame} /> : null)}
      <AbsoluteFill style={{ background: "#000", opacity: Math.max(cut.black, end) }} />
    </AbsoluteFill>
  );
};
