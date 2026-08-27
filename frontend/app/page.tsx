"use client";

import React, { useEffect, useRef, useState } from "react";
import { useGSAP } from "@gsap/react";
import { gsap, ScrollTrigger, prefersReducedMotion } from "@/lib/gsap";
import Link from "next/link";

if (typeof window !== "undefined") {
  gsap.registerPlugin(ScrollTrigger);
}
import {
  GitFork,
  Cpu,
  FileCode2,
  Database,
  Lock,
  ArrowRight,
  Server,
  ShieldCheck,
} from "lucide-react";
import { fetchHealth, fetchSampleConfigs } from "@/lib/api";
import { HealthStatus, SampleConfigMeta } from "@/lib/types";

/* ── Abstract SVG network topology backdrop ─────────────────────── */
const NetworkBackdrop: React.FC = () => (
  <svg
    aria-hidden="true"
    className="absolute inset-0 w-full h-full opacity-[0.07]"
    viewBox="0 0 800 400"
    preserveAspectRatio="xMidYMid slice"
    xmlns="http://www.w3.org/2000/svg"
  >
    {/* Nodes */}
    {[
      [100, 80], [280, 50], [460, 100], [640, 60], [720, 180],
      [560, 240], [380, 300], [200, 260], [60, 200], [340, 170],
      [500, 160], [160, 150],
    ].map(([cx, cy], i) => (
      <circle key={i} cx={cx} cy={cy} r={i % 3 === 0 ? 6 : 4} fill="#D94F1E" opacity={i % 4 === 0 ? 0.9 : 0.5} />
    ))}
    {/* Hash-chain / edge links */}
    {[
      [100,80, 280,50], [280,50, 460,100], [460,100, 640,60], [640,60, 720,180],
      [720,180, 560,240], [560,240, 380,300], [380,300, 200,260], [200,260, 60,200],
      [60,200, 100,80], [340,170, 280,50], [340,170, 460,100], [340,170, 200,260],
      [500,160, 460,100], [500,160, 640,60], [500,160, 560,240],
      [160,150, 100,80], [160,150, 200,260], [160,150, 340,170],
    ].map(([x1,y1,x2,y2], i) => (
      <line key={i} x1={x1} y1={y1} x2={x2} y2={y2} stroke="#2E6B45" strokeWidth={i % 5 === 0 ? 1.5 : 0.8} />
    ))}
    {/* SHA-256 "block" rectangles */}
    {[[50,310, 100,30], [200,330, 100,25], [350,320, 100,28], [500,335, 100,24], [660,315, 100,28]].map(([x,y,w,h], i) => (
      <rect key={i} x={x} y={y} width={w} height={h} rx={3} fill="none" stroke="#D94F1E" strokeWidth={0.7} opacity={0.6} />
    ))}
    {/* Faint hash text labels */}
    {["8f4e2b19", "a0b923820", "f75849b29", "c4ca4238a", "7f14a935"].map((txt, i) => (
      <text key={i} x={55 + i * 150} y={330 + (i % 2) * 12} fontSize={7} fill="#D94F1E" opacity={0.45} fontFamily="monospace">{txt}</text>
    ))}
  </svg>
);

export default function Home() {
  const [health, setHealth] = useState<HealthStatus | null>(null);
  const [samples, setSamples] = useState<SampleConfigMeta[]>([]);
  const [loading, setLoading] = useState(true);

  // ── DOM refs for animations ─────────────────────────────────
  const pageRef       = useRef<HTMLDivElement>(null);
  const heroRef       = useRef<HTMLDivElement>(null);
  const missionRef    = useRef<HTMLParagraphElement>(null);
  const descRef       = useRef<HTMLParagraphElement>(null);
  const ctaRef        = useRef<HTMLDivElement>(null);
  const statusGridRef = useRef<HTMLDivElement>(null);
  const benchGridRef  = useRef<HTMLDivElement>(null);

  useEffect(() => {
    async function loadData() {
      try {
        const [h, s] = await Promise.all([
          fetchHealth().catch(() => null),
          fetchSampleConfigs().catch(() => []),
        ]);
        setHealth(h);
        setSamples(s);
      } finally {
        setLoading(false);
      }
    }
    loadData();
  }, []);

  // ── GSAP animations ─────────────────────────────────────
  useGSAP(() => {
    const reduced = prefersReducedMotion();

    // ── Effect 3: Hero entrance (mission text + CTA fade-up) ───────
    if (!reduced) {
      // Hero panel: fade + scale in on first load (no ScrollTrigger needed)
      gsap.fromTo(
        heroRef.current,
        { opacity: 0, y: 24 },
        { opacity: 1, y: 0, duration: 0.8, ease: "power3.out", delay: 0.1 }
      );

      // Mission + desc + CTA: staggered reveal
      gsap.fromTo(
        [missionRef.current, descRef.current, ctaRef.current],
        { opacity: 0, y: 18 },
        {
          opacity: 1,
          y: 0,
          duration: 0.65,
          stagger: 0.12,
          ease: "power2.out",
          delay: 0.35,
        }
      );
    }

    // ── Effect 2a: Status cards stagger ───────────────────────
    const statusCards = statusGridRef.current?.querySelectorAll(":scope > div");
    if (statusCards?.length && !reduced) {
      gsap.fromTo(
        statusCards,
        { y: 30, opacity: 0 },
        {
          y: 0,
          opacity: 1,
          duration: 0.5,
          stagger: 0.08,
          ease: "power2.out",
          scrollTrigger: {
            trigger: statusGridRef.current,
            start: "top 85%",
            toggleActions: "play none none none",
          },
        }
      );
    }

    // ── Effect 2b: Benchmark cards stagger (re-runs after data loads) ──
    const benchCards = benchGridRef.current?.querySelectorAll(":scope > div");
    if (benchCards?.length && !reduced) {
      gsap.fromTo(
        benchCards,
        { y: 40, opacity: 0 },
        {
          y: 0,
          opacity: 1,
          duration: 0.5,
          stagger: 0.09,
          ease: "power2.out",
          scrollTrigger: {
            trigger: benchGridRef.current,
            start: "top 82%",
            toggleActions: "play none none none",
          },
        }
      );
    }

    // ── Effect 5: Grain parallax ────────────────────────────
    if (!reduced) {
      const grain = document.querySelector(".grain-overlay") as HTMLElement | null;
      if (grain) {
        gsap.to(grain, {
          yPercent: -10,
          ease: "none",
          scrollTrigger: {
            trigger: document.body,
            start: "top top",
            end: "bottom bottom",
            scrub: true,
          },
        });
      }
    }
  }, { scope: pageRef, dependencies: [loading] });

  return (
    <div ref={pageRef} className="flex-1 max-w-7xl mx-auto px-6 py-10 space-y-10">
      
      {/* ── HERO SECTION ────────────────────────────────────────── */}
      <div ref={heroRef} className="relative rounded-xl overflow-hidden border border-mc-border shadow-2xl bg-mc-panel min-h-[340px] flex items-center">
        {/* Moody network / hash-chain backdrop */}
        <NetworkBackdrop />

        {/* Faint vignette overlay */}
        <div className="absolute inset-0 bg-gradient-to-r from-mc-panel/95 via-mc-panel/70 to-transparent pointer-events-none" />

        {/* Hero content */}
        <div className="relative z-10 p-8 sm:p-12 max-w-2xl space-y-5">
          {/* SIH classification stamp */}
          <div className="flex items-center space-x-3">
            <span className="font-mono text-[10px] tracking-[0.2em] text-mc-accent uppercase border border-mc-accent/40 px-3 py-1 rounded-sm bg-mc-accent/5">
              SIH 2026 · SIH26155 · NTRO
            </span>
            <span className="font-mono text-[10px] text-mc-muted tracking-widest uppercase">
              Chakravyuha
            </span>
          </div>

          {/* Display wordmark */}
          <h1 className="font-display text-5xl sm:text-6xl tracking-[0.08em] text-mc-text leading-none uppercase">
            SENTINEL<span className="text-mc-accent">X</span>
          </h1>

          {/* Mission statement */}
          <p
            ref={missionRef}
            className="font-mono text-sm text-mc-muted tracking-[0.15em] uppercase"
          >
            "Teach Once.{" "}
            <span className="text-mc-accent">Audit Forever.</span>"
          </p>

          {/* Sub-description */}
          <p
            ref={descRef}
            className="text-mc-text/70 text-sm leading-relaxed max-w-lg font-body"
          >
            AI-driven multi-vendor network security compliance auditor. Translates 
            Cisco, Juniper, and proprietary CLI syntax into a vendor-neutral schema — 
            then enforces deterministic CIS/NIST controls with adversarial verification 
            and a tamper-evident SHA-256 ledger.
          </p>

          {/* CTAs */}
          <div ref={ctaRef} className="flex flex-wrap items-center gap-3 pt-1">
            <Link
              data-cursor-hover
              href="/workflow"
              className="inline-flex items-center space-x-2 px-6 py-3 bg-mc-accent hover:bg-mc-accent2 text-mc-text font-display tracking-[0.1em] text-sm uppercase rounded-sm shadow-lg shadow-mc-accent/20 transition-all duration-200 hover:-translate-y-0.5"
            >
              <GitFork className="w-4 h-4" />
              <span>Scan Now</span>
              <ArrowRight className="w-4 h-4" />
            </Link>
            <a
              data-cursor-hover
              href="http://localhost:8000/docs"
              target="_blank"
              rel="noreferrer"
              className="inline-flex items-center space-x-2 px-5 py-3 bg-mc-bg hover:bg-mc-surface text-mc-muted hover:text-mc-text border border-mc-border font-mono text-xs tracking-wider uppercase rounded-sm transition-all duration-200"
            >
              <Server className="w-3.5 h-3.5 text-mc-accent" />
              <span>API Docs</span>
            </a>
          </div>
        </div>

        {/* Right-side vertical rule accent */}
        <div className="absolute right-0 top-8 bottom-8 w-px bg-gradient-to-b from-transparent via-mc-accent/30 to-transparent" />
      </div>

      {/* ── SYSTEM STATUS BAR ───────────────────────────────── */}
      <div ref={statusGridRef} className="grid grid-cols-1 md:grid-cols-4 gap-3">
        {[
          {
            label: "System Status",
            value: health ? health.status.toUpperCase() : "CHECKING…",
            sub: "FastAPI Async Core v1.0.0",
            valueClass: "text-mc-pass-fg",
            dot: true,
          },
          {
            label: "Reasoning Engine",
            value: "NVIDIA Nemotron",
            sub: "nemotron-3-ultra-550b",
            valueClass: "text-mc-accent",
            Icon: Cpu,
          },
          {
            label: "Database Engine",
            value: "PostgreSQL / Async",
            sub: "SQLAlchemy 2.0 Async",
            valueClass: "text-mc-text",
            Icon: Database,
          },
          {
            label: "Execution Mode",
            value: "DEMO_MODE",
            sub: "Deterministic & Offline",
            valueClass: "text-mc-warn-fg",
            Icon: Lock,
          },
        ].map(({ label, value, sub, valueClass, dot, Icon }) => (
          <div key={label} className="p-4 rounded-sm bg-mc-panel border border-mc-border space-y-1.5 hover:border-mc-accent/30 transition-colors">
            <div className="text-[10px] font-mono tracking-[0.15em] text-mc-muted uppercase">{label}</div>
            <div className={`text-sm font-display tracking-[0.08em] ${valueClass} flex items-center space-x-2`}>
              {dot && <span className="w-2 h-2 rounded-full bg-mc-pass-fg animate-pulse" />}
              {Icon && <Icon className="w-4 h-4 opacity-60" />}
              <span>{value}</span>
            </div>
            <div className="text-[10px] font-mono text-mc-muted/60">{sub}</div>
          </div>
        ))}
      </div>

      {/* ── HAIRLINE DIVIDER ─────────────────────────────────────── */}
      <div className="flex items-center space-x-4">
        <hr className="hairline flex-1" />
        <span className="text-[10px] font-mono tracking-[0.2em] text-mc-muted uppercase">Benchmark Datasets</span>
        <hr className="hairline flex-1" />
      </div>

      {/* ── SYNTHETIC BENCHMARK CONFIGURATIONS ───────────────────── */}
      <div className="space-y-4">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="font-display text-xl tracking-[0.12em] text-mc-text uppercase flex items-center space-x-2">
              <FileCode2 className="w-5 h-5 text-mc-accent" />
              <span>Synthetic Benchmark Datasets</span>
            </h2>
            <p className="text-xs text-mc-muted font-mono mt-1 tracking-wide">
              32 verified configurations for deterministic audits & learning loop evaluation.
            </p>
          </div>
        </div>

        {loading ? (
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            {[1,2,3].map(i => (
              <div key={i} className="h-40 rounded-sm bg-mc-panel border border-mc-border animate-pulse" />
            ))}
          </div>
        ) : (
          <div ref={benchGridRef} className="grid grid-cols-1 md:grid-cols-3 gap-4">
            {samples.map((sample) => (
              <div
                key={sample.id}
                className="p-5 rounded-sm bg-mc-panel border border-mc-border hover:border-mc-accent/40 transition-all group cursor-pointer flex flex-col justify-between space-y-4"
              >
                <div className="space-y-3">
                  <div className="flex items-center justify-between">
                    <span className="text-[10px] font-mono tracking-[0.15em] px-2 py-0.5 rounded-sm bg-mc-bg border border-mc-border text-mc-accent uppercase">
                      {sample.vendor}
                    </span>
                    <span className="text-[9px] font-mono text-mc-muted/70 bg-mc-bg/80 px-2 py-0.5 rounded-sm border border-mc-border uppercase tracking-widest">
                      SYNTHETIC
                    </span>
                  </div>

                  <div>
                    <h3 className="text-sm font-semibold text-mc-text group-hover:text-mc-accent transition-colors font-body">
                      {sample.device_type}
                    </h3>
                    <p className="text-xs text-mc-muted mt-1 leading-relaxed font-body">
                      {sample.description}
                    </p>
                  </div>

                  <div className="space-y-1.5 pt-2 border-t border-mc-border">
                    <span className="text-[10px] font-mono text-mc-muted tracking-wider uppercase block">Eval Features:</span>
                    <div className="flex flex-wrap gap-1.5">
                      {sample.highlight_features.map((feat, idx) => (
                        <span
                          key={idx}
                          className="text-[9px] font-mono px-2 py-0.5 rounded-sm bg-mc-bg text-mc-muted border border-mc-border"
                        >
                          {feat}
                        </span>
                      ))}
                    </div>
                  </div>
                </div>

                <div className="pt-2 flex items-center justify-between text-xs font-mono text-mc-muted/60">
                  <span>{sample.filename}</span>
                  <Link
                    href="/workflow"
                    className="text-mc-accent hover:text-mc-accent2 font-semibold flex items-center space-x-1 transition-colors"
                  >
                    <span>Select &amp; Audit</span>
                    <ArrowRight className="w-3.5 h-3.5" />
                  </Link>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
