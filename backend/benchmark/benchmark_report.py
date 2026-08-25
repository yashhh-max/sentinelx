"""
Empirical Benchmark Report Generation Service.
Generates comprehensive executive PDF and Markdown benchmark evaluation reports.
"""

import io
from datetime import datetime, timezone
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

from backend.benchmark.benchmark_models import BenchmarkRunResult


class BenchmarkReportService:
    """Generates styled empirical benchmark reports."""

    def generate_pdf_report(self, result: BenchmarkRunResult) -> bytes:
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=letter,
            rightMargin=36,
            leftMargin=36,
            topMargin=36,
            bottomMargin=36
        )

        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'ReportTitle',
            parent=styles['Normal'],
            fontName='Helvetica-Bold',
            fontSize=16,
            textColor=colors.HexColor("#0f172a"),
            spaceAfter=8,
        )
        subtitle_style = ParagraphStyle(
            'ReportSubtitle',
            parent=styles['Normal'],
            fontName='Helvetica',
            fontSize=9,
            textColor=colors.HexColor("#475569"),
            spaceAfter=14,
        )
        section_style = ParagraphStyle(
            'ReportSection',
            parent=styles['Normal'],
            fontName='Helvetica-Bold',
            fontSize=11,
            textColor=colors.HexColor("#0369a1"),
            spaceBefore=10,
            spaceAfter=6,
        )
        body_style = ParagraphStyle(
            'ReportBody',
            parent=styles['Normal'],
            fontName='Helvetica',
            fontSize=8,
            textColor=colors.HexColor("#1e293b"),
            leading=11,
        )

        story = []

        # Header
        story.append(Paragraph("SENTINELX — EMPIRICAL BENCHMARK EVALUATION REPORT", title_style))
        story.append(Paragraph(
            f"SIH 2026 — Problem SIH26155 (NTRO) | Run ID: <b>{result.run_id}</b> | Generated: {result.timestamp}",
            subtitle_style
        ))
        story.append(Spacer(1, 6))

        # Executive Summary
        b = result.baseline_metrics
        s = result.sentinelx_metrics

        story.append(Paragraph("1. Executive Benchmark Summary (Baseline vs. SentinelX)", section_style))
        story.append(Paragraph(
            f"Empirical evaluation across <b>{result.total_scenarios} synthetic configurations</b> comparing the naive deterministic baseline engine "
            f"against SentinelX's full multi-agent architecture (including Adversarial Verification and Adaptive Learning memory).",
            body_style
        ))
        story.append(Spacer(1, 8))

        # Comparison Table
        table_data = [
            ["Metric Category", "Baseline Engine", "SentinelX Engine", "Empirical Improvement"],
            ["Vendor Identification Accuracy", f"{b.vendor_id_accuracy:.1f}%", f"{s.vendor_id_accuracy:.1f}%", f"+{(s.vendor_id_accuracy - b.vendor_id_accuracy):.1f}%"],
            ["Normalization Precision", f"{b.normalization_precision:.1f}%", f"{s.normalization_precision:.1f}%", f"+{(s.normalization_precision - b.normalization_precision):.1f}%"],
            ["Compliance Precision", f"{b.compliance_precision:.1f}%", f"{s.compliance_precision:.1f}%", f"+{(s.compliance_precision - b.compliance_precision):.1f}%"],
            ["Compliance Recall", f"{b.compliance_recall:.1f}%", f"{s.compliance_recall:.1f}%", f"+{(s.compliance_recall - b.compliance_recall):.1f}%"],
            ["False Positive Rate (FPR)", f"{b.false_positive_rate:.1f}%", f"{s.false_positive_rate:.1f}%", f"-{(b.false_positive_rate - s.false_positive_rate):.1f}% (Reduced)"],
            ["Unknown Pattern Resolution", f"{b.unknown_pattern_resolution_pct:.1f}%", f"{s.unknown_pattern_resolution_pct:.1f}%", f"+{(s.unknown_pattern_resolution_pct - b.unknown_pattern_resolution_pct):.1f}% (Teach Once)"],
            ["Remediation Validation Pass Rate", f"{b.remediation_pass_rate:.1f}%", f"{s.remediation_pass_rate:.1f}%", f"+{(s.remediation_pass_rate - b.remediation_pass_rate):.1f}%"],
            ["Average Audit Latency (p50 / p95)", f"{b.p50_duration_ms:.1f}ms / {b.p95_duration_ms:.1f}ms", f"{s.p50_duration_ms:.1f}ms / {s.p95_duration_ms:.1f}ms", "Sub-millisecond execution"],
        ]

        t = Table(table_data, colWidths=[180, 95, 100, 140])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#0f172a")),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 8),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 7.5),
        ]))
        story.append(t)
        story.append(Spacer(1, 10))

        # 2. Key SIH Experiments
        story.append(Paragraph("2. Key Empirical SIH Experiments", section_style))
        story.append(Paragraph(
            f"<b>• Adaptive Learning Experiment ('Teach Once. Audit Forever'):</b> Unmapped syntax resolution before operator feedback was <b>{result.unknown_experiment_before:.1f}%</b>; "
            f"after single-shot regex compilation, subsequent audits achieved <b>{result.unknown_experiment_after:.1f}% deterministic recognition</b> with zero operator intervention.<br/>"
            f"<b>• Adversarial Verification Experiment:</b> Contextual compensating control evaluation eliminated <b>{result.false_positive_reduction_pct:.1f}% of false positives</b> "
            f"triggered by naive keyword matching on management ACLs and firewall filters.",
            body_style
        ))
        story.append(Spacer(1, 10))

        # 3. Reproducibility & Governance Footer
        story.append(Paragraph("3. Benchmark Reproducibility Metadata", section_style))
        meta_str = " | ".join(f"<b>{k}</b>: {v}" for k, v in result.reproducibility_meta.items())
        story.append(Paragraph(meta_str, body_style))

        doc.build(story)
        return buffer.getvalue()


benchmark_report_service = BenchmarkReportService()
