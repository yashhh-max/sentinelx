"use client";

import React, { useRef } from "react";
import { useGSAP } from "@gsap/react";
import { gsap, ScrollTrigger, prefersReducedMotion } from "@/lib/gsap";

// Register useGSAP hook (idempotent, safe to call multiple times)
if (typeof window !== "undefined") {
  gsap.registerPlugin(ScrollTrigger);
}

interface SectionNumeralProps {
  numeral: string;        // "01", "02", …
  label: string;          // "VISUAL GRAPH", "FINDINGS", …
  sublabel?: string;      // optional short description
  className?: string;
}

/**
 * Large translucent numeral + label + hairline rule.
 * Scroll-driven entrance: numeral scales 0.8→1 + fades, label/sublabel
 * stagger slightly after. All animations respect prefers-reduced-motion.
 */
export const SectionNumeral: React.FC<SectionNumeralProps> = ({
  numeral,
  label,
  sublabel,
  className = "",
}) => {
  const rootRef    = useRef<HTMLDivElement>(null);
  const numRef     = useRef<HTMLSpanElement>(null);
  const labelRef   = useRef<HTMLHeadingElement>(null);
  const subRef     = useRef<HTMLParagraphElement>(null);
  const hairlineRef = useRef<HTMLHRElement>(null);

  useGSAP(() => {
    const root = rootRef.current;
    if (!root) return;

    const reduced = prefersReducedMotion();

    if (reduced) {
      // Immediately show final state — no animation
      gsap.set([numRef.current, labelRef.current, subRef.current, hairlineRef.current], {
        opacity: 1, scale: 1, y: 0,
      });
      return;
    }

    // ── Numeral: scale + fade in ─────────────────────────────────────
    gsap.fromTo(
      numRef.current,
      { scale: 0.78, opacity: 0 },
      {
        scale: 1,
        opacity: 1,
        duration: 0.75,
        ease: "power3.out",
        scrollTrigger: {
          trigger: root,
          start: "top 82%",
          toggleActions: "play none none none",
        },
      }
    );

    // ── Label: slide up + fade ───────────────────────────────────────
    gsap.fromTo(
      labelRef.current,
      { y: 14, opacity: 0 },
      {
        y: 0,
        opacity: 1,
        duration: 0.6,
        ease: "power2.out",
        delay: 0.1,
        scrollTrigger: {
          trigger: root,
          start: "top 82%",
          toggleActions: "play none none none",
        },
      }
    );

    // ── Sublabel + hairline: stagger in ─────────────────────────────
    const extras = [subRef.current, hairlineRef.current].filter(Boolean);
    if (extras.length) {
      gsap.fromTo(
        extras,
        { y: 8, opacity: 0 },
        {
          y: 0,
          opacity: 1,
          duration: 0.5,
          stagger: 0.07,
          ease: "power2.out",
          delay: 0.2,
          scrollTrigger: {
            trigger: root,
            start: "top 82%",
            toggleActions: "play none none none",
          },
        }
      );
    }
  }, { scope: rootRef });

  return (
    <div ref={rootRef} className={`relative flex items-start space-x-4 mb-6 select-none ${className}`}>
      {/* ── Translucent backing numeral ─────────── */}
      <span
        ref={numRef}
        aria-hidden="true"
        className="section-numeral leading-none mt-0.5 flex-shrink-0"
        style={{ fontSize: "4.5rem" }}
      >
        {numeral}
      </span>

      {/* ── Label + hairline ────────────────────── */}
      <div className="flex-1 pt-3">
        <h2
          ref={labelRef}
          className="font-display text-2xl tracking-[0.15em] text-mc-text uppercase leading-none"
        >
          {label}
        </h2>
        {sublabel && (
          <p
            ref={subRef}
            className="text-xs text-mc-muted font-body mt-1 tracking-wide"
          >
            {sublabel}
          </p>
        )}
        <hr ref={hairlineRef} className="hairline mt-3" />
      </div>
    </div>
  );
};
