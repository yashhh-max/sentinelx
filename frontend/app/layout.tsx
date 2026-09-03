import type { Metadata } from "next";
import { Anton, IBM_Plex_Sans } from "next/font/google";
import "./globals.css";
import { Navbar } from "@/components/layout/Navbar";
import { CustomCursor } from "@/components/ui/CustomCursor";
import { RoleProvider } from "@/context/RoleContext";
import { CopilotProvider, CopilotPanel, FloatingCopilotButton } from "@/components/copilot";

// ── Display font: Anton (bold condensed, all-caps headings) ─────────
const anton = Anton({
  weight: "400",
  subsets: ["latin"],
  variable: "--font-display",
  display: "swap",
});

// ── Body / data font: IBM Plex Sans (clean grotesque for data density) ─
const ibmPlexSans = IBM_Plex_Sans({
  weight: ["400", "500", "600", "700"],
  subsets: ["latin"],
  variable: "--font-body",
  display: "swap",
});

export const metadata: Metadata = {
  title: "SentinelX | Multi-Vendor Network Security Compliance Auditor",
  description:
    "AI-Driven Multi-Vendor Network Security Compliance Auditor (SIH26155). Teach Once. Audit Forever.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" className={`dark ${anton.variable} ${ibmPlexSans.variable}`}>
      <body className="bg-mc-bg text-mc-text min-h-screen flex flex-col antialiased selection:bg-mc-accent/30 selection:text-mc-text font-body">
        {/* ── Grain / noise texture overlay ────────────────────────── */}
        <div
          aria-hidden="true"
          className="grain-overlay pointer-events-none fixed inset-0 z-[9999]"
        />

        {/* ── Custom GSAP cursor (desktop only, hidden on touch) ────── */}
        <CustomCursor />

        <RoleProvider>
          <CopilotProvider>
            <Navbar />
            <main className="flex-1 flex flex-col">
              {children}
            </main>
            
            {/* ── SentinelX Copilot Control Plane Slide-over Drawer & Launcher ── */}
            <CopilotPanel />
            <FloatingCopilotButton />
          </CopilotProvider>
        </RoleProvider>
      </body>
    </html>
  );
}
