"""PDF disease report generator using ReportLab."""

import io
from datetime import datetime
from pathlib import Path
from typing import Any

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    Image as RLImage,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from .config import UPLOAD_DIR
from .disease_kb import build_base_report, get_disclaimer

PRIMARY_GREEN = colors.HexColor("#14532D")
FRESH_GREEN = colors.HexColor("#22C55E")
SOFT_BG = colors.HexColor("#F8FAF7")
BORDER_COLOR = colors.HexColor("#D1DDD3")
WARN_BG = colors.HexColor("#FEF9C3")
TEXT_DARK = colors.HexColor("#1F2937")
TEXT_MUTED = colors.HexColor("#4B5563")


def _safe_ascii(text: Any) -> str:
    if text is None:
        return "-"
    s = str(text)
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def generate_scan_pdf(scan_data: dict[str, Any]) -> bytes:
    """Generate a clean, structured PDF report for a scan.

    Uses ReportLab's standard Latin fonts reliably across Windows/Linux/Docker without
    complex Indic shaping corruption. For Indic scripts, the frontend also provides a
    native Browser Print-to-PDF view powered by HarfBuzz shaping.
    """
    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=A4,
        rightMargin=1.6 * cm,
        leftMargin=1.6 * cm,
        topMargin=1.5 * cm,
        bottomMargin=1.5 * cm,
        title="KRISHI DOCTOR - Crop Health Report",
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "KDTitle",
        parent=styles["Heading1"],
        fontName="Helvetica-Bold",
        fontSize=20,
        textColor=colors.white,
        spaceAfter=4,
    )
    subtitle_style = ParagraphStyle(
        "KDSubtitle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=10,
        textColor=colors.HexColor("#DCFCE7"),
    )
    h2_style = ParagraphStyle(
        "KDH2",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=12,
        textColor=PRIMARY_GREEN,
        spaceBefore=12,
        spaceAfter=5,
    )
    body_style = ParagraphStyle(
        "KDBody",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9.5,
        textColor=TEXT_DARK,
        leading=14,
    )
    muted_style = ParagraphStyle(
        "KDMuted",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=8.5,
        textColor=TEXT_MUTED,
        leading=12,
    )

    en_report = build_base_report(scan_data.get("prediction_key") or "", "en")
    elements = []

    # Header banner
    header_table = Table(
        [
            [
                Paragraph("KRISHI DOCTOR", title_style),
                Paragraph(
                    f"Report #{scan_data.get('id', '-')}<br/>"
                    f"Date: {str(scan_data.get('created_at', datetime.utcnow()))[:19]} UTC",
                    ParagraphStyle("HRight", parent=subtitle_style, alignment=2),
                ),
            ],
            [
                Paragraph("AI-Assisted Crop Disease Screening Report", subtitle_style),
                Paragraph("Initial Assessment Only", ParagraphStyle("HRight2", parent=subtitle_style, alignment=2)),
            ],
        ],
        colWidths=[11.8 * cm, 6.0 * cm],
    )
    header_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), PRIMARY_GREEN),
                ("LEFTPADDING", (0, 0), (-1, -1), 14),
                ("RIGHTPADDING", (0, 0), (-1, -1), 14),
                ("TOPPADDING", (0, 0), (-1, 0), 12),
                ("BOTTOMPADDING", (0, -1), (-1, -1), 12),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ]
        )
    )
    elements.append(header_table)
    elements.append(Spacer(1, 14))

    # Summary block with image
    img_flowable: Any = Paragraph("No image preview available", muted_style)
    img_filename = scan_data.get("image_filename")
    if img_filename:
        img_path = Path(UPLOAD_DIR) / Path(img_filename).name
        if img_path.is_file():
            try:
                img_flowable = RLImage(str(img_path), width=5.6 * cm, height=5.6 * cm, kind="proportional")
            except Exception:
                pass

    status_label = str(scan_data.get("status", "unknown")).replace("_", " ").upper()
    conf_pct = round(float(scan_data.get("confidence", 0.0)) * 100, 1)
    sev_pct = scan_data.get("severity_estimate")
    sev_lvl = scan_data.get("severity_level") or "Not estimated"
    sev_text = f"{sev_lvl.title()} (~{sev_pct}% visible leaf area estimate)" if sev_pct is not None else "Not applicable / unsupported"

    summary_rows = [
        ["Crop", _safe_ascii(en_report.get("crop_name") or scan_data.get("crop_key") or "Unknown")],
        ["Possible Condition", _safe_ascii(en_report.get("disease_name") or scan_data.get("prediction_key") or "Uncertain")],
        ["Category", _safe_ascii(str(en_report.get("category_label") or "-"))],
        ["Screening Status", _safe_ascii(status_label)],
        ["Model Confidence", f"{conf_pct}% (MobileNetV3-Small)"],
        ["Estimated Severity", _safe_ascii(sev_text)],
        ["Location", _safe_ascii(scan_data.get("location_name") or "Not provided")],
        ["Weather Risk Level", _safe_ascii(scan_data.get("risk_level") or "Not calculated")],
    ]
    info_table = Table(
        [[Paragraph(f"<b>{k}</b>", body_style), Paragraph(v, body_style)] for k, v in summary_rows],
        colWidths=[4.2 * cm, 7.6 * cm],
    )
    info_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), SOFT_BG),
                ("GRID", (0, 0), (-1, -1), 0.5, BORDER_COLOR),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 7),
                ("RIGHTPADDING", (0, 0), (-1, -1), 7),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )

    top_layout = Table([[img_flowable, info_table]], colWidths=[6.0 * cm, 11.8 * cm])
    top_layout.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0)]))
    elements.append(top_layout)
    elements.append(Spacer(1, 10))

    # Top-3 model predictions
    top_preds = scan_data.get("top_predictions") or []
    if top_preds:
        elements.append(Paragraph("Model Top Candidates (Softmax Probabilities)", h2_style))
        pred_rows = [["Rank", "Class Label", "Confidence"]]
        for idx, item in enumerate(top_preds, start=1):
            label = str(item.get("class_key", "")).replace("___", " - ").replace("__", " - ").replace("_", " ")
            pred_rows.append([str(idx), _safe_ascii(label), f"{item.get('confidence_pct', round(item.get('confidence', 0)*100, 1))}%"])
        pt = Table(pred_rows, colWidths=[1.6 * cm, 12.6 * cm, 3.6 * cm])
        pt.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), PRIMARY_GREEN),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, -1), 9),
                    ("GRID", (0, 0), (-1, -1), 0.5, BORDER_COLOR),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, SOFT_BG]),
                    ("LEFTPADDING", (0, 0), (-1, -1), 7),
                    ("TOPPADDING", (0, 0), (-1, -1), 5),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                ]
            )
        )
        elements.append(pt)

    # Only include detailed disease guidance if plant supported and confident enough
    if scan_data.get("status") in {"healthy", "diseased"}:
        if en_report.get("summary"):
            elements.append(Paragraph("Overview", h2_style))
            elements.append(Paragraph(_safe_ascii(en_report["summary"]), body_style))

        for heading, field in [
            ("Visible Symptoms", "symptoms"),
            ("Possible Causes", "causes"),
            ("Organic & Cultural Treatment", "organic_treatments"),
            ("Chemical Guidance (Active Ingredients - Follow Approved Label & KVK)", "chemical_treatments"),
            ("Irrigation Recommendations", "irrigation"),
            ("Prevention Methods", "prevention"),
            ("Follow-Up Care", "follow_up"),
            ("Future Precautions", "precautions"),
        ]:
            items = en_report.get(field) or []
            if items:
                elements.append(Paragraph(heading, h2_style))
                for bullet in items:
                    elements.append(Paragraph(f"&bull; {_safe_ascii(bullet)}", body_style))
    else:
        elements.append(Paragraph("Photo Quality / Confidence Guidance", h2_style))
        elements.append(
            Paragraph(
                "The uploaded image could not be reliably matched to a supported crop disease "
                "(Tomato, Potato, Bell Pepper). Please retake a clear, well-lit close-up photo "
                "showing a single affected leaf against a clean background.",
                body_style,
            )
        )

    # Disclaimer box
    elements.append(Spacer(1, 14))
    disc = Table(
        [[Paragraph(f"<b>Important Disclaimer:</b> {_safe_ascii(get_disclaimer('en'))}", body_style)]],
        colWidths=[17.8 * cm],
    )
    disc.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), WARN_BG),
                ("BOX", (0, 0), (-1, -1), 0.75, colors.HexColor("#EAB308")),
                ("LEFTPADDING", (0, 0), (-1, -1), 10),
                ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                ("TOPPADDING", (0, 0), (-1, -1), 8),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
            ]
        )
    )
    elements.append(disc)
    elements.append(Spacer(1, 8))
    elements.append(
        Paragraph(
            "Generated by KRISHI DOCTOR | Note: For regional Indian script PDF copies, use the 'Print / Save Regional PDF' button in the web report.",
            muted_style,
        )
    )

    doc.build(elements)
    return buf.getvalue()
