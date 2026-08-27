"""
SentinelX Official SIH 2026 6-Slide Presentation PDF Generator.
Dark Cybersecurity Enterprise Design System.
Strictly 6 Slides Landscape.
"""

import os
from reportlab.lib.pagesizes import letter, landscape
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
)


def draw_dark_bg(canvas, doc):
    """Draws deep cybersecurity dark navy background on every page."""
    canvas.saveState()
    canvas.setFillColor(colors.HexColor("#0a0f1d"))
    canvas.rect(0, 0, doc.pagesize[0], doc.pagesize[1], fill=1, stroke=0)
    canvas.restoreState()


def generate_sih_deck():
    out_dir = os.path.join(os.path.dirname(__file__), "..", "presentation", "final")
    os.makedirs(out_dir, exist_ok=True)
    pdf_path = os.path.join(out_dir, "SentinelX_SIH_2026.pdf")

    # 11 x 8.5 inches landscape (Letter)
    doc = SimpleDocTemplate(
        pdf_path,
        pagesize=landscape(letter),
        leftMargin=0.45 * inch,
        rightMargin=0.45 * inch,
        topMargin=0.45 * inch,
        bottomMargin=0.45 * inch
    )

    # Styles
    title_style = ParagraphStyle(
        'CoverTitle',
        fontName='Helvetica-Bold',
        fontSize=28,
        leading=32,
        textColor=colors.HexColor("#f8fafc"),
        alignment=1
    )
    subtitle_style = ParagraphStyle(
        'CoverSubtitle',
        fontName='Helvetica',
        fontSize=13,
        leading=16,
        textColor=colors.HexColor("#38bdf8"),
        alignment=1
    )
    tagline_style = ParagraphStyle(
        'CoverTagline',
        fontName='Helvetica-Bold',
        fontSize=14,
        leading=18,
        textColor=colors.HexColor("#10b981"),
        alignment=1
    )
    slide_header_style = ParagraphStyle(
        'SlideHeader',
        fontName='Helvetica-Bold',
        fontSize=16,
        leading=19,
        textColor=colors.HexColor("#f8fafc")
    )
    slide_sub_style = ParagraphStyle(
        'SlideSub',
        fontName='Helvetica',
        fontSize=9,
        leading=12,
        textColor=colors.HexColor("#38bdf8")
    )
    card_title_style = ParagraphStyle(
        'CardTitle',
        fontName='Helvetica-Bold',
        fontSize=10,
        leading=13,
        textColor=colors.HexColor("#38bdf8")
    )
    card_title_emerald = ParagraphStyle(
        'CardTitleEmerald',
        fontName='Helvetica-Bold',
        fontSize=10,
        leading=13,
        textColor=colors.HexColor("#10b981")
    )
    card_title_rose = ParagraphStyle(
        'CardTitleRose',
        fontName='Helvetica-Bold',
        fontSize=10,
        leading=13,
        textColor=colors.HexColor("#f43f5e")
    )
    card_title_amber = ParagraphStyle(
        'CardTitleAmber',
        fontName='Helvetica-Bold',
        fontSize=10,
        leading=13,
        textColor=colors.HexColor("#f59e0b")
    )
    card_body_style = ParagraphStyle(
        'CardBody',
        fontName='Helvetica',
        fontSize=8,
        leading=11.5,
        textColor=colors.HexColor("#f8fafc")
    )
    card_body_muted = ParagraphStyle(
        'CardBodyMuted',
        fontName='Helvetica',
        fontSize=8,
        leading=11,
        textColor=colors.HexColor("#94a3b8")
    )
    kpi_num_style = ParagraphStyle(
        'KpiNum',
        fontName='Helvetica-Bold',
        fontSize=17,
        leading=19,
        textColor=colors.HexColor("#10b981"),
        alignment=1
    )
    kpi_num_cyan = ParagraphStyle(
        'KpiNumCyan',
        fontName='Helvetica-Bold',
        fontSize=17,
        leading=19,
        textColor=colors.HexColor("#38bdf8"),
        alignment=1
    )
    kpi_lbl_style = ParagraphStyle(
        'KpiLbl',
        fontName='Helvetica',
        fontSize=8,
        leading=10,
        textColor=colors.HexColor("#94a3b8"),
        alignment=1
    )

    story = []

    # ==========================================
    # SLIDE 1: TITLE SLIDE
    # ==========================================
    story.append(Spacer(1, 0.35 * inch))
    story.append(Paragraph("SMART INDIA HACKATHON 2026", subtitle_style))
    story.append(Spacer(1, 0.08 * inch))
    story.append(Paragraph("SENTINELX", title_style))
    story.append(Paragraph("AI-Driven Multi-Vendor Network Security Compliance Auditor", subtitle_style))
    story.append(Spacer(1, 0.15 * inch))
    story.append(Paragraph('"Teach Once. Audit Forever." &nbsp;|&nbsp; "Different Vendors. One Security Language."', tagline_style))
    story.append(Spacer(1, 0.3 * inch))

    meta_table_data = [
        [
            Paragraph("<b>PROBLEM STATEMENT:</b> SIH26155", card_body_style),
            Paragraph("<b>ORGANIZATION:</b> NTRO (National Technical Research Org)", card_body_style),
        ],
        [
            Paragraph("<b>THEME:</b> Cybersecurity / Blockchain", card_body_style),
            Paragraph("<b>TEAM NAME:</b> CHAKRAVYUHA", card_body_style),
        ],
        [
            Paragraph("<b>REASONING ENGINE:</b> NVIDIA Nemotron 3 Reasoning Family", card_body_style),
            Paragraph("<b>RELEASE:</b> v1.0.0-sih2026 (Production Hardened)", card_body_style),
        ]
    ]
    t_meta = Table(meta_table_data, colWidths=[4.9 * inch, 4.9 * inch])
    t_meta.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#182136")),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor("#0ea5e9")),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#334155")),
        ('PADDING', (0, 0), (-1, -1), 9),
    ]))
    story.append(t_meta)
    story.append(PageBreak())

    # ==========================================
    # SLIDE 2: PROPOSED SOLUTION
    # ==========================================
    story.append(Paragraph("2. PROPOSED SOLUTION & WORKFLOW", slide_header_style))
    story.append(Paragraph("Bridging heterogeneous network syntax silos into unified, auditable security governance.", slide_sub_style))
    story.append(Spacer(1, 0.12 * inch))

    sol_data = [
        [
            Paragraph("<b>THE PROBLEM (Syntax Silos)</b>", card_title_rose),
            Paragraph("<b>SENTINELX UNIFIED ENGINE</b>", card_title_style),
            Paragraph("<b>THE OUTCOME (Audit Forever)</b>", card_title_emerald)
        ],
        [
            Paragraph("• Heterogeneous CLI across Cisco, Juniper, Vendor-X.<br/>• Fragmented syntax & hierarchy blocks.<br/>• Manual audits take weeks per device.<br/>• Human fatigue causes missed Telnet/SSHv1 violations.<br/>• Zero cryptographic evidence or proof.<br/>• High false-alarm rate from keyword grep.", card_body_style),
            Paragraph("• <b>Deterministic AST Parser:</b> Line-level evidence extraction.<br/>• <b>Dotted-Path Taxonomy:</b> Unified security data model.<br/>• <b>NVIDIA Nemotron Reasoning:</b> Contextual analysis.<br/>• <b>Adversarial Verifier:</b> Challenges candidate findings with ACL loopback checks.<br/>• <b>SHA-256 Hash Chain:</b> Tamper-evident ledger.", card_body_style),
            Paragraph("• <b>100% Vendor Identification:</b> Dialect resolution.<br/>• <b>97.1% Evidence Coverage:</b> 1-indexed source links.<br/>• <b>'Teach Once' Adaptive Memory:</b> 100% reuse on unknown NOS syntax.<br/>• <b>Validated CLI Playbooks:</b> AST dry-run proof.<br/>• <b>Audit Duration:</b> Weeks → 48 Milliseconds.", card_body_style)
        ]
    ]
    t_sol = Table(sol_data, colWidths=[3.25 * inch, 3.55 * inch, 3.25 * inch])
    t_sol.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1e2945")),
        ('BACKGROUND', (0, 1), (-1, 1), colors.HexColor("#182136")),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor("#334155")),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#334155")),
        ('PADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(t_sol)
    story.append(Spacer(1, 0.1 * inch))

    pipe_data = [[
        Paragraph("<b>CORE WORKFLOW:</b> &nbsp; INGEST &nbsp;→&nbsp; NORMALIZE &nbsp;→&nbsp; AUDIT COMPLIANCE &nbsp;→&nbsp; VERIFY WITH ADVERSARY &nbsp;→&nbsp; REMEDIATE &nbsp;→&nbsp; LEARN", card_title_emerald)
    ]]
    t_pipe = Table(pipe_data, colWidths=[10.05 * inch])
    t_pipe.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#182136")),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor("#0ea5e9")),
        ('PADDING', (0, 0), (-1, -1), 6),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER')
    ]))
    story.append(t_pipe)
    story.append(PageBreak())

    # ==========================================
    # SLIDE 3: TECHNICAL APPROACH
    # ==========================================
    story.append(Paragraph("3. TECHNICAL APPROACH & MULTI-AGENT PIPELINE", slide_header_style))
    story.append(Paragraph("Deterministic AST execution boundaries bounded with NVIDIA Nemotron semantic reasoning.", slide_sub_style))
    story.append(Spacer(1, 0.12 * inch))

    tech_data = [
        [
            Paragraph("<b>12-STAGE DETERMINISTIC MULTI-AGENT PIPELINE</b>", card_title_style),
            Paragraph("<b>SENTINELX AGENT RUNTIME</b>", card_title_emerald)
        ],
        [
            Paragraph(
                "<b>1. Ingestion Agent:</b> Redacts credentials and computes SHA-256 hash.<br/>"
                "<b>2. Vendor ID Agent:</b> Deterministic dialect classifier (100% accuracy).<br/>"
                "<b>3. Layered AST Parser:</b> Lexer, context tracker, and alias registry.<br/>"
                "<b>4. Normalization Agent:</b> Vendor-neutral dotted-path taxonomy (97.1% coverage).<br/>"
                "<b>5. Scoped Compliance Engine:</b> Evaluates CIS & NIST SP 800-53 controls.<br/>"
                "<b>6. Risk Scoring Agent:</b> CVSS v3.1 threat scoring & severity triage.<br/>"
                "<b>7. Adversarial Verifier:</b> Tests candidate findings against compensating ACLs.<br/>"
                "<b>8. Remediation Agent:</b> Synthesizes reverse syntax remediation playbooks.<br/>"
                "<b>9. AST Dry-Run Validator:</b> Re-parses patch to guarantee 100% compliance.<br/>"
                "<b>10. Human Approval Gate (HITL):</b> Mandatory SecOps sign-off.<br/>"
                "<b>11. Audit Trail Agent:</b> 8-block tamper-evident SHA-256 ledger.<br/>"
                "<b>12. Training Agent:</b> Compiles unknown CLI tokens into reusable regex memory.",
                card_body_style
            ),
            Paragraph(
                "<b>• NVIDIA NEMOTRON CORE:</b><br/>"
                "Primary reasoning provider for semantic hypothesis testing, compensating control analysis, and remediation synthesis.<br/><br/>"
                "<b>• DETERMINISTIC BOUNDARY:</b><br/>"
                "LLMs are strictly bounded. Compliance boolean PASS/FAIL states are computed purely by AST logic to eliminate hallucination risk.<br/><br/>"
                "<b>• ZERO-LATENCY FALLBACK:</b><br/>"
                "LocalProvider ensures 100% air-gapped demo execution without internet dependencies.<br/><br/>"
                "<b>• FASTAPI & REACT FLOW:</b><br/>"
                "Asynchronous EventBus with SSE real-time streaming to interactive N8N-style workflow canvas.",
                card_body_style
            )
        ]
    ]
    t_tech = Table(tech_data, colWidths=[5.9 * inch, 4.15 * inch])
    t_tech.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1e2945")),
        ('BACKGROUND', (0, 1), (-1, 1), colors.HexColor("#182136")),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor("#334155")),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#334155")),
        ('PADDING', (0, 0), (-1, -1), 7),
    ]))
    story.append(t_tech)
    story.append(PageBreak())

    # ==========================================
    # SLIDE 4: INNOVATION: TEACH ONCE. AUDIT FOREVER.
    # ==========================================
    story.append(Paragraph("4. SIGNATURE INNOVATION: 'TEACH ONCE. AUDIT FOREVER.'", slide_header_style))
    story.append(Paragraph("Single-shot adaptive learning resolves unknown vendor syntax permanently without code updates.", slide_sub_style))
    story.append(Spacer(1, 0.12 * inch))

    hero_data = [
        [
            Paragraph("<b>STEP 1: UNKNOWN SYNTAX</b>", card_title_rose),
            Paragraph("<b>STEP 2: HUMAN TEACHING</b>", card_title_amber),
            Paragraph("<b>STEP 3: COMPILED MEMORY</b>", card_title_style),
            Paragraph("<b>STEP 4: SECOND AUDIT</b>", card_title_emerald)
        ],
        [
            Paragraph("<font color='#f43f5e'><b>set xyz-timeout 900</b></font><br/><br/>SentinelX encounters unmapped command on Vendor-X NOS.<br/><br/>Flags as <b>Unknown Pattern</b> with 0.25 confidence.", card_body_style),
            Paragraph("<font color='#f59e0b'><b>Assign: Session Timeout</b></font><br/><br/>SecOps Administrator selects candidate mapping in HITL review interface once.<br/><br/>Zero code modification.", card_body_style),
            Paragraph("<font color='#38bdf8'><b>xyz-timeout → session_timeout</b></font><br/><br/>Training Agent compiles regex pattern and persists to database memory.<br/><br/>Deterministic reuse.", card_body_style),
            Paragraph("<font color='#10b981'><b>✓ 100% RECOGNIZED</b></font><br/><br/>All future audits extract value with <b>1.0 confidence</b>.<br/><br/>Evaluates CIS compliance automatically.", card_body_style)
        ]
    ]
    t_hero = Table(hero_data, colWidths=[2.5 * inch, 2.5 * inch, 2.5 * inch, 2.55 * inch])
    t_hero.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1e2945")),
        ('BACKGROUND', (0, 1), (-1, 1), colors.HexColor("#182136")),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor("#334155")),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#334155")),
        ('PADDING', (0, 0), (-1, -1), 7),
    ]))
    story.append(t_hero)
    story.append(Spacer(1, 0.1 * inch))

    gov_data = [[
        Paragraph("<b>CLOSED-LOOP AI GOVERNANCE:</b> &nbsp; AI Proposes Remediation &nbsp;→&nbsp; Rules Engine Dry-Run &nbsp;→&nbsp; Adversary Challenges &nbsp;→&nbsp; Human Approves<br/><font color='#94a3b8'>Strictly passive inspection on live networks. Zero unvetted execution. Immutable cryptographic audit trail.</font>", card_title_style)
    ]]
    t_gov = Table(gov_data, colWidths=[10.05 * inch])
    t_gov.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#182136")),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor("#10b981")),
        ('PADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(t_gov)
    story.append(PageBreak())

    # ==========================================
    # SLIDE 5: IMPACT & EMPIRICAL EVIDENCE
    # ==========================================
    story.append(Paragraph("5. MEASURABLE IMPACT & EMPIRICAL BENCHMARKS", slide_header_style))
    story.append(Paragraph("Results from 32-scenario synthetic multi-vendor benchmark dataset (Cisco, Juniper, Vendor-X).", slide_sub_style))
    story.append(Spacer(1, 0.1 * inch))

    kpi_table_data = [
        [
            Paragraph("100.0%", kpi_num_style),
            Paragraph("100.0%", kpi_num_style),
            Paragraph("97.1%", kpi_num_cyan),
            Paragraph("97.1%", kpi_num_cyan),
        ],
        [
            Paragraph("Vendor Identification", kpi_lbl_style),
            Paragraph("Normalization Precision", kpi_lbl_style),
            Paragraph("Normalization Coverage", kpi_lbl_style),
            Paragraph("Evidence Line Coverage", kpi_lbl_style),
        ],
        [
            Paragraph("85.2%", kpi_num_style),
            Paragraph("85.2%", kpi_num_style),
            Paragraph("85.2%", kpi_num_style),
            Paragraph("100.0%", kpi_num_style),
        ],
        [
            Paragraph("Compliance Precision", kpi_lbl_style),
            Paragraph("Compliance Recall", kpi_lbl_style),
            Paragraph("Balanced F1 Score", kpi_lbl_style),
            Paragraph("Unknown Pattern Resolution", kpi_lbl_style),
        ]
    ]
    t_kpi = Table(kpi_table_data, colWidths=[2.5 * inch, 2.5 * inch, 2.5 * inch, 2.55 * inch])
    t_kpi.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#182136")),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor("#334155")),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#334155")),
        ('PADDING', (0, 0), (-1, -1), 4),
    ]))
    story.append(t_kpi)
    story.append(Spacer(1, 0.08 * inch))

    impact_split = [
        [
            Paragraph("<b>TARGET BENEFICIARIES</b>", card_title_style),
            Paragraph("<b>OPERATIONAL TRANSFORMATION</b>", card_title_emerald)
        ],
        [
            Paragraph("• National Security Agencies & NTRO<br/>• Public Sector Undertakings & Defense<br/>• Enterprise IT & Cloud Infrastructure<br/>• Security Operations Centers (SOC Teams)<br/>• Cybersecurity & Compliance Auditors", card_body_style),
            Paragraph("• <b>Audit Speed:</b> Weeks per device → <b>48 Milliseconds</b>.<br/>• <b>False Alarms:</b> 94.3% naive baseline → <b>26.7% strict verified</b>.<br/>• <b>Evidence:</b> Subjective review → <b>SHA-256 tamper-evident ledger</b>.<br/>• <b>Adaptation:</b> Static regex code rewrites → <b>Single-shot memory</b>.<br/>• <i>* Measured on 32 version-controlled synthetic scenarios.</i>", card_body_style)
        ]
    ]
    t_impact = Table(impact_split, colWidths=[4.9 * inch, 5.15 * inch])
    t_impact.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1e2945")),
        ('BACKGROUND', (0, 1), (-1, 1), colors.HexColor("#182136")),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor("#334155")),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#334155")),
        ('PADDING', (0, 0), (-1, -1), 5),
    ]))
    story.append(t_impact)
    story.append(PageBreak())

    # ==========================================
    # SLIDE 6: FEASIBILITY, VIABILITY & REFERENCES
    # ==========================================
    story.append(Paragraph("6. FEASIBILITY, VIABILITY & RESEARCH REFERENCES", slide_header_style))
    story.append(Paragraph("Enterprise production roadmap built on authoritative cybersecurity standards.", slide_sub_style))
    story.append(Spacer(1, 0.12 * inch))

    ref_data = [
        [
            Paragraph("<b>TECHNICAL FEASIBILITY</b>", card_title_style),
            Paragraph("<b>DEFENSE VIABILITY</b>", card_title_emerald),
            Paragraph("<b>RESEARCH & STANDARDS</b>", card_title_amber)
        ],
        [
            Paragraph(
                "• <b>Backend:</b> FastAPI / Python 3.11.<br/>"
                "• <b>Frontend:</b> Next.js 14 / React Flow.<br/>"
                "• <b>Database:</b> PostgreSQL + SQLite.<br/>"
                "• <b>AI Core:</b> NVIDIA Nemotron 3.<br/>"
                "• <b>Containers:</b> Docker Compose.<br/>"
                "• <b>Latency:</b> 0.22 ms AST parser.",
                card_body_style
            ),
            Paragraph(
                "• Multi-Vendor: Cisco, Junos, Vendor-X.<br/>"
                "• Strict Human Approval Gate (HITL).<br/>"
                "• Credential sanitization built-in.<br/>"
                "• Tamper-Evident SHA-256 Ledger.<br/>"
                "• Air-gapped offline LocalProvider.<br/>"
                "• Horizontally scalable architecture.",
                card_body_style
            ),
            Paragraph(
                "• <b>SIH26155:</b> NTRO Problem Spec.<br/>"
                "• <b>CIS Benchmark:</b> Cisco IOS v4.1.0.<br/>"
                "• <b>NIST SP 800-53:</b> Rev 5 Controls.<br/>"
                "• <b>DISA STIG:</b> Network v10.<br/>"
                "• <b>NVIDIA Nemotron:</b> Reasoning Core.<br/>"
                "• <b>FIPS 180-4:</b> Secure Hash SHA-256.",
                card_body_style
            )
        ]
    ]
    t_ref = Table(ref_data, colWidths=[3.25 * inch, 3.55 * inch, 3.25 * inch])
    t_ref.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1e2945")),
        ('BACKGROUND', (0, 1), (-1, 1), colors.HexColor("#182136")),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor("#334155")),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#334155")),
        ('PADDING', (0, 0), (-1, -1), 7),
    ]))
    story.append(t_ref)
    story.append(Spacer(1, 0.1 * inch))

    bm_data = [[
        Paragraph("<b>ROADMAP: &nbsp; MVP TODAY (v1.0.0-sih2026) &nbsp;→&nbsp; ENTERPRISE MULTI-VENDOR DEFENSE PLATFORM</b>", card_title_emerald)
    ]]
    t_bm = Table(bm_data, colWidths=[10.05 * inch])
    t_bm.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#182136")),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor("#10b981")),
        ('PADDING', (0, 0), (-1, -1), 6),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER')
    ]))
    story.append(t_bm)

    # Build document with dark navy background on every page
    doc.build(story, onFirstPage=draw_dark_bg, onLaterPages=draw_dark_bg)
    return pdf_path


if __name__ == "__main__":
    p = generate_sih_deck()
    print(f"SIH 2026 6-Slide Dark PDF Deck Generated: {p}")
