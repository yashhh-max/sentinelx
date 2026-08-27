"use client";

import React, { useRef } from "react";
import { useGSAP } from "@gsap/react";
import { gsap, ScrollTrigger, prefersReducedMotion } from "@/lib/gsap";

if (typeof window !== "undefined") {
  gsap.registerPlugin(ScrollTrigger);
}

type VerdictType = "PASS" | "FAIL" | "WARN" | "INFO" | string;

interface VerdictStampProps {
  verdict: VerdictType;
  size?: "sm" | "md" | "lg";
  className?: string;
}

/**
 * Circular rotated "stamp" badge for compliance verdicts.
 *
 * Scroll-driven entrance: stamp hits the page like a real rubber stamp —
 * overshoots scale (1.4 → 1) + snap rotation (-15 → natural tilt),
 * punchy ease "back.out(1.7)". No scrub. Feels physical, not scroll-tied.
 *
 * prefers-reduced-motion: skip straight to final state.
 */
export const VerdictStamp: React.FC<VerdictStampProps> = ({
  verdict,
  size = "md",
  className = "",
}) => {
  const stampRef = useRef<HTMLDivElement>(null);
  const upper = verdict.toUpperCase();

  const getVariantClass = () => {
    if (upper === "PASS" || upper === "COMPLIANT")                         return "verdict-stamp-pass";
    if (upper === "FAIL" || upper === "NON-COMPLIANT" || upper === "FAILED") return "verdict-stamp-fail";
    if (upper === "WARN" || upper === "WARNING" || upper === "PARTIAL")     return "verdict-stamp-warn";
    return "verdict-stamp-warn";
  };

  const sizeMap = {
    sm: { outer: "44px", fontSize: "0.5rem",  letterSpacing: "0.1em"  },
    md: { outer: "56px", fontSize: "0.58rem", letterSpacing: "0.12em" },
    lg: { outer: "68px", fontSize: "0.68rem", letterSpacing: "0.14em" },
  };
  const s = sizeMap[size] || sizeMap.md;

  // Natural resting rotation from CSS class (-6deg)
  const restingRotation = -6;

  const shortLabel = () => {
    if (upper === "NON-COMPLIANT") return "FAIL";
    if (upper === "COMPLIANT")     return "PASS";
    if (upper === "WARNING")       return "WARN";
    if (upper === "PARTIAL")       return "WARN";
    if (upper === "FAILED")        return "FAIL";
    return upper.length > 6 ? upper.slice(0, 6) : upper;
  };

  useGSAP(() => {
    const el = stampRef.current;
    if (!el) return;

    const reduced = prefersReducedMotion();

    if (reduced) {
      // Skip to final state immediately
      gsap.set(el, { opacity: 1, scale: 1, rotate: restingRotation });
      return;
    }

    // Start hidden above final position
    gsap.set(el, { opacity: 0, scale: 1.4, rotate: -15 });

    gsap.to(el, {
      opacity: 1,
      scale: 1,
      rotate: restingRotation,
      duration: 0.35,
      ease: "back.out(1.7)",
      scrollTrigger: {
        trigger: el,
        start: "top 92%",
        toggleActions: "play none none none",
        // No scrub — impact must feel instant, not scroll-tied
      },
    });
  }, { scope: stampRef });

  return (
    <div
      ref={stampRef}
      data-cursor-hover
      className={`verdict-stamp ${getVariantClass()} ${className}`}
      style={{
        width:         s.outer,
        height:        s.outer,
        fontSize:      s.fontSize,
        letterSpacing: s.letterSpacing,
        // CSS class provides rotate(-6deg); GSAP will animate TO this
        // We override the CSS animation with GSAP, so remove the CSS one
        animation: "none",
      }}
      title={`Verdict: ${verdict}`}
      aria-label={`Compliance verdict: ${verdict}`}
    >
      <span className="font-display text-center leading-tight px-1">
        {shortLabel()}
      </span>
    </div>
  );
};
