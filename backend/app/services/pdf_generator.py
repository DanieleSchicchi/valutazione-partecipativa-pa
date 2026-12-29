import io
from datetime import datetime
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY, TA_RIGHT
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    HRFlowable,
    KeepTogether
)
from app.core.config import settings

PHASE_METADATA_PA = {
    1: {
        "title": "Scelta della prestazione erogata da sottomettere a valutazione partecipativa",
        "pa_context": (
            "Individuazione amministrativa del servizio pubblico a rilevanza esterna erogato dalla struttura "
            "dell'Ente, motivazione della scelta strategica e definizione del perimetro di utenza interessato."
        )
    },
    2: {
        "title": "Mapping degli stakeholders",
        "pa_context": (
            "Ricognizione metodologica e mappatura dei portatori di interesse (cittadini, imprese, "
            "associazioni di categoria, ordini professionali, organizzazioni sindacali ed enti del Terzo Settore) "
            "coinvolti nel processo di erogazione e fruizione della prestazione."
        )
    },
    3: {
        "title": "Focus group con gli stakeholders",
        "pa_context": (
            "Attività di consultazione e partecipazione attiva mediante tavoli tecnici e incontri di focus group "
            "finalizzati all'ascolto strutturato, alla rilevazione dei fabbisogni e all'emersione delle criticità "
            "procedimentali o organizzative."
        )
    },
    4: {
        "title": "Implementazione dei miglioramenti delle criticità emersi dagli incontri",
        "pa_context": (
            "Definizione e attuazione delle misure correttive, di semplificazione amministrativa, "
            "reingegnerizzazione dei processi o digitalizzazione adottate dalla struttura competente per "
            "superare le criticità rilevate in sede di confronto partecipativo."
        )
    },
    5: {
        "title": "Customer satisfaction",
        "pa_context": (
            "Misurazione del grado di soddisfazione dell'utenza esterna e verifica dell'impatto generato "
            "dalle azioni di miglioramento sul livello qualitativo del servizio pubblico erogato."
        )
    }
}


def _safe_hex_color(hex_val: str, fallback: str) -> colors.Color:
    try:
        return colors.HexColor(hex_val)
    except Exception:
        return colors.HexColor(fallback)


def format_status_pa(status: str) -> str:
    if status == "COMPLETATA":
        return "COMPLETATA"
    if status == "IN_CORSO":
        return "IN CORSO DI ATTUAZIONE"
    if status == "TRASMESSO":
        return "TRASMESSA E CONCLUSA"
    return "NON AVVIATA"


def build_pa_final_report_text(ev, referents=None) -> str:
    """
    Genera il testo formale PA della Relazione Finale e Sintesi Consolidata,
    riportando fedelmente ed esattamente quanto scritto dai referenti per ciascuna delle 5 fasi.
    """
    year = ev.campaign.year if ev.campaign else datetime.now().year
    start_str = ev.campaign.start_date.strftime("%d/%m/%Y") if (ev.campaign and ev.campaign.start_date) else f"01/01/{year}"
    end_str = ev.campaign.end_date.strftime("%d/%m/%Y") if (ev.campaign and ev.campaign.end_date) else f"31/12/{year}"
    dept_name = ev.department.name if ev.department else "Struttura Organizzativa"
    dept_code = ev.department.code if ev.department else "N/D"
    service_name = ev.service_name.strip() if ev.service_name and ev.service_name.strip() else "In corso di individuazione"
    service_desc = ev.service_description.strip() if ev.service_description and ev.service_description.strip() else "Articolazione Competente"
    now_str = datetime.now().strftime("%d/%m/%Y %H:%M")

    phases_map = {p.phase_number: p for p in (ev.phases or [])}
    completed_count = sum(1 for p in (ev.phases or []) if p.status == "COMPLETATA")

    header_lines = [settings.ORG_NAME.upper()]
    if settings.ORG_SUBTITLE and settings.ORG_SUBTITLE.strip():
        header_lines.append(settings.ORG_SUBTITLE.strip())
    if settings.ORG_OFFICE and settings.ORG_OFFICE.strip():
        header_lines.append(settings.ORG_OFFICE.strip())

    lines = [
        *header_lines,
        "=" * 78,
        f"RELAZIONE FINALE DI VALUTAZIONE PARTECIPATIVA E SINTESI CONSOLIDATA - ANNO {year}",
        f"(Ciclo Annuale della Performance: {start_str} - {end_str})",
        "=" * 78,
        "",
        "1. INQUADRAMENTO AMMINISTRATIVO DELLA STRUTTURA",
        "-" * 78,
        f"STRUTTURA / DIPARTIMENTO: {dept_name} [{dept_code}]",
        f"UFFICIO / SERVIZIO COMPETENTE: {service_desc}",
        f"PRESTAZIONE EROGATA OGGETTO DI VALUTAZIONE: {service_name}",
        f"STATO DEL PROCEDIMENTO: {format_status_pa(ev.status)} (Avanzamento: {ev.progress_percentage or 0}%)",
        f"DATA DI GENERAZIONE DEL DOCUMENTO: {now_str}",
    ]

    if referents:
        ref_names = ", ".join(
            f"{r.full_name} ({r.job_title or 'Referente'})" for r in referents
        )
        lines.append(f"REFERENTI DESIGNATI: {ref_names}")

    lines.extend([
        "",
        "2. RENDICONTAZIONE ANALITICA DELLE 5 FASI PROCEDIMENTALI",
        "-" * 78,
        ""
    ])

    for p_num in range(1, 6):
        p = phases_map.get(p_num)
        meta = PHASE_METADATA_PA[p_num]
        status_label = (
            "Completata" if p and p.status == "COMPLETATA"
            else ("In corso" if p and p.status == "IN_CORSO" else "Non avviata")
        )
        content = (
            p.content.strip()
            if p and p.content and p.content.strip()
            else "Nessuna informazione o operato inserito per questa fase."
        )

        lines.append(f"FASE {p_num}: {meta['title'].upper()}")
        lines.append(f"Inquadramento procedimentale: {meta['pa_context']}")
        lines.append(f"Stato di attuazione: {status_label}")
        lines.append("-" * 78)
        lines.append(content)
        lines.append("")

    lines.extend([
        "=" * 78,
        "3. SINTESI CONSOLIDATA DEL CICLO ANNUALE",
        "-" * 78,
        f"Fasi procedimentali completate: {completed_count} su 5 (Avanzamento complessivo: {ev.progress_percentage or 0}%).",
        ""
    ])

    return "\n".join(lines)


def _draw_page_decorations(canvas, doc):
    """Draws institutional header line and footer with page numbering on every page."""
    canvas.saveState()
    page_width, page_height = A4

    # Top thin institutional color bar (Tricolore + Ente accent)
    bar_y = page_height - 10 * mm
    seg_w = (page_width - 30 * mm) / 5.0
    start_x = 15 * mm

    bar_colors = [
        colors.HexColor("#008C45"),  # Verde Italia
        colors.HexColor("#E2E8F0"),  # Bianco/Grigio tenue
        colors.HexColor("#CD212A"),  # Rosso Italia
        _safe_hex_color(settings.ACCENT_COLOR, "#F59E0B"),
        _safe_hex_color(settings.PRIMARY_DARK_COLOR, "#004080"),
    ]
    for i, c in enumerate(bar_colors):
        canvas.setFillColor(c)
        canvas.rect(start_x + i * seg_w, bar_y, seg_w, 1.5 * mm, stroke=0, fill=1)

    # Footer
    footer_y = 11 * mm
    canvas.setStrokeColor(colors.HexColor("#CBD5E1"))
    canvas.setLineWidth(0.5)
    canvas.line(15 * mm, footer_y + 4 * mm, page_width - 15 * mm, footer_y + 4 * mm)

    canvas.setFont("Helvetica", 7.5)
    canvas.setFillColor(colors.HexColor("#64748B"))
    footer_parts = [settings.ORG_NAME]
    if settings.ORG_SUBTITLE and settings.ORG_SUBTITLE.strip():
        footer_parts.append(settings.ORG_SUBTITLE.strip())
    footer_left = " - ".join(footer_parts)
    if settings.ORG_EMAIL and settings.ORG_EMAIL.strip():
        footer_left += f" | {settings.ORG_EMAIL.strip()}"

    canvas.drawString(15 * mm, footer_y, footer_left)
    canvas.drawRightString(
        page_width - 15 * mm,
        footer_y,
        f"Pagina {doc.page}"
    )
    canvas.restoreState()


def generate_evaluation_pdf_bytes(ev, referents=None) -> bytes:
    """
    Genera un unico documento PDF ufficiale in formato A4 contenente la
    Relazione Finale e Sintesi Consolidata di Valutazione Partecipativa per la PA,
    con le firme dei referenti della struttura e uno spazio firma aggiuntivo.
    """
    buffer = io.BytesIO()
    author_label = f"{settings.ORG_NAME} - {settings.ORG_SUBTITLE}" if settings.ORG_SUBTITLE else settings.ORG_NAME
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=16 * mm,
        rightMargin=16 * mm,
        topMargin=16 * mm,
        bottomMargin=20 * mm,
        title=f"Relazione Finale Valutazione Partecipativa - {ev.department.code if ev.department else ''}",
        author=author_label
    )

    styles = getSampleStyleSheet()
    primary_dark = _safe_hex_color(settings.PRIMARY_DARK_COLOR, "#004080")

    # Custom PA Styles
    style_inst_top = ParagraphStyle(
        "InstTop",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=10,
        leading=13,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#0F172A"),
        spaceAfter=1
    )
    style_inst_sub = ParagraphStyle(
        "InstSub",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=8.5,
        leading=11,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#334155"),
        spaceAfter=1
    )
    style_doc_title = ParagraphStyle(
        "DocTitle",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=13,
        leading=16,
        alignment=TA_CENTER,
        textColor=primary_dark,
        spaceBefore=6,
        spaceAfter=3
    )
    style_doc_subtitle = ParagraphStyle(
        "DocSubtitle",
        parent=styles["Normal"],
        fontName="Helvetica-Oblique",
        fontSize=8,
        leading=11,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#475569"),
        spaceAfter=8
    )
    style_section_heading = ParagraphStyle(
        "SectionHeading",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=10,
        leading=13,
        textColor=primary_dark,
        spaceBefore=10,
        spaceAfter=4
    )
    style_phase_title = ParagraphStyle(
        "PhaseTitle",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=9.5,
        leading=12.5,
        textColor=colors.HexColor("#0F172A")
    )
    style_phase_context = ParagraphStyle(
        "PhaseContext",
        parent=styles["Normal"],
        fontName="Helvetica-Oblique",
        fontSize=8,
        leading=11,
        textColor=colors.HexColor("#475569"),
        spaceAfter=4
    )
    style_phase_content = ParagraphStyle(
        "PhaseContent",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9,
        leading=13.5,
        alignment=TA_LEFT,
        textColor=colors.HexColor("#0F172A")
    )
    style_phase_empty = ParagraphStyle(
        "PhaseEmpty",
        parent=styles["Normal"],
        fontName="Helvetica-Oblique",
        fontSize=8.5,
        leading=12,
        textColor=colors.HexColor("#64748B")
    )
    style_meta_label = ParagraphStyle(
        "MetaLabel",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=7.5,
        leading=10,
        textColor=colors.HexColor("#475569")
    )
    style_meta_val = ParagraphStyle(
        "MetaVal",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=8.5,
        leading=11.5,
        textColor=colors.HexColor("#0F172A")
    )
    style_sig_header = ParagraphStyle(
        "SigHeader",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=8.5,
        leading=11,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#0F172A")
    )
    style_sig_person = ParagraphStyle(
        "SigPerson",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=8,
        leading=10.5,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#334155")
    )

    story = []

    year = ev.campaign.year if ev.campaign else datetime.now().year
    start_str = ev.campaign.start_date.strftime("%d/%m/%Y") if (ev.campaign and ev.campaign.start_date) else f"01/01/{year}"
    end_str = ev.campaign.end_date.strftime("%d/%m/%Y") if (ev.campaign and ev.campaign.end_date) else f"31/12/{year}"
    dept_name = escape(ev.department.name if ev.department else "Struttura Organizzativa")
    dept_code = escape(ev.department.code if ev.department else "N/D")
    service_name_raw = ev.service_name.strip() if ev.service_name and ev.service_name.strip() else "In corso di individuazione"
    service_name = escape(service_name_raw)
    service_desc_raw = ev.service_description.strip() if ev.service_description and ev.service_description.strip() else "Articolazione Competente"
    service_desc = escape(service_desc_raw)
    status_str = format_status_pa(ev.status)
    progress = ev.progress_percentage or 0

    if ev.is_submitted and ev.submitted_at:
        date_label = "Data di Trasmissione Formale"
        date_val = ev.submitted_at.strftime("%d/%m/%Y %H:%M")
    else:
        date_label = "Data di Estrazione Ufficiale"
        date_val = datetime.now().strftime("%d/%m/%Y %H:%M")

    # 1. INTESTAZIONE ISTITUZIONALE
    story.append(Paragraph(escape(settings.ORG_NAME.upper()), style_inst_top))
    if settings.ORG_SUBTITLE and settings.ORG_SUBTITLE.strip():
        story.append(Paragraph(escape(settings.ORG_SUBTITLE.strip().upper()), style_inst_sub))
    if settings.ORG_OFFICE and settings.ORG_OFFICE.strip():
        story.append(Paragraph(escape(settings.ORG_OFFICE.strip()), style_inst_sub))

    story.append(
        Paragraph(
            "RELAZIONE FINALE E SINTESI CONSOLIDATA<br/>DI VALUTAZIONE PARTECIPATIVA",
            style_doc_title
        )
    )
    subtitle_text = f"Ciclo Annuale della Performance {year} ({start_str} – {end_str})"
    if settings.ORG_REGULATORY_REF and settings.ORG_REGULATORY_REF.strip():
        subtitle_text += f" • {escape(settings.ORG_REGULATORY_REF.strip())}"
    story.append(Paragraph(subtitle_text, style_doc_subtitle))
    story.append(HRFlowable(width="100%", thickness=1.2, color=primary_dark, spaceAfter=8))

    # 2. SEZIONE I - INQUADRAMENTO AMMINISTRATIVO E ANAGRAFICA STRUTTURA
    story.append(Paragraph("SEZIONE I — INQUADRAMENTO AMMINISTRATIVO E ANAGRAFICA DELLA STRUTTURA", style_section_heading))

    meta_data = [
        [
            Paragraph("STRUTTURA / DIPARTIMENTO", style_meta_label),
            Paragraph(f"<b>{dept_name}</b> [Cod. {dept_code}]", style_meta_val),
            Paragraph("ANNUALITÀ DI ESERCIZIO", style_meta_label),
            Paragraph(f"<b>Anno {year}</b> ({start_str} – {end_str})", style_meta_val),
        ],
        [
            Paragraph("PRESTAZIONE SOTTOPOSTA A VALUTAZIONE", style_meta_label),
            Paragraph(f"<b>{service_name}</b>", style_meta_val),
            Paragraph("UFFICIO / SERVIZIO COMPETENTE", style_meta_label),
            Paragraph(service_desc, style_meta_val),
        ],
        [
            Paragraph("STATO DEL PROCEDIMENTO", style_meta_label),
            Paragraph(f"<b>{status_str}</b> (Avanzamento: {progress}%)", style_meta_val),
            Paragraph(date_label.upper(), style_meta_label),
            Paragraph(date_val, style_meta_val),
        ]
    ]

    meta_table = Table(meta_data, colWidths=[38 * mm, 55 * mm, 38 * mm, 47 * mm])
    meta_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F8FAFC")),
        ("BOX", (0, 0), (-1, -1), 0.75, colors.HexColor("#CBD5E1")),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(meta_table)
    story.append(Spacer(1, 5))

    # Referents table inside Section I
    if referents and len(referents) > 0:
        ref_rows = [[
            Paragraph("REFERENTI DESIGNATI", style_meta_label),
            Paragraph("QUALIFICA / INCARICO", style_meta_label),
            Paragraph("RECAPITI ISTITUZIONALI", style_meta_label),
        ]]
        for r in referents:
            r_name = escape(r.full_name or "")
            r_job = escape(r.job_title or "Referente per la Valutazione Partecipativa")
            r_contact = f"Email: {escape(r.email or '')}"
            if getattr(r, "phone", None):
                r_contact += f" | Tel: {escape(r.phone)}"
            ref_rows.append([
                Paragraph(f"<b>{r_name}</b>", style_meta_val),
                Paragraph(r_job, style_meta_val),
                Paragraph(r_contact, style_meta_val),
            ])
        ref_table = Table(ref_rows, colWidths=[52 * mm, 54 * mm, 72 * mm])
        ref_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#EFF6FF")),
            ("BACKGROUND", (0, 1), (-1, -1), colors.white),
            ("BOX", (0, 0), (-1, -1), 0.75, colors.HexColor("#CBD5E1")),
            ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ]))
        story.append(ref_table)
        story.append(Spacer(1, 6))

    # 3. SEZIONE II - RENDICONTAZIONE ANALITICA DELLE 5 FASI
    story.append(Paragraph("SEZIONE II — RENDICONTAZIONE ISTRUTTORIA DELLE 5 FASI PROCEDIMENTALI", style_section_heading))

    phases_map = {p.phase_number: p for p in (ev.phases or [])}

    for p_num in range(1, 6):
        p = phases_map.get(p_num)
        meta = PHASE_METADATA_PA[p_num]
        p_status = p.status if p else "NON_AVVIATA"
        p_status_label = format_status_pa(p_status)

        if p_status == "COMPLETATA":
            badge_bg = colors.HexColor("#DCFCE7")
            badge_fg = "#166534"
        elif p_status == "IN_CORSO":
            badge_bg = colors.HexColor("#FEF3C7")
            badge_fg = "#92400E"
        else:
            badge_bg = colors.HexColor("#F1F5F9")
            badge_fg = "#475569"

        raw_content = p.content.strip() if (p and p.content and p.content.strip()) else ""
        if raw_content:
            formatted_content = escape(raw_content).replace("\n", "<br/>")
            content_para = Paragraph(formatted_content, style_phase_content)
        else:
            content_para = Paragraph(
                "Nessuna attività o relazione istruttoria registrata per la presente fase alla data di generazione del documento.",
                style_phase_empty
            )

        updated_str = (
            f"Ultimo aggiornamento istruttorio: {p.updated_at.strftime('%d/%m/%Y %H:%M')}"
            if (p and p.updated_at) else ""
        )

        header_row = [
            Paragraph(f"<b>FASE {p_num} — {escape(meta['title'].upper())}</b>", style_phase_title),
            Paragraph(
                f"<font color='{badge_fg}'><b>{p_status_label}</b></font>",
                ParagraphStyle("Badge", parent=style_meta_label, alignment=TA_RIGHT)
            )
        ]

        context_text = f"<b>Inquadramento P.A.:</b> {escape(meta['pa_context'])}"
        if updated_str:
            context_text += f" <i>({updated_str})</i>"

        phase_rows = [
            header_row,
            [Paragraph(context_text, style_phase_context), ""],
            [content_para, ""]
        ]

        phase_table = Table(phase_rows, colWidths=[136 * mm, 42 * mm])
        phase_table.setStyle(TableStyle([
            ("SPAN", (0, 1), (1, 1)),
            ("SPAN", (0, 2), (1, 2)),
            ("BACKGROUND", (0, 0), (0, 0), colors.HexColor("#F1F5F9")),
            ("BACKGROUND", (1, 0), (1, 0), badge_bg),
            ("BACKGROUND", (0, 1), (1, 1), colors.HexColor("#F8FAFC")),
            ("BACKGROUND", (0, 2), (1, 2), colors.white),
            ("BOX", (0, 0), (-1, -1), 0.75, colors.HexColor("#CBD5E1")),
            ("LINEBELOW", (0, 0), (-1, 0), 0.5, colors.HexColor("#CBD5E1")),
            ("LINEBELOW", (0, 1), (-1, 1), 0.5, colors.HexColor("#E2E8F0")),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, 0), 5),
            ("BOTTOMPADDING", (0, 0), (-1, 0), 5),
            ("TOPPADDING", (0, 1), (-1, 1), 4),
            ("BOTTOMPADDING", (0, 1), (-1, 1), 4),
            ("TOPPADDING", (0, 2), (-1, 2), 7),
            ("BOTTOMPADDING", (0, 2), (-1, 2), 7),
            ("LEFTPADDING", (0, 0), (-1, -1), 7),
            ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ]))

        story.append(KeepTogether([phase_table, Spacer(1, 6)]))

    # 4. SEZIONE III - SINTESI CONSOLIDATA ED ESITO DEL CICLO ANNUALE
    story.append(Paragraph("SEZIONE III — SINTESI CONSOLIDATA ED ESITO DEL CICLO ANNUALE", style_section_heading))

    summary_rows = [[
        Paragraph("FASE PROCEDIMENTALE", style_meta_label),
        Paragraph("STATO DI ATTUAZIONE", style_meta_label),
        Paragraph("ESITO RENDICONTAZIONE", style_meta_label),
    ]]
    for p_num in range(1, 6):
        p = phases_map.get(p_num)
        has_text = bool(p and p.content and p.content.strip())
        st_lbl = format_status_pa(p.status if p else "NON_AVVIATA")
        summary_rows.append([
            Paragraph(f"<b>Fase {p_num}</b> — {escape(PHASE_METADATA_PA[p_num]['title'])}", style_meta_val),
            Paragraph(st_lbl, style_meta_val),
            Paragraph("Relazione istruttoria acquisita" if has_text else "In attesa di compilazione", style_meta_val),
        ])

    summary_table = Table(summary_rows, colWidths=[92 * mm, 42 * mm, 44 * mm])
    summary_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#EFF6FF")),
        ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#F8FAFC")),
        ("BOX", (0, 0), (-1, -1), 0.75, colors.HexColor("#CBD5E1")),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(summary_table)
    story.append(Spacer(1, 6))

    # Eventuali note di coordinamento
    if ev.notes and len(ev.notes) > 0:
        story.append(Spacer(1, 4))
        story.append(Paragraph("<b>Annotazioni Istruttorie della Struttura di Coordinamento:</b>", style_meta_label))
        for note in ev.notes:
            n_date = note.created_at.strftime("%d/%m/%Y") if note.created_at else ""
            n_phase = f" (Fase {note.phase_number})" if note.phase_number else ""
            story.append(
                Paragraph(
                    f"• <i>[{n_date}{n_phase}]</i>: {escape(note.content or '')}",
                    style_meta_val
                )
            )

    # 5. SEZIONE IV - SOTTOSCRIZIONI DEL DOCUMENTO
    story.append(Spacer(1, 14))

    ref_sig_elements = [
        Paragraph("<b>I Referenti della Struttura</b>", style_sig_header),
        Paragraph(f"<i>({dept_name})</i>", style_sig_person),
        Spacer(1, 10)
    ]

    if referents and len(referents) > 0:
        for r in referents:
            r_name = escape(r.full_name or "")
            r_job = escape(r.job_title or "Referente")
            ref_sig_elements.append(Paragraph(f"<b>{r_name}</b> — {r_job}", style_sig_person))
            ref_sig_elements.append(Spacer(1, 14))
            ref_sig_elements.append(Paragraph("________________________________________", style_sig_person))
            ref_sig_elements.append(Spacer(1, 8))
    else:
        ref_sig_elements.append(Spacer(1, 18))
        ref_sig_elements.append(Paragraph("________________________________________", style_sig_person))

    blank_sig_elements = [
        Paragraph("&nbsp;", style_sig_header),
        Paragraph("&nbsp;", style_sig_person),
        Spacer(1, 28),
        Paragraph("________________________________________", style_sig_person),
    ]

    sig_table = Table(
        [[ref_sig_elements, blank_sig_elements]],
        colWidths=[89 * mm, 89 * mm]
    )
    sig_table.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LINEABOVE", (0, 0), (-1, 0), 1, colors.HexColor("#0F172A")),
        ("TOPPADDING", (0, 0), (-1, -1), 10),
    ]))

    story.append(KeepTogether([sig_table]))

    doc.build(story, onFirstPage=_draw_page_decorations, onLaterPages=_draw_page_decorations)
    pdf_bytes = buffer.getvalue()
    buffer.close()
    return pdf_bytes
