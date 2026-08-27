"""
SentinelX SIH 2026 Master Presentation Generator (Editable PPTX + PDF + Previews).
Strictly 6 Slides Landscape with Dark Cybersecurity Enterprise Theme.
"""

import os
import sys

root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE
from pptx.dml.color import RGBColor

# Colors
C_BG = RGBColor(10, 15, 29)          # #0a0f1d
C_CARD = RGBColor(24, 33, 54)        # #182136
C_CARD_ALT = RGBColor(30, 41, 69)    # #1e2945
C_BORDER = RGBColor(51, 65, 85)      # #334155
C_CYAN = RGBColor(14, 165, 233)      # #0ea5e9
C_CYAN_LIGHT = RGBColor(56, 189, 248)# #38bdf8
C_EMERALD = RGBColor(16, 185, 129)   # #10b981
C_ROSE = RGBColor(244, 63, 94)       # #f43f5e
C_AMBER = RGBColor(245, 158, 11)     # #f59e0b
C_WHITE = RGBColor(248, 250, 252)    # #f8fafc
C_MUTED = RGBColor(148, 163, 184)    # #94a3b8


def add_bg(slide):
    """Add dark background shape to slide."""
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    bg.fill.solid()
    bg.fill.fore_color.rgb = C_BG
    bg.line.fill.background()
    return bg


def add_header(slide, title_text, subtitle_text):
    """Add standard header across slides."""
    tb = slide.shapes.add_textbox(Inches(0.8), Inches(0.4), Inches(11.733), Inches(0.9))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    
    p = tf.paragraphs[0]
    p.text = title_text
    p.font.name = "Segoe UI"
    p.font.size = Pt(22)
    p.font.bold = True
    p.font.color.rgb = C_WHITE

    p2 = tf.add_paragraph()
    p2.text = subtitle_text
    p2.font.name = "Segoe UI"
    p2.font.size = Pt(11)
    p2.font.color.rgb = C_CYAN_LIGHT


def add_card(slide, left, top, width, height, bg_color=C_CARD, border_color=C_BORDER):
    """Create a rounded card container."""
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    card.fill.solid()
    card.fill.fore_color.rgb = bg_color
    card.line.color.rgb = border_color
    card.line.width = Pt(1)
    return card


def build_pptx():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    # =========================================================================
    # SLIDE 1: TITLE SLIDE
    # =========================================================================
    s1 = prs.slides.add_slide(blank_layout)
    add_bg(s1)

    # Main Hero Card
    hero_card = add_card(s1, Inches(0.8), Inches(0.6), Inches(11.733), Inches(6.3), C_CARD, C_CYAN)

    tb = s1.shapes.add_textbox(Inches(1.2), Inches(0.9), Inches(10.933), Inches(3.2))
    tf = tb.text_frame
    tf.word_wrap = True

    p = tf.paragraphs[0]
    p.text = "SMART INDIA HACKATHON 2026"
    p.font.name = "Segoe UI"
    p.font.size = Pt(13)
    p.font.bold = True
    p.font.color.rgb = C_CYAN_LIGHT

    p_title = tf.add_paragraph()
    p_title.text = "SENTINELX"
    p_title.font.name = "Segoe UI"
    p_title.font.size = Pt(40)
    p_title.font.bold = True
    p_title.font.color.rgb = C_WHITE

    p_sub = tf.add_paragraph()
    p_sub.text = "AI-Driven Multi-Vendor Network Security Compliance Auditor"
    p_sub.font.name = "Segoe UI"
    p_sub.font.size = Pt(18)
    p_sub.font.color.rgb = C_MUTED

    p_tag = tf.add_paragraph()
    p_tag.text = '“Teach Once. Audit Forever.”   |   “Different Vendors. One Security Language.”'
    p_tag.font.name = "Segoe UI"
    p_tag.font.size = Pt(15)
    p_tag.font.bold = True
    p_tag.font.color.rgb = C_EMERALD

    # 4 Meta Badges
    meta_info = [
        ("Problem Statement", "SIH26155", C_CARD_ALT),
        ("Organization", "NTRO (National Technical Research Org)", C_CARD_ALT),
        ("Team Name", "CHAKRAVYUHA", C_CARD_ALT),
        ("Reasoning Core", "NVIDIA Nemotron 3 Reasoning Engine", C_CARD_ALT),
    ]

    for i, (label, val, col) in enumerate(meta_info):
        m_left = Inches(1.2 + (i % 2) * 5.6)
        m_top = Inches(4.3 + (i // 2) * 1.1)
        add_card(s1, m_left, m_top, Inches(5.3), Inches(0.95), col, C_BORDER)
        tb_m = s1.shapes.add_textbox(m_left + Inches(0.15), m_top + Inches(0.1), Inches(5.0), Inches(0.75))
        tf_m = tb_m.text_frame
        p_l = tf_m.paragraphs[0]
        p_l.text = label.upper()
        p_l.font.name = "Segoe UI"
        p_l.font.size = Pt(9)
        p_l.font.bold = True
        p_l.font.color.rgb = C_CYAN_LIGHT

        p_v = tf_m.add_paragraph()
        p_v.text = val
        p_v.font.name = "Segoe UI"
        p_v.font.size = Pt(12)
        p_v.font.bold = True
        p_v.font.color.rgb = C_WHITE

    # =========================================================================
    # SLIDE 2: PROPOSED SOLUTION & VALUE PROPOSITION
    # =========================================================================
    s2 = prs.slides.add_slide(blank_layout)
    add_bg(s2)
    add_header(s2, "2. PROPOSED SOLUTION & ARCHITECTURAL OUTCOME", "Bridging heterogeneous network syntax silos into unified, verifiable security governance.")

    # 3 Stage Boxes (Problem -> SentinelX -> Outcome)
    stages = [
        ("THE PROBLEM: SYNTAX SILOS", [
            "• Heterogeneous CLI: Cisco IOS, Junos, Vendor-X.",
            "• Inconsistent syntax & hierarchical blocks.",
            "• Manual audit toil: takes weeks per device.",
            "• High false-positive rate from naive regex.",
            "• Zero cryptographic evidence or proof."
        ], C_CARD, C_ROSE),
        ("SENTINELX MULTI-AGENT CORE", [
            "• Deterministic AST Parsing with 1-indexed lines.",
            "• Vendor-neutral dotted-path taxonomy.",
            "• Scoped CIS & NIST SP 800-53 evaluation.",
            "• NVIDIA Nemotron Adversarial Verification.",
            "• Immutable SHA-256 cryptographic ledger."
        ], C_CARD_ALT, C_CYAN),
        ("THE OUTCOME: AUDIT FOREVER", [
            "• One Security Language across all vendors.",
            "• 100% Vendor Identification & 97.1% Evidence.",
            "• 'Teach Once' Adaptive Learning on unknown NOS.",
            "• Validated CLI remediation with AST dry-runs.",
            "• Audit duration: Weeks → 48 Milliseconds."
        ], C_CARD, C_EMERALD)
    ]

    for i, (st_title, st_bullets, bg_col, bdr_col) in enumerate(stages):
        c_left = Inches(0.8 + i * 3.95)
        add_card(s2, c_left, Inches(1.5), Inches(3.8), Inches(3.9), bg_col, bdr_col)
        tb_st = s2.shapes.add_textbox(c_left + Inches(0.2), Inches(1.65), Inches(3.4), Inches(3.6))
        tf_st = tb_st.text_frame
        tf_st.word_wrap = True

        p_t = tf_st.paragraphs[0]
        p_t.text = st_title
        p_t.font.name = "Segoe UI"
        p_t.font.size = Pt(12)
        p_t.font.bold = True
        p_t.font.color.rgb = bdr_col

        for b in st_bullets:
            p_b = tf_st.add_paragraph()
            p_b.text = b
            p_b.font.name = "Segoe UI"
            p_b.font.size = Pt(10)
            p_b.font.color.rgb = C_WHITE

    # Bottom Pipeline Card
    add_card(s2, Inches(0.8), Inches(5.6), Inches(11.733), Inches(1.3), C_CARD, C_CYAN)
    tb_pipe = s2.shapes.add_textbox(Inches(1.0), Inches(5.7), Inches(11.333), Inches(1.1))
    tf_pipe = tb_pipe.text_frame
    p_pipe_t = tf_pipe.paragraphs[0]
    p_pipe_t.text = "CORE EXECUTION WORKFLOW"
    p_pipe_t.font.name = "Segoe UI"
    p_pipe_t.font.size = Pt(10)
    p_pipe_t.font.bold = True
    p_pipe_t.font.color.rgb = C_CYAN_LIGHT

    p_pipe_f = tf_pipe.add_paragraph()
    p_pipe_f.text = "INGEST  →  NORMALIZE  →  AUDIT COMPLIANCE  →  VERIFY WITH ADVERSARY  →  REMEDIATE  →  LEARN"
    p_pipe_f.font.name = "Segoe UI"
    p_pipe_f.font.size = Pt(13)
    p_pipe_f.font.bold = True
    p_pipe_f.font.color.rgb = C_EMERALD

    # =========================================================================
    # SLIDE 3: TECHNICAL APPROACH & MULTI-AGENT ARCHITECTURE
    # =========================================================================
    s3 = prs.slides.add_slide(blank_layout)
    add_bg(s3)
    add_header(s3, "3. TECHNICAL APPROACH & MULTI-AGENT PIPELINE", "Deterministic AST execution boundaries bounded with NVIDIA Nemotron deep reasoning.")

    # Left: 12-Step Pipeline Card
    add_card(s3, Inches(0.8), Inches(1.5), Inches(7.5), Inches(5.4), C_CARD, C_BORDER)
    tb_p12 = s3.shapes.add_textbox(Inches(1.0), Inches(1.65), Inches(7.1), Inches(5.1))
    tf_p12 = tb_p12.text_frame
    tf_p12.word_wrap = True

    p_p12_t = tf_p12.paragraphs[0]
    p_p12_t.text = "12-STAGE MULTI-AGENT AUDIT PIPELINE"
    p_p12_t.font.name = "Segoe UI"
    p_p12_t.font.size = Pt(13)
    p_p12_t.font.bold = True
    p_p12_t.font.color.rgb = C_CYAN_LIGHT

    steps = [
        "1. Ingestion Agent: Redacts credentials and generates SHA-256 origin fingerprint.",
        "2. Vendor Intelligence Agent: 100% deterministic dialect classification.",
        "3. Layered AST Parser: Lexical tokenizer, hierarchical context stack, and alias lookup.",
        "4. Normalization Agent: Vendor-neutral dotted-path taxonomy (97.1% coverage).",
        "5. Scoped Compliance Engine: Evaluates CIS Benchmarks & NIST SP 800-53 controls.",
        "6. Risk Scoring Agent: CVSS v3.1 calculation based on threat vector & impact.",
        "7. Adversarial Verifier: Challenges candidate findings against compensating ACL filters.",
        "8. Remediation Agent: Synthesizes reverse configuration playbooks.",
        "9. AST Dry-Run Validator: Proves remediation syntax achieves 100% compliance.",
        "10. Human Approval Gate (HITL): Mandatory operator review before execution.",
        "11. Audit Trail Agent: Cryptographically seals an 8-block SHA-256 ledger.",
        "12. Training Agent: Persists unknown syntax mappings into reusable regex memory."
    ]
    for st in steps:
        p_st = tf_p12.add_paragraph()
        p_st.text = st
        p_st.font.name = "Segoe UI"
        p_st.font.size = Pt(9.5)
        p_st.font.color.rgb = C_WHITE

    # Right: Runtime Architecture Card
    add_card(s3, Inches(8.5), Inches(1.5), Inches(4.033), Inches(5.4), C_CARD_ALT, C_CYAN)
    tb_rt = s3.shapes.add_textbox(Inches(8.7), Inches(1.65), Inches(3.633), Inches(5.1))
    tf_rt = tb_rt.text_frame
    tf_rt.word_wrap = True

    p_rt_t = tf_rt.paragraphs[0]
    p_rt_t.text = "SENTINELX RUNTIME ENGINE"
    p_rt_t.font.name = "Segoe UI"
    p_rt_t.font.size = Pt(13)
    p_rt_t.font.bold = True
    p_rt_t.font.color.rgb = C_EMERALD

    rt_points = [
        ("NVIDIA NEMOTRON CORE", "Primary semantic reasoning provider for adversarial hypothesis testing, compensating control reasoning, and remediation synthesis.", C_CYAN_LIGHT),
        ("DETERMINISTIC COMPLIANCE", "LLMs are strictly bounded. Compliance boolean PASS/FAIL states are calculated by deterministic AST logic to eliminate hallucination.", C_WHITE),
        ("ZERO-LATENCY FALLBACK", "LocalProvider ensures 100% air-gapped demo execution without internet or external API dependence.", C_MUTED),
        ("FASTAPI & REACT FLOW", "Asynchronous EventBus with SSE real-time event streaming to interactive N8N-style workflow canvas.", C_WHITE)
    ]
    for r_title, r_desc, col in rt_points:
        p_rh = tf_rt.add_paragraph()
        p_rh.text = f"• {r_title}"
        p_rh.font.name = "Segoe UI"
        p_rh.font.size = Pt(10)
        p_rh.font.bold = True
        p_rh.font.color.rgb = col

        p_rd = tf_rt.add_paragraph()
        p_rd.text = f"  {r_desc}"
        p_rd.font.name = "Segoe UI"
        p_rd.font.size = Pt(9)
        p_rd.font.color.rgb = C_WHITE

    # =========================================================================
    # SLIDE 4: INNOVATION: "TEACH ONCE. AUDIT FOREVER."
    # =========================================================================
    s4 = prs.slides.add_slide(blank_layout)
    add_bg(s4)
    add_header(s4, "4. SIGNATURE INNOVATION: 'TEACH ONCE. AUDIT FOREVER.'", "Single-shot adaptive learning resolves unknown vendor syntax permanently without code changes.")

    # 4 Sequential Steps in Adaptive Loop
    learn_steps = [
        ("STEP 1: UNKNOWN SYNTAX", "set xyz-timeout 900", "SentinelX identifies an unmapped command on Vendor-X NOS with low confidence.", C_ROSE),
        ("STEP 2: HUMAN TEACHING", "Map to: Session Timeout", "Administrator assigns semantic meaning once via HITL review interface.", C_AMBER),
        ("STEP 3: COMPILED MEMORY", "xyz-timeout → session_timeout", "Training Agent compiles regex pattern and persists it to database memory.", C_CYAN),
        ("STEP 4: SECOND AUDIT", "✓ 100% RECOGNIZED", "All future audits extract value with 1.0 confidence and evaluate compliance.", C_EMERALD),
    ]

    for i, (ls_title, ls_cmd, ls_desc, ls_col) in enumerate(learn_steps):
        l_left = Inches(0.8 + i * 2.95)
        add_card(s4, l_left, Inches(1.5), Inches(2.85), Inches(3.6), C_CARD, ls_col)
        tb_ls = s4.shapes.add_textbox(l_left + Inches(0.15), Inches(1.65), Inches(2.55), Inches(3.3))
        tf_ls = tb_ls.text_frame
        tf_ls.word_wrap = True

        p_lt = tf_ls.paragraphs[0]
        p_lt.text = ls_title
        p_lt.font.name = "Segoe UI"
        p_lt.font.size = Pt(11)
        p_lt.font.bold = True
        p_lt.font.color.rgb = ls_col

        p_lc = tf_ls.add_paragraph()
        p_lc.text = ls_cmd
        p_lc.font.name = "Consolas"
        p_lc.font.size = Pt(10)
        p_lc.font.bold = True
        p_lc.font.color.rgb = C_WHITE

        p_ld = tf_ls.add_paragraph()
        p_ld.text = ls_desc
        p_ld.font.name = "Segoe UI"
        p_ld.font.size = Pt(9.5)
        p_ld.font.color.rgb = C_MUTED

    # Bottom Closed-Loop Governance Card
    add_card(s4, Inches(0.8), Inches(5.3), Inches(11.733), Inches(1.6), C_CARD_ALT, C_CYAN)
    tb_gov = s4.shapes.add_textbox(Inches(1.0), Inches(5.4), Inches(11.333), Inches(1.4))
    tf_gov = tb_gov.text_frame
    p_gov_t = tf_gov.paragraphs[0]
    p_gov_t.text = "CLOSED-LOOP AI GOVERNANCE & SAFETY GATES"
    p_gov_t.font.name = "Segoe UI"
    p_gov_t.font.size = Pt(11)
    p_gov_t.font.bold = True
    p_gov_t.font.color.rgb = C_CYAN_LIGHT

    p_gov_f = tf_gov.add_paragraph()
    p_gov_f.text = "AI PROPOSES REMEDIATION  →  RULES ENGINE DRY-RUN  →  ADVERSARY CHALLENGES  →  HUMAN APPROVES"
    p_gov_f.font.name = "Segoe UI"
    p_gov_f.font.size = Pt(13)
    p_gov_f.font.bold = True
    p_gov_f.font.color.rgb = C_EMERALD

    p_gov_d = tf_gov.add_paragraph()
    p_gov_d.text = "Zero unsupervised execution on network devices. Full cryptographic accountability."
    p_gov_d.font.name = "Segoe UI"
    p_gov_d.font.size = Pt(10)
    p_gov_d.font.color.rgb = C_WHITE

    # =========================================================================
    # SLIDE 5: IMPACT & EMPIRICAL EVIDENCE
    # =========================================================================
    s5 = prs.slides.add_slide(blank_layout)
    add_bg(s5)
    add_header(s5, "5. MEASURABLE IMPACT & EMPIRICAL BENCHMARKS", "Results from 32-scenario synthetic multi-vendor benchmark dataset (Cisco, Juniper, Vendor-X).")

    # 8 KPI Metric Cards
    kpis = [
        ("100.0%", "Vendor Identification", C_EMERALD),
        ("100.0%", "Normalization Precision", C_EMERALD),
        ("97.1%", "Normalization Coverage", C_CYAN_LIGHT),
        ("97.1%", "Evidence Coverage (Lines)", C_CYAN_LIGHT),
        ("85.2%", "Compliance Precision", C_WHITE),
        ("85.2%", "Compliance Recall", C_WHITE),
        ("85.2%", "Balanced F1 Score", C_EMERALD),
        ("100.0%", "Unknown Pattern Resolution", C_EMERALD),
    ]

    for i, (val, lbl, col) in enumerate(kpis):
        k_left = Inches(0.8 + (i % 4) * 2.95)
        k_top = Inches(1.45 + (i // 4) * 1.3)
        add_card(s5, k_left, k_top, Inches(2.85), Inches(1.15), C_CARD, C_BORDER)
        tb_k = s5.shapes.add_textbox(k_left + Inches(0.1), k_top + Inches(0.1), Inches(2.65), Inches(0.95))
        tf_k = tb_k.text_frame
        p_kv = tf_k.paragraphs[0]
        p_kv.text = val
        p_kv.font.name = "Segoe UI"
        p_kv.font.size = Pt(20)
        p_kv.font.bold = True
        p_kv.font.color.rgb = col

        p_kl = tf_k.add_paragraph()
        p_kl.text = lbl
        p_kl.font.name = "Segoe UI"
        p_kl.font.size = Pt(9.5)
        p_kl.font.color.rgb = C_MUTED

    # Bottom 2 Comparison Cards
    add_card(s5, Inches(0.8), Inches(4.3), Inches(5.75), Inches(2.6), C_CARD_ALT, C_BORDER)
    tb_who = s5.shapes.add_textbox(Inches(1.0), Inches(4.45), Inches(5.35), Inches(2.3))
    tf_who = tb_who.text_frame
    tf_who.word_wrap = True
    p_wt = tf_who.paragraphs[0]
    p_wt.text = "TARGET BENEFICIARIES"
    p_wt.font.name = "Segoe UI"
    p_wt.font.size = Pt(12)
    p_wt.font.bold = True
    p_wt.font.color.rgb = C_CYAN_LIGHT

    who_list = [
        "• Government & National Security Agencies (NTRO)",
        "• Public Sector Undertakings (PSUs) & Defense",
        "• Enterprise IT & Cloud Infrastructure Teams",
        "• Security Operations Centers (SOC Teams)",
        "• Third-Party Cybersecurity & Compliance Auditors"
    ]
    for w in who_list:
        p_w = tf_who.add_paragraph()
        p_w.text = w
        p_w.font.name = "Segoe UI"
        p_w.font.size = Pt(10)
        p_w.font.color.rgb = C_WHITE

    add_card(s5, Inches(6.783), Inches(4.3), Inches(5.75), Inches(2.6), C_CARD_ALT, C_BORDER)
    tb_what = s5.shapes.add_textbox(Inches(6.983), Inches(4.45), Inches(5.35), Inches(2.3))
    tf_what = tb_what.text_frame
    tf_what.word_wrap = True
    p_wh_t = tf_what.paragraphs[0]
    p_wh_t.text = "OPERATIONAL TRANSFORMATION"
    p_wh_t.font.name = "Segoe UI"
    p_wh_t.font.size = Pt(12)
    p_wh_t.font.bold = True
    p_wh_t.font.color.rgb = C_EMERALD

    what_list = [
        "• Audit Speed: Weeks per device → 48 Milliseconds.",
        "• False Alarms: 94.3% naive baseline → 26.7% strict verified.",
        "• Governance: Subjective manual review → SHA-256 ledger.",
        "• Learning: Static regex rewrites → Single-shot memory.",
        "• * Dataset: 32 synthetic multi-vendor scenarios."
    ]
    for wh in what_list:
        p_wh = tf_what.add_paragraph()
        p_wh.text = wh
        p_wh.font.name = "Segoe UI"
        p_wh.font.size = Pt(10)
        p_wh.font.color.rgb = C_WHITE

    # =========================================================================
    # SLIDE 6: FEASIBILITY, VIABILITY & RESEARCH REFERENCES
    # =========================================================================
    s6 = prs.slides.add_slide(blank_layout)
    add_bg(s6)
    add_header(s6, "6. FEASIBILITY, VIABILITY & RESEARCH REFERENCES", "Enterprise production roadmap built on authoritative cybersecurity standards.")

    cols = [
        ("TECHNICAL FEASIBILITY", [
            "• Backend: FastAPI / Python 3.11 AsyncIO.",
            "• Frontend: Next.js 14 / TypeScript / React Flow.",
            "• Database: PostgreSQL + SQLite async fallback.",
            "• AI Reasoning: NVIDIA Nemotron 3 Reasoning.",
            "• Deployment: Multi-stage Docker Compose.",
            "• Deterministic Latency: 0.22 ms (p50) AST parse."
        ], C_CARD, C_CYAN_LIGHT),
        ("DEFENSE & ENTERPRISE VIABILITY", [
            "• Multi-Vendor NOS: Cisco, Juniper, Vendor-X.",
            "• Strict Human Approval Gate (HITL RBAC).",
            "• Credential Sanitization: zero secret leakage.",
            "• Tamper-Evident SHA-256 Ledger.",
            "• Air-Gapped / Offline LocalProvider fallback.",
            "• Horizontal worker scaling for 10,000+ devices."
        ], C_CARD_ALT, C_EMERALD),
        ("RESEARCH & STANDARDS", [
            "• SIH26155: NTRO Problem Statement.",
            "• CIS Benchmark for Cisco IOS v4.1.0.",
            "• NIST SP 800-53 Rev. 5 (AC-17, AU-12, IA-2).",
            "• DISA Network Infrastructure STIG v10.",
            "• NVIDIA Nemotron Reasoning Architecture.",
            "• FIPS 180-4 Secure Hash Standard (SHA-256)."
        ], C_CARD, C_AMBER),
    ]

    for i, (col_title, col_items, bg_c, bdr_c) in enumerate(cols):
        c_left = Inches(0.8 + i * 3.95)
        add_card(s6, c_left, Inches(1.45), Inches(3.8), Inches(4.3), bg_c, bdr_c)
        tb_c = s6.shapes.add_textbox(c_left + Inches(0.2), Inches(1.6), Inches(3.4), Inches(4.0))
        tf_c = tb_c.text_frame
        tf_c.word_wrap = True

        p_ct = tf_c.paragraphs[0]
        p_ct.text = col_title
        p_ct.font.name = "Segoe UI"
        p_ct.font.size = Pt(12)
        p_ct.font.bold = True
        p_ct.font.color.rgb = bdr_c

        for itm in col_items:
            p_itm = tf_c.add_paragraph()
            p_itm.text = itm
            p_itm.font.name = "Segoe UI"
            p_itm.font.size = Pt(9.5)
            p_itm.font.color.rgb = C_WHITE

    # Bottom Roadmap Banner
    add_card(s6, Inches(0.8), Inches(5.9), Inches(11.733), Inches(1.0), C_CARD_ALT, C_CYAN)
    tb_bm = s6.shapes.add_textbox(Inches(1.0), Inches(6.0), Inches(11.333), Inches(0.8))
    tf_bm = tb_bm.text_frame
    p_bm = tf_bm.paragraphs[0]
    p_bm.text = "ROADMAP:  MVP TODAY (v1.0.0-sih2026)   →   ENTERPRISE MULTI-VENDOR DEFENSE PLATFORM"
    p_bm.font.name = "Segoe UI"
    p_bm.font.size = Pt(12)
    p_bm.font.bold = True
    p_bm.font.color.rgb = C_EMERALD

    # Save PPTX
    out_pptx = os.path.join(os.path.dirname(__file__), "..", "presentation", "source", "SentinelX_SIH_2026.pptx")
    os.makedirs(os.path.dirname(out_pptx), exist_ok=True)
    prs.save(out_pptx)
    print(f"Editable PPTX Presentation Generated: {out_pptx}")
    return out_pptx


def generate_pdf_and_previews():
    """Generates the final PDF and PNG slide previews."""
    from scripts.generate_sih_deck_pdf import generate_sih_deck
    import fitz  # PyMuPDF

    pdf_path = generate_sih_deck()
    print(f"High-Res PDF Generated: {pdf_path}")

    # Render PDF pages to PNG previews
    preview_dir = os.path.join(os.path.dirname(__file__), "..", "presentation", "previews")
    os.makedirs(preview_dir, exist_ok=True)

    doc = fitz.open(pdf_path)
    for i, page in enumerate(doc):
        pix = page.get_pixmap(dpi=200)
        img_path = os.path.join(preview_dir, f"slide-{i+1}.png")
        pix.save(img_path)
        print(f"Slide Preview Generated: {img_path}")


if __name__ == "__main__":
    build_pptx()
    generate_pdf_and_previews()
