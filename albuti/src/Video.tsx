import React, {useEffect, useState} from 'react';
import {AbsoluteFill, Audio, continueRender, delayRender, Easing, interpolate, OffthreadVideo, random, Sequence, staticFile, useCurrentFrame} from 'remotion';
import '@fontsource/montserrat/500.css';
import '@fontsource/montserrat/600.css';
import '@fontsource/montserrat/700.css';
import '@fontsource/montserrat/800.css';
import '@fontsource/montserrat/900.css';
import '@fontsource/amiri/400.css';
import '@fontsource/amiri/700.css';
import {at, AYAT, Ayat, BAB, CLIP_END, CLIP_START, FPS, SYEIKH, TOTAL} from './data';

const NAVY = '#0a1530';
const CREAM = '#fbf5e6';
const GOLD = '#e6c36a';
const GOLD_D = '#b8913c';
const DIM = '#9fb0cc';
const CARD = 'rgba(12, 24, 52, 0.82)';
const SANS = "'Montserrat', sans-serif";
const ARAB = "'Amiri', serif";

const eo = Easing.bezier(0.16, 1, 0.3, 1);
const eio = Easing.bezier(0.65, 0, 0.35, 1);
const bo = Easing.bezier(0.34, 1.56, 0.64, 1);
const ci = (fr: number, a: number, b: number, x = 0, y = 1, e?: (t: number) => number) =>
  interpolate(fr, [a, b], [x, y], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: e});
const useP = () => {
  const fr = useCurrentFrame();
  return (t: number, d = 0.5, e: (x: number) => number = eo) => ci(fr, at(t), at(t) + d * FPS, 0, 1, e);
};
const center: React.CSSProperties = {display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center'};

// ------------------------------------------------------------------ latar
const STAR = (() => {
  const pts: string[] = [];
  for (let i = 0; i < 16; i++) {
    const r = i % 2 === 0 ? 50 : 26;
    const a = (i / 16) * Math.PI * 2 - Math.PI / 8;
    pts.push(`${(70 + r * Math.cos(a)).toFixed(1)},${(70 + r * Math.sin(a)).toFixed(1)}`);
  }
  const svg = `<svg xmlns='http://www.w3.org/2000/svg' width='140' height='140'><g fill='none' stroke='%23e6c36a' stroke-width='1.6'><polygon points='${pts.join(' ')}'/><circle cx='70' cy='70' r='14'/><path d='M0 70H20M120 70H140M70 0V20M70 120V140'/></g></svg>`;
  return `url("data:image/svg+xml;utf8,${svg}")`;
})();
const Latar: React.FC = () => {
  const fr = useCurrentFrame();
  const t = fr / FPS;
  return (
    <AbsoluteFill style={{background: `radial-gradient(ellipse at 50% 22%, #1c2f5e 0%, ${NAVY} 55%, #050a18 100%)`}}>
      <AbsoluteFill style={{backgroundImage: STAR, backgroundSize: '140px 140px', backgroundPosition: `${t * 3}px ${t * 5}px`, opacity: 0.09}} />
      {/* sinar lembut dari atas */}
      <AbsoluteFill style={{background: `conic-gradient(from 180deg at 50% -8%, rgba(0,0,0,0) 165deg, rgba(230,195,106,0.07) ${174 + Math.sin(t * 0.2) * 3}deg, rgba(0,0,0,0) 182deg, rgba(230,195,106,0.05) ${189 + Math.sin(t * 0.17) * 3}deg, rgba(0,0,0,0) 197deg)`}} />
      {Array.from({length: 40}).map((_, i) => {
        const x = random(`x${i}`) * 1080;
        const y = (random(`y${i}`) * 1920 - t * (6 + random(`v${i}`) * 14) + 1920 * 4) % 1920;
        const o = 0.15 + 0.35 * Math.abs(Math.sin(t * (0.5 + random(`s${i}`)) + i));
        return <div key={i} style={{position: 'absolute', left: x, top: y, width: 4, height: 4, borderRadius: 2, background: '#ffe6a6', opacity: o}} />;
      })}
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 50%, rgba(0,0,0,0) 50%, rgba(0,0,0,0.55) 100%)'}} />
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ kepala
const Kepala: React.FC = () => {
  const fr = useCurrentFrame();
  const vis = ci(fr, 4, 20) * ci(fr, at(CLIP_END + 0.3), at(CLIP_END + 0.9), 1, 0);
  const cur = BAB.filter((b) => fr >= at(b.t)).length - 1;
  const prog = ci(fr, at(CLIP_START), at(CLIP_END));
  return (
    <div style={{position: 'absolute', left: 60, right: 60, top: 70, opacity: vis}}>
      <div style={{display: 'flex', alignItems: 'center', justifyContent: 'space-between'}}>
        <div style={{fontFamily: SANS, fontWeight: 800, fontSize: 26, color: NAVY, background: GOLD, borderRadius: 30, padding: '8px 20px', letterSpacing: 3}}>TAZKIRAH</div>
        <div style={{fontFamily: SANS, fontWeight: 700, fontSize: 24, color: DIM, letterSpacing: 2}}>{cur >= 0 ? `BAB ${cur + 1} / ${BAB.length}` : ''}</div>
      </div>
      <div style={{display: 'flex', gap: 8, marginTop: 18}}>
        {BAB.map((b, i) => {
          const a0 = at(b.t);
          const a1 = i + 1 < BAB.length ? at(BAB[i + 1].t) : at(CLIP_END);
          const f = ci(fr, a0, a1);
          return (
            <div key={b.no} style={{flex: a1 - a0, height: 7, borderRadius: 4, background: 'rgba(159,176,204,0.2)', overflow: 'hidden'}}>
              <div style={{width: `${f * 100}%`, height: '100%', background: GOLD}} />
            </div>
          );
        })}
      </div>
      <div style={{display: 'none'}}>{prog}</div>
    </div>
  );
};

// ------------------------------------------------------------------ Syeikh (bulat)
const Syeikh: React.FC = () => {
  const fr = useCurrentFrame();
  const a = at(CLIP_START);
  const b = at(CLIP_END);
  const pin = ci(fr, a, a + 22, 0, 1, bo);
  const pout = ci(fr, b, b + 20, 1, 0, eio);
  const ring = (fr % 75) / 75;
  const d = 380;
  return (
    <div style={{position: 'absolute', left: 540 - d / 2, top: 205, width: d, height: d, transform: `scale(${pin * pout})`, opacity: Math.min(1, pin * 2) * pout}}>
      <div style={{position: 'absolute', inset: -18 - ring * 34, borderRadius: '50%', border: `3px solid ${GOLD}`, opacity: 0.45 * (1 - ring)}} />
      <div style={{position: 'absolute', inset: -11, borderRadius: '50%', background: `conic-gradient(${GOLD}, ${GOLD_D}, #fff1c2, ${GOLD_D}, ${GOLD})`, boxShadow: '0 20px 60px rgba(0,0,0,0.6)'}} />
      <div style={{position: 'absolute', inset: 0, borderRadius: '50%', overflow: 'hidden', background: '#000'}}>
        <Sequence from={a} durationInFrames={b - a}>
          <OffthreadVideo src={staticFile('video/syeikh.mp4')} muted style={{width: '100%', height: '100%', objectFit: 'cover', transform: 'scale(1.04)'}} />
        </Sequence>
      </div>
      <div
        style={{
          position: 'absolute',
          left: '50%',
          top: d - 18,
          transform: 'translateX(-50%)',
          background: GOLD,
          color: NAVY,
          fontFamily: SANS,
          borderRadius: 18,
          padding: '8px 24px 10px',
          textAlign: 'center',
          whiteSpace: 'nowrap',
          boxShadow: '0 10px 28px rgba(0,0,0,0.5)',
        }}
      >
        <div style={{fontWeight: 900, fontSize: 27, lineHeight: 1.15}}>{SYEIKH}</div>
      </div>
    </div>
  );
};

// ------------------------------------------------------------------ ikon kecil
const Ikon: React.FC<{n: string; s?: number}> = ({n, s = 54}) => {
  const c = GOLD;
  const p: Record<string, React.ReactNode> = {
    hati: <path d="M32 54 C14 40 6 31 6 20 A13 13 0 0 1 32 15 A13 13 0 0 1 58 20 C58 31 50 40 32 54 Z" fill={c} />,
    cahaya: (
      <g fill={c}>
        <circle cx={32} cy={32} r={12} />
        {Array.from({length: 8}).map((_, i) => (
          <rect key={i} x={30} y={2} width={4} height={12} rx={2} transform={`rotate(${i * 45} 32 32)`} />
        ))}
      </g>
    ),
    orang: (
      <g fill={c}>
        <circle cx={20} cy={20} r={8} />
        <path d="M6 52 Q20 28 34 52 Z" />
        <circle cx={44} cy={20} r={8} opacity={0.6} />
        <path d="M30 52 Q44 28 58 52 Z" opacity={0.6} />
      </g>
    ),
    petik: <path d="M8 40 Q8 16 28 12 L28 20 Q18 22 18 32 L28 32 L28 52 L8 52 Z M36 40 Q36 16 56 12 L56 20 Q46 22 46 32 L56 32 L56 52 L36 52 Z" fill={c} />,
    mimbar: (
      <g fill={c}>
        <path d="M12 30 L52 30 L46 56 L18 56 Z" />
        <rect x={26} y={8} width={12} height={18} rx={6} />
      </g>
    ),
    tabir: (
      <g fill="none" stroke={c} strokeWidth={5} strokeLinecap="round">
        <path d="M8 10 H56" />
        <path d="M12 10 Q16 34 10 56 M24 10 Q28 34 22 56 M40 10 Q36 34 42 56 M52 10 Q48 34 54 56" />
      </g>
    ),
    doa: (
      <g fill={c}>
        <path d="M14 56 L14 30 Q14 18 22 14 L26 40 Z" />
        <path d="M50 56 L50 30 Q50 18 42 14 L38 40 Z" />
      </g>
    ),
  };
  return (
    <svg width={s} height={s} viewBox="0 0 64 64">
      {p[n]}
    </svg>
  );
};

// ------------------------------------------------------------------ tajuk bab
const TajukBab: React.FC = () => {
  const fr = useCurrentFrame();
  const P = useP();
  const cur = BAB.filter((b) => fr >= at(b.t)).length - 1;
  if (cur < 0) return null;
  const b = BAB[cur];
  const p = P(b.t, 0.6, bo);
  const out = ci(fr, at(CLIP_END) - 6, at(CLIP_END) + 6, 1, 0);
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: 700, ...center, opacity: out}}>
      <div style={{display: 'flex', alignItems: 'center', gap: 18, opacity: Math.min(1, p * 2), transform: `translateY(${(1 - Math.min(1, p)) * 30}px)`}}>
        <Ikon n={b.ikon} s={50} />
        <div style={{fontFamily: SANS, fontWeight: 800, fontSize: 40, color: GOLD, letterSpacing: 1}}>{b.tajuk}</div>
      </div>
      <div style={{width: 200 * p, height: 3, background: `linear-gradient(90deg, transparent, ${GOLD}, transparent)`, marginTop: 14}} />
    </div>
  );
};

// ------------------------------------------------------------------ terjemahan
const Teks: React.FC<{s: string; size: number; color?: string}> = ({s, size, color = CREAM}) => {
  const parts = s.split('*');
  return (
    <span style={{fontFamily: SANS, fontWeight: 700, fontSize: size, lineHeight: 1.32, color}}>
      {parts.map((x, i) =>
        i % 2 ? (
          <span key={i} style={{color: GOLD, fontWeight: 800, textShadow: '0 0 24px rgba(230,195,106,0.35)'}}>
            {x}
          </span>
        ) : (
          <span key={i}>{x}</span>
        )
      )}
    </span>
  );
};
const LABEL: Record<string, string> = {quote: 'SYEIKH AHMAD AR-RIFA‘I BERKATA', allah: 'ALLAH ﷻ BERTANYA', hamba: 'HAMBA ITU MENJAWAB', doa: 'DOA'};
const Kad: React.FC<{a: Ayat; i: number}> = ({a, i}) => {
  const fr = useCurrentFrame();
  const t0 = at(a.t);
  const t1 = i + 1 < AYAT.length ? at(AYAT[i + 1].t) : at(CLIP_END) - 6;
  if (fr < t0 - 2 || fr > t1 + 8) return null;
  const pin = ci(fr, t0, t0 + 14, 0, 1, eo);
  const pout = ci(fr, t1 - 2, t1 + 8, 0, 1, eio);
  const len = a.ms.replace(/\*/g, '').length;
  const size = len <= 45 ? 72 : len <= 80 ? 62 : len <= 115 ? 54 : 48;
  const k = a.kind;
  let label = k ? LABEL[k] : '';
  if (k === 'allah' && a.t >= 229) label = 'LALU ALLAH ﷻ BERFIRMAN';
  const border = k === 'allah' ? GOLD : k === 'hamba' ? 'rgba(159,176,204,0.6)' : k === 'quote' || k === 'doa' ? GOLD_D : 'rgba(230,195,106,0.35)';
  const bg = k === 'allah' ? 'linear-gradient(160deg, rgba(60,48,16,0.9), rgba(20,26,50,0.92))' : CARD;
  return (
    <div style={{position: 'absolute', left: 50, right: 50, top: 800, height: 600, ...center, opacity: pin * (1 - pout), transform: `translateY(${(1 - pin) * 40 - pout * 30}px) scale(${0.97 + 0.03 * pin})`}}>
      <div style={{width: k === 'hamba' ? 760 : 980, alignSelf: k === 'hamba' ? 'flex-end' : 'center', background: bg, border: `3px solid ${border}`, borderRadius: 36, padding: '40px 50px', boxShadow: '0 30px 80px rgba(0,0,0,0.45)', position: 'relative', textAlign: 'center'}}>
        {label && (
          <div style={{position: 'absolute', top: -24, left: '50%', transform: 'translateX(-50%)', background: k === 'hamba' ? DIM : GOLD, color: NAVY, fontFamily: SANS, fontWeight: 800, fontSize: 24, letterSpacing: 2, borderRadius: 24, padding: '8px 20px', whiteSpace: 'nowrap'}}>
            {label}
          </div>
        )}
        {k === 'quote' && <div style={{position: 'absolute', left: 24, top: -10, fontFamily: ARAB, fontSize: 150, color: GOLD, opacity: 0.35, lineHeight: 1}}>“</div>}
        <Teks s={a.ms} size={size} />
      </div>
    </div>
  );
};

// ------------------------------------------------------------------ aksen bawah
const Chip: React.FC<{p: number; children: React.ReactNode; tone?: 'gold' | 'dim'}> = ({p, children, tone = 'gold'}) => (
  <div style={{fontFamily: SANS, fontWeight: 800, fontSize: 34, color: tone === 'gold' ? NAVY : CREAM, background: tone === 'gold' ? GOLD : 'rgba(159,176,204,0.25)', border: tone === 'dim' ? '2px solid rgba(159,176,204,0.5)' : 'none', borderRadius: 40, padding: '12px 28px', opacity: Math.min(1, p * 2), transform: `scale(${0.7 + 0.3 * Math.min(1, p)})`, whiteSpace: 'nowrap'}}>
    {children}
  </div>
);
const Aksen: React.FC = () => {
  const fr = useCurrentFrame();
  const P = useP();
  const win = (a: number, b: number) => ci(fr, at(a), at(a) + 12) * ci(fr, at(b) - 10, at(b), 1, 0);
  const row: React.CSSProperties = {position: 'absolute', left: 0, right: 0, top: 1450, display: 'flex', justifyContent: 'center', gap: 22, flexWrap: 'wrap', padding: '0 40px'};
  return (
    <>
      <div style={{...row, opacity: win(13, 30)}}>
        <Chip p={P(13.0)}>Berdiri di hadapan-Nya</Chip>
        <Chip p={P(25.0)}>Sujud kepada-Nya</Chip>
      </div>
      <div style={{...row, opacity: win(41.5, 61.5)}}>
        <Chip p={P(41.5)}>Cinta Allah</Chip>
        <Chip p={P(46.5)} tone="dim">menghalau kegelapan</Chip>
      </div>
      <div style={{...row, opacity: win(67.5, 81.5)}}>
        <Chip p={P(67.5)} tone="dim">Hari ini</Chip>
        <Chip p={P(73.0)}>Esok — mungkin lebih baik</Chip>
      </div>
      <div style={{...row, opacity: win(97.5, 109.5)}}>
        {['Firaun', 'Namrud', 'Haman'].map((n, i) => (
          <Chip key={n} p={P(99 + i * 0.5)} tone="dim">
            {n}
          </Chip>
        ))}
      </div>
      <div style={{...row, opacity: win(113.5, 121)}}>
        <Chip p={P(113.5)}>Rendah diri</Chip>
        <Chip p={P(115.5)} tone="dim">Kedudukan = kurniaan Allah</Chip>
      </div>
      <div style={{...row, opacity: win(136, 172)}}>
        <Chip p={P(136)} tone="dim">Jangan rasa lebih mulia</Chip>
        <Chip p={P(163.5)}>Mereka mungkin lebih tinggi di sisi Allah</Chip>
      </div>
      <div style={{...row, opacity: win(190, 238)}}>
        <Chip p={P(190)}>Hadis sahih · riwayat al-Bukhari & Muslim</Chip>
      </div>
      <div style={{...row, opacity: win(238, 258.5)}}>
        <Chip p={P(238)}>Akhlak Allah</Chip>
        <Chip p={P(243)} tone="dim">Kasih sayang</Chip>
        <Chip p={P(248.5)} tone="dim">Menarik kepada Allah</Chip>
      </div>
      <div style={{...row, opacity: win(269.5, CLIP_END)}}>
        <Chip p={P(269.5)} tone="dim">Jauhi kesombongan</Chip>
        <Chip p={P(275)} tone="dim">Kawal nafsu & ego</Chip>
      </div>
    </>
  );
};

// ------------------------------------------------------------------ tajuk awal & penutup
const Pembuka: React.FC = () => {
  const fr = useCurrentFrame();
  const a = at(CLIP_START);
  if (fr > a) return null;
  const o = ci(fr, 0, 10) * ci(fr, a - 12, a, 1, 0);
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: 820, ...center, opacity: o}}>
      <div style={{fontFamily: SANS, fontWeight: 700, fontSize: 32, color: DIM, letterSpacing: 6}}>TAZKIRAH RINGKAS</div>
      <div style={{fontFamily: SANS, fontWeight: 900, fontSize: 92, color: CREAM, textAlign: 'center', lineHeight: 1.05, marginTop: 16}}>
        Allah
        <br />
        <span style={{color: GOLD}}>Mencintai Kita</span>
      </div>
      <div style={{fontFamily: SANS, fontWeight: 600, fontSize: 32, color: DIM, marginTop: 24}}>Terjemahan Bahasa Melayu</div>
    </div>
  );
};
const Penutup: React.FC = () => {
  const fr = useCurrentFrame();
  const a = at(CLIP_END + 0.3);
  if (fr < a) return null;
  const o = ci(fr, a, a + 18) * ci(fr, TOTAL - 18, TOTAL - 2, 1, 0);
  return (
    <AbsoluteFill style={{...center, opacity: o, padding: 60, paddingTop: 640}}>
      <div style={{fontFamily: ARAB, fontSize: 92, color: GOLD, whiteSpace: 'nowrap'}}>أَسْتَغْفِرُ اللَّهَ الْعَظِيمَ</div>
      <div style={{fontFamily: SANS, fontWeight: 700, fontSize: 40, color: CREAM, marginTop: 10, textAlign: 'center'}}>Aku memohon ampun kepada Allah Yang Maha Agung</div>
      <div style={{width: 300, height: 3, background: GOLD, margin: '50px 0 40px'}} />
      <div style={{fontFamily: SANS, fontWeight: 600, fontSize: 30, color: DIM}}>Tazkirah oleh</div>
      <div style={{fontFamily: SANS, fontWeight: 900, fontSize: 46, color: CREAM, textAlign: 'center', marginTop: 8}}>{SYEIKH}</div>
      <div style={{fontFamily: SANS, fontWeight: 600, fontSize: 28, color: DIM, marginTop: 30}}>Terjemahan Bahasa Melayu</div>
    </AbsoluteFill>
  );
};

const useFonts = () => {
  const [h] = useState(() => delayRender('fonts'));
  useEffect(() => {
    Promise.all([...[500, 600, 700, 800, 900].map((w) => document.fonts.load(`${w} 40px 'Montserrat'`)), document.fonts.load("400 60px 'Amiri'", 'الله')])
      .then(() => document.fonts.ready)
      .then(() => continueRender(h));
  }, [h]);
};

export const VideoTipografi: React.FC = () => {
  useFonts();
  const fr = useCurrentFrame();
  const fade = ci(fr, TOTAL - 8, TOTAL - 1, 1, 0);
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <AbsoluteFill style={{opacity: fade}}>
        <Latar />
        <Syeikh />
        <Kepala />
        <TajukBab />
        {AYAT.map((a, i) => (
          <Kad key={i} a={a} i={i} />
        ))}
        <Aksen />
        <Pembuka />
        <Penutup />
      </AbsoluteFill>
      <Sequence from={at(CLIP_START)} durationInFrames={at(CLIP_END) - at(CLIP_START)}>
        <Audio src={staticFile('audio/suara.wav')} />
      </Sequence>
    </AbsoluteFill>
  );
};
