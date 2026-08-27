"use client";

import React, { useEffect, useRef } from "react";
import { gsap } from "@/lib/gsap";

/**
 * CustomCursor
 *
 * A small circular ring that follows the mouse via GSAP (not React state,
 * so zero re-render jank). Expands and turns rust-orange when hovering
 * over any element with [data-cursor-hover].
 *
 * Hidden automatically on:
 * - Touch/coarse pointer devices (CSS: @media (pointer: coarse))
 * - prefers-reduced-motion
 *
 * Mount once in app/layout.tsx, outside any scrollable container.
 */
export const CustomCursor: React.FC = () => {
  const cursorRef = useRef<HTMLDivElement>(null);
  const dotRef    = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const cursor = cursorRef.current;
    const dot    = dotRef.current;
    if (!cursor || !dot) return;

    // Skip on reduced motion or touch devices
    if (
      window.matchMedia("(prefers-reduced-motion: reduce)").matches ||
      window.matchMedia("(pointer: coarse)").matches
    ) {
      cursor.style.display = "none";
      return;
    }

    // Hide native cursor on desktop
    document.documentElement.style.cursor = "none";

    let rafId: number;

    const onMouseMove = (e: MouseEvent) => {
      cancelAnimationFrame(rafId);
      rafId = requestAnimationFrame(() => {
        gsap.to(cursor, {
          x: e.clientX,
          y: e.clientY,
          duration: 0.18,
          ease: "power2.out",
          overwrite: "auto",
        });
        gsap.to(dot, {
          x: e.clientX,
          y: e.clientY,
          duration: 0.04,
          ease: "none",
          overwrite: "auto",
        });
      });
    };

    // Expand + orange tint on hover targets
    const onEnter = (e: MouseEvent) => {
      const target = e.target as HTMLElement;
      if (!target.closest("[data-cursor-hover]")) return;
      gsap.to(cursor, {
        scale: 2.2,
        backgroundColor: "rgba(217,79,30,0.15)",
        borderColor: "#D94F1E",
        duration: 0.2,
      });
    };

    const onLeave = (e: MouseEvent) => {
      const target = e.relatedTarget as HTMLElement | null;
      if (target?.closest("[data-cursor-hover]")) return;
      gsap.to(cursor, {
        scale: 1,
        backgroundColor: "transparent",
        borderColor: "rgba(242,239,233,0.35)",
        duration: 0.25,
      });
    };

    document.addEventListener("mousemove", onMouseMove, { passive: true });
    document.addEventListener("mouseover", onEnter,    { passive: true });
    document.addEventListener("mouseout",  onLeave,    { passive: true });

    return () => {
      cancelAnimationFrame(rafId);
      document.documentElement.style.cursor = "";
      document.removeEventListener("mousemove", onMouseMove);
      document.removeEventListener("mouseover", onEnter);
      document.removeEventListener("mouseout",  onLeave);
    };
  }, []);

  return (
    <>
      {/* ── Trailing ring (larger, lagged) ── */}
      <div
        ref={cursorRef}
        aria-hidden="true"
        className="custom-cursor-ring pointer-events-none fixed z-[99999] top-0 left-0 -translate-x-1/2 -translate-y-1/2
                   w-8 h-8 rounded-full border border-mc-text/35
                   hidden sm:block"
        style={{ willChange: "transform" }}
      />
      {/* ── Precise dot (instant) ── */}
      <div
        ref={dotRef}
        aria-hidden="true"
        className="custom-cursor-dot pointer-events-none fixed z-[99999] top-0 left-0 -translate-x-1/2 -translate-y-1/2
                   w-1.5 h-1.5 rounded-full bg-mc-accent
                   hidden sm:block"
        style={{ willChange: "transform" }}
      />
    </>
  );
};
