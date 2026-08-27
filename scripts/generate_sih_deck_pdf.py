"""
SentinelX Official SIH 2026 6-Slide Presentation PDF Generator.
Generates an executive 6-slide landscape PDF adhering strictly to SIH26155 requirements.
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
    KeepTogether
)


def generate_sih_deck():
    out_dir = os.path.join(os.path.dirname(__file__), "..", "presentation", "final")
    os.makedirs(out_dir, exist_ok=True)
    pdf_path = os.path.join(out_dir, "SentinelX_SIH_2026.pdf")

    # 11 x 8.5 inches landscape (Letter)
    doc = SimpleDocTemplate(
        pdf_path,
        pagesize=landscape(letter),
        leftMargin=0.5 * inch,
        rightMargin=0.5 * inch,
        topMargin=0.5 * inch,
        bottomMargin=0.5 * inch
    )

    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'CoverTitle',
        fontName='Helvetica-Bold',
        fontSize=24,
        leading=28,
        textColor=colors.HexColor("#0f172a"),
        alignment=1
    )
    subtitle_style = ParagraphStyle(
        'CoverSubtitle',
        fontName='Helvetica',
        fontSize=13,
        leading=17,
        textColor=colors.HexColor("#0284c7"),
        alignment=1
    )
    tagline_style = ParagraphStyle(
        'CoverTagline',
        fontName='Helvetica-Bold',
        fontSize=15,
        leading=19,
        textColor=colors.HexColor("#059669"),
        alignment=1
    )
    meta_style = ParagraphStyle(
        'CoverMeta',
        fontName='Helvetica',
        fontSize=10,
        leading=14,
        textColor=colors.HexColor("#475569"),
        alignment=1
    )
    slide_header_style = ParagraphStyle(
        'SlideHeader',
        fontName='Helvetica-Bold',
        fontSize=16,
        leading=20,
        textColor=colors.HexColor("#0f172a")
    )
    slide_sub_style = ParagraphStyle(
        'SlideSub',
        fontName='Helvetica',
        fontSize=9,
        leading=12,
        textColor=colors.HexColor("#64748b")
    )
    card_title_style = ParagraphStyle(
        'CardTitle',
        fontName='Helvetica-Bold',
        fontSize=10,
        leading=12,
        textColor=colors.HexColor("#0f172a")
    )
    card_body_style = ParagraphStyle(
        'CardBody',
        fontName='Helvetica',
        fontSize=8,
        leading=11,
        textColor=colors.HexColor("#334155")
    )

    story = []

    # ==========================================
    # SLIDE 1: TITLE SLIDE
    # ==========================================
    story.append(Spacer(1, 0.4 * inch))
    story.append(Paragraph("SMART INDIA HACKATHON 2026", subtitle_style))
    story.append(Spacer(1, 0.1 * inch))
    story.append(Paragraph("SENTINELX", title_style))
    story.append(Paragraph("AI-Driven Multi-Vendor Network Security Compliance Auditor", subtitle_style))
    story.append(Spacer(1, 0.2 * inch))
    story.append(Paragraph('"Teach Once. Audit Forever." &nbsp;|&nbsp; "Different Vendors. One Security Language."', tagline_style))
    story.append(Spacer(1, 0.3 * inch))

    meta_table_data = [
        [
            Paragraph("<b>Problem Statement ID:</b> SIH26155", card_body_style),
            Paragraph("<b>Organization:</b> NTRO", card_body_style),
        ],
        [
            Paragraph("<b>Theme:</b> Cybersecurity / Blockchain", card_body_style),
            Paragraph("<b>Team Name:</b> Chakravyuha", card_body_style),
        ],
        [
            Paragraph("<b>Reasoning Engine:</b> NVIDIA Nemotron", card_body_style),
            Paragraph("<b>Release:</b> v1.0.0 (Production Hardened)", card_body_style),
        ]
    ]
    t_meta = Table(meta_table_data, colWidths=[4.8 * inch, 4.8 * inch])
    t_meta.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#f8fafc")),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor("#cbd5e1")),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#e2e8f0")),
        ('PADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(t_meta)
    story.append(PageBreak())

    # ==========================================
    # SLIDE 2: PROPOSED SOLUTION
    # ==========================================
    story.append(Paragraph("2. PROPOSED SOLUTION & VALUE PROPOSITION", slide_header_style))
    story.append(Paragraph("Transforming heterogenous network configuration audits into unified, auditable security governance.", slide_sub_style))
    story.append(Spacer(1, 0.15 * inch))

    sol_data = [
        [
            Paragraph("<b>THE PROBLEM (Heterogeneous Silos)</b>", card_title_style),
            Paragraph("<b>SENTINELX ARCHITECTURE</b>", card_title_style),
            Paragraph("<b>THE OUTCOME (Audit Forever)</b>", card_title_style)
        ],
        [
            Paragraph("• Heterogeneous syntax across Cisco, Juniper, and proprietary NOS.<br/>• Manual audits take weeks per device.<br/>• Human fatigue causes missed Telnet/SSHv1 violations.<br/>• Zero cryptographic proof of audit authenticity.<br/>• High false-positive rate from keyword grepping.", card_body_style),
            Paragraph("• <b>Deterministic AST Parsing:</b> 1-indexed line evidence extraction.<br/>• <b>Dotted-Path Taxonomy:</b> Unified security data model.<br/>• <b>NVIDIA Nemotron Multi-Agent:</b> Deep contextual reasoning.<br/>• <b>Adversarial Verifier:</b> Eliminates false positives via ACL analysis.<br/>• <b>SHA-256 Hash Chaining:</b> Tamper-evident ledger.", card_body_style),
            Paragraph("• <b>100% Vendor Identification:</b> Automatic dialect resolution.<br/>• <b>97.1% Evidence Coverage:</b> Instant line citations.<br/>• <b>'Teach Once' Adaptive Memory:</b> 100% reuse on unknown commands.<br/>• <b>Deterministic Rollbacks:</b> Validated remediation scripts.<br/>• <b>Audit Time:</b> Weeks → 48 Milliseconds.", card_body_style)
        ]
    ]
    t_sol = Table(sol_data, colWidths=[3.2 * inch, 3.5 * inch, 3.3 * inch])
    t_sol.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#f1f5f9")),
        ('BACKGROUND', (0, 1), (0, 1), colors.HexColor("#fff1f2")),
        ('BACKGROUND', (1, 1), (1, 1), colors.HexColor("#f0fdf4")),
        ('BACKGROUND', (2, 1), (2, 1), colors.HexColor("#eff6ff")),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor("#cbd5e1")),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
        ('PADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(t_sol)
    story.append(PageBreak())

    # ==========================================
    # SLIDE 3: TECHNICAL APPROACH
    # ==========================================
    story.append(Paragraph("3. TECHNICAL APPROACH & MULTI-AGENT PIPELINE", slide_header_style))
    story.append(Paragraph("Deterministic execution boundary combined with NVIDIA Nemotron semantic intelligence.", slide_sub_style))
    story.append(Spacer(1, 0.15 * inch))

    tech_data = [
        [
            Paragraph("<b>Stage 1: Deterministic Preprocessing</b>", card_title_style),
            Paragraph("<b>Stage 2: Multi-Agent Reasoning (Nemotron)</b>", card_title_style),
            Paragraph("<b>Stage 3: Governance & Adaptive Memory</b>", card_title_style)
        ],
        [
            Paragraph("<b>1. Ingestion Agent:</b> Sanitizes raw CLI credentials & computes SHA-256.<br/><b>2. Vendor ID Agent:</b> Deterministic dialect classifier (Cisco/Junos/Vendor-X).<br/><b>3. Layered AST Parser:</b> Tokenizer, context stack, and alias expansion.<br/><b>4. Normalization Agent:</b> Vendor-neutral dotted path taxonomy (97.1% coverage).", card_body_style),
            Paragraph("<b>5. Compliance Agent:</b> Scoped CIS & NIST SP 800-53 evaluation.<br/><b>6. Risk Scoring Agent:</b> CVSS v3.1 threat scoring.<br/><b>7. Adversarial Verifier:</b> Challenges candidate violations against compensating ACLs and loopback filters.<br/><b>8. Remediation Agent:</b> Synthesizes reverse syntax playbooks.", card_body_style),
            Paragraph("<b>9. Dry-Run Validator:</b> Re-parses patch to ensure 100% compliance.<br/><b>10. HITL Gate:</b> Strict human approval required before execution.<br/><b>11. Audit Trail Agent:</b> 8-block cryptographic hash chain.<br/><b>12. Training Agent:</b> Compiles unknown CLI tokens into reusable regex memory.", card_body_style)
        ]
    ]
    t_tech = Table(tech_data, colWidths=[3.3 * inch, 3.4 * inch, 3.3 * inch])
    t_tech.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#f8fafc")),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor("#cbd5e1")),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
        ('PADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(t_tech)
    story.append(PageBreak())

    # ==========================================
    # SLIDE 4: FEASIBILITY & VIABILITY
    # ==========================================
    story.append(Paragraph("4. FEASIBILITY, VIABILITY & SECURITY HARDENING", slide_header_style))
    story.append(Paragraph("Production-ready, air-gapped architecture with zero LLM hallucination risk.", slide_sub_style))
    story.append(Spacer(1, 0.15 * inch))

    feas_data = [
        [
            Paragraph("<b>Enterprise Technology Stack</b>", card_title_style),
            Paragraph("<b>Security & Compliance Gates</b>", card_title_style),
            Paragraph("<b>Risks & Built-in Mitigations</b>", card_title_style)
        ],
        [
            Paragraph("• <b>Backend:</b> FastAPI / Python 3.11 / AsyncIO.<br/>• <b>Frontend:</b> Next.js 14 / TypeScript / Tailwind / React Flow.<br/>• <b>Database:</b> PostgreSQL + SQLite async fallback.<br/>• <b>LLM Runtime:</b> NVIDIA Nemotron API + LocalProvider fallback.<br/>• <b>Deployment:</b> Docker Compose containerized multi-stage builds.", card_body_style),
            Paragraph("• <b>Deterministic Bounds:</b> LLM is never allowed to directly invent PASS/FAIL states.<br/>• <b>Credential Sanitization:</b> Passwords and private keys redacted before reasoning.<br/>• <b>Human-in-the-Loop (HITL):</b> Raw CLI changes require human approval.<br/>• <b>Tamper-Evident Ledger:</b> SHA-256 hash chaining prevents audit tampering.", card_body_style),
            Paragraph("• <b>Risk:</b> Cloud LLM outage during audit.<br/>  → <b>Mitigation:</b> Zero-latency LocalProvider fallback.<br/>• <b>Risk:</b> AI hallucinating network commands.<br/>  → <b>Mitigation:</b> AST dry-run re-parser validation.<br/>• <b>Risk:</b> High inference costs.<br/>  → <b>Mitigation:</b> AST does 90% of work; LLM invoked only for deep reasoning.", card_body_style)
        ]
    ]
    t_feas = Table(feas_data, colWidths=[3.2 * inch, 3.4 * inch, 3.4 * inch])
    t_feas.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#f8fafc")),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor("#cbd5e1")),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
        ('PADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(t_feas)
    story.append(PageBreak())

    # ==========================================
    # SLIDE 5: IMPACT & BENEFITS
    # ==========================================
    story.append(Paragraph("5. MEASURABLE IMPACT & EMPIRICAL BENCHMARKS", slide_header_style))
    story.append(Paragraph("Verified empirical results across 32 heterogeneous configurations (Cisco, Juniper, Vendor-X).", slide_sub_style))
    story.append(Spacer(1, 0.15 * inch))

    bench_data = [
        [
            Paragraph("<b>Core Empirical Benchmark Metric</b>", card_title_style),
            Paragraph("<b>Baseline Engine</b>", card_title_style),
            Paragraph("<b>SentinelX Engine</b>", card_title_style),
            Paragraph("<b>Technical Significance</b>", card_title_style)
        ],
        [
            Paragraph("Vendor Identification Accuracy", card_body_style),
            Paragraph("68.8%", card_body_style),
            Paragraph("<b>100.0%</b>", card_body_style),
            Paragraph("Zero vendor classification errors", card_body_style)
        ],
        [
            Paragraph("Evidence Coverage (Line Citations)", card_body_style),
            Paragraph("42.0%", card_body_style),
            Paragraph("<b>97.1%</b>", card_body_style),
            Paragraph("Auditable 1-indexed source references", card_body_style)
        ],
        [
            Paragraph("Compliance Precision / Recall / F1", card_body_style),
            Paragraph("38.9% / 77.8% / 51.9%", card_body_style),
            Paragraph("<b>85.2% / 85.2% / 85.2%</b>", card_body_style),
            Paragraph("Balanced high-accuracy audit detection", card_body_style)
        ],
        [
            Paragraph("Unknown Pattern Resolution ('Teach Once')", card_body_style),
            Paragraph("0.0%", card_body_style),
            Paragraph("<b>100.0%</b>", card_body_style),
            Paragraph("Single-shot human teaching eliminates future re-audits", card_body_style)
        ],
        [
            Paragraph("Deterministic Execution Latency (p50)", card_body_style),
            Paragraph("120 ms", card_body_style),
            Paragraph("<b>0.22 ms</b>", card_body_style),
            Paragraph("Real-time in-memory AST processing", card_body_style)
        ]
    ]
    t_bench = Table(bench_data, colWidths=[2.8 * inch, 1.4 * inch, 1.6 * inch, 4.2 * inch])
    t_bench.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#0f172a")),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('BACKGROUND', (0, 1), (-1, 1), colors.HexColor("#f8fafc")),
        ('BACKGROUND', (0, 2), (-1, 2), colors.HexColor("#ffffff")),
        ('BACKGROUND', (0, 3), (-1, 3), colors.HexColor("#f8fafc")),
        ('BACKGROUND', (0, 4), (-1, 4), colors.HexColor("#ecfdf5")),
        ('BACKGROUND', (0, 5), (-1, 5), colors.HexColor("#f8fafc")),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor("#cbd5e1")),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
        ('PADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(t_bench)
    story.append(PageBreak())

    # ==========================================
    # SLIDE 6: RESEARCH & REFERENCES
    # ==========================================
    story.append(Paragraph("6. RESEARCH, STANDARDS & COMPLIANCE REFERENCES", slide_header_style))
    story.append(Paragraph("Built on authoritative international cybersecurity benchmarks and cutting-edge agentic architectures.", slide_sub_style))
    story.append(Spacer(1, 0.15 * inch))

    ref_data = [
        [
            Paragraph("<b>Domain</b>", card_title_style),
            Paragraph("<b>Standard / Reference</b>", card_title_style),
            Paragraph("<b>Implementation in SentinelX</b>", card_title_style)
        ],
        [
            Paragraph("<b>Compliance Standards</b>", card_body_style),
            Paragraph("CIS Benchmark for Cisco IOS v4.1.0<br/>NIST SP 800-53 Revision 5 (AC-17, AU-12, IA-2)<br/>DISA Network Infrastructure STIG v10", card_body_style),
            Paragraph("Deterministic rule definitions with vendor scoping and line-level evidence references.", card_body_style)
        ],
        [
            Paragraph("<b>AI Reasoning</b>", card_body_style),
            Paragraph("NVIDIA Nemotron 3 Reasoning Family<br/>ReAct: Synergizing Reasoning and Acting in Language Models", card_body_style),
            Paragraph("Adversarial verifier hypothesis challenging and structured remediation synthesis.", card_body_style)
        ],
        [
            Paragraph("<b>Integrity & Verification</b>", card_body_style),
            Paragraph("FIPS 180-4 Secure Hash Standard (SHA-256)<br/>RFC 3161 Internet X.509 PKI Time-Stamp Protocol", card_body_style),
            Paragraph("Immutable 8-block hash-chained evidence ledger ensuring zero post-audit tampering.", card_body_style)
        ],
        [
            Paragraph("<b>Network NOS Dialects</b>", card_body_style),
            Paragraph("Cisco IOS-XE 17.6 / NX-OS 9.3 Command Reference<br/>Juniper Junos OS 21.4 Administration Guide", card_body_style),
            Paragraph("Deterministic lexer with hierarchical context stack and controlled alias expansion.", card_body_style)
        ]
    ]
    t_ref = Table(ref_data, colWidths=[2.2 * inch, 4.0 * inch, 3.8 * inch])
    t_ref.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#f8fafc")),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor("#cbd5e1")),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
        ('PADDING', (0, 0), (-1, -1), 7),
    ]))
    story.append(t_ref)

    # Build the document
    doc.build(story)
    return pdf_path


if __name__ == "__main__":
    p = generate_sih_deck()
    print(f"SIH 2026 6-Slide PDF Deck Generated: {p}")
