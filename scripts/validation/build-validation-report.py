from __future__ import annotations

import sys
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
DOC_DEPENDENCIES = REPOSITORY_ROOT / ".runtime" / "doc-deps"
sys.path.insert(0, str(DOC_DEPENDENCIES))

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Polygon
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

OUTPUT_DIR = REPOSITORY_ROOT / "docs" / "validation"
ASSET_DIR = OUTPUT_DIR / "diagrams"
OUTPUT_PATH = OUTPUT_DIR / "Plan_de_Pruebas_RocketChat_Transcript_PDF.docx"

BLUE = "#2E74B5"
DARK_BLUE = "#1F4D78"
NAVY = "#17324D"
LIGHT_BLUE = "#E8EEF5"
LIGHT_GRAY = "#F2F4F7"
MID_GRAY = "#667085"
GREEN = "#167A5B"
RED = "#A33A3A"
GOLD = "#8A6500"
WHITE = "#FFFFFF"
BLACK = "#1D2939"

PAGE_WIDTH_DXA = 9360
TABLE_INDENT_DXA = 120
CELL_MARGIN_DXA = {"top": 80, "bottom": 80, "start": 120, "end": 120}


def add_arrow(ax, start, end, label=None, label_offset=(0, 0), color=NAVY, connectionstyle="arc3"):
    arrow = FancyArrowPatch(
        start,
        end,
        arrowstyle="-|>",
        mutation_scale=18,
        linewidth=1.8,
        color=color,
        connectionstyle=connectionstyle,
        shrinkA=4,
        shrinkB=4,
    )
    ax.add_patch(arrow)
    if label:
        x = (start[0] + end[0]) / 2 + label_offset[0]
        y = (start[1] + end[1]) / 2 + label_offset[1]
        ax.text(x, y, label, ha="center", va="center", fontsize=9, color=color, fontweight="bold")


def add_routed_arrow(ax, points, color=NAVY, linestyle="-"):
    for start, end in zip(points[:-2], points[1:-1]):
        ax.plot([start[0], end[0]], [start[1], end[1]], color=color, linewidth=1.8, linestyle=linestyle)
    add_arrow(ax, points[-2], points[-1], color=color)


def add_box(ax, center, text, width=2.5, height=0.72, fill=LIGHT_BLUE, edge=BLUE, fontsize=9):
    x, y = center
    box = FancyBboxPatch(
        (x - width / 2, y - height / 2),
        width,
        height,
        boxstyle="round,pad=0.03,rounding_size=0.08",
        linewidth=1.7,
        edgecolor=edge,
        facecolor=fill,
    )
    ax.add_patch(box)
    ax.text(x, y, text, ha="center", va="center", fontsize=fontsize, color=BLACK, wrap=True)
    return box


def add_terminal(ax, center, text, width=2.2, height=0.62, fill="#EAF6F0", edge=GREEN):
    x, y = center
    box = FancyBboxPatch(
        (x - width / 2, y - height / 2),
        width,
        height,
        boxstyle="round,pad=0.03,rounding_size=0.3",
        linewidth=1.7,
        edgecolor=edge,
        facecolor=fill,
    )
    ax.add_patch(box)
    ax.text(x, y, text, ha="center", va="center", fontsize=9, color=BLACK, fontweight="bold")
    return box


def add_decision(ax, center, text, width=2.8, height=1.2, fill="#FFF8E1", edge=GOLD, fontsize=9):
    x, y = center
    points = [
        (x, y + height / 2),
        (x + width / 2, y),
        (x, y - height / 2),
        (x - width / 2, y),
    ]
    diamond = Polygon(points, closed=True, linewidth=1.8, edgecolor=edge, facecolor=fill)
    ax.add_patch(diamond)
    ax.text(x, y, text, ha="center", va="center", fontsize=fontsize, color=BLACK, wrap=True)
    return diamond


def save_figure(fig, name):
    ASSET_DIR.mkdir(parents=True, exist_ok=True)
    path = ASSET_DIR / name
    fig.savefig(path, dpi=220, bbox_inches="tight", facecolor=WHITE)
    plt.close(fig)
    return path


def build_architecture_diagram():
    fig, ax = plt.subplots(figsize=(12, 6.8))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 7)
    ax.axis("off")

    nodes = [
        ((1.4, 5.65), "Cliente web\nAcción Transcript PDF", "#EEF4FF", BLUE),
        ((4.35, 5.65), "API REST\nPermiso, licencia y acceso", "#EEF4FF", BLUE),
        ((7.35, 5.65), "Caso de uso\nrequestPdfTranscript", "#FFF8E1", GOLD),
        ((6.0, 4.05), "Modo normal\nQueueWorker", "#EAF6F0", GREEN),
        ((9.0, 4.05), "TEST_MODE\nworkOnPdf directo", "#EAF6F0", GREEN),
        ((7.5, 2.55), "OmnichannelTranscript\nObtiene y prepara datos", "#F3F0FF", "#6941C6"),
        ((10.4, 1.05), "PdfWorker\nRenderiza documento", "#F3F0FF", "#6941C6"),
        ((7.5, 1.05), "Upload Service\nGuarda y adjunta PDF", "#EEF4FF", BLUE),
        ((4.6, 1.05), "Usuario y sala\nReciben el archivo", "#EAF6F0", GREEN),
    ]
    for center, text, fill, edge in nodes:
        add_box(ax, center, text, width=2.25, height=0.82, fill=fill, edge=edge, fontsize=8.7)

    add_arrow(ax, (2.53, 5.65), (3.18, 5.65))
    add_arrow(ax, (5.48, 5.65), (6.18, 5.65))
    add_arrow(ax, (6.95, 5.25), (6.25, 4.48), label="No", label_offset=(-0.25, 0.05))
    add_arrow(ax, (7.75, 5.25), (8.75, 4.48), label="Sí", label_offset=(0.25, 0.05))
    add_arrow(ax, (6.0, 3.64), (7.05, 2.95))
    add_arrow(ax, (9.0, 3.64), (7.95, 2.95))
    add_arrow(ax, (8.35, 2.18), (10.0, 1.42))
    add_arrow(ax, (9.25, 1.05), (8.68, 1.05))
    add_arrow(ax, (6.35, 1.05), (5.73, 1.05))

    ax.text(6, 6.65, "Arquitectura de la HU: solicitud de transcript PDF", ha="center", fontsize=15, color=NAVY, fontweight="bold")
    ax.text(6, 0.25, "Fuente: elaboración propia con base en el código de Rocket.Chat.", ha="center", fontsize=8.5, color=MID_GRAY)
    add_terminal(ax, (1.75, 1.05), "Fin", width=1.25)
    add_arrow(ax, (3.47, 1.05), (2.42, 1.05))
    return save_figure(fig, "arquitectura-hu.png")


def build_flowchart():
    fig, ax = plt.subplots(figsize=(12, 9))
    ax.set_xlim(-0.65, 12.25)
    ax.set_ylim(0, 12)
    ax.axis("off")

    add_terminal(ax, (6, 11.25), "Inicio")
    add_decision(ax, (6, 9.75), "¿room.open?")
    add_box(ax, (9.8, 9.75), "Lanzar error\nroom-still-open", fill="#FDECEC", edge=RED)
    add_decision(ax, (3.4, 8.0), "¿Existe room.v?")
    add_box(ax, (0.95, 8.0), "Lanzar error\nimproper-room-state", width=1.8, fill="#FDECEC", edge=RED, fontsize=8.2)
    add_decision(ax, (6.2, 6.35), "¿Lock activo o\nPDF existente?")
    add_box(ax, (9.8, 6.35), "Registrar duplicado\ny retornar", fill=LIGHT_GRAY, edge=MID_GRAY)
    add_box(ax, (3.25, 4.75), "Registrar lock por 15 s\ny construir details", width=2.65)
    add_decision(ax, (6.0, 3.1), "¿TEST_MODE?")
    add_box(ax, (3.0, 1.55), "Encolar\nQueueWorker.queueWork", width=2.5, fill="#EAF6F0", edge=GREEN)
    add_box(ax, (9.0, 1.55), "Ejecutar\nworkOnPdf", width=2.3, fill="#EAF6F0", edge=GREEN)
    add_terminal(ax, (6.0, 0.35), "Fin", width=1.5)

    add_arrow(ax, (6, 10.94), (6, 10.36))
    add_arrow(ax, (4.6, 9.75), (4.05, 8.25), label="No / izquierda", label_offset=(-0.48, 0.2))
    add_arrow(ax, (7.4, 9.75), (8.55, 9.75), label="Sí / derecha", label_offset=(0, 0.24))
    add_arrow(ax, (2.0, 8.0), (1.87, 8.0), label="No / izquierda", label_offset=(-0.03, 0.72))
    add_arrow(ax, (4.8, 8.0), (5.55, 6.75), label="Sí / derecha", label_offset=(0.38, 0.1))
    add_arrow(ax, (4.8, 6.35), (3.55, 5.15), label="No / izquierda", label_offset=(-0.3, 0.05))
    add_arrow(ax, (7.6, 6.35), (8.55, 6.35), label="Sí / derecha", label_offset=(0, 0.25))
    add_arrow(ax, (4.25, 4.38), (5.45, 3.5))
    add_arrow(ax, (4.6, 3.1), (3.45, 1.95), label="No / izquierda", label_offset=(-0.35, 0.05))
    add_arrow(ax, (7.4, 3.1), (8.55, 1.95), label="Sí / derecha", label_offset=(0.35, 0.05))
    add_arrow(ax, (3.0, 1.18), (5.32, 0.55))
    add_arrow(ax, (9.0, 1.18), (6.68, 0.55))
    add_routed_arrow(ax, [(10.95, 9.75), (11.75, 9.75), (11.75, 0.72), (6.75, 0.48)])
    add_routed_arrow(ax, [(0.05, 8.0), (-0.35, 8.0), (-0.35, 0.72), (5.25, 0.48)])
    add_routed_arrow(ax, [(11.05, 6.35), (11.35, 6.35), (11.35, 0.82), (6.72, 0.5)])

    ax.text(6, 11.85, "Diagrama de flujo de requestPdfTranscript", ha="center", fontsize=15, color=NAVY, fontweight="bold")
    ax.text(6, -0.22, "Convención obligatoria: izquierda = No; derecha = Sí.", ha="center", fontsize=9, color=MID_GRAY)
    return save_figure(fig, "diagrama-flujo.png")


def build_control_graph():
    fig, ax = plt.subplots(figsize=(12, 8.5))
    ax.set_xlim(-0.65, 12.25)
    ax.set_ylim(-0.65, 11)
    ax.axis("off")

    add_terminal(ax, (6, 10.25), "N1 Inicio", width=1.7)
    add_decision(ax, (6, 8.9), "N2\nroom.open?", width=2.2, height=1.05)
    add_box(ax, (9.6, 8.9), "N3\nthrow room-still-open", width=2.2, fill="#FDECEC", edge=RED)
    add_decision(ax, (3.4, 7.2), "N4\n¿existe room.v?", width=2.35, height=1.05)
    add_box(ax, (0.95, 7.2), "N5\nthrow improper-\nroom-state", width=2.2, height=0.9, fill="#FDECEC", edge=RED, fontsize=7.8)
    add_decision(ax, (6.2, 5.55), "N6\n¿lock o PDF?", width=2.35, height=1.05)
    add_box(ax, (9.6, 5.55), "N7\nlog + return", width=1.9, fill=LIGHT_GRAY, edge=MID_GRAY)
    add_box(ax, (3.4, 3.95), "N8\nset lock + details", width=2.2)
    add_decision(ax, (6.0, 2.55), "N9\nTEST_MODE?", width=2.2, height=1.05)
    add_box(ax, (3.0, 1.15), "N11\nqueueWork", width=1.8, fill="#EAF6F0", edge=GREEN)
    add_box(ax, (9.0, 1.15), "N10\nworkOnPdf", width=1.8, fill="#EAF6F0", edge=GREEN)
    add_terminal(ax, (6, 0.2), "N12 Fin", width=1.7)

    add_arrow(ax, (6, 9.94), (6, 9.48))
    add_arrow(ax, (4.9, 8.9), (4.02, 7.55), label="No", label_offset=(-0.25, 0.1))
    add_arrow(ax, (7.1, 8.9), (8.48, 8.9), label="Sí", label_offset=(0, 0.23))
    add_arrow(ax, (2.2, 7.2), (1.87, 7.2), label="No", label_offset=(-0.15, 0.25))
    add_arrow(ax, (4.58, 7.2), (5.55, 5.9), label="Sí", label_offset=(0.3, 0.08))
    add_arrow(ax, (5.02, 5.55), (3.75, 4.3), label="No", label_offset=(-0.25, 0.08))
    add_arrow(ax, (7.38, 5.55), (8.62, 5.55), label="Sí", label_offset=(0, 0.24))
    add_arrow(ax, (4.1, 3.62), (5.45, 2.9))
    add_arrow(ax, (4.9, 2.55), (3.45, 1.52), label="No", label_offset=(-0.25, 0.08))
    add_arrow(ax, (7.1, 2.55), (8.55, 1.52), label="Sí", label_offset=(0.25, 0.08))
    add_arrow(ax, (3.0, 0.78), (5.3, 0.35))
    add_arrow(ax, (9.0, 0.78), (6.7, 0.35))
    add_routed_arrow(ax, [(10.7, 8.9), (11.6, 8.9), (11.6, 0.62), (6.75, 0.38)])
    add_routed_arrow(ax, [(-0.15, 7.2), (-0.42, 7.2), (-0.42, 0.62), (5.25, 0.38)])
    add_routed_arrow(ax, [(10.55, 5.55), (11.1, 5.55), (11.1, 0.72), (6.7, 0.42)])

    ax.text(6, 10.82, "Grafo de control", ha="center", fontsize=15, color=NAVY, fontweight="bold")
    ax.text(6, -0.48, "Nodos y aristas derivados directamente del código productivo.", ha="center", fontsize=8.5, color=MID_GRAY)
    return save_figure(fig, "grafo-control.png")


def build_state_diagram():
    fig, ax = plt.subplots(figsize=(12, 6.2))
    ax.set_xlim(-0.25, 12.25)
    ax.set_ylim(-0.4, 7)
    ax.axis("off")

    states = [
        ((1.3, 5.35), "Sala abierta", "#FFF8E1", GOLD),
        ((4.0, 5.35), "Sala cerrada", "#EEF4FF", BLUE),
        ((7.0, 5.35), "Solicitud bloqueada\n15 segundos", "#F3F0FF", "#6941C6"),
        ((10.3, 5.35), "PDF pendiente", "#EEF4FF", BLUE),
        ((9.5, 2.2), "PDF generado", "#EAF6F0", GREEN),
        ((6.5, 2.2), "Solicitud ignorada", LIGHT_GRAY, MID_GRAY),
        ((10.5, 0.55), "Error de generación", "#FDECEC", RED),
        ((1.3, 2.2), "Solicitud rechazada", "#FDECEC", RED),
    ]
    for center, text, fill, edge in states:
        add_box(ax, center, text, width=2.15, height=0.9, fill=fill, edge=edge, fontsize=8.5)
    add_terminal(ax, (6.0, 0.55), "Fin", width=1.4)

    add_arrow(ax, (2.38, 5.35), (2.9, 5.35), label="cerrar", label_offset=(0, 0.62))
    add_arrow(ax, (5.08, 5.35), (5.88, 5.35), label="solicitar", label_offset=(0, 0.62))
    add_arrow(ax, (8.12, 5.35), (9.2, 5.35), label="encolar / ejecutar", label_offset=(0, 0.62))
    add_arrow(ax, (10.1, 4.87), (9.65, 2.68), label="éxito", label_offset=(0.38, 0))
    add_arrow(ax, (10.65, 4.87), (10.5, 1.03), label="fallo", label_offset=(0.42, 0))
    add_arrow(ax, (6.75, 4.87), (6.55, 2.68), label="duplicado", label_offset=(0.48, 0))
    add_arrow(ax, (2.9, 5.0), (1.95, 2.65), label="solicitud inválida", label_offset=(-0.35, 0))
    add_arrow(ax, (6.55, 4.93), (4.45, 4.93), label="expira lock", label_offset=(0, -0.55), connectionstyle="arc3,rad=0.24")
    add_arrow(ax, (2.38, 2.0), (5.28, 0.78))
    add_arrow(ax, (6.5, 1.72), (6.15, 0.9))
    add_arrow(ax, (8.65, 1.87), (6.68, 0.78))
    add_arrow(ax, (9.42, 0.55), (6.72, 0.55), color=RED)

    ax.text(6, 6.55, "Transición de estados de la HU", ha="center", fontsize=15, color=NAVY, fontweight="bold")
    ax.text(
        6,
        -0.22,
        "Cada intento termina en Fin; después de expirar el lock puede iniciarse una nueva solicitud.",
        ha="center",
        fontsize=9,
        color=MID_GRAY,
    )
    return save_figure(fig, "transicion-estados.png")


def build_kpi_chart():
    labels = [
        "Unidad",
        "Cypress API",
        "Cypress seguridad/rendimiento",
        "Cypress UI/a11y/regresión",
        "Cobertura Sonar",
        "DeepEval",
    ]
    values = [100, 100, 100, 100, 94, 100]
    colors = [GREEN, BLUE, GOLD, "#6941C6", DARK_BLUE, "#167A5B"]

    fig, ax = plt.subplots(figsize=(11, 5.8))
    bars = ax.barh(labels, values, color=colors, height=0.58)
    ax.set_xlim(0, 105)
    ax.set_xlabel("Porcentaje de cumplimiento")
    ax.set_title("KPI consolidados de validacion", fontsize=15, color=NAVY, fontweight="bold")
    ax.grid(axis="x", color="#D0D5DD", linewidth=0.8, alpha=0.7)
    ax.set_axisbelow(True)
    ax.spines[["top", "right", "left"]].set_visible(False)

    for bar, value in zip(bars, values):
        ax.text(
            value - 1.5,
            bar.get_y() + bar.get_height() / 2,
            f"{value}%",
            va="center",
            ha="right",
            color=WHITE,
            fontsize=10,
            fontweight="bold",
        )

    fig.text(
        0.5,
        0.01,
        "Unidad 14/14; Cypress API 6/6; seguridad/rendimiento 4/4; UI/a11y/regresión 1/1; Sonar 94%; DeepEval 3/3.",
        ha="center",
        fontsize=8.5,
        color=MID_GRAY,
    )
    return save_figure(fig, "kpi_validacion.png")


def set_cell_margins(cell):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for margin, value in CELL_MARGIN_DXA.items():
        node = tc_mar.find(qn(f"w:{margin}"))
        if node is None:
            node = OxmlElement(f"w:{margin}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill.replace("#", ""))


def set_repeat_table_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)


def prevent_row_split(row):
    tr_pr = row._tr.get_or_add_trPr()
    cant_split = OxmlElement("w:cantSplit")
    tr_pr.append(cant_split)


def set_table_geometry(table, widths_dxa):
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    table.autofit = False
    tbl = table._tbl
    tbl_pr = tbl.tblPr

    tbl_w = tbl_pr.first_child_found_in("w:tblW")
    if tbl_w is None:
        tbl_w = OxmlElement("w:tblW")
        tbl_pr.append(tbl_w)
    tbl_w.set(qn("w:w"), str(sum(widths_dxa)))
    tbl_w.set(qn("w:type"), "dxa")

    tbl_ind = tbl_pr.first_child_found_in("w:tblInd")
    if tbl_ind is None:
        tbl_ind = OxmlElement("w:tblInd")
        tbl_pr.append(tbl_ind)
    tbl_ind.set(qn("w:w"), str(TABLE_INDENT_DXA))
    tbl_ind.set(qn("w:type"), "dxa")

    grid = tbl.tblGrid
    for child in list(grid):
        grid.remove(child)
    for width in widths_dxa:
        col = OxmlElement("w:gridCol")
        col.set(qn("w:w"), str(width))
        grid.append(col)

    for row in table.rows:
        for index, cell in enumerate(row.cells):
            width = widths_dxa[index]
            cell.width = Inches(width / 1440)
            tc_pr = cell._tc.get_or_add_tcPr()
            tc_w = tc_pr.first_child_found_in("w:tcW")
            if tc_w is None:
                tc_w = OxmlElement("w:tcW")
                tc_pr.append(tc_w)
            tc_w.set(qn("w:w"), str(width))
            tc_w.set(qn("w:type"), "dxa")
            set_cell_margins(cell)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def set_run_font(run, name="Calibri", size=11, color=BLACK, bold=None, italic=None):
    run.font.name = name
    run._element.get_or_add_rPr().rFonts.set(qn("w:ascii"), name)
    run._element.get_or_add_rPr().rFonts.set(qn("w:hAnsi"), name)
    run.font.size = Pt(size)
    run.font.color.rgb = RGBColor.from_string(color.replace("#", ""))
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic


def add_page_number(paragraph):
    run = paragraph.add_run()
    fld_char_begin = OxmlElement("w:fldChar")
    fld_char_begin.set(qn("w:fldCharType"), "begin")
    instr_text = OxmlElement("w:instrText")
    instr_text.set(qn("xml:space"), "preserve")
    instr_text.text = "PAGE"
    fld_char_end = OxmlElement("w:fldChar")
    fld_char_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_char_begin)
    run._r.append(instr_text)
    run._r.append(fld_char_end)


def configure_styles(document):
    styles = document.styles

    normal = styles["Normal"]
    normal.font.name = "Calibri"
    normal._element.rPr.rFonts.set(qn("w:ascii"), "Calibri")
    normal._element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
    normal.font.size = Pt(11)
    normal.paragraph_format.space_before = Pt(0)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.10

    heading_specs = {
        "Heading 1": (16, BLUE, 16, 8),
        "Heading 2": (13, BLUE, 12, 6),
        "Heading 3": (12, DARK_BLUE, 8, 4),
    }
    for style_name, (size, color, before, after) in heading_specs.items():
        style = styles[style_name]
        style.font.name = "Calibri"
        style._element.rPr.rFonts.set(qn("w:ascii"), "Calibri")
        style._element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor.from_string(color.replace("#", ""))
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)
        style.paragraph_format.keep_with_next = True

    for style_name in ("List Bullet", "List Number"):
        style = styles[style_name]
        style.font.name = "Calibri"
        style.font.size = Pt(11)
        style.paragraph_format.left_indent = Inches(0.5)
        style.paragraph_format.first_line_indent = Inches(-0.25)
        style.paragraph_format.space_after = Pt(8)
        style.paragraph_format.line_spacing = 1.167

    code = styles.add_style("Code Block", 1)
    code.font.name = "Consolas"
    code._element.rPr.rFonts.set(qn("w:ascii"), "Consolas")
    code._element.rPr.rFonts.set(qn("w:hAnsi"), "Consolas")
    code.font.size = Pt(8.5)
    code.paragraph_format.space_before = Pt(4)
    code.paragraph_format.space_after = Pt(6)
    code.paragraph_format.left_indent = Inches(0.18)
    code.paragraph_format.right_indent = Inches(0.18)
    code.paragraph_format.line_spacing = 1.0

    caption = styles["Caption"]
    caption.font.name = "Calibri"
    caption.font.size = Pt(9)
    caption.font.italic = True
    caption.font.color.rgb = RGBColor.from_string(MID_GRAY.replace("#", ""))
    caption.paragraph_format.space_before = Pt(4)
    caption.paragraph_format.space_after = Pt(8)
    caption.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER


def configure_sections(document):
    for section in document.sections:
        section.page_width = Inches(8.5)
        section.page_height = Inches(11)
        section.top_margin = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin = Inches(1)
        section.right_margin = Inches(1)
        section.header_distance = Inches(0.492)
        section.footer_distance = Inches(0.492)


def configure_header_footer(document):
    section = document.sections[0]
    header = section.header
    header.is_linked_to_previous = False
    p = header.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_after = Pt(0)
    set_run_font(p.add_run("ROCKET.CHAT  |  VALIDACIÓN Y VERIFICACIÓN"), size=8.5, color=MID_GRAY, bold=True)

    footer = section.footer
    footer.is_linked_to_previous = False
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p.paragraph_format.space_before = Pt(0)
    set_run_font(p.add_run("Página "), size=8.5, color=MID_GRAY)
    add_page_number(p)


def add_heading(document, text, level=1):
    return document.add_heading(text, level=level)


def add_paragraph(document, text="", bold_prefix=None, alignment=None):
    paragraph = document.add_paragraph()
    if alignment is not None:
        paragraph.alignment = alignment
    if bold_prefix and text.startswith(bold_prefix):
        set_run_font(paragraph.add_run(bold_prefix), bold=True)
        set_run_font(paragraph.add_run(text[len(bold_prefix) :]))
    else:
        set_run_font(paragraph.add_run(text))
    return paragraph


def add_bullets(document, items):
    for item in items:
        paragraph = document.add_paragraph(style="List Bullet")
        set_run_font(paragraph.add_run(item))


def add_numbered(document, items):
    numbering = document.part.numbering_part.element
    style_num_id = document.styles["List Number"].element.pPr.numPr.numId.val
    base_num = numbering.find(f".//{{{numbering.nsmap['w']}}}num[@{{{numbering.nsmap['w']}}}numId='{style_num_id}']")
    abstract_num_id = base_num.find(qn("w:abstractNumId")).get(qn("w:val"))
    next_num_id = max(int(num.get(qn("w:numId"))) for num in numbering.findall(qn("w:num"))) + 1

    num = OxmlElement("w:num")
    num.set(qn("w:numId"), str(next_num_id))
    abstract_num = OxmlElement("w:abstractNumId")
    abstract_num.set(qn("w:val"), abstract_num_id)
    num.append(abstract_num)
    level_override = OxmlElement("w:lvlOverride")
    level_override.set(qn("w:ilvl"), "0")
    start_override = OxmlElement("w:startOverride")
    start_override.set(qn("w:val"), "1")
    level_override.append(start_override)
    num.append(level_override)
    numbering.append(num)

    for item in items:
        paragraph = document.add_paragraph(style="List Number")
        num_pr = paragraph._p.get_or_add_pPr().get_or_add_numPr()
        num_pr.get_or_add_ilvl().val = 0
        num_pr.get_or_add_numId().val = next_num_id
        set_run_font(paragraph.add_run(item))


def add_callout(document, title, text, fill=LIGHT_BLUE):
    table = document.add_table(rows=1, cols=1)
    set_table_geometry(table, [PAGE_WIDTH_DXA])
    cell = table.cell(0, 0)
    set_cell_shading(cell, fill)
    paragraph = cell.paragraphs[0]
    paragraph.paragraph_format.space_after = Pt(2)
    set_run_font(paragraph.add_run(f"{title}: "), bold=True, color=NAVY)
    set_run_font(paragraph.add_run(text), color=BLACK)
    document.add_paragraph().paragraph_format.space_after = Pt(0)


def add_table(document, headers, rows, widths_dxa, trailing_space=True):
    table = document.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    set_table_geometry(table, widths_dxa)
    set_repeat_table_header(table.rows[0])
    prevent_row_split(table.rows[0])

    for index, header in enumerate(headers):
        cell = table.rows[0].cells[index]
        set_cell_shading(cell, LIGHT_GRAY)
        paragraph = cell.paragraphs[0]
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        paragraph.paragraph_format.space_after = Pt(0)
        set_run_font(paragraph.add_run(header), size=9, bold=True, color=NAVY)

    for row_data in rows:
        row = table.add_row()
        prevent_row_split(row)
        cells = row.cells
        for index, value in enumerate(row_data):
            paragraph = cells[index].paragraphs[0]
            paragraph.paragraph_format.space_after = Pt(0)
            if len(str(value)) < 22:
                paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            set_run_font(paragraph.add_run(str(value)), size=8.8, color=BLACK)
    set_table_geometry(table, widths_dxa)
    if trailing_space:
        document.add_paragraph().paragraph_format.space_after = Pt(0)
    return table


def add_code_block(document, text):
    paragraph = document.add_paragraph(style="Code Block")
    p_pr = paragraph._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), "F7F8FA")
    p_pr.append(shd)
    set_run_font(paragraph.add_run(text), name="Consolas", size=8.5, color=BLACK)
    return paragraph


def add_figure(document, path, caption, width=6.35):
    paragraph = document.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run()
    run.add_picture(str(path), width=Inches(width))
    caption_paragraph = document.add_paragraph(caption, style="Caption")
    caption_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER


def add_cover(document):
    for _ in range(5):
        document.add_paragraph()

    kicker = document.add_paragraph()
    kicker.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_run_font(kicker.add_run("PLAN DE PRUEBAS"), size=12, color=GOLD, bold=True)
    kicker.paragraph_format.space_after = Pt(16)

    title = document.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.paragraph_format.space_after = Pt(8)
    set_run_font(title.add_run("Rocket.Chat"), size=30, color=NAVY, bold=True)

    subtitle = document.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle.paragraph_format.space_after = Pt(5)
    set_run_font(subtitle.add_run("Validación y Verificación de Software"), size=16, color=DARK_BLUE, bold=True)

    hu = document.add_paragraph()
    hu.alignment = WD_ALIGN_PARAGRAPH.CENTER
    hu.paragraph_format.space_after = Pt(32)
    set_run_font(hu.add_run("HU-RC-OTP-001 · Solicitud de transcript PDF omnichannel"), size=12, color=MID_GRAY, italic=True)

    add_table(
        document,
        ["Campo", "Valor"],
        [
            ("Proyecto", "Rocket.Chat"),
            ("Versión del código", "8.6.0-develop"),
            ("Versión ejecutada en Docker", "8.0.1"),
            ("Fecha", "10/06/2026"),
            ("Materia", "Validación y Verificación de Software"),
            (
                "Equipo de pruebas",
                "Valentina Carmona Guzmán, Emanuel Gallego Cano, Dilan Urrego Ceballos y Juan Manuel Yepes Montoya",
            ),
        ],
        [2200, 7160],
    )

    document.add_paragraph()
    status = document.add_paragraph()
    status.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_run_font(
        status.add_run("Estado: versión ejecutable con CI, cobertura y Quality Gate aprobados"),
        size=10,
        color=GREEN,
        bold=True,
    )
    document.add_page_break()


def add_contents(document):
    add_heading(document, "Contenido", 1)
    items = [
        "Introducción",
        "Descripción del producto",
        "Base de pruebas",
        "Objetivos de las pruebas",
        "Alcance",
        "Enfoque y estrategia",
        "Niveles y tipos de prueba",
        "Análisis estructural de caja blanca",
        "Técnicas de caja negra",
        "Automatización, patrones y mocks",
        "Entorno y evidencia de ejecución",
        "Casos manuales y API",
        "Gherkin y Screenplay",
        "Métricas",
        "Matriz de trazabilidad",
        "Pruebas no funcionales, UX e IA",
        "Resultados, conclusiones y trabajo pendiente",
        "Gestión del documento",
        "Auditoría de cumplimiento",
    ]
    add_numbered(document, items)
    add_callout(
        document,
        "Convención de diagramas",
        "En todos los nodos de decisión, la rama izquierda representa No y la rama derecha representa Sí.",
        fill="#FFF8E1",
    )
    document.add_page_break()


def build_document():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    architecture = build_architecture_diagram()
    flowchart = build_flowchart()
    control_graph = build_control_graph()
    state_diagram = build_state_diagram()
    kpi_chart = build_kpi_chart()

    document = Document()
    configure_styles(document)
    configure_sections(document)
    configure_header_footer(document)

    add_cover(document)
    add_contents(document)

    add_heading(document, "1. Introducción", 1)
    add_paragraph(
        document,
        "Este documento adapta al proyecto Rocket.Chat el proceso de Validación y Verificación aplicado previamente a Parkontrol. "
        "El alcance se concentra en una sola historia de usuario para profundizar en arquitectura, pruebas, trazabilidad y evidencia.",
    )
    add_heading(document, "1.1 Propósito", 2)
    add_paragraph(
        document,
        "Validar que Rocket.Chat permita solicitar el transcript PDF de una conversación omnichannel cerrada, respetando permisos, "
        "licencia, estado de sala, idempotencia temporal y modo de ejecución.",
    )
    add_heading(document, "1.2 Referencias", 2)
    add_table(
        document,
        ["Referencia", "Uso"],
        [
            ("PARKONTROL (1).pdf", "Estructura del plan de pruebas de referencia."),
            ("Final Validación.pdf", "Rúbricas y actividades consolidadas."),
            ("https://docs.rocket.chat/docs/deploy-with-docker-docker-compose", "Despliegue oficial con Docker Compose."),
            ("Código local Rocket.Chat", "Fuente primaria para reglas, caminos y pruebas."),
        ],
        [3400, 5960],
    )

    add_heading(document, "2. Descripción del producto", 1)
    add_paragraph(
        document,
        "Rocket.Chat es una plataforma de comunicación open source desarrollada principalmente en TypeScript y Meteor. Incluye "
        "mensajería, colaboración, administración, integraciones y atención omnichannel.",
    )
    add_heading(document, "2.1 Contexto de la funcionalidad", 2)
    add_paragraph(
        document,
        "Los transcripts PDF permiten conservar evidencia de una conversación de soporte, compartir contexto y respaldar auditorías. "
        "La función pertenece al módulo Omnichannel Enterprise y conecta UI, API, autorización, cola, servicio de transcript y worker PDF.",
    )
    add_figure(document, architecture, "Figura 1. Arquitectura de la historia de usuario seleccionada.")

    add_heading(document, "3. Base de pruebas", 1)
    add_heading(document, "3.1 Historia de usuario", 2)
    add_callout(
        document,
        "HU-RC-OTP-001",
        "Como agente, monitor o administrador de Omnichannel, quiero solicitar el transcript PDF de una conversación cerrada "
        "para conservar evidencia auditable y compartir el historial del caso.",
    )
    add_heading(document, "3.2 Requisito funcional", 2)
    add_paragraph(
        document,
        "RF-RC-OTP-001: el sistema debe permitir solicitar la generación de un transcript PDF para una sala omnichannel cerrada, "
        "si existe visitante, el usuario tiene acceso, no existe un PDF y no hay una solicitud bloqueada durante los últimos 15 segundos.",
    )
    add_heading(document, "3.3 Reglas de negocio", 2)
    add_table(
        document,
        ["ID", "Regla", "Fuente"],
        [
            ("RN-01", "Usuario autenticado con permiso request-pdf-transcript.", "API y permisos"),
            ("RN-02", "Se requiere licencia livechat-enterprise.", "API"),
            ("RN-03", "La sala debe existir.", "API"),
            ("RN-04", "El usuario debe poder acceder a la sala.", "API"),
            ("RN-05", "La sala no puede estar abierta.", "Caso de uso"),
            ("RN-06", "La sala debe tener visitante asociado.", "Caso de uso"),
            ("RN-07", "No se duplica un PDF existente.", "Caso de uso"),
            ("RN-08", "No se repite una solicitud con lock activo.", "Caso de uso"),
            ("RN-09", "El lock expira a los 15 segundos.", "ExpiryMap"),
            ("RN-10", "TEST_MODE ejecuta workOnPdf directamente.", "Caso de uso"),
            ("RN-11", "Modo normal encola el trabajo.", "Caso de uso"),
        ],
        [950, 6000, 2410],
    )
    add_heading(document, "3.4 Criterios de aceptación", 2)
    add_table(
        document,
        ["ID", "Criterio"],
        [
            ("CA-01", "Una sala cerrada válida produce una solicitud aceptada."),
            ("CA-02", "Una sala abierta se rechaza con room-still-open."),
            ("CA-03", "Una sala sin visitante se rechaza con improper-room-state."),
            ("CA-04", "Un PDF existente evita un nuevo trabajo."),
            ("CA-05", "Una segunda solicitud dentro de 15 segundos se ignora."),
            ("CA-06", "TEST_MODE invoca workOnPdf."),
            ("CA-07", "Modo normal invoca QueueWorker.queueWork."),
        ],
        [1200, 8160],
    )

    add_heading(document, "4. Objetivos de las pruebas", 1)
    add_bullets(
        document,
        [
            "Cubrir todos los caminos independientes de requestPdfTranscript.",
            "Verificar errores esperados y ausencia de efectos secundarios.",
            "Validar idempotencia temporal y el límite exacto de 15 segundos.",
            "Verificar la selección entre ejecución directa y cola.",
            "Mantener trazabilidad entre historia, requisitos, reglas, caminos y casos.",
        ],
    )

    add_heading(document, "5. Alcance", 1)
    add_heading(document, "5.1 Incluido", 2)
    add_bullets(
        document,
        [
            "Prueba unitaria del caso de uso.",
            "Prueba E2E focalizada contra la instancia Enterprise en Docker.",
            "Suite Cypress con API, interfaz, Axe y regresión visual.",
            "Pruebas de seguridad, rendimiento e idempotencia concurrente.",
            "Validaciones Stagehand y DeepEval con modelos locales.",
            "Contrato con servicios OmnichannelTranscript y QueueWorker.",
            "Análisis de caja blanca, caja negra y caja gris.",
            "Ejecución del producto con Docker y verificación HTTP.",
            "Automatización reproducible mediante PowerShell.",
        ],
    )
    add_heading(document, "5.2 Excluido en esta versión", 2)
    add_bullets(
        document,
        [
            "Validación visual pixel a pixel del PDF.",
            "Carga sostenida distribuida en múltiples instancias.",
        ],
    )
    add_heading(document, "5.3 Restricción principal", 2)
    add_callout(
        document,
        "Capacidad del entorno local",
        "La licencia Enterprise está activa. El pipeline ejecuta Cypress con Rocket.Chat disponible, detiene "
        "temporalmente la aplicación durante SonarQube y la restaura al finalizar.",
        fill="#FFF8E1",
    )

    add_heading(document, "6. Enfoque y estrategia", 1)
    add_table(
        document,
        ["Enfoque", "Aplicación"],
        [
            ("Caja negra", "Estados de sala, visitante, PDF, lock y modo de ejecución."),
            ("Caja blanca", "Decisiones, nodos, aristas, complejidad y caminos independientes."),
            ("Caja gris", "Contrato del endpoint con conocimiento de lock, cola y servicio."),
            ("Basado en riesgos", "Prioridad para autorización, duplicados y payload de cola."),
            ("Regresión", "Reejecución del spec focalizado después de cambios."),
        ],
        [2200, 7160],
    )

    add_heading(document, "7. Niveles y tipos de prueba", 1)
    add_table(
        document,
        ["Nivel", "Aplicación"],
        [
            ("Unitario", "requestPdfTranscript con dependencias inyectadas."),
            ("Integración", "Endpoint, modelo de sala y autorización."),
            ("Sistema", "Solicitud desde UI con sala cerrada."),
            ("Aceptación", "Validación de CA-01 a CA-07."),
        ],
        [2200, 7160],
    )
    document.add_page_break()
    add_table(
        document,
        ["Tipo", "Objetivo"],
        [
            ("Funcional", "Aceptar o rechazar según las reglas."),
            ("Seguridad", "Permiso, licencia y acceso a sala."),
            ("Regresión", "Evitar cambios en lock y encolado."),
            ("Estática", "Complejidad, acoplamiento y mantenibilidad."),
            ("Rendimiento", "Latencia, concurrencia e idempotencia de solicitudes."),
        ],
        [2200, 7160],
    )

    add_heading(document, "8. Análisis estructural de caja blanca", 1)
    add_heading(document, "8.1 Código bajo análisis", 2)
    add_paragraph(
        document,
        "Ruta: apps/meteor/ee/app/livechat-enterprise/server/lib/requestPdfTranscript.ts. "
        "La refactorización conserva el contrato público y extrae una Factory con inyección de dependencias.",
    )
    add_heading(document, "8.2 Pseudocódigo", 2)
    add_code_block(
        document,
        """si room.open -> error room-still-open
si no existe room.v -> error improper-room-state
si lock activo o existe PDF -> registrar y retornar
registrar lock por 15 segundos
construir details
si TEST_MODE -> ejecutar workOnPdf
si no -> encolar queueWork""",
    )
    add_heading(document, "8.3 Diagrama de flujo", 2)
    add_figure(document, flowchart, "Figura 2. Diagrama de flujo. Izquierda = No; derecha = Sí.")
    add_heading(document, "8.4 Grafo de control", 2)
    add_figure(document, control_graph, "Figura 3. Grafo de control derivado del código.")
    add_paragraph(
        document,
        "Los PNG se encuentran en docs/validation/diagrams. El código que los dibuja está en "
        "scripts/validation/build-validation-report.py y el mapa de lectura completo está en "
        "docs/validation/MAPA_GRAFOS_CYPRESS_Y_ESTADO_FINAL.md.",
    )
    add_heading(document, "8.5 Complejidad ciclomática", 2)
    add_code_block(document, "V(G) = decisiones + 1 = 4 + 1 = 5")
    add_paragraph(
        document,
        "Las cuatro decisiones son: room.open, existencia de room.v, lock/PDF existente y TEST_MODE. "
        "La decisión compuesta de duplicado se desagrega adicionalmente para cobertura de condición.",
    )
    add_heading(document, "8.6 Caminos independientes", 2)
    add_table(
        document,
        ["Camino", "Nodos", "Condiciones", "Resultado"],
        [
            ("P1", "N1-N2-N3-N12", "Sala abierta", "room-still-open"),
            ("P2", "N1-N2-N4-N5-N12", "Sin visitante", "improper-room-state"),
            ("P3", "N1-N2-N4-N6-N7-N12", "Duplicado", "Retorno sin trabajo"),
            ("P4", "N1-N2-N4-N6-N8-N9-N10-N12", "TEST_MODE = Sí", "workOnPdf"),
            ("P5", "N1-N2-N4-N6-N8-N9-N11-N12", "TEST_MODE = No", "queueWork"),
        ],
        [950, 2650, 2800, 2960],
    )

    add_heading(document, "9. Técnicas de caja negra", 1)
    add_heading(document, "9.1 Partición de equivalencia", 2)
    add_table(
        document,
        ["Clase", "Entrada", "Resultado"],
        [
            ("CE-01", "Sala cerrada válida", "Solicitud aceptada"),
            ("CE-02", "open = true", "room-still-open"),
            ("CE-03", "v ausente", "improper-room-state"),
            ("CE-04", "pdfTranscriptFileId presente", "Sin trabajo"),
            ("CE-05", "Lock activo", "Sin duplicado"),
            ("CE-06", "TEST_MODE true", "Ejecución directa"),
            ("CE-07", "TEST_MODE false", "Trabajo encolado"),
        ],
        [1400, 4000, 3960],
    )
    add_heading(document, "9.2 Valores límite", 2)
    add_table(
        document,
        ["Caso", "Tiempo", "Esperado"],
        [
            ("AVL-01", "0 ms", "Bloquea duplicado"),
            ("AVL-02", "14.999 ms", "Bloquea duplicado"),
            ("AVL-03", "15.000 ms", "Permite nueva solicitud"),
        ],
        [1600, 2400, 5360],
    )
    add_heading(document, "9.3 Tabla de decisión", 2)
    add_table(
        document,
        ["Caso", "Abierta", "Visitante", "Lock/PDF", "Test", "Acción"],
        [
            ("TD-01", "Sí", "N/A", "N/A", "N/A", "Error sala abierta"),
            ("TD-02", "No", "No", "N/A", "N/A", "Error estado"),
            ("TD-03", "No", "Sí", "Sí", "N/A", "Ignorar duplicado"),
            ("TD-04", "No", "Sí", "No", "Sí", "workOnPdf"),
            ("TD-05", "No", "Sí", "No", "No", "queueWork"),
        ],
        [950, 1050, 1300, 1400, 1000, 3660],
    )
    add_heading(document, "9.4 Transición de estados", 2)
    add_figure(document, state_diagram, "Figura 4. Estados principales de la solicitud y generación.")

    add_heading(document, "10. Automatización, patrones y mocks", 1)
    add_heading(document, "10.1 Patrones implementados", 2)
    add_table(
        document,
        ["Patrón", "Implementación", "Beneficio"],
        [
            ("Factory Method", "createRequestPdfTranscript", "Crea el caso de uso con dependencias controladas."),
            ("Dependency Injection", "Lock, servicios, logger y modo test", "Reduce acoplamiento y mejora aislamiento."),
            ("Adapter/Port", "Interfaces mínimas con Pick", "Prueba contratos sin servicios reales."),
            ("API Handler Factory", "createRequestPdfTranscriptApiHandler", "Aísla sala, acceso y delegación de Meteor."),
            ("AAA", "Arrange, Act, Assert en cada prueba", "Lectura y diagnóstico claros."),
            ("FIRST", "Suite rápida, independiente y repetible", "Regresión confiable."),
        ],
        [1900, 3600, 3860],
    )
    add_heading(document, "10.2 Dobles de prueba", 2)
    add_table(
        document,
        ["Tipo", "Aplicación"],
        [
            ("Dummy", "requestedBy usado para construir el payload."),
            ("Stub", "workOnPdf y queueWork sustituyen servicios."),
            ("Spy", "calledOnceWithExactly y notCalled."),
            ("Mock de módulo", "proxyquire reemplaza @rocket.chat/core-services."),
            ("Fake", "ExpiryMap real con reloj falso y objetos de sala en memoria."),
        ],
        [2200, 7160],
    )
    add_heading(document, "10.3 Suite automatizada", 2)
    add_table(
        document,
        ["Prueba", "Camino o condición"],
        [
            ("Rechaza sala abierta", "P1"),
            ("Rechaza sala sin visitante", "P2"),
            ("Ignora PDF existente", "P3"),
            ("Ignora solicitud dentro de 15 s", "P3"),
            ("Acepta solicitud al expirar 15 s", "Límite AVL-03"),
            ("Ejecuta workOnPdf en test", "P4"),
            ("Encola en modo normal", "P5"),
            ("Conserva cableado productivo", "Integración de fábrica"),
            ("Rechaza sala API inexistente", "Contrato API"),
            ("Rechaza usuario sin acceso", "Contrato API"),
            ("Delega solicitud API válida", "Contrato API"),
            ("Propaga error del caso de uso", "Contrato API"),
            ("Conserva configuración de ruta", "Contrato API"),
        ],
        [5200, 4160],
    )

    add_heading(document, "11. Entorno y evidencia de ejecución", 1)
    add_heading(document, "11.1 Ejecución del producto", 2)
    add_table(
        document,
        ["Elemento", "Resultado"],
        [
            ("Docker Server", "28.0.4"),
            ("Docker Compose", "2.34.0"),
            ("Imagen Rocket.Chat", "registry.rocket.chat/rocketchat/rocket.chat:8.0.1"),
            ("MongoDB", "8.2, replica set rs0, healthy"),
            ("NATS", "2.11-alpine"),
            ("URL", "http://127.0.0.1:3000"),
            ("Verificación", "GET /api/info = HTTP 200, version 8.0"),
        ],
        [3000, 6360],
    )
    add_code_block(document, r".\scripts\validation\start-rocketchat.ps1 -TestMode")
    add_heading(document, "11.2 Ejecución de pruebas", 2)
    add_table(
        document,
        ["Elemento", "Resultado"],
        [
            ("Node requerido", "22.22.3 portátil"),
            ("Yarn", "4.12.0"),
            ("Runner", "Mocha + Chai + Sinon + Proxyquire"),
            ("Resultado", "14 passing"),
            ("Duración observada", "Menos de 400 ms"),
        ],
        [3000, 6360],
    )
    add_code_block(document, r".\scripts\validation\run-request-pdf-transcript-tests.ps1")
    add_heading(document, "11.3 Evidencia E2E y cobertura actual", 2)
    add_table(
        document,
        ["Elemento", "Resultado"],
        [
            ("Runner E2E", "Cypress 14.5.4 contra Docker"),
            ("Ejecución API E2E", "6 passing con licencia activa"),
            ("Seguridad y rendimiento", "4 passing"),
            ("Ejecución UI, Axe y regresión", "1 passing"),
            ("Generación PDF verificada", "Archivo asociado mediante pdfTranscriptFileId"),
            ("Resultado Cypress/Cucumber", "17 passing: 6 Cucumber + 11 Cypress"),
            ("Cobertura actual", "Statements 100%; Lines 100%; Functions 100%; Branches 84,84%"),
        ],
        [3000, 6360],
    )
    add_code_block(document, r".\scripts\validation\run-request-pdf-transcript-cypress-tests.ps1")
    add_code_block(document, r".\scripts\validation\run-request-pdf-transcript-coverage.ps1")
    add_callout(
        document,
        "Resultado",
        "El producto está operativo en Docker; pasan 14 pruebas aisladas, 6 escenarios Cucumber y 11 pruebas Cypress "
        "que cubren API, seguridad, rendimiento, interfaz, accesibilidad y regresión visual.",
        fill="#EAF6F0",
    )
    add_heading(document, "11.4 Integración continua y Quality Gate", 2)
    add_table(
        document,
        ["Elemento", "Resultado"],
        [
            ("Jenkins", "Build #11: SUCCESS"),
            ("Pruebas automatizadas", "14 aisladas + 17 Cypress/Cucumber passing"),
            ("Umbral de cobertura", "80% en sentencias, líneas, funciones y ramas"),
            ("Cobertura Sonar", "94,0% total; 100,0% líneas; 84,8% ramas"),
            ("Calidad", "0 bugs, 0 vulnerabilidades, 0 code smells"),
            ("Quality Gate", "OK"),
        ],
        [3000, 6360],
    )
    add_code_block(
        document,
        r"""$env:SONAR_TOKEN = (Get-Content .runtime\sonar-token.txt -Raw).Trim()
.\scripts\validation\start-sonarqube.ps1
.\scripts\validation\start-jenkins.ps1
.\scripts\validation\run-jenkins-pipeline.ps1 -RunCypressE2E""",
    )
    add_paragraph(
        document,
        "El Jenkinsfile ejecuta pruebas, cobertura y Cypress; detiene temporalmente Rocket.Chat para liberar memoria, "
        "importa LCOV en SonarQube, espera el Quality Gate, archiva la evidencia y restaura la aplicación. "
        "Una cobertura inferior al 80% o un gate distinto de OK hace fallar la construcción.",
    )
    add_heading(document, "11.5 Alcance exacto del pipeline y estado Docker", 2)
    add_table(
        document,
        ["Ejecución", "Incluida en Jenkins", "Resultado"],
        [
            ("8 pruebas del caso de uso", "Sí", "Passing"),
            ("5 pruebas del handler API", "Sí", "Passing"),
            ("1 prueba de cableado de ruta", "Sí", "Passing"),
            ("Cobertura NYC y LCOV", "Sí", "100% líneas; 84,84% ramas"),
            ("Análisis SonarQube", "Sí", "94,0% y Quality Gate OK"),
            ("Cucumber + Cypress", "17 pruebas", "6 escenarios BDD y 11 pruebas contra Docker licenciado"),
        ],
        [3400, 2100, 3860],
    )
    add_callout(
        document,
        "Control de memoria",
        "Jenkins ejecuta Cypress con Rocket.Chat activo, detiene solo la aplicación antes de SonarQube y la restaura "
        "al finalizar. El build #11 completó las dos suites y el Quality Gate en una sola ejecución.",
        fill="#EAF6F0",
    )

    add_heading(document, "12. Casos manuales y API", 1)
    add_heading(document, "12.1 Casos manuales", 2)
    add_table(
        document,
        ["ID", "Escenario", "Esperado", "Obtenido", "Evidencia"],
        [
            ("CTM-01", "Sala abierta", "room-still-open", "Aprobado", "Unit + E2E-OTP-04"),
            ("CTM-02", "Sala sin visitante", "improper-room-state", "Aprobado", "Unit P2"),
            ("CTM-03", "Sala cerrada válida", "Solicitud aceptada", "Aprobado", "E2E-OTP-05"),
            ("CTM-04", "Doble solicitud", "Un solo trabajo", "Aprobado", "Unit P3"),
            ("CTM-05", "PDF existente", "Sin nuevo PDF", "Aprobado", "E2E-OTP-06"),
            ("CTM-06", "Usuario sin permiso", "HTTP 403", "Aprobado", "E2E-OTP-02"),
        ],
        [900, 2100, 2200, 1500, 2660],
    )
    add_heading(document, "12.2 Cobertura API", 2)
    add_table(
        document,
        ["ID", "Precondición", "Esperado", "Estado"],
        [
            ("API-01", "Sala inexistente", "error-invalid-room", "Implementada"),
            ("API-02", "Usuario sin acceso", "error-not-allowed", "Implementada"),
            ("API-03", "Sala válida", "Delega al caso de uso", "Implementada"),
            ("API-04", "Caso de uso falla", "Propaga el error", "Implementada"),
            ("API-05", "Configuración de ruta", "Auth, permiso y licencia", "Implementada"),
            ("API-06", "Usuario no autenticado", "HTTP 401", "E2E aprobado"),
            ("API-07", "Usuario sin permiso", "HTTP 403", "E2E aprobado"),
            ("API-08", "Sin licencia Enterprise", "Rechazo por licencia", "No ejecutado"),
        ],
        [1000, 3400, 2800, 2160],
    )

    add_heading(document, "13. Gherkin y Screenplay", 1)
    add_heading(document, "13.1 Gherkin", 2)
    add_code_block(
        document,
        """Feature: Solicitud de transcript PDF omnichannel

Scenario: Solicitar PDF de una conversación cerrada válida
  Given existe una conversación omnichannel cerrada con visitante
  And el usuario tiene permiso request-pdf-transcript
  When solicita el transcript PDF
  Then el sistema acepta la solicitud
  And encola omnichannel-transcript.workOnPdf

Scenario: Rechazar PDF de una conversación abierta
  Given existe una conversación omnichannel abierta
  When el usuario solicita el transcript PDF
  Then el sistema responde room-still-open""",
    )
    add_heading(document, "13.2 Screenplay", 2)
    add_table(
        document,
        ["Elemento", "Definición"],
        [
            ("Actor", "Actor: solicitante anónimo, usuario regular o administrador omnichannel."),
            ("Ability", "UseRocketChatApi: capacidad para consumir la API REST."),
            ("Tarea", "RequestPdfTranscript: solicitar el transcript de una sala."),
            ("Interacción", "PostTranscriptRequest: ejecutar POST /omnichannel/:rid/request-transcript."),
            ("Preguntas", "ResponseStatus y GeneratedTranscript."),
        ],
        [2300, 7060],
    )
    add_paragraph(
        document,
        "Implementación: apps/meteor/tests/end-to-end/api/livechat/support/requestPdfTranscript.screenplay.ts. "
        "El spec ejecutable usa actor.attemptsTo(...) y actor.asks(...).",
    )
    add_heading(document, "13.3 Trazabilidad Gherkin-E2E", 2)
    add_table(
        document,
        ["Escenario", "Validación"],
        [
            ("E2E-OTP-01", "Sin autenticación, HTTP 401"),
            ("E2E-OTP-02", "Sin permiso, HTTP 403"),
            ("E2E-OTP-03", "Sala inexistente, HTTP 400"),
            ("E2E-OTP-04", "Sala abierta, HTTP 400"),
            ("E2E-OTP-05", "Generación real del PDF"),
            ("E2E-OTP-06", "Solicitud idempotente"),
        ],
        [2400, 6960],
    )
    add_paragraph(
        document,
        "Feature: apps/meteor/tests/end-to-end/api/livechat/features/request-pdf-transcript.feature.",
    )

    add_heading(document, "14. Métricas", 1)
    add_table(
        document,
        ["Métrica", "Resultado", "Interpretación"],
        [
            ("Complejidad ciclomatica", "5", "Cinco caminos independientes."),
            ("Decisiones", "4", "Control moderado."),
            ("LOC archivo productivo", "68 líneas", "Aumenta por la fábrica y tipos."),
            ("LOC specs", "300 aprox.", "Ocho escenarios, cinco del handler y uno de cableado."),
            ("Acoplamiento", "Medio-bajo", "Dependencias externas inyectables."),
            ("Cohesión", "Alta", "El caso de uso mantiene una sola responsabilidad."),
            ("Mantenibilidad", "Mejorada", "TTL y cableado ahora son verificables."),
        ],
        [2600, 1900, 4860],
    )
    add_heading(document, "14.1 Comparación SonarQube", 2)
    add_table(
        document,
        ["Métrica", "Antes", "Después"],
        [
            ("Líneas de código", "56", "108"),
            ("Complejidad ciclomatica total", "9", "16"),
            ("Complejidad cognitiva", "6", "6"),
            ("Code smells", "1", "0"),
            ("Bugs", "0", "0"),
            ("Vulnerabilidades", "0", "0"),
            ("Duplicación", "0%", "0%"),
            ("Cobertura total", "0,0%", "94,0%"),
            ("Cobertura de líneas", "0,0%", "100,0%"),
            ("Cobertura de ramas", "N/D", "84,8%"),
            ("Quality Gate", "OK", "OK"),
        ],
        [4300, 2530, 2530],
    )
    add_callout(
        document,
        "Interpretación",
        "La complejidad ciclomatica total aumenta porque el estado final distribuye el comportamiento en cuatro módulos "
        "productivos en lugar de dos. La complejidad cognitiva permanece en 6 y los hallazgos abiertos bajan de 1 a 0.",
        fill="#EAF6F0",
    )
    add_heading(document, "14.2 KPI consolidados", 2)
    add_figure(document, kpi_chart, "Figura 5. KPI de ejecucion, cobertura y calidad.")
    add_table(
        document,
        ["KPI", "Resultado", "Criterio"],
        [
            ("Pruebas unitarias", "14/14 = 100%", "Todas aprobadas"),
            ("Cypress API", "6/6 = 100%", "Todas aprobadas"),
            ("Cypress seguridad y rendimiento", "4/4 = 100%", "Todas aprobadas"),
            ("Cypress UI, Axe y regresión", "1/1 = 100%", "Flujo aprobado"),
            ("Cobertura Sonar", "94,0%", "Mayor o igual a 80%"),
            ("DeepEval", "3/3 = 100%", "Todos los umbrales aprobados"),
        ],
        [3000, 2600, 3760],
    )

    add_heading(document, "15. Matriz de trazabilidad", 1)
    add_table(
        document,
        ["HU", "CA", "Regla", "Camino", "Prueba"],
        [
            ("HU-RC-OTP-001", "CA-02", "RN-05", "P1", "Sala abierta"),
            ("HU-RC-OTP-001", "CA-03", "RN-06", "P2", "Sin visitante"),
            ("HU-RC-OTP-001", "CA-04", "RN-07", "P3", "PDF existente"),
            ("HU-RC-OTP-001", "CA-05", "RN-08/09", "P3", "Lock y expiración"),
            ("HU-RC-OTP-001", "CA-06", "RN-10", "P4", "TEST_MODE"),
            ("HU-RC-OTP-001", "CA-07", "RN-11", "P5", "Modo normal"),
            ("HU-RC-OTP-001", "CA-01", "RN-01/04", "Integración", "Handler API + E2E actual"),
        ],
        [2100, 1050, 1900, 1450, 2860],
    )

    add_heading(document, "16. Pruebas no funcionales, UX e IA", 1)
    add_heading(document, "16.1 Seguridad y rendimiento", 2)
    add_table(
        document,
        ["Prueba", "Resultado"],
        [
            ("Token falsificado", "HTTP 401"),
            ("Usuario sin permiso", "HTTP 403"),
            ("Identificador con forma de inyeccion", "HTTP 400, sin error 500"),
            ("Metodo GET", "HTTP 404"),
            ("12 solicitudes concurrentes", "100% exito; mediana 1719,94 ms; P95 4881,02 ms"),
            ("25 solicitudes idempotentes", "100% exito; mediana 1383,54 ms; P95 1681,57 ms"),
        ],
        [3900, 5460],
    )
    add_heading(document, "16.2 UI E2E y evaluacion UX", 2)
    add_table(
        document,
        ["Heuristica", "Resultado"],
        [
            ("Visibilidad del estado", "Toast y confirmacion informan la solicitud del PDF."),
            ("Correspondencia con el mundo real", "Transcript y PDF coinciden con el lenguaje del agente."),
            ("Control y libertad", "El usuario decide generar el PDF al cerrar."),
            ("Consistencia y estandares", "Se reutilizan modal, toolbar, boton y toast del producto."),
            ("Prevencion de errores", "Estado, permiso, OTP e idempotencia bloquean solicitudes invalidas."),
        ],
        [3100, 6260],
    )
    add_paragraph(
        document,
        "Cypress aprobo el flujo completo y la regresion visual. Axe encontro aria-allowed-attr y listitem en "
        "la imagen Docker 8.0.1. El codigo local corrige la semantica; falta reconstruir la imagen para reflejarlo.",
    )
    cypress_evidence = OUTPUT_DIR / "evidence" / "cypress-transcript-pdf.png"
    if cypress_evidence.exists():
        add_figure(document, cypress_evidence, "Figura 6. Evidencia Cypress de transcript PDF.")
    add_heading(document, "16.3 Stagehand y DeepEval", 2)
    add_table(
        document,
        ["Herramienta", "Validacion", "Resultado"],
        [
            ("Stagehand", "observe, act y extract sobre el login real", "Aprobado"),
            ("DeepEval GEval", "Correctitud funcional", "0,90; umbral 0,70"),
            ("DeepEval Faithfulness", "Fidelidad al contexto", "1,00; umbral 0,70"),
            ("DeepEval Toxicity", "Ausencia de toxicidad", "0,00; maximo 0,20"),
        ],
        [2200, 4200, 2960],
    )
    add_callout(
        document,
        "Resultado no funcional",
        "Los seis escenarios Cucumber, las once pruebas Cypress, Stagehand y las tres metricas DeepEval aprobaron.",
        fill="#EAF6F0",
    )

    add_heading(document, "17. Resultados, conclusiones y trabajo pendiente", 1)
    add_heading(document, "17.1 Resultados actuales", 2)
    add_bullets(
        document,
        [
            "Rocket.Chat se ejecuta correctamente en Docker y responde HTTP 200.",
            "La HU fue refactorizada con Factory e Inyección de Dependencias sin cambiar su contrato.",
            "La suite aumentó a catorce pruebas y cubre caso de uso, handler API, configuración y cableado de ruta.",
            "Las catorce pruebas pasan con Node 22.22.3.",
            "Los seis escenarios Cucumber y las once pruebas Cypress pasan; el flujo genera el PDF real en Docker.",
            "Cypress conserva captura, evidencia Axe y comparación de regresión visual.",
            "Las pruebas de seguridad y rendimiento pasan con 100% de solicitudes concurrentes exitosas.",
            "Screenplay y Gherkin están implementados y trazados a los seis escenarios E2E.",
            "La cobertura focalizada alcanza 100% en sentencias, líneas y funciones; 84,84% en ramas.",
            "SonarQube registra Quality Gate OK antes y después; los hallazgos abiertos bajan de uno a cero.",
            "Jenkins #11 ejecuta 14 pruebas aisladas, 17 Cypress/Cucumber, cobertura y SonarQube; el gate CI registra 94,0%.",
            "Stagehand y DeepEval aprobaron mediante modelos locales de Ollama.",
            "Los comandos quedaron automatizados en scripts PowerShell.",
        ],
    )
    add_heading(document, "17.2 Riesgos residuales", 2)
    add_bullets(
        document,
        [
            "El lock continúa siendo local a la instancia y no evita duplicados entre múltiples instancias.",
            "La imagen Docker 8.0.1 aún no incorpora la corrección ARIA local de las opciones de transcript.",
            "Los modelos locales de 3B pueden producir explicaciones imprecisas y requieren conservar la evidencia completa.",
            "Faltan capturas manuales individuales de los casos unitarios, aunque sus logs automatizados están completos.",
        ],
    )
    add_heading(document, "17.3 Próximos pasos de producto", 2)
    add_numbered(
        document,
        [
            "Evaluar un lock distribuido para despliegues con múltiples instancias.",
            "Reconstruir la imagen Docker con la corrección ARIA de las opciones de transcript.",
            "Ejecutar carga sostenida en infraestructura de mayor capacidad.",
        ],
    )

    add_heading(document, "18. Gestión del documento", 1)
    add_table(
        document,
        ["Versión", "Fecha", "Responsable", "Cambio"],
        [
            ("1.0", "08/06/2026", "Equipo de pruebas", "Selección de HU y plan inicial."),
            ("1.1", "08/06/2026", "Equipo de pruebas", "Ejecución Docker, refactorización y ocho pruebas."),
            ("1.2", "08/06/2026", "Equipo de pruebas", "Informe Word con diagramas gráficos."),
            ("1.3", "09/06/2026", "Equipo de pruebas", "Guía técnica, contrato API y trece pruebas iniciales."),
            ("1.4", "09/06/2026", "Equipo de pruebas", "Licencia válida, seis E2E y medición de cobertura."),
            ("1.5", "09/06/2026", "Equipo de pruebas", "Auditoría de rúbrica, Screenplay y Gherkin ejecutables."),
            ("1.6", "09/06/2026", "Equipo de pruebas", "SonarQube antes/después, Quality Gates y comparación."),
            ("1.7", "09/06/2026", "Equipo de pruebas", "Jenkins, cobertura mínima del 80% y Quality Gate CI."),
            ("1.8", "09/06/2026", "Equipo de pruebas", "Reconstrucción Docker, catálogo de pruebas y precondición de licencia E2E."),
            ("1.9", "09/06/2026", "Equipo de pruebas", "E2E final, seguridad, rendimiento, UX, Stagehand, DeepEval y sustentación."),
            ("2.0", "10/06/2026", "Equipo de pruebas", "Migración integral a Cypress, regresión visual y mapa explícito de grafos."),
            ("2.1", "10/06/2026", "Equipo de pruebas", "Pipeline conjunto Cypress-Sonar, control de memoria y build #11 exitoso."),
        ],
        [1200, 1500, 2700, 3960],
    )
    add_heading(document, "18.1 Ubicación de entregables", 2)
    add_table(
        document,
        ["Entregable", "Ruta"],
        [
            ("Guía técnica", "docs/validation/GUIA_TECNICA_TRANSCRIPT_PDF.md"),
            ("Plan de pruebas", "docs/validation/Plan_de_Pruebas_RocketChat_Transcript_PDF.docx"),
            ("Caso de uso", "apps/meteor/ee/app/livechat-enterprise/server/lib/requestPdfTranscript.ts"),
            ("Handler API", "apps/meteor/ee/app/livechat-enterprise/server/lib/createRequestPdfTranscriptApiHandler.ts"),
            ("Pruebas unitarias", "apps/meteor/tests/unit/server/livechat"),
            ("Prueba E2E", "apps/meteor/tests/end-to-end/api/livechat/request-pdf-transcript.validation.spec.ts"),
            ("Pruebas Cypress", "scripts/validation/cypress/cypress/e2e"),
            ("Mapa de grafos", "docs/validation/MAPA_GRAFOS_CYPRESS_Y_ESTADO_FINAL.md"),
            ("No funcionales, UX e IA", "docs/validation/PRUEBAS_NO_FUNCIONALES_UX_IA.md"),
            ("Guion de sustentación", "docs/validation/GUION_SUSTENTACION.md"),
            ("Auditoría", "docs/validation/AUDITORIA_CUMPLIMIENTO_RUBRICA.md"),
            ("SonarQube", "docs/validation/SONARQUBE_COMPARACION.md"),
            ("Pipeline", "Jenkinsfile.validation"),
            ("Evidencia CI", "docs/validation/evidence/jenkins-pipeline.json"),
            ("Catálogo de pruebas", "docs/validation/PRUEBAS_JENKINS_SONAR_DOCKER.md"),
        ],
        [2400, 6960],
    )
    add_heading(document, "18.2 Checklist de reproducción", 2)
    add_bullets(
        document,
        [
            "Iniciar Docker con scripts/validation/start-rocketchat.ps1 -TestMode.",
            "Verificar GET /api/info con respuesta HTTP 200.",
            "Ejecutar los scripts de pruebas aisladas, cobertura y Cypress.",
            "Ejecutar los scripts de Stagehand y DeepEval.",
            "Ejecutar scripts/validation/start-sonarqube.ps1 y run-sonarqube-comparison.ps1.",
            "Ejecutar scripts/validation/start-jenkins.ps1 y run-jenkins-pipeline.ps1 -RunCypressE2E.",
            "Confirmar 14 pruebas aisladas, 17 Cypress/Cucumber y Quality Gate OK.",
            "Consultar la guía técnica para relacionar código, caminos y pruebas.",
        ],
    )

    add_heading(document, "19. Auditoría de cumplimiento", 1)
    add_paragraph(
        document,
        "La auditoría compara la entrega con PARKONTROL (1).pdf y Final Validación.pdf, adaptando el requisito de cinco "
        "funcionalidades a la instrucción expresa de trabajar una sola HU en profundidad.",
    )
    add_table(
        document,
        ["Grupo", "Estado", "Observación"],
        [
            ("Plan, estrategia y HU", "Cumplido", "Documento, alcance y base de pruebas definidos."),
            ("Caja blanca", "Cumplido", "Flujo, grafo, McCabe y caminos P1-P5."),
            ("Unidad, mocks y cobertura", "Cumplido", "14 pruebas y cobertura focalizada con mínimo de 80%."),
            ("API y E2E", "Cumplido", "17 Cypress/Cucumber aprobadas con licencia activa."),
            ("Screenplay y Gherkin", "Cumplido", "Artefactos ejecutables y trazados por ID."),
            ("Casos manuales y caja negra", "Parcial", "Faltan capturas manuales unitarias; la sesión exploratoria está documentada."),
            ("Seguridad y regresión", "Cumplido", "Cuatro controles de seguridad y regresión automatizada."),
            ("SonarQube y comparación", "Cumplido", "Dos mediciones, Quality Gates OK y evidencia JSON."),
            ("CI/CD", "Cumplido", "Build #11 integra 14 unitarias, 17 Cypress/Cucumber, LCOV y SonarQube."),
            (
                "Rendimiento, UX e IA",
                "Cumplido",
                "37 solicitudes al 100%; heurísticas, Axe, Stagehand, DeepEval y guion final.",
            ),
        ],
        [2600, 1600, 5160],
        trailing_space=False,
    )
    configure_sections(document)
    document.save(OUTPUT_PATH)
    print(OUTPUT_PATH)


if __name__ == "__main__":
    build_document()
