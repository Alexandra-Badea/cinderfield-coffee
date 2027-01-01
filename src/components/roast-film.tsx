"use client";

import Image from "next/image";
import Link from "next/link";
import { useEffect, useRef, useSyncExternalStore } from "react";
import { ArrowRight, PackageCheck } from "lucide-react";
import { buttonClass } from "./ui/button";
import { frames, frameUrl, scenes } from "@/lib/roast-film";
import { deliveryLine } from "@/lib/roast-week";

/*
 * "Roasted Friday": a film you scroll through. The frames are drawn on a canvas, picked by how far the
 * section has scrolled, with a slow push-in on each scene and steam drawn over the cooling tray and the cup.
 * Phones held upright get their own frames. With reduced motion (or before the script runs) the same
 * five scenes are a row of stills with their captions.
 */

const REDUCED = "(prefers-reduced-motion: reduce)";
function onMotionChange(cb: () => void) {
  const m = matchMedia(REDUCED);
  m.addEventListener("change", cb);
  return () => m.removeEventListener("change", cb);
}
const useFilm = () => useSyncExternalStore(onMotionChange, () => !matchMedia(REDUCED).matches, () => false);

/** The last part of the scroll holds the last frame while the closing line comes in */
const HOLD = 0.1;
const SPAN = (1 - HOLD) / scenes.length;
const smooth = (a: number, b: number, x: number) => {
  const t = Math.min(1, Math.max(0, (x - a) / (b - a)));
  return t * t * (3 - 2 * t);
};
const firstFrame = scenes.map((_, i) => frames.findIndex((f) => f.scene === i));

/** Each scene's first frame, then every fourth, then the rest: a fast scroll always has a frame nearby */
function loadOrder() {
  const order: number[] = [];
  const add = (i: number) => !order.includes(i) && order.push(i);
  firstFrame.forEach(add);
  frames.forEach((_, i) => i % 4 === 0 && add(i));
  frames.forEach((_, i) => add(i));
  return order;
}

function steamSprite() {
  const c = document.createElement("canvas");
  c.width = c.height = 96;
  const g = c.getContext("2d")!;
  const grad = g.createRadialGradient(48, 48, 0, 48, 48, 48);
  grad.addColorStop(0, "rgba(255,247,238,0.85)");
  grad.addColorStop(0.45, "rgba(255,247,238,0.35)");
  grad.addColorStop(1, "rgba(255,247,238,0)");
  g.fillStyle = grad;
  g.fillRect(0, 0, 96, 96);
  return c;
}

type Puff = { x: number; y: number; vx: number; vy: number; age: number; life: number; size: number; wobble: number };

const counterText = (i: number) => `${String(i + 1).padStart(2, "0")} / ${String(scenes.length).padStart(2, "0")}`;

export function RoastFilm() {
  const film = useFilm();
  return (
    <section id="story" className="scroll-mt-28 pt-20 md:pt-28" aria-labelledby="story-title">
      <div className="container-x reveal grid gap-6 md:grid-cols-[1fr_1fr] md:items-end">
        <div>
          <p className="eyebrow">Our roastery</p>
          <h2 id="story-title" className="mt-3 text-5xl md:text-7xl">
            Roasted Friday
          </h2>
        </div>
        <p className="text-lg text-roast md:pb-2">
          Cinderfield started with a 5kg roaster in a garage. We still roast by hand, one small batch at a time, and every week runs the same way. Scroll through a Friday.
        </p>
      </div>
      {film ? <Film /> : <Stills />}
      <p className="container-x mt-8 flex items-center gap-2 text-sm text-muted">
        <PackageCheck className="h-4 w-4 text-sage" aria-hidden="true" /> Home-compostable bags and recycled paper tape.
      </p>
    </section>
  );
}

function Stills() {
  return (
    <div className="container-x mt-10">
      <ol className="grid gap-x-6 gap-y-10 md:grid-cols-2 lg:grid-cols-3">
        {scenes.map((s) => (
          <li key={s.key}>
            <figure>
              <div className="relative aspect-video overflow-hidden rounded-[1.75rem] bg-espresso">
                <Image src={`/roast-day/land/${s.still}.webp`} alt={s.alt} fill sizes="(min-width: 1024px) 33vw, (min-width: 768px) 50vw, 100vw" className="object-cover" />
              </div>
              <figcaption className="mt-4">
                <span className="eyebrow block">{s.time}</span>
                <span className="mt-1 block font-display text-2xl font-semibold tracking-[-0.03em]">{s.title}</span>
                <span className="mt-1 block text-muted">{s.text}</span>
              </figcaption>
            </figure>
          </li>
        ))}
        <li className="roastery relative flex flex-col justify-between overflow-hidden rounded-[1.75rem] p-7">
          <p className="display text-3xl text-cream">{deliveryLine}</p>
          <Link href="/shop" className={buttonClass("primary", "md", "mt-6 self-start")}>
            Shop this week&apos;s roast <ArrowRight className="h-4 w-4" aria-hidden="true" />
          </Link>
        </li>
      </ol>
    </div>
  );
}

function Film() {
  const track = useRef<HTMLDivElement>(null);
  const canvas = useRef<HTMLCanvasElement>(null);
  const poster = useRef<HTMLDivElement>(null);
  const captions = useRef<(HTMLLIElement | null)[]>([]);
  const end = useRef<HTMLDivElement>(null);
  const counter = useRef<HTMLSpanElement>(null);
  const bar = useRef<HTMLSpanElement>(null);

  useEffect(() => {
    const trackEl = track.current;
    const cv = canvas.current;
    const ctx = cv?.getContext("2d");
    if (!trackEl || !cv || !ctx) return;

    const pickOrient = () => (innerHeight > innerWidth ? "port" : "land") as "land" | "port";
    let orient = pickOrient();
    let images: (HTMLImageElement | null)[] = frames.map(() => null);
    let generation = 0;
    let loading = false;
    let raf = 0;
    let last = performance.now();
    let shownScene = -1;
    let drewOnce = false;
    const puffs: Puff[] = [];
    const sprite = steamSprite();

    function load() {
      loading = true;
      const gen = ++generation;
      images = frames.map(() => null);
      const queue = loadOrder();
      let active = 0;
      const next = () => {
        while (active < 4 && queue.length) {
          const i = queue.shift()!;
          active++;
          const img = new window.Image();
          img.decoding = "async";
          img.onload = () => {
            active--;
            if (gen === generation) images[i] = img;
            next();
          };
          img.onerror = () => {
            active--;
            next();
          };
          img.src = frameUrl(orient, frames[i].name);
        }
      };
      next();
    }

    function fit() {
      const dpr = Math.min(2, devicePixelRatio || 1);
      const w = Math.round(cv!.clientWidth * dpr);
      const h = Math.round(cv!.clientHeight * dpr);
      if (cv!.width !== w || cv!.height !== h) {
        cv!.width = w;
        cv!.height = h;
      }
      const o = pickOrient();
      if (o !== orient) {
        orient = o;
        if (loading) load();
      }
    }

    /** The frame, or the closest one in the same scene that has arrived */
    function nearest(i: number) {
      if (images[i]) return images[i];
      const scene = frames[i].scene;
      for (let d = 1; d < frames.length; d++) {
        for (const j of [i - d, i + d]) if (j >= 0 && j < frames.length && frames[j].scene === scene && images[j]) return images[j];
      }
      return null;
    }

    function draw(i: number, alpha: number, scale: number, dx: number) {
      const img = nearest(i);
      if (!img) return null;
      const cw = cv!.width;
      const ch = cv!.height;
      const r = Math.max(cw / img.naturalWidth, ch / img.naturalHeight) * scale;
      const w = img.naturalWidth * r;
      const h = img.naturalHeight * r;
      const rect = { x: (cw - w) / 2 + dx * cw, y: (ch - h) / 2, w, h };
      ctx!.globalAlpha = alpha;
      ctx!.drawImage(img, rect.x, rect.y, rect.w, rect.h);
      return rect;
    }

    function progress() {
      const r = trackEl!.getBoundingClientRect();
      const total = r.height - innerHeight;
      return total > 0 ? Math.min(1, Math.max(0, -r.top / total)) : 0;
    }

    function steam(dt: number, si: number, into: number, rect: { x: number; y: number; w: number; h: number } | null) {
      const s = scenes[si].steam?.[orient];
      if (s && rect) {
        const rate = 16 * s.amount * into * (s.w > 0.5 ? 1.6 : 0.8);
        let n = rate * dt;
        while (n > 0 && puffs.length < 90) {
          if (Math.random() < n)
            puffs.push({
              x: s.x + (Math.random() - 0.5) * s.w,
              y: s.y + (Math.random() - 0.5) * 0.03,
              vx: (Math.random() - 0.5) * 0.01,
              vy: -(0.02 + Math.random() * 0.03),
              age: 0,
              life: 2.6 + Math.random() * 2.2,
              size: (s.w > 0.5 ? 0.07 : 0.05) * (0.7 + Math.random() * 0.6),
              wobble: Math.random() * 6.28,
            });
          n -= 1;
        }
      }
      if (!rect) return;
      ctx!.globalCompositeOperation = "screen";
      for (let k = puffs.length - 1; k >= 0; k--) {
        const p = puffs[k];
        p.age += dt;
        if (p.age > p.life) {
          puffs.splice(k, 1);
          continue;
        }
        p.x += (p.vx + Math.sin(p.age * 1.3 + p.wobble) * 0.004) * dt;
        p.y += p.vy * dt;
        const life = p.age / p.life;
        const size = p.size * rect.w * (1 + life * 1.6);
        ctx!.globalAlpha = 0.16 * Math.sin(Math.PI * life) * (s ? into : Math.max(0, 1 - life * 2));
        ctx!.drawImage(sprite, rect.x + p.x * rect.w - size / 2, rect.y + p.y * rect.h - size / 2, size, size);
      }
      ctx!.globalCompositeOperation = "source-over";
    }

    function tick(now: number) {
      raf = requestAnimationFrame(tick);
      const dt = Math.min(0.05, (now - last) / 1000);
      last = now;
      fit();
      const p = progress();
      const si = Math.min(scenes.length - 1, Math.floor(p / SPAN));
      const t = Math.min(1, (p - si * SPAN) / SPAN);
      const scene = scenes[si];
      const f = scene.frames > 1 ? t * (scene.frames - 1) : 0;
      const a = firstFrame[si] + Math.floor(f);
      const b = Math.min(firstFrame[si] + scene.frames - 1, a + 1);
      const mix = f - Math.floor(f);
      const push = 1.03 + 0.05 * t;
      const pan = (si % 2 ? 1 : -1) * 0.012 * (t - 0.5);
      // the scene before stays underneath while this one fades in
      const into = si > 0 ? smooth(0, 0.16, t) : 1;

      ctx!.globalAlpha = 1;
      ctx!.clearRect(0, 0, cv!.width, cv!.height);
      if (into < 1) draw(firstFrame[si] - 1, 1, 1.08, ((si - 1) % 2 ? 1 : -1) * 0.006);
      const rect = draw(a, into, push, pan);
      if (rect && mix > 0.001 && b !== a) draw(b, into * mix, push, pan);
      if (rect && !drewOnce) {
        drewOnce = true;
        if (poster.current) poster.current.style.opacity = "0";
      }
      steam(dt, si, into, rect);
      ctx!.globalAlpha = 1;

      captions.current.forEach((el, i) => {
        if (!el) return;
        const ti = (p - i * SPAN) / SPAN;
        const o = (i === 0 ? 1 : smooth(0.08, 0.2, ti)) * (1 - smooth(0.8, 0.95, ti));
        el.style.opacity = String(o);
        el.style.transform = `translateY(${(1 - o) * 14}px)`;
        el.style.visibility = o < 0.01 ? "hidden" : "visible";
      });
      if (end.current) {
        const o = smooth(1 - HOLD - SPAN * 0.08, 1 - HOLD * 0.5, p);
        end.current.style.opacity = String(o);
        end.current.style.visibility = o < 0.01 ? "hidden" : "visible";
      }
      if (si !== shownScene && counter.current) {
        shownScene = si;
        counter.current.textContent = counterText(si);
      }
      if (bar.current) bar.current.style.transform = `scaleX(${p})`;
    }

    // start fetching frames a screen and a half before the film, and only draw while it's on screen
    const near = new IntersectionObserver(([e]) => e.isIntersecting && !loading && load(), { rootMargin: "150% 0px" });
    const onScreen = new IntersectionObserver(
      ([e]) => {
        cancelAnimationFrame(raf);
        if (e.isIntersecting) {
          last = performance.now();
          raf = requestAnimationFrame(tick);
        }
      },
      { rootMargin: "10% 0px" },
    );
    near.observe(trackEl);
    onScreen.observe(trackEl);
    return () => {
      near.disconnect();
      onScreen.disconnect();
      cancelAnimationFrame(raf);
      generation++;
    };
  }, []);

  return (
    <div ref={track} className="relative mt-10" style={{ height: `${scenes.length * 95 + 70}svh` }}>
      <div className="sticky top-0 h-svh overflow-hidden bg-espresso">
        {/* the first frame, until the canvas has something to draw */}
        <div ref={poster} className="absolute inset-0 transition-opacity duration-500" aria-hidden="true">
          <Image src={`/roast-day/land/${scenes[0].still}.webp`} alt="" fill sizes="100vw" className="object-cover portrait:hidden" />
          <Image src={`/roast-day/port/${scenes[0].still}.webp`} alt="" fill sizes="100vw" className="object-cover landscape:hidden" />
        </div>
        <canvas ref={canvas} className="absolute inset-0 h-full w-full" aria-hidden="true" />
        <div className="pointer-events-none absolute inset-x-0 bottom-0 h-3/4 bg-gradient-to-t from-espresso/90 via-espresso/45 to-transparent" aria-hidden="true" />
        <div className="pointer-events-none absolute inset-x-0 top-0 h-40 bg-gradient-to-b from-espresso/60 to-transparent" aria-hidden="true" />

        <p className="absolute right-5 top-24 flex items-center gap-3 text-sm font-semibold tabular-nums text-cream/75 sm:right-8 sm:top-28">
          <span className="hidden sm:inline">Roasted Friday</span>
          <span ref={counter} aria-hidden="true">{counterText(0)}</span>
        </p>

        <div className="absolute inset-x-0 bottom-0 pb-[max(2.75rem,calc(env(safe-area-inset-bottom)+1.5rem))] sm:pb-16">
          <div className="container-x">
            <ol className="relative h-[15.5rem] sm:h-[17rem]">
              {scenes.map((s, i) => (
                <li
                  key={s.key}
                  ref={(el) => {
                    captions.current[i] = el;
                  }}
                  className={`absolute inset-x-0 bottom-0 max-w-xl will-change-transform ${s.captionRight ? "sm:left-auto sm:right-0 sm:text-right [&>p:last-child]:sm:ml-auto" : ""}`}
                  style={{ opacity: i === 0 ? 1 : 0, visibility: i === 0 ? "visible" : "hidden" }}
                >
                  <p className="eyebrow text-crema">{s.time}</p>
                  <h3 className="display mt-2 text-[2.6rem] leading-none text-cream sm:text-6xl">{s.title}</h3>
                  <p className="mt-4 max-w-md text-cream/80 sm:text-lg">{s.text}</p>
                </li>
              ))}
            </ol>
          </div>
        </div>

        <div ref={end} className="absolute inset-0 flex items-center justify-center bg-espresso/55 px-6 text-center backdrop-blur-[2px]" style={{ opacity: 0, visibility: "hidden" }}>
          <div className="max-w-2xl">
            <p className="display text-4xl text-cream sm:text-6xl">{deliveryLine}</p>
            <Link href="/shop" className={buttonClass("primary", "lg", "mt-8")}>
              Shop this week&apos;s roast <ArrowRight className="h-4 w-4" aria-hidden="true" />
            </Link>
          </div>
        </div>

        <span className="absolute inset-x-0 bottom-0 h-1 bg-cream/10" aria-hidden="true">
          <span ref={bar} className="block h-full origin-left bg-glow" style={{ transform: "scaleX(0)" }} />
        </span>
      </div>
    </div>
  );
}
