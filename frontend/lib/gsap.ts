/**
 * lib/gsap.ts
 *
 * Central GSAP initialisation for SentinelX.
 * Import gsap/ScrollTrigger exclusively from HERE so the plugin is never
 * registered more than once, even with Next.js module hot-reloading.
 *
 * Usage:
 *   import { gsap, ScrollTrigger } from "@/lib/gsap";
 */
import gsap from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";

// Guard: only register in the browser (not during SSR)
if (typeof window !== "undefined") {
  gsap.registerPlugin(ScrollTrigger);

  // Sensible defaults for the whole app
  gsap.defaults({
    ease: "power2.out",
    duration: 0.6,
  });

  // Smooth scrub lag for scroll-tied values
  ScrollTrigger.defaults({ markers: false });
}

export { gsap, ScrollTrigger };

// ── prefers-reduced-motion helper ────────────────────────────────────────
/**
 * Returns true when the user has requested reduced motion.
 * Safe to call on the server (returns false there).
 */
export function prefersReducedMotion(): boolean {
  if (typeof window === "undefined") return false;
  return window.matchMedia("(prefers-reduced-motion: reduce)").matches;
}
