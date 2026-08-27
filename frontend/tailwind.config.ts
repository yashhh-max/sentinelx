import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}",
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  darkMode: "class",
  theme: {
    extend: {
      colors: {
        // ── Mission-Control Design System ──────────────────────────
        // Base backgrounds
        "mc-bg":      "#0F1210",   // near-black charcoal
        "mc-panel":   "#1B2A22",   // deep forest green
        "mc-border":  "#2A3D30",   // muted green hairline
        "mc-surface": "#16211A",   // mid-tone panel surface

        // Accent
        "mc-accent":  "#D94F1E",   // rust / safety-orange
        "mc-accent2": "#E8622E",   // lighter rust for hover

        // Text
        "mc-text":    "#F2EFE9",   // off-white primary
        "mc-muted":   "#8A9E92",   // muted forest-green grey

        // Semantic
        "mc-pass":    "#2E6B45",   // forest green (PASS)
        "mc-pass-fg": "#6FCF97",   // PASS text
        "mc-fail":    "#D94F1E",   // rust orange (FAIL)
        "mc-warn":    "#C07C2A",   // amber (WARN)
        "mc-warn-fg": "#F2994A",   // WARN text

        // ── Legacy soc.* aliases → remapped to mc-* ───────────────
        // These keep every existing className working without grep-replace
        soc: {
          bg:     "#0F1210",
          panel:  "#1B2A22",
          border: "#2A3D30",
          accent: "#D94F1E",
        },

        // Other legacy tokens
        background: "#0F1210",
        foreground:  "#F2EFE9",
        card:        "#1B2A22",
        cardBorder:  "#2A3D30",
        primary: {
          50:  "#fff3ed",
          500: "#D94F1E",
          600: "#bf4118",
          700: "#9f3614",
        },
        accent: {
          blue:   "#3b82f6",
          emerald:"#10b981",
          amber:  "#f59e0b",
          rose:   "#f43f5e",
          purple: "#a855f7",
        },
      },
      fontFamily: {
        display: ["var(--font-display)", "Impact", "Arial Narrow", "sans-serif"],
        body:    ["var(--font-body)",    "system-ui", "sans-serif"],
        mono:    ["JetBrains Mono", "Courier New", "monospace"],
        sans:    ["var(--font-body)",    "system-ui", "sans-serif"],
      },
      animation: {
        "pulse-slow":   "pulse 3s cubic-bezier(0.4, 0, 0.6, 1) infinite",
        "glow-orange":  "glowOrange 2s ease-in-out infinite alternate",
        "glow-green":   "glowGreen 2s ease-in-out infinite alternate",
        "stamp-appear": "stampAppear 0.3s cubic-bezier(0.34,1.56,0.64,1) both",
      },
      keyframes: {
        glowOrange: {
          "0%":   { boxShadow: "0 0 5px rgba(217,79,30, 0.2)" },
          "100%": { boxShadow: "0 0 20px rgba(217,79,30, 0.6)" },
        },
        glowGreen: {
          "0%":   { boxShadow: "0 0 5px rgba(46,107,69, 0.2)" },
          "100%": { boxShadow: "0 0 20px rgba(46,107,69, 0.5)" },
        },
        stampAppear: {
          "0%":   { opacity: "0", transform: "rotate(-8deg) scale(0.7)" },
          "100%": { opacity: "1", transform: "rotate(-6deg) scale(1)" },
        },
      },
    },
  },
  plugins: [],
};
export default config;
