#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = [
#   "pillow==13.0.0",
#   "reportlab==5.2.0",
# ]
# ///
"""Generate the Infinite Debugging consultancy profile PDF.

Run directly with uv; no local environment or manual installation is needed:
    uv run scripts/generate_consultancy_pdf.py

The script uses the bundled IBM Plex Sans fonts and the tightly trimmed,
white-background RGB PNG derived from static/logo.svg.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    Image,
    KeepTogether,
    NextPageTemplate,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

ROOT = Path(__file__).resolve().parent.parent
FONT_DIR = ROOT / "scripts" / "fonts"
DEFAULT_LOGO = ROOT / "static" / "logo-print.png"
DEFAULT_PROFILE_IMAGE = ROOT / "static" / "profile-800.jpg"
DEFAULT_OUTPUT = ROOT / "consultancy-profile.pdf"
DEFAULT_FONT = ROOT / "scripts" / "fonts" / "IBM-Plex-LICENSE.txt"

PAGE_W, PAGE_H = A4
MARGIN_X = 48
BOTTOM_MARGIN = 52
CONTENT_W = PAGE_W - (MARGIN_X * 2)
FIRST_FRAME_TOP = 746
LATER_FRAME_TOP = 754

INK = HexColor("#202424")
SLATE = HexColor("#5D6462")
RULE = HexColor("#D9DDDA")
OXBLOOD = HexColor("#8C3035")
SIGNAL = HexColor("#C52B36")
PAPER = HexColor("#F6F7F5")
WHITE = HexColor("#FFFFFF")
BLUSH = HexColor("#F7EDEE")

URL_WEBSITE = "https://infinitedebugging.com/"
URL_EMAIL = "mailto:kostas@infinitedebugging.com"
URL_LINKEDIN = "https://www.linkedin.com/in/konstantinos-anastasiou-ds/"
URL_CALENDLY = "https://calendly.com/kostas-infinitedebugging/30min"

PAGE_TITLE = "AI & MLOps Consultant | Infinite Debugging"
AUTHOR = "Konstantinos Anastasiou"
SUBJECT = "Principal-led AI, ML and MLOps consultancy"


def register_fonts(font_dir: Path) -> None:
    font_files = {
        "Plex": "IBMPlexSans-Regular.ttf",
        "Plex-Medium": "IBMPlexSans-Medium.ttf",
        "Plex-SemiBold": "IBMPlexSans-SemiBold.ttf",
        "Plex-Bold": "IBMPlexSans-Bold.ttf",
    }
    for name, filename in font_files.items():
        path = font_dir / filename
        if not path.exists():
            raise FileNotFoundError(f"Missing font file: {path}")
        pdfmetrics.registerFont(TTFont(name, str(path)))

    pdfmetrics.registerFontFamily(
        "Plex", normal="Plex", bold="Plex-Bold", italic="Plex", boldItalic="Plex-Bold"
    )
    pdfmetrics.registerFontFamily(
        "Plex-Medium",
        normal="Plex-Medium",
        bold="Plex-SemiBold",
        italic="Plex-Medium",
        boldItalic="Plex-SemiBold",
    )
    pdfmetrics.registerFontFamily(
        "Plex-SemiBold",
        normal="Plex-SemiBold",
        bold="Plex-Bold",
        italic="Plex-SemiBold",
        boldItalic="Plex-Bold",
    )


def build_styles():
    styles = {}
    styles["location"] = ParagraphStyle(
        "location",
        fontName="Plex",
        fontSize=8.4,
        leading=11.2,
        textColor=SLATE,
    )
    styles["title"] = ParagraphStyle(
        "title",
        fontName="Plex-Bold",
        fontSize=36,
        leading=38,
        textColor=INK,
    )
    styles["tagline"] = ParagraphStyle(
        "tagline",
        fontName="Plex-SemiBold",
        fontSize=19.5,
        leading=23,
        textColor=OXBLOOD,
    )
    styles["hero_body"] = ParagraphStyle(
        "hero_body",
        fontName="Plex",
        fontSize=9.5,
        leading=14,
        textColor=INK,
    )
    styles["cta"] = ParagraphStyle(
        "cta",
        fontName="Plex-SemiBold",
        fontSize=8.8,
        leading=11,
        alignment=TA_LEFT,
        textColor=WHITE,
    )
    styles["contact_links"] = ParagraphStyle(
        "contact_links",
        fontName="Plex",
        fontSize=7.7,
        leading=11.5,
        textColor=SLATE,
    )
    styles["proof_value"] = ParagraphStyle(
        "proof_value",
        fontName="Plex-SemiBold",
        fontSize=11.2,
        leading=14,
        textColor=OXBLOOD,
    )
    styles["proof_desc"] = ParagraphStyle(
        "proof_desc",
        fontName="Plex",
        fontSize=7.4,
        leading=10,
        textColor=SLATE,
    )
    styles["section"] = ParagraphStyle(
        "section",
        fontName="Plex-SemiBold",
        fontSize=21,
        leading=25,
        textColor=INK,
        keepWithNext=True,
    )
    styles["section_intro"] = ParagraphStyle(
        "section_intro",
        fontName="Plex",
        fontSize=8.8,
        leading=12.4,
        textColor=SLATE,
    )
    styles["attribution"] = ParagraphStyle(
        "attribution",
        fontName="Plex",
        fontSize=7.3,
        leading=10.2,
        textColor=SLATE,
    )
    styles["h3"] = ParagraphStyle(
        "h3",
        fontName="Plex-SemiBold",
        fontSize=11.4,
        leading=14,
        textColor=INK,
    )
    styles["service_note"] = ParagraphStyle(
        "service_note",
        fontName="Plex-Medium",
        fontSize=7.2,
        leading=9,
        textColor=OXBLOOD,
    )
    styles["service_name"] = ParagraphStyle(
        "service_name",
        fontName="Plex-Medium",
        fontSize=8.3,
        leading=10.8,
        textColor=OXBLOOD,
    )
    styles["meta"] = ParagraphStyle(
        "meta",
        fontName="Plex-Medium",
        fontSize=8.1,
        leading=11.2,
        alignment=TA_RIGHT,
        textColor=SLATE,
    )
    styles["detail_label"] = ParagraphStyle(
        "detail_label",
        fontName="Plex-SemiBold",
        fontSize=6.9,
        leading=9,
        textColor=OXBLOOD,
    )
    styles["detail"] = ParagraphStyle(
        "detail",
        fontName="Plex",
        fontSize=7.75,
        leading=10.7,
        textColor=INK,
    )
    styles["approach_head"] = ParagraphStyle(
        "approach_head",
        fontName="Plex-SemiBold",
        fontSize=9.4,
        leading=12,
        textColor=INK,
    )
    styles["approach_body"] = ParagraphStyle(
        "approach_body",
        fontName="Plex",
        fontSize=8.05,
        leading=11.8,
        textColor=INK,
    )
    styles["note"] = ParagraphStyle(
        "note",
        fontName="Plex",
        fontSize=7.8,
        leading=11,
        textColor=SLATE,
    )
    styles["case_title"] = ParagraphStyle(
        "case_title",
        fontName="Plex-SemiBold",
        fontSize=11,
        leading=13.6,
        textColor=INK,
    )
    styles["case_company"] = ParagraphStyle(
        "case_company",
        fontName="Plex-Medium",
        fontSize=7.7,
        leading=10.4,
        textColor=OXBLOOD,
    )
    styles["case_body"] = ParagraphStyle(
        "case_body",
        fontName="Plex",
        fontSize=8.35,
        leading=12.2,
        textColor=INK,
    )
    styles["role"] = ParagraphStyle(
        "role",
        fontName="Plex-Medium",
        fontSize=9.6,
        leading=13,
        textColor=OXBLOOD,
    )
    styles["body"] = ParagraphStyle(
        "body",
        fontName="Plex",
        fontSize=8.9,
        leading=13.3,
        textColor=INK,
    )
    styles["body_small"] = ParagraphStyle(
        "body_small",
        fontName="Plex",
        fontSize=8.4,
        leading=12.2,
        textColor=INK,
    )
    styles["cap_head"] = ParagraphStyle(
        "cap_head",
        fontName="Plex-SemiBold",
        fontSize=7.2,
        leading=9.5,
        textColor=OXBLOOD,
    )
    styles["cap_domain"] = ParagraphStyle(
        "cap_domain",
        fontName="Plex-SemiBold",
        fontSize=8,
        leading=11,
        textColor=INK,
    )
    styles["cap_tools"] = ParagraphStyle(
        "cap_tools",
        fontName="Plex",
        fontSize=8,
        leading=11.4,
        textColor=INK,
    )
    styles["contact_title"] = ParagraphStyle(
        "contact_title",
        fontName="Plex-SemiBold",
        fontSize=19,
        leading=22,
        textColor=WHITE,
    )
    styles["contact_body"] = ParagraphStyle(
        "contact_body",
        fontName="Plex",
        fontSize=8.6,
        leading=12.6,
        textColor=BLUSH,
    )
    styles["contact_cta"] = ParagraphStyle(
        "contact_cta",
        fontName="Plex-SemiBold",
        fontSize=8.5,
        leading=11,
        textColor=OXBLOOD,
    )
    styles["contact_details"] = ParagraphStyle(
        "contact_details",
        fontName="Plex",
        fontSize=7.5,
        leading=10.5,
        textColor=BLUSH,
    )
    return styles


def link(url: str, label: str, color: str) -> str:
    return f'<a href="{url}" color="{color}">{label}</a>'


class NumberedCanvas(canvas.Canvas):
    """Adds accurate “Page X of Y” values after all pages are known."""

    def __init__(self, *args, **kwargs):
        canvas.Canvas.__init__(self, *args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        total_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.setFont("Plex", 7.2)
            self.setFillColor(SLATE)
            self.drawRightString(
                PAGE_W - MARGIN_X,
                28,
                f"Page {self._pageNumber} of {total_pages}",
            )
            canvas.Canvas.showPage(self)
        canvas.Canvas.save(self)


def draw_footer_base(c: canvas.Canvas) -> None:
    c.saveState()
    c.setStrokeColor(RULE)
    c.setLineWidth(0.55)
    c.line(MARGIN_X, 41, PAGE_W - MARGIN_X, 41)
    c.setFont("Plex-SemiBold", 7.2)
    c.setFillColor(INK)
    c.drawString(MARGIN_X, 28, "Infinite Debugging")
    c.setFont("Plex", 7.2)
    c.setFillColor(SLATE)
    website = "infinitedebugging.com"
    website_width = c.stringWidth(website, "Plex", 7.2)
    website_x = (PAGE_W - website_width) / 2
    c.drawString(website_x, 28, website)
    c.linkURL(
        URL_WEBSITE,
        (website_x, 25, website_x + website_width, 37),
        relative=0,
        thickness=0,
    )
    c.restoreState()


def draw_first_header(c: canvas.Canvas, doc, logo: Path) -> None:
    del doc
    c.saveState()
    c.drawImage(
        str(logo),
        MARGIN_X,
        768,
        width=78,
        height=39,
    )
    c.setFillColor(INK)
    c.setFont("Plex-Bold", 15.7)
    c.drawString(136, 790, "Infinite Debugging")
    c.setFillColor(SLATE)
    c.setFont("Plex", 7.7)
    c.drawString(136, 777, "Independent AI, ML & MLOps consultancy")
    c.setFillColor(OXBLOOD)
    c.setFont("Plex-SemiBold", 8.4)
    c.drawRightString(PAGE_W - MARGIN_X, 790, "Consultancy profile")
    c.setFillColor(SLATE)
    c.setFont("Plex", 7.5)
    c.drawRightString(PAGE_W - MARGIN_X, 777, "2026")
    c.setStrokeColor(OXBLOOD)
    c.setLineWidth(0.9)
    c.line(MARGIN_X, 758, PAGE_W - MARGIN_X, 758)
    c.restoreState()
    draw_footer_base(c)


def draw_later_header(c: canvas.Canvas, doc, logo: Path) -> None:
    del doc
    c.saveState()
    c.drawImage(
        str(logo),
        MARGIN_X,
        779,
        width=52,
        height=26,
    )
    c.setFillColor(INK)
    c.setFont("Plex-SemiBold", 11.7)
    c.drawString(112, 788, "Infinite Debugging")
    c.setFillColor(SLATE)
    c.setFont("Plex", 8.2)
    c.drawRightString(PAGE_W - MARGIN_X, 788, "Consultancy profile")
    c.setStrokeColor(RULE)
    c.setLineWidth(0.55)
    c.line(MARGIN_X, 767, PAGE_W - MARGIN_X, 767)
    c.restoreState()
    draw_footer_base(c)


def section_header(title: str, intro: str | None, styles) -> list:
    items = [Paragraph(title, styles["section"])]
    if intro:
        items.extend([Spacer(1, 4), Paragraph(intro, styles["section_intro"])])
    return items


def make_cta_row(styles) -> Table:
    cta = Table(
        [
            [
                Paragraph(
                    link(
                        URL_CALENDLY,
                        "Book a 30-minute technical call",
                        "#FFFFFF",
                    ),
                    styles["cta"],
                )
            ]
        ],
        colWidths=[205],
        rowHeights=[27],
    )
    cta.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), OXBLOOD),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 12),
                ("RIGHTPADDING", (0, 0), (-1, -1), 12),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
            ]
        )
    )

    contact = (
        f'{link(URL_WEBSITE, "infinitedebugging.com", "#8C3035")}'
        f'&nbsp;&nbsp;|&nbsp;&nbsp;'
        f'{link(URL_EMAIL, "kostas@infinitedebugging.com", "#8C3035")}'
        f"<br/>"
        f'{link(URL_LINKEDIN, "linkedin.com/in/konstantinos-anastasiou-ds", "#8C3035")}'
    )
    row = Table(
        [[cta, Paragraph(contact, styles["contact_links"])]],
        colWidths=[221, CONTENT_W - 221],
    )
    row.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
            ]
        )
    )
    return row


def make_proof_strip(styles) -> Table:
    proofs = [
        (
            "10+ years",
            "Building production AI and ML systems.",
        ),
        (
            "80% runtime reduction",
            "Delivered in a real-time maritime AI project through algorithm redesign and vectorisation.",
        ),
        (
            "Four operational domains",
            "Logistics, maritime intelligence, fraud prevention, and market intelligence.",
        ),
    ]
    cells = []
    for value, description in proofs:
        cells.append(
            [
                Paragraph(value, styles["proof_value"]),
                Spacer(1, 3),
                Paragraph(description, styles["proof_desc"]),
            ]
        )
    table = Table([cells], colWidths=[CONTENT_W / 3] * 3)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), PAPER),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LINEABOVE", (0, 0), (-1, 0), 1.1, OXBLOOD),
                ("LINEBELOW", (0, 0), (-1, -1), 0.55, RULE),
                ("LINEAFTER", (0, 0), (1, 0), 0.55, RULE),
                ("LEFTPADDING", (0, 0), (0, 0), 0),
                ("RIGHTPADDING", (0, 0), (0, 0), 14),
                ("LEFTPADDING", (1, 0), (1, 0), 14),
                ("RIGHTPADDING", (1, 0), (1, 0), 14),
                ("LEFTPADDING", (2, 0), (2, 0), 14),
                ("RIGHTPADDING", (2, 0), (2, 0), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 10),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
            ]
        )
    )
    return table


def make_service(
    styles,
    title: str,
    service_name: str,
    duration: str | None,
    model: str,
    best_for: str,
    what_happens: str,
    deliverables: str,
    note: str | None = None,
) -> KeepTogether:
    heading_parts = []
    if note:
        heading_parts.extend([Paragraph(note, styles["service_note"]), Spacer(1, 1.5)])
    heading_parts.extend(
        [
            Paragraph(title, styles["h3"]),
            Spacer(1, 2),
            Paragraph(service_name, styles["service_name"]),
        ]
    )
    meta_lines = [duration, model] if duration else [model]
    meta = Paragraph("<br/>".join(meta_lines), styles["meta"])

    top = Table([[heading_parts, meta]], colWidths=[370, CONTENT_W - 370])
    top.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
                ("LINEBELOW", (0, 0), (-1, -1), 0.55, RULE),
            ]
        )
    )

    detail_cells = []
    for label, text in [
        ("Best for", best_for),
        ("What happens", what_happens),
        ("Deliverables", deliverables),
    ]:
        detail_cells.append(
            [
                Paragraph(label, styles["detail_label"]),
                Spacer(1, 2),
                Paragraph(text, styles["detail"]),
            ]
        )

    details = Table(
        [detail_cells],
        colWidths=[112, 207, CONTENT_W - 112 - 207],
    )
    details.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (0, 0), 14),
                ("RIGHTPADDING", (1, 0), (1, 0), 14),
                ("RIGHTPADDING", (2, 0), (2, 0), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
            ]
        )
    )
    return KeepTogether([top, details, Spacer(1, 14)])


def make_case_cell(styles, title: str, company: str, body: str) -> list:
    return [
        Paragraph(title, styles["case_title"]),
        Spacer(1, 3),
        Paragraph(company, styles["case_company"]),
        Spacer(1, 5),
        Paragraph(body, styles["case_body"]),
    ]


def build_story(styles, logo: Path, profile_image: Path) -> list:
    story = []

    # Page 1 — title, positioning, selected proof, and services.
    story.extend(
        [
            Spacer(1, 2),
            Paragraph(
                "Independent AI/ML consultancy based in Belfast, working with teams across the UK and EU.",
                styles["location"],
            ),
            Spacer(1, 8),
            Paragraph("Infinite Debugging", styles["title"]),
            Spacer(1, 4),
            Paragraph(
                "Turn promising AI work into reliable production systems.",
                styles["tagline"],
            ),
            Spacer(1, 10),
            Paragraph(
                "I help engineering and product leaders unblock stalled AI initiatives, validate new ideas, and build systems their teams can operate with confidence. You work directly with me from architecture through deployment and handover.",
                styles["hero_body"],
            ),
            Spacer(1, 12),
            make_cta_row(styles),
            Spacer(1, 18),
            make_proof_strip(styles),
            Spacer(1, 22),
        ]
    )

    story.extend(
        section_header(
            "Clear ways to move your initiative forward",
            "Defined outcomes, explicit deliverables, and a clear decision about what happens next.",
            styles,
        )
    )
    story.append(Spacer(1, 12))
    story.append(
        make_service(
            styles,
            "Find out what is blocking production",
            "AI/ML &amp; MLOps Production Readiness Audit",
            "2 weeks",
            "Fixed fee",
            "Teams with stalled releases, rising inference costs, reliability concerns, or a fragmented ML architecture.",
            "I review models, data pipelines, deployment workflows, validation, and monitoring to identify release blockers, operational risks, drift exposure, and infrastructure debt.",
            "A prioritised architectural roadmap, risk scorecard, and actionable 90-day remediation plan.",
            note="A practical place to start",
        )
    )
    story.append(
        make_service(
            styles,
            "Validate the idea before full investment",
            "Feasibility &amp; Proof-of-Concept Sprint",
            "4–6 weeks",
            "Milestone-based",
            "Teams assessing a new AI, optimisation, or GenAI initiative before committing a full engineering effort.",
            "I work with you to define the business outcome and measurable baseline, design the experiment, and test a working prototype against real data and operational constraints.",
            "A functional prototype, benchmark report, clear build/no-build recommendation, and production architecture blueprint.",
        )
    )
    story.append(
        make_service(
            styles,
            "Build and deploy the production system",
            "Zero-to-One Production Delivery &amp; Optimisation",
            None,
            "Scoped engagement",
            "Teams shipping a business-critical intelligent service or modernising a slow legacy pipeline.",
            "I design and build the service, integrate it with your cloud environment, and introduce appropriate validation, deployment, observability, and MLOps practices.",
            "A deployed containerised service, monitoring dashboards, documentation, reproducible pipelines, and team handover.",
        )
    )

    story.extend([NextPageTemplate("Later"), PageBreak()])

    # Page 2 — experience and approach.
    story.extend(
        section_header(
            "Experience with problems like yours",
            "Production evidence framed around the operational problems it can help you solve.",
            styles,
        )
    )
    story.extend(
        [
            Spacer(1, 5),
            Paragraph(
                "Selected experience from Konstantinos’s previous professional roles and project teams. Company names identify those roles, not Infinite Debugging client engagements.",
                styles["attribution"],
            ),
            Spacer(1, 10),
        ]
    )

    cases = [
        make_case_cell(
            styles,
            "Real-time decisions under changing operational constraints",
            "Relevant experience: JustEatTakeaway",
            "Real-time dispatch decisions only work when they respect what is happening on the ground. At JustEatTakeaway, Konstantinos developed and deployed ML and reinforcement-learning decision-optimisation models aimed at reducing courier waiting time at restaurants. He worked with Operations and adjacent Data Science teams to align algorithmic changes with live dispatch constraints and operational KPIs. This experience is relevant to teams building decision systems that must balance model outputs with changing real-world operating conditions.",
        ),
        make_case_cell(
            styles,
            "Making slow AI pipelines viable in production",
            "Relevant experience: 90 Percent of Everything",
            "Real-time maritime intelligence needed an architecture that could move faster without sacrificing model quality. Konstantinos architected the organisation’s first full production AI service, covering API design, system architecture, and implementation. Through algorithm redesign and vectorisation, he achieved an 80% runtime reduction. He also introduced model-quality dashboards and automated validation to help prevent flawed models reaching production. The work connects performance optimisation with the release controls needed to operate a live AI service.",
        ),
        make_case_cell(
            styles,
            "Taking fraud models from experiment to production",
            "Relevant experience: Signifyd",
            "Fraud models need measurable evidence before release and reliable features once they are live. At Signifyd, Konstantinos led a client proof of concept, defining the experimental design and success criteria. He implemented high-throughput real-time features in a Java-based rules and features engine, with Python-based data science work, and owned the lifecycle of an inaugural chargeback-detection model from design and deployment through monitoring and updates. This experience spans feasibility, production engineering, and ongoing model responsibility.",
        ),
        make_case_cell(
            styles,
            "Delivering an organisation’s first production AI system",
            "Relevant experience: Mintel Group",
            "Moving research into a first production service requires both technical integration and delivery discipline. At Mintel Group, Konstantinos led and mentored a five-person R&amp;D team delivering its inaugural productionised AI/ML solution. The work brought together NLP and computer vision/OCR with data-processing pipelines and supporting infrastructure for training and validation. A tailored Agile/Scrum approach helped coordinate the research and engineering effort. This experience is relevant to organisations turning fragmented experiments into an operational capability.",
        ),
    ]

    case_grid = Table(
        [[cases[0], cases[1]], [cases[2], cases[3]]],
        colWidths=[CONTENT_W / 2, CONTENT_W / 2],
    )
    case_grid.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LINEABOVE", (0, 0), (-1, 0), 1, OXBLOOD),
                ("LINEABOVE", (0, 1), (-1, 1), 0.55, RULE),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (0, -1), 13),
                ("RIGHTPADDING", (1, 0), (1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 10),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 18),
            ]
        )
    )
    story.extend([case_grid, Spacer(1, 12)])

    story.extend(
        section_header(
            "Senior involvement throughout. Ownership stays with your team.",
            None,
            styles,
        )
    )
    story.append(Spacer(1, 12))
    approach_cells = [
        [
            Paragraph("Direct ownership", styles["approach_head"]),
            Spacer(1, 4),
            Paragraph(
                "You work with me throughout discovery, architectural decisions, stakeholder alignment, and technical governance. The person leading the first conversation stays close to the technical work.",
                styles["approach_body"],
            ),
        ],
        [
            Paragraph("Production thinking from the start", styles["approach_head"]),
            Spacer(1, 4),
            Paragraph(
                "Latency, resilience, failure modes, validation, deployment, and monitoring are addressed as part of the design—not added after the prototype works.",
                styles["approach_body"],
            ),
        ],
        [
            Paragraph("A clean handover", styles["approach_head"]),
            Spacer(1, 4),
            Paragraph(
                "Engagements end with documentation, reproducible infrastructure and pipelines, knowledge transfer, and internal operational ownership.",
                styles["approach_body"],
            ),
        ],
    ]
    approach = Table([approach_cells], colWidths=[CONTENT_W / 3] * 3)
    approach.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LINEABOVE", (0, 0), (-1, 0), 0.55, RULE),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (0, 0), 18),
                ("RIGHTPADDING", (1, 0), (1, 0), 18),
                ("RIGHTPADDING", (2, 0), (2, 0), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 11),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
            ]
        )
    )
    story.append(approach)
    story.extend(
        [
            Spacer(1, 14),
            Paragraph(
                "Where additional specialist capacity would materially accelerate delivery, this is discussed and agreed upfront; principal oversight remains with Konstantinos.",
                styles["note"],
            ),
            PageBreak(),
        ]
    )

    # Page 3 — principal, capabilities, and contact.
    story.extend(
        section_header(
            "Konstantinos Anastasiou",
            "Principal AI/ML Consultant and Founder, Infinite Debugging",
            styles,
        )
    )
    story.append(Spacer(1, 12))

    if not profile_image.exists():
        raise FileNotFoundError(f"Missing profile image: {profile_image}")
    portrait = Image(str(profile_image), width=126, height=157.5)
    bio = [
        Paragraph(
            "I’m a principal AI/ML consultant with more than 10 years across applied research, software engineering, production ML, and R&amp;D leadership. I have taken first-generation AI systems into production and improved existing real-time services, working across engineering, operations, product, and commercial teams.",
            styles["body"],
        ),
        Spacer(1, 8),
        Paragraph(
            "That cross-functional perspective helps me connect architectural choices with operational constraints and measurable outcomes. My focus is reliable systems that internal teams can understand, operate, and develop after handover. Through Infinite Debugging, I work directly with clients from discovery and technical governance through deployment, documentation, and knowledge transfer.",
            styles["body"],
        ),
        Spacer(1, 10),
        Paragraph(
            f'{link(URL_LINKEDIN, "Connect on LinkedIn", "#8C3035")}'
            f'&nbsp;&nbsp;&nbsp;|&nbsp;&nbsp;&nbsp;'
            f'{link(URL_WEBSITE, "infinitedebugging.com", "#8C3035")}',
            styles["body_small"],
        ),
    ]
    about_table = Table([[portrait, bio]], colWidths=[126, CONTENT_W - 126])
    about_table.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ("LEFTPADDING", (1, 0), (1, 0), 20),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
            ]
        )
    )
    story.extend([about_table, Spacer(1, 26)])

    story.extend(section_header("Technical capabilities", None, styles))
    story.append(Spacer(1, 9))
    capabilities = [
        [
            Paragraph("AI, ML &amp; Optimisation", styles["cap_domain"]),
            Paragraph(
                "PyTorch, JAX, XGBoost, Reinforcement Learning, NLP, Computer Vision, Scikit-learn, Pandas, Polars.",
                styles["cap_tools"],
            ),
        ],
        [
            Paragraph("GenAI &amp; Agentic Systems", styles["cap_domain"]),
            Paragraph(
                "RAG architectures, FAISS, LangChain, CrewAI, Google ADK, OpenAI API and fine-tuning.",
                styles["cap_tools"],
            ),
        ],
        [
            Paragraph("Cloud, MLOps &amp; Data", styles["cap_domain"]),
            Paragraph(
                "AWS, Kubernetes, Docker, Terraform, MLflow, Databricks, Apache Spark, Airflow, PostgreSQL, Neo4j.",
                styles["cap_tools"],
            ),
        ],
        [
            Paragraph("Production Engineering", styles["cap_domain"]),
            Paragraph(
                "Python, Java, C++, Go, FastAPI, gRPC, distributed systems, high-throughput microservices.",
                styles["cap_tools"],
            ),
        ],
    ]
    cap_table = Table(
        [
            [
                Paragraph("Domain", styles["cap_head"]),
                Paragraph("Core technologies and tooling", styles["cap_head"]),
            ]
        ]
        + capabilities,
        colWidths=[137, CONTENT_W - 137],
    )
    cap_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), PAPER),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LINEBELOW", (0, 0), (-1, -1), 0.5, RULE),
                ("LEFTPADDING", (0, 0), (0, -1), 8),
                ("LEFTPADDING", (1, 0), (1, -1), 10),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, 0), 6),
                ("BOTTOMPADDING", (0, 0), (-1, 0), 6),
                ("TOPPADDING", (0, 1), (-1, -1), 8),
                ("BOTTOMPADDING", (0, 1), (-1, -1), 8),
            ]
        )
    )
    story.extend(
        [
            cap_table,
            Spacer(1, 8),
            Paragraph(
                "Tooling is selected to fit your existing stack and operational needs, rather than imposing a preferred toolkit.",
                styles["note"],
            ),
            Spacer(1, 24),
        ]
    )

    cta_small = Table(
        [
            [
                Paragraph(
                    link(
                        URL_CALENDLY,
                        "Book a 30-minute technical call",
                        "#8C3035",
                    ),
                    styles["contact_cta"],
                )
            ]
        ],
        colWidths=[167],
        rowHeights=[31],
    )
    cta_small.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), WHITE),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
            ]
        )
    )

    contact_left = [
        Paragraph("Discuss your AI roadmap or production bottleneck", styles["contact_title"]),
        Spacer(1, 5),
        Paragraph(
            "Book a 30-minute technical call to review your current architecture, examine a stalled initiative, or assess an upcoming project.",
            styles["contact_body"],
        ),
    ]
    details = (
        f'Email&nbsp; {link(URL_EMAIL, "kostas@infinitedebugging.com", "#FFFFFF")}'
        f'&nbsp;&nbsp;&nbsp;|&nbsp;&nbsp;&nbsp;'
        f"Belfast, Northern Ireland, UK"
        f'&nbsp;&nbsp;&nbsp;|&nbsp;&nbsp;&nbsp;'
        f"Remote and UK/EU delivery"
    )
    contact_table = Table(
        [
            [contact_left, cta_small],
            [Paragraph(details, styles["contact_details"]), ""],
        ],
        colWidths=[CONTENT_W - 208, 208],
    )
    contact_table.setStyle(
        TableStyle(
            [
                ("SPAN", (0, 1), (1, 1)),
                ("BACKGROUND", (0, 0), (-1, -1), OXBLOOD),
                ("VALIGN", (0, 0), (-1, 0), "MIDDLE"),
                ("VALIGN", (0, 1), (-1, 1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 18),
                ("RIGHTPADDING", (0, 0), (-1, -1), 18),
                ("TOPPADDING", (0, 0), (-1, 0), 17),
                ("BOTTOMPADDING", (0, 0), (-1, 0), 12),
                ("TOPPADDING", (0, 1), (-1, 1), 2),
                ("BOTTOMPADDING", (0, 1), (-1, 1), 16),
            ]
        )
    )
    story.append(contact_table)
    return story


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT,
        help=f"Destination PDF (default: {DEFAULT_OUTPUT})",
    )
    parser.add_argument(
        "--logo",
        type=Path,
        default=DEFAULT_LOGO,
        help="High-resolution PNG derived from static/logo.svg",
    )
    parser.add_argument(
        "--profile-image",
        type=Path,
        default=DEFAULT_PROFILE_IMAGE,
        help="Cropped 4:5 portrait JPEG",
    )
    parser.add_argument(
        "--fonts-dir",
        type=Path,
        default=FONT_DIR,
        help="Directory containing the IBM Plex Sans TTF files",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    output = args.output.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    register_fonts(args.fonts_dir.resolve())
    styles = build_styles()

    doc = BaseDocTemplate(
        str(output),
        pagesize=A4,
        leftMargin=MARGIN_X,
        rightMargin=MARGIN_X,
        topMargin=0,
        bottomMargin=0,
        title=PAGE_TITLE,
        author=AUTHOR,
        subject=SUBJECT,
        creator="Infinite Debugging PDF generator (ReportLab)",
    )

    first_frame = Frame(
        MARGIN_X,
        BOTTOM_MARGIN,
        CONTENT_W,
        FIRST_FRAME_TOP - BOTTOM_MARGIN,
        leftPadding=0,
        rightPadding=0,
        topPadding=0,
        bottomPadding=0,
        id="first",
    )
    later_frame = Frame(
        MARGIN_X,
        BOTTOM_MARGIN,
        CONTENT_W,
        LATER_FRAME_TOP - BOTTOM_MARGIN,
        leftPadding=0,
        rightPadding=0,
        topPadding=0,
        bottomPadding=0,
        id="later",
    )

    logo = args.logo.resolve()
    if not logo.exists():
        raise FileNotFoundError(f"Missing print logo: {logo}")

    doc.addPageTemplates(
        [
            PageTemplate(
                id="First",
                frames=[first_frame],
                onPage=lambda c, d: draw_first_header(c, d, logo),
            ),
            PageTemplate(
                id="Later",
                frames=[later_frame],
                onPage=lambda c, d: draw_later_header(c, d, logo),
            ),
        ]
    )

    story = build_story(styles, logo, args.profile_image.resolve())
    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Generated {output}")


if __name__ == "__main__":
    main()
