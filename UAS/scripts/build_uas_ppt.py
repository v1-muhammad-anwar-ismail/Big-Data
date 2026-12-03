from __future__ import annotations

from pathlib import Path
import re
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

UAS_DIR = Path(r"d:\Semester 5\Big Data\UAS")
FIG_DIR = UAS_DIR / "Figures"
SHOT_DIR = UAS_DIR / "Screenshots"
OUT_PPTX = UAS_DIR / "Presentasi_UAS_BigData_Kelompok2.pptx"
FALLBACK_PPTX = UAS_DIR / "Presentasi_UAS_BigData_Kelompok2_Revisi.pptx"

# Modern Engineering Palette (Clean Crisp White / Cool Slate + Midnight Cobalt + Warm Copper + Emerald)
C_DARK = RGBColor(0x0D, 0x1B, 0x2A)       # Deep Midnight Cover/Footer bar
C_COBALT = RGBColor(0x1B, 0x3B, 0x6F)     # Primary Cobalt Headline
C_BLUE = RGBColor(0x03, 0x69, 0xA1)       # Sky Cobalt Accent
C_TEAL = RGBColor(0x0F, 0x76, 0x6E)       # Emerald / Validation
C_COPPER = RGBColor(0xC2, 0x41, 0x0C)     # Warm Copper / Peak highlight
C_AMBER = RGBColor(0xB4, 0x53, 0x09)      # Warm Amber tag
C_AMBER_BRIGHT = RGBColor(0xF5, 0x9E, 0x0B)

C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
C_SLATE_BG = RGBColor(0xF4, 0xF6, 0xF9)   # Cool soft canvas
C_CARD_BLUE = RGBColor(0xEF, 0xF6, 0xFF)
C_CARD_TEAL = RGBColor(0xEC, 0xFD, 0xF5)
C_CARD_AMBER = RGBColor(0xFF, 0xFB, 0xEB)
C_CARD_RED = RGBColor(0xFE, 0xF2, 0xF2)
C_CARD_SLATE = RGBColor(0xF1, 0xF5, 0xF9)

C_INK = RGBColor(0x1E, 0x29, 0x3B)        # Body text
C_MUTED = RGBColor(0x47, 0x55, 0x69)      # Secondary text
C_BORDER = RGBColor(0xCB, 0xD5, 0xE1)     # Crisp hairline border
C_TERM_BG = RGBColor(0x0F, 0x14, 0x1A)    # Dark frame for terminal screenshots

FONT_HEAD = "Bahnschrift"
FONT_BODY = "Segoe UI"
FONT_MONO = "Cascadia Mono"

SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)


def set_bg(slide, color: RGBColor) -> None:
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(
    slide,
    left: float,
    top: float,
    w: float,
    h: float,
    fill_color: RGBColor | None = None,
    line_color: RGBColor | None = None,
    line_pt: float = 0.75,
    rounded: bool = False,
    radius: float = 0.04,
):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(shape_type, Inches(left), Inches(top), Inches(w), Inches(h))
    if rounded:
        shp.adjustments[0] = radius
    if fill_color is not None:
        shp.fill.solid()
        shp.fill.fore_color.rgb = fill_color
    else:
        shp.fill.background()
    if line_color is not None:
        shp.line.color.rgb = line_color
        shp.line.width = Pt(line_pt)
    else:
        shp.line.fill.background()
    shp.shadow.inherit = False
    return shp


def add_pill(
    slide,
    left: float,
    top: float,
    w: float,
    h: float,
    text: str,
    fill_color: RGBColor,
    text_color: RGBColor = C_WHITE,
    font_size: float = 10.0,
    bold: bool = True,
    font_name: str = FONT_BODY,
):
    shp = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(w), Inches(h))
    shp.adjustments[0] = 0.5
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill_color
    shp.line.fill.background()
    shp.shadow.inherit = False
    tf = shp.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Inches(0.06)
    tf.margin_right = Inches(0.06)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = text
    r.font.name = font_name
    r.font.size = Pt(font_size)
    r.font.bold = bold
    r.font.color.rgb = text_color
    return shp


def add_textbox(
    slide,
    left: float,
    top: float,
    w: float,
    h: float,
    text: str = "",
    font_name: str = FONT_BODY,
    font_size: float = 12.5,
    bold: bool = False,
    italic: bool = False,
    color: RGBColor = C_INK,
    align: PP_ALIGN = PP_ALIGN.LEFT,
    valign: MSO_ANCHOR = MSO_ANCHOR.TOP,
    line_spacing: float = 1.20,
    margin_lr: float = 0.04,
    margin_tb: float = 0.02,
):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(margin_lr)
    tf.margin_right = Inches(margin_lr)
    tf.margin_top = Inches(margin_tb)
    tf.margin_bottom = Inches(margin_tb)
    if text:
        p = tf.paragraphs[0]
        p.alignment = align
        p.line_spacing = line_spacing
        r = p.add_run()
        r.text = text
        r.font.name = font_name
        r.font.size = Pt(font_size)
        r.font.bold = bold
        r.font.italic = italic
        r.font.color.rgb = color
    return tb


def add_para(
    tf,
    text: str,
    font_name: str = FONT_BODY,
    font_size: float = 12.0,
    bold: bool = False,
    italic: bool = False,
    color: RGBColor = C_INK,
    align: PP_ALIGN = PP_ALIGN.LEFT,
    space_before: float = 0,
    space_after: float = 5,
    line_spacing: float = 1.20,
    first: bool = False,
):
    p = tf.paragraphs[0] if first else tf.add_paragraph()
    p.alignment = align
    p.space_before = Pt(space_before)
    p.space_after = Pt(space_after)
    p.line_spacing = line_spacing
    r = p.add_run()
    r.text = text
    r.font.name = font_name
    r.font.size = Pt(font_size)
    r.font.bold = bold
    r.font.italic = italic
    r.font.color.rgb = color
    return p


def add_mixed_para(
    tf,
    parts: list[tuple[str, bool, bool, RGBColor | None, str | None]],
    font_size: float = 11.8,
    space_before: float = 0,
    space_after: float = 5,
    line_spacing: float = 1.20,
    first: bool = False,
    align: PP_ALIGN = PP_ALIGN.LEFT,
):
    p = tf.paragraphs[0] if first else tf.add_paragraph()
    p.alignment = align
    p.space_before = Pt(space_before)
    p.space_after = Pt(space_after)
    p.line_spacing = line_spacing
    for txt, b, it, col, fname in parts:
        r = p.add_run()
        r.text = txt
        r.font.name = fname or FONT_BODY
        r.font.size = Pt(font_size)
        r.font.bold = b
        r.font.italic = it
        r.font.color.rgb = col or C_INK
    return p


def add_header(
    slide,
    chapter_pill: str,
    pill_color: RGBColor,
    title: str,
    subtitle: str,
    page_num: int,
    total_pages: int,
    bg_color: RGBColor = C_WHITE,
) -> None:
    set_bg(slide, bg_color)
    # Minimalist pill badge sized dynamically so it always stays single-line
    pill_w = max(2.35, len(chapter_pill) * 0.098 + 0.55)
    add_pill(slide, 0.62, 0.28, pill_w, 0.28, chapter_pill, fill_color=pill_color, font_size=9.5)
    add_textbox(
        slide,
        11.30,
        0.26,
        1.40,
        0.30,
        f"Slide {page_num} / {total_pages}",
        font_name=FONT_HEAD,
        font_size=11.0,
        bold=True,
        color=C_MUTED,
        align=PP_ALIGN.RIGHT,
    )
    add_textbox(
        slide,
        0.62,
        0.60,
        12.08,
        0.46,
        title,
        font_name=FONT_HEAD,
        font_size=23.5,
        bold=True,
        color=C_DARK,
        margin_tb=0.0,
    )
    if subtitle:
        add_textbox(
            slide,
            0.62,
            1.05,
            12.08,
            0.28,
            subtitle,
            font_name=FONT_BODY,
            font_size=11.5,
            color=C_MUTED,
            margin_tb=0.0,
        )
    # Clean slim footer
    add_rect(slide, 0.62, 7.12, 12.08, 0.012, fill_color=C_BORDER)
    add_textbox(
        slide,
        0.62,
        7.16,
        9.5,
        0.24,
        "Kelompok 2 TIE24  |  Proyek Akhir Big Data  |  S1 Teknik Informatika UNESA (2026)",
        font_size=9.0,
        color=C_MUTED,
        margin_tb=0.0,
    )


def add_picture_fitted(
    slide,
    img_path: Path,
    left: float,
    top: float,
    max_w: float,
    max_h: float,
    frame_bg: RGBColor | None = C_WHITE,
    border_color: RGBColor | None = C_BORDER,
    rounded: bool = True,
):
    with Image.open(img_path) as im:
        iw, ih = im.size
    ratio = min(max_w / iw, max_h / ih)
    disp_w = iw * ratio
    disp_h = ih * ratio
    pos_x = left + (max_w - disp_w) / 2.0
    pos_y = top + (max_h - disp_h) / 2.0
    if frame_bg is not None:
        add_rect(
            slide,
            pos_x - 0.05,
            pos_y - 0.05,
            disp_w + 0.10,
            disp_h + 0.10,
            fill_color=frame_bg,
            line_color=border_color,
            line_pt=0.8,
            rounded=rounded,
            radius=0.025,
        )
    slide.shapes.add_picture(str(img_path), Inches(pos_x), Inches(pos_y), width=Inches(disp_w), height=Inches(disp_h))


def style_table(
    table,
    col_widths: list[float],
    headers: list[str],
    rows: list[list[str]],
    font_pt: float = 10.5,
    aligns: list[PP_ALIGN] | None = None,
    header_color: RGBColor = C_COBALT,
):
    for ci, w in enumerate(col_widths):
        table.columns[ci].width = Inches(w)
    for ci, htxt in enumerate(headers):
        cell = table.cell(0, ci)
        cell.fill.solid()
        cell.fill.fore_color.rgb = header_color
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf = cell.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.alignment = aligns[ci] if aligns else PP_ALIGN.CENTER
        r = p.add_run()
        r.text = htxt
        r.font.name = FONT_BODY
        r.font.size = Pt(font_pt)
        r.font.bold = True
        r.font.color.rgb = C_WHITE

    for ri, row_vals in enumerate(rows, start=1):
        bg = C_WHITE if ri % 2 == 1 else C_SLATE_BG
        for ci, val in enumerate(row_vals):
            cell = table.cell(ri, ci)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.alignment = aligns[ci] if aligns else PP_ALIGN.CENTER
            r = p.add_run()
            r.text = val
            r.font.name = FONT_BODY
            r.font.size = Pt(font_pt)
            r.font.bold = (ci == 0 and any(k in val for k in ("RandomForest", "GBTRegressor", "karhutla", "Pengunduran", "40.000")))
            r.font.color.rgb = C_INK


def add_num_card(
    slide,
    left: float,
    top: float,
    w: float,
    h: float,
    num_text: str,
    badge_color: RGBColor,
    title: str,
    body: str,
    fill_color: RGBColor = C_WHITE,
    border_color: RGBColor = C_BORDER,
    title_size: float = 12.5,
    body_size: float = 11.2,
):
    add_rect(slide, left, top, w, h, fill_color=fill_color, line_color=border_color, line_pt=0.8, rounded=True, radius=0.05)
    badge_w = 0.48 if len(num_text) >= 2 else 0.36
    add_pill(slide, left + 0.16, top + 0.15, badge_w, 0.34, num_text, fill_color=badge_color, font_size=10.5 if len(num_text) >= 2 else 11.0, font_name=FONT_HEAD)
    title_x = left + 0.16 + badge_w + 0.11
    add_textbox(slide, title_x, top + 0.14, (left + w - 0.14) - title_x, 0.38, title, font_name=FONT_HEAD, font_size=title_size, bold=True, color=C_DARK, valign=MSO_ANCHOR.MIDDLE)
    add_textbox(slide, left + 0.16, top + 0.58, w - 0.32, h - 0.68, body, font_name=FONT_BODY, font_size=body_size, color=C_INK, line_spacing=1.22)


def set_notes(slide, cue: str) -> None:
    # Keep speaker notes strictly as brief presenter cues so all essential explanations live inside the slides.
    slide.notes_slide.notes_text_frame.text = cue


def audit_human_style(prs: Presentation) -> None:
    """Verify no antithesis phrasing or AI boilerplate leaked into slide text."""
    banned_patterns = [
        r"\bbukan\s+(?:hanya|sekadar|sekedar|tentang|cuma|soal)\b",
        r"\bmelainkan\b",
        r"\btidak\s+hanya\b",
        r"\btak\s+hanya\b",
        r"\balih-alih\b",
        r"\bwawasan yang dapat ditindaklanjuti\b",
        r"\blanskap digital\b",
        r"\bmengorkestrasi\b",
        r"\bfondasi krusial\b",
        r"\bsecara holistik\b",
    ]
    hits = []
    for si, slide in enumerate(prs.slides, start=1):
        for shp in slide.shapes:
            if shp.has_text_frame:
                txt = shp.text_frame.text
                for pat in banned_patterns:
                    if re.search(pat, txt, flags=re.I):
                        hits.append((si, pat, txt[:100]))
            if shp.has_table:
                for row in shp.table.rows:
                    for cell in row.cells:
                        txt = cell.text
                        for pat in banned_patterns:
                            if re.search(pat, txt, flags=re.I):
                                hits.append((si, pat, txt[:100]))
    if hits:
        for si, pat, snippet in hits:
            print(f"[STYLE WARNING] Slide {si} matched {pat}: {snippet}")
        raise ValueError(f"Detected {len(hits)} banned antithesis/AI patterns!")
    print("Style audit PASSED: 0 antithesis patterns & 0 AI cliche phrases across all slides.")


def build_deck() -> None:
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H
    blank = prs.slide_layouts[6]
    TOTAL = 19

    # =========================================================================
    # SLIDE 1: COVER
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    set_bg(s1, C_DARK)
    add_rect(s1, 0.0, 0.0, 13.333, 0.10, fill_color=C_AMBER_BRIGHT)

    add_pill(s1, 0.80, 0.65, 5.85, 0.34, "PROYEK AKHIR BIG DATA  |  S1 TEKNIK INFORMATIKA UNESA", fill_color=C_COBALT, font_size=10.0)
    add_textbox(
        s1,
        0.80,
        1.22,
        11.6,
        1.55,
        "Pemodelan Siklus Atensi Isu Publik\nLintas Platform pada Skala Big Data",
        font_name=FONT_HEAD,
        font_size=38,
        bold=True,
        color=C_WHITE,
        line_spacing=1.12,
    )
    add_textbox(
        s1,
        0.80,
        2.85,
        11.2,
        0.72,
        "Kami mengolah 40.000 rekaman terkurasi dari YouTube API serta portal berita GDELT/RSS memakai Hadoop HDFS, Apache Spark (SQL dan MLlib), lalu menyimpannya ke MongoDB.",
        font_name=FONT_BODY,
        font_size=14.5,
        color=RGBColor(0xE2, 0xE8, 0xF0),
        line_spacing=1.25,
    )

    chips = [
        ("5 Dataset -> 40.000 Baris", C_TEAL),
        ("Hadoop HDFS (1,97 TB)", C_BLUE),
        ("Spark SQL & MLlib", C_COPPER),
        ("MongoDB NoSQL", RGBColor(0x33, 0x41, 0x55)),
    ]
    for idx, (clbl, ccol) in enumerate(chips):
        add_pill(s1, 0.80 + idx * 2.58, 3.82, 2.40, 0.36, clbl, fill_color=ccol, font_size=10.5)

    members = [
        ("Muhammad Anwar Ismail", "24051204161", "Klaster Docker, HDFS, Spark MLlib & MongoDB"),
        ("Ramzi Pandu Maarif", "24051204148", "Kurasi Data, Teori Downs & Validasi Statistik"),
        ("Adam Rahmatullah", "24051204162", "Akuisisi Data, Kepatuhan UU PDP & Uji Skala"),
        ("Ahmad Ramadhan Shobrunjamil", "24051204168", "Analisis Lintas Platform, Sentimen & Naskah"),
    ]
    coords = [(0.80, 4.55), (6.72, 4.55), (0.80, 5.65), (6.72, 5.65)]
    for (nm, nim, role), (mx, my) in zip(members, coords):
        add_rect(s1, mx, my, 5.75, 0.92, fill_color=RGBColor(0x16, 0x2A, 0x42), line_color=RGBColor(0x2D, 0x4A, 0x6D), line_pt=0.8, rounded=True, radius=0.08)
        tb = add_textbox(s1, mx + 0.18, my + 0.11, 5.4, 0.72)
        add_para(tb.text_frame, f"{nm}  (NIM {nim})", font_name=FONT_HEAD, font_size=12.8, bold=True, color=C_WHITE, space_after=2, first=True)
        add_para(tb.text_frame, role, font_size=10.8, color=RGBColor(0xCB, 0xD5, 0xE1), space_after=0)

    add_textbox(s1, 0.80, 6.82, 11.7, 0.32, "Kelompok 2 (Kelas TIE24)  |  Semester 5, Tahun 2026", font_size=11.0, color=RGBColor(0x94, 0xA3, 0xB8))
    set_notes(s1, "Pembuka oleh Anwar: perkenalan tim Kelompok 2 TIE24 dan gambaran singkat proyek.")

    # =========================================================================
    # SLIDE 2: PETA ALUR PRESENTASI (UX PANDUAN AUDIENS & TIM)
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    add_header(
        s2,
        "PANDUAN ALUR MATERI",
        C_COBALT,
        "Empat Bagian Utama yang Akan Kami Bahas",
        "Susunan ini dirancang agar alur dari pengambilan data hingga pemodelan mudah diikuti oleh seluruh audiens.",
        2,
        TOTAL,
        bg_color=C_SLATE_BG,
    )

    chapters = [
        ("01", "Slide 3 - 5", "Masalah & Asal Dataset", C_COBALT, C_CARD_BLUE,
         "• Mengapa siklus atensi perlu diukur lintas kanal.\n"
         "• Bagaimana jinwoo-crawl menarik 5 topik lewat YouTube API & portal berita.\n"
         "• Cara menyaring 58.549 baris mentah menjadi tepat 40.000 data seimbang."),
        ("02", "Slide 6 - 8", "Infrastruktur & Persiapan Data", C_BLUE, C_WHITE,
         "• Peran nyata Docker, HDFS, Apache Spark, serta MongoDB secara sederhana.\n"
         "• Bukti kontainer dan blok HDFS aktif.\n"
         "• Empat pembersihan krusial PySpark: pemisahan komentar, sentimen, dan penjajaran waktu."),
        ("03", "Slide 9 - 17", "Temuan SQL, MLlib & NoSQL", C_TEAL, C_CARD_TEAL,
         "• Pola kurva atensi jendela 29 hari serta alasan angka hari aktif 219 & 474 hari.\n"
         "• Perbandingan platform YouTube vs berita.\n"
         "• Kinerja Random Forest (97,09%), uji skala 10k-40k, dan baca-tulis MongoDB."),
        ("04", "Slide 18 - 19", "Evaluasi Jujur & Peran Tim", C_COPPER, C_CARD_AMBER,
         "• Tiga batasan teknis eksperimen yang kami temukan di VM lokal.\n"
         "• Simpulan utama beserta rencana lanjutan.\n"
         "• Pembagian tugas resmi tiap anggota dan daftar skrip siap demo."),
    ]
    for idx, (num, rng, hdr, col, card_bg, desc) in enumerate(chapters):
        cx = 0.62 + idx * 3.08
        add_rect(s2, cx, 1.56, 2.86, 5.25, fill_color=card_bg, line_color=C_BORDER, line_pt=0.9, rounded=True, radius=0.04)
        add_pill(s2, cx + 0.20, 1.78, 0.56, 0.44, num, fill_color=col, font_size=15.0, font_name=FONT_HEAD)
        add_textbox(s2, cx + 0.86, 1.84, 1.80, 0.32, rng, font_name=FONT_HEAD, font_size=11.0, bold=True, color=col)
        add_textbox(s2, cx + 0.20, 2.38, 2.46, 0.62, hdr, font_name=FONT_HEAD, font_size=15.5, bold=True, color=C_DARK, line_spacing=1.12)
        add_rect(s2, cx + 0.20, 3.06, 2.46, 0.015, fill_color=C_BORDER)
        add_textbox(s2, cx + 0.20, 3.22, 2.46, 3.40, desc, font_size=11.5, color=C_INK, line_spacing=1.32)

    set_notes(s2, "Anwar: beri gambaran singkat 4 bagian presentasi agar audiens paham alurnya sejak awal.")

    # =========================================================================
    # SLIDE 3: LANDASAN TEORI DOWNS (1972) & 5 TOPIK UJI KONTRAS
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    add_header(
        s3,
        "01 / KONSEP & TOPIK UJI",
        C_COBALT,
        "Mengukur Naik-Turunnya Perhatian Publik dengan Teori Downs (1972)",
        "Lima topik lintas bidang dipilih sengaja agar pola kemunculan, puncak, dan peluruhannya bisa saling dibandingkan.",
        3,
        TOTAL,
    )

    add_picture_fitted(s3, FIG_DIR / "ppt_downs_curve.png", 0.62, 1.48, 6.20, 3.65, frame_bg=C_WHITE, border_color=C_BORDER)

    add_rect(s3, 0.62, 5.24, 6.20, 1.68, fill_color=C_CARD_BLUE, line_color=C_BORDER, rounded=True, radius=0.05)
    tb3_l = add_textbox(s3, 0.80, 5.34, 5.85, 1.48)
    add_para(tb3_l.text_frame, "Kenapa Harus Lintas Platform & Sejajar Puncak?", font_name=FONT_HEAD, font_size=13.0, bold=True, color=C_COBALT, space_after=4, first=True)
    add_para(tb3_l.text_frame, "Kabar di portal berita dan obrolan video YouTube berjalan beriringan, namun tanggal meledaknya tiap isu selalu berbeda. Di Spark SQL, kami menggeser semua kurva agar hari puncaknya bertemu di titik t = 0.", font_size=11.5, color=C_INK, line_spacing=1.22, space_after=0)

    add_textbox(s3, 7.05, 1.48, 5.65, 0.34, "Lima Kata Kunci Kontras yang Kami Uji (Masing-masing 8.000 Baris)", font_name=FONT_HEAD, font_size=13.0, bold=True, color=C_DARK)
    topics_rows = [
        ["Pengunduran Gibran", "Politik Nasional", "Isu viral dadakan, lonjakan harian tajam lalu cepat redup"],
        ["Prabowo disadap", "Politik & Keamanan", "Isu sensitif berdurasi pendek dan memicu debat cepat"],
        ["GTA VI", "Hiburan Gim Global", "Antisipasi rilis gim, interaksi YouTube sangat masif"],
        ["Jen-Hsun Huang", "Teknologi AI", "Figur industri semikonduktor, memicu diskusi panjang"],
        ["karhutla", "Bencana Ekologis", "Peristiwa berulang tahunan, liputan berita formal kuat"],
    ]
    t3 = s3.shapes.add_table(6, 3, Inches(7.05), Inches(1.88), Inches(5.65), Inches(4.05)).table
    style_table(
        t3,
        [1.75, 1.45, 2.45],
        ["Kata Kunci", "Bidang", "Alasan Dipilih"],
        topics_rows,
        font_pt=10.5,
        aligns=[PP_ALIGN.LEFT, PP_ALIGN.LEFT, PP_ALIGN.LEFT],
    )

    add_rect(s3, 7.05, 6.08, 5.65, 0.84, fill_color=C_CARD_SLATE, line_color=C_BORDER, rounded=True, radius=0.06)
    add_textbox(s3, 7.22, 6.16, 5.32, 0.68, "Kombinasi isu politik sesaat, hiburan global, figur AI, dan bencana menahun memastikan model Machine Learning melihat variasi bentuk kurva yang nyata.", font_size=11.0, color=C_INK, line_spacing=1.20)
    set_notes(s3, "Ramzi: jelaskan 5 fase siklus atensi Downs dan alasan memilih 5 topik yang karakternya kontras.")

    # =========================================================================
    # SLIDE 4: MEKANISME AKUISISI 5 DATASET (JINWOO-CRAWL)
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    add_header(
        s4,
        "01 / MEKANISME PENGUMPULAN DATA",
        C_COBALT,
        "Cara Kami Mengumpulkan 5 Dataset Mentah Lewat jinwoo-crawl",
        "Setiap topik ditarik terpisah melalui aplikasi web crawler kelompok (React + FastAPI) lalu disimpan ke lima file JSON.",
        4,
        TOTAL,
        bg_color=C_SLATE_BG,
    )

    add_picture_fitted(s4, FIG_DIR / "ppt_crawl_mechanism.png", 0.62, 1.44, 12.08, 3.65, frame_bg=C_WHITE, border_color=C_BORDER)

    add_num_card(
        s4, 0.62, 5.22, 3.88, 1.72, "A", C_COPPER,
        "Penarikan YouTube API v3",
        "Endpoint search.list mengambil hingga 500 video per topik, lalu videos.list membaca views & likes. Delapan thread paralel menarik komentar netizen hingga total 49.997 baris.",
        fill_color=C_WHITE, title_size=12.0, body_size=10.6,
    )
    add_num_card(
        s4, 4.72, 5.22, 3.88, 1.72, "B", C_TEAL,
        "Penarikan Berita GDELT & Media ID",
        "Modul gdelt menelusuri GDELT Master GKG, arsip Detik.com per tahun, Kompas, AntaraNews, dan RSS media Indonesia. Total 8.552 artikel berita terkumpul (karhutla 7.369 baris).",
        fill_color=C_WHITE, title_size=12.0, body_size=10.6,
    )
    add_num_card(
        s4, 8.82, 5.22, 3.88, 1.72, "C", C_COBALT,
        "Filter Spam & Kepatuhan UU PDP",
        "Crawler otomatis membuang komentar judi daring (judol) dan duplikat hash/URL. Kami hanya membaca metadata publik terbuka tanpa cookie login pribadi sesuai UU No. 27/2022.",
        fill_color=C_CARD_BLUE, title_size=12.0, body_size=10.6,
    )
    set_notes(s4, "Adam: jelaskan alur kerja jinwoo-crawl untuk mendapatkan 5 file JSON terpisah (58.549 baris mentah) beserta aturan UU PDP.")

    # =========================================================================
    # SLIDE 5: MENYATUKAN 5 DATASET MENJADI 40.000 DATA (BUILD_DATASET_40K.PY)
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    add_header(
        s5,
        "01 / PENYATUAN & PENYEIMBANGAN DATA",
        C_COBALT,
        "Bagaimana 5 File Terpisah Disatukan Menjadi Tepat 40.000 Baris?",
        "Skrip build_dataset_40k.py menggabungkan 58.549 baris mentah lalu menyeimbangkan tiap topik agar adil saat masuk ke Spark.",
        5,
        TOTAL,
    )

    add_picture_fitted(s5, FIG_DIR / "ppt_unify_40k.png", 0.62, 1.46, 7.60, 4.35, frame_bg=C_WHITE, border_color=C_BORDER)

    add_rect(s5, 0.62, 5.96, 7.60, 0.98, fill_color=C_CARD_TEAL, line_color=C_BORDER, rounded=True, radius=0.05)
    add_textbox(
        s5,
        0.80,
        6.05,
        7.25,
        0.80,
        "Mengapa Dipilih Format NDJSON (46,5 MB) untuk Spark?  Berbeda dari CSV (24,04 MB), file NDJSON menyimpan satu dokumen JSON utuh per baris lengkap dengan isi teks penuh (content), stempel waktu UTC (published_at), dan penanda raw_data.type sehingga mudah dibaca paralel oleh Spark.",
        font_size=10.8,
        color=C_INK,
        line_spacing=1.22,
    )

    steps_40k = [
        ("1", C_COBALT, "Gabung & Deduplikasi Lintas File",
         "Kelima JSON dibaca bersamaan lalu disaring berdasarkan canonical_url unik, menyisakan 58.547 baris bebas tautan ganda."),
        ("2", C_BLUE, "Pisahkan Artikel, Video, dan Komentar",
         "Rekaman dipilah ke tiga kelompok supaya video induk (451-500 buah/topik) tetap dipertahankan utuh."),
        ("3", C_TEAL, "Stratified Sampling Bulanan (seed=42)",
         "Kuota dikunci 8.000/topik. Berita karhutla (7.369) diambil merata tiap bulan jadi 4.000 agar tahun 2021-2026 seimbang, lalu sisa kuota diisi komentar berstrata."),
        ("4", C_COPPER, "Acak Urutan & Ekspor ke HDFS",
         "Seluruh 40.000 baris diacak lalu ditulis menjadi uas_dataset_40k.json (NDJSON) dan uas_dataset_40k.csv."),
    ]
    for idx, (num, bcol, st_hdr, st_body) in enumerate(steps_40k):
        add_num_card(
            s5, 8.42, 1.46 + idx * 1.38, 4.28, 1.26, num, bcol,
            st_hdr, st_body, fill_color=C_SLATE_BG, title_size=11.5, body_size=10.1,
        )

    set_notes(s5, "Adam: jelaskan transformasi 58.549 baris menjadi tepat 40.000 baris seimbang lewat build_dataset_40k.py dan alasan memilih NDJSON.")

    # =========================================================================
    # SLIDE 6: EKOSISTEM BIG DATA UNTUK PEMULA
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    add_header(
        s6,
        "02 / ARSITEKTUR SISTEM",
        C_BLUE,
        "Mengenal Peran Setiap Teknologi di Ekosistem Big Data Kami",
        "Penjelasan ringkas fungsi masing-masing layanan dalam alur pengolahan dari file mentah hingga basis data siap baca.",
        6,
        TOTAL,
        bg_color=C_SLATE_BG,
    )

    add_picture_fitted(s6, FIG_DIR / "ppt_architecture.png", 0.62, 1.46, 12.08, 3.05, frame_bg=C_WHITE, border_color=C_BORDER)

    roles = [
        ("1", C_DARK, "Docker (11 Kontainer)",
         "Membungkus seluruh layanan (Hadoop, Spark, MongoDB, Kafka) di WSL2 berkapasitas 8 vCPU dan 3,45 GiB RAM agar berjalan seragam tanpa bentrok konfigurasi."),
        ("2", C_BLUE, "HDFS (Gudang File)",
         "NameNode bertindak sebagai pengatur indeks alamat, sedangkan datanode1 dan datanode2 (total 1,97 TB) menyimpan pecahan blok file uas_dataset_40k.json."),
        ("3", C_COPPER, "Spark (Mesin Hitung)",
         "Membaca NDJSON langsung dari HDFS dengan parameter --master local[4] --driver-memory 1280m, lalu menjalankan SQL dan Machine Learning serta menyimpan Parquet."),
        ("4", C_TEAL, "MongoDB (Hasil Akhir)",
         "Menampung hasil ringkasan siklus (5 dokumen) dan sampel prediksi (250 dokumen) dalam format JSON supaya cepat ditarik aplikasi atau dasbor."),
    ]
    for idx, (num, bcol, rhdr, rdesc) in enumerate(roles):
        add_num_card(
            s6, 0.62 + idx * 3.08, 4.70, 2.86, 2.24, num, bcol,
            rhdr, rdesc, fill_color=C_WHITE, title_size=11.5, body_size=10.4,
        )

    set_notes(s6, "Anwar: jelaskan peran Docker, HDFS, Spark, dan MongoDB secara sederhana agar semua anggota tim paham alurnya.")

    # =========================================================================
    # SLIDE 7: BUKTI KLASTER & UNGGAHAN HDFS (SHOT 1)
    # =========================================================================
    s7 = prs.slides.add_slide(blank)
    add_header(
        s7,
        "02 / BUKTI INFRASTRUKTUR",
        C_BLUE,
        "Verifikasi 11 Kontainer Aktif dan Unggahan Dataset ke HDFS",
        "Tangkapan layar terminal membuktikan file NDJSON 46,5 MB tersimpan aman pada dua DataNode aktif tanpa blok rusak.",
        7,
        TOTAL,
    )

    add_picture_fitted(s7, SHOT_DIR / "shot1_cluster_hdfs_ingest.png", 0.62, 1.48, 8.35, 5.42, frame_bg=C_TERM_BG, border_color=C_DARK, rounded=True)

    proofs_1 = [
        ("1", C_TEAL, "Status docker ps", "Kesebelas kontainer termasuk namenode, 2 datanode, spark-master, dan mongodb-praktikum berjalan aktif (Up)."),
        ("2", C_BLUE, "Direktori HDFS Raw", "Perintah hdfs dfs -ls menunjukkan berkas uas_dataset_40k.json (46.5 M) di /user/bigdata/uas/raw."),
        ("3", C_COBALT, "Pemakaian Ruang (du)", "Total ruang terpakai di folder raw tercatat 46.5 M sebelum folder output diisi oleh hasil Spark."),
        ("4", C_AMBER, "Laporan dfsadmin", "Tercatat Live datanodes (2) dari kapasitas 1,97 TB dengan DFS Used 94,30 MB serta 0 blok corrupt."),
    ]
    for idx, (num, col, phdr, pdesc) in enumerate(proofs_1):
        add_num_card(
            s7, 9.18, 1.48 + idx * 1.38, 3.52, 1.26, num, col,
            phdr, pdesc, fill_color=C_SLATE_BG, title_size=11.5, body_size=10.1,
        )

    set_notes(s7, "Anwar: tunjukkan bukti terminal 11 kontainer dan file 46,5 MB di HDFS dengan 2 DataNode hidup.")

    # =========================================================================
    # SLIDE 8: EMPAT LANGKAH PRAPEMROSESAN PYSPARK (31,629 DETIK)
    # =========================================================================
    s8 = prs.slides.add_slide(blank)
    add_header(
        s8,
        "02 / PRAPEMROSESAN PYSPARK",
        C_BLUE,
        "Empat Langkah Pembersihan di PySpark (Selesai dalam 31,629 Detik)",
        "Sebelum dihitung di SQL dan MLlib, data mentah dari HDFS melewati empat perbaikan struktur agar metriknya akurat.",
        8,
        TOTAL,
        bg_color=C_SLATE_BG,
    )

    prep_cards = [
        ("1", C_COBALT, "Validasi Skema & Pecah Waktu UTC",
         "• Kondisi Awal: Data JSON menyimpan waktu UTC penuh pada published_at serta potensi duplikat URL.\n"
         "• Perbaikan PySpark: Membuang duplikat canonical_url lalu memecah timestamp menjadi pub_date (tanggal) dan pub_hour (jam 0-23).\n"
         "• Hasil: Seluruh 40.000 baris lolos bersih (0 baris terbuang)."),
        ("2", C_COPPER, "Pemisahan Entitas Induk vs Komentar (is_parent)",
         "• Masalah: Ribuan komentar netizen di YouTube memiliki nilai views = 0. Jika dicampur, rata-rata views video langsung jatuh.\n"
         "• Perbaikan PySpark: Memberi tanda is_parent = 1 untuk artikel berita dan video induk, serta is_parent = 0 untuk komentar.\n"
         "• Hasil: Perhitungan rata-rata views dan media unik menjadi valid."),
        ("3", C_TEAL, "Skoring Ulang Sentimen Dwibahasa (ID + EN)",
         "• Masalah: Rekaman dari YouTube API membawa skor sentimen bawaan 0 (missing baseline).\n"
         "• Perbaikan PySpark: Menghitung ulang polaritas memakai 30 kata positif dan 38 kata negatif lewat rumus (N_pos - N_neg) / (N_pos + N_neg + 1,0).\n"
         "• Hasil: Tiap baris terbagi rapi ke Positif (> 0,05), Negatif (< -0,05), dan Netral."),
        ("4", C_BLUE, "Penjajaran Waktu ke Hari Puncak (day_from_peak)",
         "• Masalah: Lima isu memuncak pada tanggal berbeda (17 Okt sampai 19 Nov 2026), sehingga tanggal kalender sulit dibandingkan langsung.\n"
         "• Perbaikan PySpark: Menghitung DATEDIFF(pub_date, peak_date) agar hari puncak semua topik sejajar di titik t = 0.\n"
         "• Hasil: Laju kenaikan dan penurunan atensi bisa diukur setara."),
    ]
    positions_2x2 = [(0.62, 1.48), (6.78, 1.48), (0.62, 4.28), (6.78, 4.28)]
    for (num, col, hdr, body), (px, py) in zip(prep_cards, positions_2x2):
        add_num_card(
            s8, px, py, 5.92, 2.62, num, col,
            hdr, body, fill_color=C_WHITE, title_size=13.0, body_size=11.0,
        )

    set_notes(s8, "Ramzi: jelaskan 4 langkah preprocessing PySpark dalam 31,629 detik, terutama pemisahan is_parent dan skoring ulang sentimen.")

    # =========================================================================
    # SLIDE 9: HASIL SPARK SQL (1) — SIKLUS ATENSI & CARA MEMBACA GRAFIK
    # =========================================================================
    s9 = prs.slides.add_slide(blank)
    add_header(
        s9,
        "03 / HASIL SPARK SQL (ANALISIS 1 & 2)",
        C_TEAL,
        "Isu Politik Viral Meredup Cepat, Isu Ekologis Bertahan Menahun",
        "Kurva disejajarkan pada jendela 29 hari (t = -14 sampai +14) agar lonjakan dan penurunan pascapuncak tampak jelas.",
        9,
        TOTAL,
    )

    add_picture_fitted(s9, FIG_DIR / "fig1_issue_attention_cycle.png", 0.62, 1.40, 12.08, 3.80, frame_bg=C_WHITE, border_color=C_BORDER)

    guide_cards = [
        ("1", C_COBALT, "Cara Baca Grafik Kiri (29 Hari)",
         "Sumbu mendatar berfokus pada t = -14 sampai +14 di sekitar puncak masing-masing topik (t = 0 dengan volume dinormalisasi ke 1,0). Fokus 29 hari ini memudahkan perbandingan bentuk kurva secara langsung."),
        ("2", C_COPPER, "Ledakan Akut Topik Politik",
         "Pengunduran Gibran (puncak 12 Nov, 2.555/hari) dan Prabowo disadap (puncak 4 Nov, 2.291/hari) menempel di nol pada t = -3, melonjak lurus ke 1,0 di t = 0, lalu jatuh lebih dari 72% dalam 3 hari (84,38% & 72,37%)."),
        ("3", C_TEAL, "Pantulan & Ketahanan Kronis",
         "Jen-Hsun Huang mencatat rasio diskusi tertinggi (14,87x) dan memantul kembali pada H+11. Di sisi lain, karhutla (puncak 17 Okt, 347/hari) turun paling landai sebesar 35,73% dalam 3 hari dengan rasio diskusi 0,78x."),
    ]
    for idx, (num, col, ghdr, gbody) in enumerate(guide_cards):
        add_num_card(
            s9, 0.62 + idx * 4.08, 5.30, 3.92, 1.66, num, col,
            ghdr, gbody, fill_color=C_SLATE_BG, title_size=11.5, body_size=10.0,
        )

    set_notes(s9, "Ramzi: bahas cara membaca kurva jendela 29 hari pada fig1, kontras isu politik viral vs karhutla, dan gelombang kedua Jen-Hsun Huang.")

    # =========================================================================
    # SLIDE 10: PENJELASAN ANGKA "HARI AKTIF" (ARSIP LAMA VS OKT-NOV 2026)
    # =========================================================================
    s10 = prs.slides.add_slide(blank)
    add_header(
        s10,
        "03 / PENDALAMAN METODOLOGI",
        C_AMBER,
        "Catatan Penting: Mengapa Angka 'Hari Aktif' Bisa Mencapai 219 & 474 Hari?",
        "Membedakan masa viral gelombang terbaru (Okt-Nov 2026) dari efek pencarian arsip lama saat menghitung COUNT(DISTINCT pub_date).",
        10,
        TOTAL,
        bg_color=C_SLATE_BG,
    )

    add_picture_fitted(s10, FIG_DIR / "ppt_active_days_explainer.png", 0.62, 1.40, 12.08, 3.52, frame_bg=C_WHITE, border_color=C_BORDER)

    add_rect(s10, 0.62, 5.06, 5.90, 1.90, fill_color=C_WHITE, line_color=C_BORDER, rounded=True, radius=0.05)
    tb10_l = add_textbox(s10, 0.82, 5.16, 5.50, 1.70)
    add_para(tb10_l.text_frame, "Asal Angka 219 Hari (Gibran) & 474 Hari (Jen-Hsun Huang)", font_name=FONT_HEAD, font_size=12.5, bold=True, color=C_COBALT, space_after=5, first=True)
    add_para(
        tb10_l.text_frame,
        "Bila dihitung pada gelombang viral terbarunya, Prabowo disadap (35 hr), Pengunduran Gibran (45 hr), GTA VI (52 hr), dan Jen-Hsun Huang (56 hr) terpusat pada Oktober-November 2026. Pencarian YouTube dan GDELT turut menarik video dokumenter atau berita arsip 2023-2025, lalu fungsi COUNT(DISTINCT pub_date) menghitung tiap tanggal lama itu sebagai satu hari aktif meski hanya berisi satu rekaman.",
        font_size=10.4,
        color=C_INK,
        line_spacing=1.20,
        space_after=0,
    )

    add_rect(s10, 6.80, 5.06, 5.90, 1.90, fill_color=C_CARD_TEAL, line_color=C_BORDER, rounded=True, radius=0.05)
    tb10_r = add_textbox(s10, 7.00, 5.16, 5.50, 1.70)
    add_para(tb10_r.text_frame, "Perbandingan Nyata dengan Isu Kronis karhutla (744 Hari)", font_name=FONT_HEAD, font_size=12.5, bold=True, color=C_TEAL, space_after=5, first=True)
    add_para(
        tb10_r.text_frame,
        "Pada empat topik non-ekologi, 81,8% hingga 99,9% rekaman berkumpul di Oktober-November 2026. Kondisi ini berlawanan dengan karhutla: sebanyak 40,5% (3.240 dari 8.000 baris) benar-benar tersebar nyata sepanjang 2021 hingga September 2026, sehingga angka 744 hari aktif mencerminkan liputan bencana tahunan yang terus berulang.",
        font_size=10.4,
        color=C_INK,
        line_spacing=1.20,
        space_after=0,
    )

    set_notes(s10, "Ramzi: slide khusus untuk menjawab pertanyaan dosen mengenai perbedaan hari aktif total vs gelombang Okt-Nov 2026.")

    # =========================================================================
    # SLIDE 11: HASIL SPARK SQL (2) — PLATFORM, SENTIMEN & LIKES
    # =========================================================================
    s11 = prs.slides.add_slide(blank)
    add_header(
        s11,
        "03 / HASIL SPARK SQL (ANALISIS 2B & 3)",
        C_TEAL,
        "Struktur Platform Menentukan Jangkauan, Sentimen, dan Interaksi",
        "Setelah entitas induk dipisahkan dari komentar, terlihat perbedaan perilaku audiens antara topik hiburan, politik, dan bencana.",
        11,
        TOTAL,
    )

    add_picture_fitted(s11, FIG_DIR / "fig2_platform_sentiment_engagement.png", 0.62, 1.42, 12.08, 3.82, frame_bg=C_WHITE, border_color=C_BORDER)

    plat_cards = [
        ("1", C_COBALT, "Jangkauan Raksasa YouTube: GTA VI",
         "Video GTA VI (451 induk di 370 media unik) meraih rerata 2.521.335 views dan 48.016 likes per video dengan sentimen positif (+0,0782)."),
        ("2", C_COPPER, "Dominasi Portal Berita: karhutla",
         "Terdapat 4.000 berita dari 65 portal GDELT/RSS berbanding 3.500 komentar (rasio diskusi terendah 0,78x). Sentimen rerata paling negatif (-0,4733; 6.917 baris negatif)."),
        ("3", C_TEAL, "Korelasi Sentimen vs Likes (N = 40.000)",
         "Kelompok Positif (5.609 baris) memperoleh rerata 1.725,28 likes (269,1 karakter), Netral (18.688) meraih 1.124,60 likes, dan Negatif (15.703) sebesar 182,36 likes karena padat artikel berita."),
    ]
    for idx, (num, col, phdr, pbody) in enumerate(plat_cards):
        add_num_card(
            s11, 0.62 + idx * 4.08, 5.34, 3.92, 1.62, num, col,
            phdr, pbody, fill_color=C_SLATE_BG, title_size=11.5, body_size=10.1,
        )

    set_notes(s11, "Shobrun: jelaskan perbandingan komposisi platform, dominasi jangkauan GTA VI, berita karhutla, dan sebaran likes per sentimen.")

    # =========================================================================
    # SLIDE 12: BUKTI EKSEKUSI SPARK SQL & KELUARAN PARQUET
    # =========================================================================
    s12 = prs.slides.add_slide(blank)
    add_header(
        s12,
        "03 / BUKTI EKSEKUSI SPARK SQL",
        C_BLUE,
        "Eksekusi Kueri Spark SQL dan Penulisan Parquet ke HDFS (17,936 Detik)",
        "Tampilan langsung hasil spark-submit yang mencetak tabel Analisis 1, 2B, 3A, dan 3B dari 40.000 rekaman bersih.",
        12,
        TOTAL,
        bg_color=C_SLATE_BG,
    )

    add_picture_fitted(s12, SHOT_DIR / "shot2_spark_sql_results.png", 0.62, 1.46, 6.20, 5.46, frame_bg=C_TERM_BG, border_color=C_DARK, rounded=True)

    sql_notes = [
        ("1", C_COBALT, "Pembacaan Langsung dari HDFS",
         "Skrip uas_spark_pipeline.py membaca 40.000 baris NDJSON langsung dari namenode:8020 dan memvalidasi skema sebelum membuat Temp View SQL."),
        ("2", C_BLUE, "Fungsi Window & Agregasi SQL",
         "Kueri memakai ROW_NUMBER() OVER (PARTITION BY keyword) untuk mengunci tanggal puncak tiap isu serta DATEDIFF() guna menghitung jarak hari."),
        ("3", C_TEAL, "Menulis Hasil dalam Format Parquet",
         "Output harian (daily_cycles.parquet) dan ringkasan topik (keyword_lifecycle.parquet) disimpan ke HDFS. Format biner per kolom ini jauh lebih ringkas dan cepat dibaca ulang dibanding JSON."),
    ]
    for idx, (num, col, shdr, sbody) in enumerate(sql_notes):
        add_num_card(
            s12, 7.05, 1.46 + idx * 1.85, 5.65, 1.68, num, col,
            shdr, sbody, fill_color=C_WHITE, title_size=12.5, body_size=11.0,
        )

    set_notes(s12, "Anwar: verifikasi log terminal spark-submit dan jelaskan alasan hasil SQL disimpan dalam format Parquet ke HDFS.")

    # =========================================================================
    # SLIDE 13: KONSEP SPARK MLLIB, FITUR, & ANTI-LEAKAGE (RAMAH PEMULA)
    # =========================================================================
    s13 = prs.slides.add_slide(blank)
    add_header(
        s13,
        "03 / KONSEP MACHINE LEARNING (MLLIB)",
        C_COBALT,
        "Merancang Model Prediksi Siklus Atensi dan Interaksi di Spark MLlib",
        "Penjelasan sederhana mengenai target prediksi, pengolahan teks menjadi angka, dan cara mencegah model 'menyontek'.",
        13,
        TOTAL,
    )

    # Left: 2 Tasks
    add_textbox(s13, 0.62, 1.46, 5.85, 0.34, "Dua Tugas Pemodelan (Split 80% Latih : 20% Uji, seed=42)", font_name=FONT_HEAD, font_size=13.5, bold=True, color=C_DARK)

    add_num_card(
        s13, 0.62, 1.86, 5.85, 2.36, "T1", C_COBALT,
        "Klasifikasi 3 Fase Siklus Hidup Isu",
        "Model menebak kategori durasi sebuah unggahan berdasarkan teks dan metadatanya:\n"
        "• Kelas 0 (Viral Akut Singkat): kurang dari 100 hari aktif (Prabowo disadap: 42 hr).\n"
        "• Kelas 1 (Sorotan Menengah): 100 sampai 300 hari (GTA VI: 152 hr; Peng. Gibran: 219 hr).\n"
        "• Kelas 2 (Berkelanjutan): di atas 300 hari aktif (Jen-Hsun Huang: 474 hr; karhutla: 744 hr).",
        fill_color=C_CARD_BLUE, title_size=12.5, body_size=10.8,
    )
    add_num_card(
        s13, 0.62, 4.38, 5.85, 2.48, "T2", C_COPPER,
        "Regresi Intensitas Interaksi — log1p(likes)",
        "Model menaksir perkiraan jumlah likes (dalam skala logaritmik agar angka jutaan dan puluhan tetap seimbang).\n"
        "• Algoritma yang diadu: GBTRegressor (30 pohon bertingkat, maxDepth=6) melawan LinearRegression.\n"
        "• Kolom likes dilepas dari fitur input supaya model benar-benar menebak dari karakteristik konten.",
        fill_color=C_CARD_AMBER, title_size=12.5, body_size=10.8,
    )

    # Right: Feature Pipeline & Anti-Leakage
    add_textbox(s13, 6.75, 1.46, 5.95, 0.34, "Bagaimana Teks Diubah Menjadi Fitur & Aturan Anti-Leakage", font_name=FONT_HEAD, font_size=13.5, bold=True, color=C_DARK)

    add_num_card(
        s13, 6.75, 1.86, 5.95, 2.75, "F", C_BLUE,
        "Pipeline Ekstraksi Fitur Teks + Metadata",
        "• Fitur Teks (512 dimensi): Judul + konten dipecah kata lewat Tokenizer -> HashingTF (512 fitur) -> IDF (minDocFreq=3) untuk mengukur bobot kata penting.\n"
        "• Sembilan Fitur Numerik & Kategori: platform, jenis rekaman, panjang judul/isi, jumlah kata, sentimen hitung ulang, jam terbit, log_views, dan log_likes.\n"
        "• Normalisasi: StandardScaler untuk RF/LR; fitur log non-negatif serta (sentimen+1)/2 agar Naive Bayes bebas nilai minus.",
        fill_color=C_SLATE_BG, title_size=12.5, body_size=10.5,
    )

    add_num_card(
        s13, 6.75, 4.78, 5.95, 2.08, "!", C_TEAL,
        "Pencegahan Kebocoran Fitur (Anti-Data Leakage)",
        "Kolom keyword dan active_days sengaja dikeluarkan dari data latih. Jika dua kolom itu ikut masuk, model akan langsung menghafal label jawabannya secara curang. Dengan membuang keduanya, model diuji kemampuannya mengenali pola kata dan interaksi konten.",
        fill_color=C_CARD_TEAL, title_size=12.5, body_size=10.8,
    )

    set_notes(s13, "Adam: jelaskan dua tugas MLlib, cara mengubah teks menjadi fitur TF-IDF + 9 metadata, dan mengapa keyword/active_days dibuang.")

    # =========================================================================
    # SLIDE 14: HASIL KLASIFIKASI & CONFUSION MATRIX (FIG 3)
    # =========================================================================
    s14 = prs.slides.add_slide(blank)
    add_header(
        s14,
        "03 / EVALUASI KLASIFIKASI MLLIB",
        C_TEAL,
        "Random Forest Meraih Akurasi 97,09% pada 7.865 Baris Data Uji",
        "Perbandingan tiga algoritma klasifikasi beserta cara membaca ketepatan prediksi pada matriks konfusi.",
        14,
        TOTAL,
        bg_color=C_SLATE_BG,
    )

    add_picture_fitted(s14, FIG_DIR / "fig3_mllib_evaluation_cm.png", 0.62, 1.42, 12.08, 3.82, frame_bg=C_WHITE, border_color=C_BORDER)

    cls_cards = [
        ("1", C_COBALT, "Perbandingan Tiga Algoritma (40k)",
         "RandomForest (50 pohon) unggul di akurasi 97,09% (F1 = 0,9708) dalam 33,13 detik. LogisticRegression meraih 95,08% (63,07 dtk), sedangkan NaiveBayes selesai tercepat (2,23 dtk) dengan akurasi 86,47%."),
        ("2", C_TEAL, "Cara Baca Confusion Matrix",
         "Kotak diagonal biru tua menunjukkan jumlah tebakan yang tepat sasaran. Dari 7.865 baris data uji: Kelas 0 benar 1.506/1.591 (94,7%), Kelas 1 benar 3.126/3.175 (98,5%), dan Kelas 2 benar 3.004/3.099 (96,9%)."),
        ("3", C_AMBER, "Mengapa Random Forest Unggul?",
         "Random Forest menggabungkan 50 pohon keputusan sehingga mampu menangkap kombinasi kata dan metrik non-linear. Naive Bayes lebih rendah karena menganggap tiap kata dan fitur berdiri bebas satu sama lain."),
    ]
    for idx, (num, col, chdr, cbody) in enumerate(cls_cards):
        add_num_card(
            s14, 0.62 + idx * 4.08, 5.34, 3.92, 1.62, num, col,
            chdr, cbody, fill_color=C_WHITE, title_size=11.4, body_size=10.0,
        )

    set_notes(s14, "Adam: paparkan keunggulan RandomForest 97,09% dan ajarkan audiens cara membaca kotak diagonal Confusion Matrix pada 7.865 data uji.")

    # =========================================================================
    # SLIDE 15: UJI SKALABILITAS (10k -> 25k -> 40k) & EVALUASI REGRESI
    # =========================================================================
    s15 = prs.slides.add_slide(blank)
    add_header(
        s15,
        "03 / UJI SKALA & REGRESI INTERAKSI",
        C_COBALT,
        "Saat Data Naik 4 Kali Lipat, Kueri SQL Tetap < 1 Detik & Akurasi Ikut Naik",
        "Mengukur perubahan waktu komputasi dan akurasi dari 10.000, 25.000, hingga 40.000 baris berikut perbandingan dua model regresi.",
        15,
        TOTAL,
    )

    add_picture_fitted(s15, FIG_DIR / "fig4_scale_benchmark_regression.png", 0.62, 1.42, 12.08, 3.68, frame_bg=C_WHITE, border_color=C_BORDER)

    # Bottom Left: Crisp scale table
    t15 = s15.shapes.add_table(4, 6, Inches(0.62), Inches(5.24), Inches(6.15), Inches(1.70)).table
    style_table(
        t15,
        [1.05, 0.90, 1.05, 1.05, 1.05, 1.05],
        ["Skala Data", "SQL Agg", "MLlib Total", "RF Acc", "GBT R²", "GBT RMSE"],
        [
            ["10.000", "0,42 dtk", "64,56 dtk", "96,56%", "0,4493", "1,6378"],
            ["25.000", "0,99 dtk", "82,74 dtk", "96,46%", "0,4689", "1,5967"],
            ["40.000", "0,63 dtk", "196,01 dtk", "97,09%", "0,5229", "1,5543"],
        ],
        font_pt=10.0,
        aligns=[PP_ALIGN.CENTER, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT],
    )

    # Bottom Right: Clear plain-language interpretation
    add_rect(s15, 6.96, 5.24, 5.74, 1.70, fill_color=C_CARD_BLUE, line_color=C_BORDER, rounded=True, radius=0.05)
    tb15 = add_textbox(s15, 7.16, 5.32, 5.35, 1.54)
    add_para(tb15.text_frame, "Makna Hasil Uji Skala & Regresi log1p(likes)", font_name=FONT_HEAD, font_size=12.0, bold=True, color=C_COBALT, space_after=4, first=True)
    add_para(
        tb15.text_frame,
        "• SQL Tetap Cepat (< 1 detik): Pemanfaatan memori cache Spark menjaga agregasi 40.000 baris selesai dalam 0,63 detik.\n"
        "• Peningkatan Data Bantu Prediksi: GBTRegressor menekan kesalahan RMSE dari 1,64 ke 1,55 dan menaikkan R² ke 0,5229, melampaui LinearRegression (R² 0,4735).",
        font_size=10.4,
        color=C_INK,
        line_spacing=1.22,
        space_after=0,
    )

    set_notes(s15, "Anwar: jelaskan hasil benchmark 10k-40k dan alasan GBTRegressor lebih akurat dibanding LinearRegression.")

    # =========================================================================
    # SLIDE 16: BUKTI TERMINAL MLLIB BENCHMARK & OUTPUT PARQUET (SHOT 3)
    # =========================================================================
    s16 = prs.slides.add_slide(blank)
    add_header(
        s16,
        "03 / BUKTI EKSEKUSI MLLIB & HDFS OUTPUT",
        C_BLUE,
        "Log Terminal Benchmark Tiga Skala dan Keluaran Parquet di HDFS",
        "Seluruh pelatihan pada 10.000, 25.000, dan 40.000 baris selesai dengan status SPARK_EXIT=0 beserta tiga direktori Parquet.",
        16,
        TOTAL,
        bg_color=C_SLATE_BG,
    )

    add_picture_fitted(s16, SHOT_DIR / "shot3_mllib_benchmark_hdfs_out.png", 0.62, 1.42, 12.08, 4.02, frame_bg=C_TERM_BG, border_color=C_DARK, rounded=True)

    proofs_3 = [
        ("1", C_COBALT, "Eksekusi Bersih (Exit Code 0)",
         "Tiga blok [Benchmark n=10000/25000/40000] menyelesaikan seluruh 3 klasifier dan 2 regressor berurutan tanpa out-of-memory pada driver 1280m."),
        ("2", C_TEAL, "Tiga Keluaran Parquet di HDFS",
         "hdfs dfs -ls menampilkan daily_cycles.parquet, keyword_lifecycle.parquet, dan rf_predictions_sample.parquet di /user/bigdata/uas/output."),
        ("3", C_COPPER, "Siap Lanjut ke Tahap NoSQL",
         "Sampel 250 hasil prediksi Random Forest dan 5 ringkasan topik juga diekspor ke JSON untuk dimasukkan ke basis data MongoDB."),
    ]
    for idx, (num, col, bhdr, bbody) in enumerate(proofs_3):
        add_num_card(
            s16, 0.62 + idx * 4.08, 5.56, 3.92, 1.40, num, col,
            bhdr, bbody, fill_color=C_WHITE, title_size=11.3, body_size=9.9,
        )

    set_notes(s16, "Anwar: perlihatkan bukti log terminal benchmark 10k-40k beserta tiga folder Parquet di HDFS.")

    # =========================================================================
    # SLIDE 17: INTEGRASI NOSQL MONGODB (SHOT 4)
    # =========================================================================
    s17 = prs.slides.add_slide(blank)
    add_header(
        s17,
        "03 / INTEGRASI NOSQL (OPSIONAL 6D)",
        C_TEAL,
        "Menyimpan Hasil Akhir Spark ke MongoDB agar Cepat Diakses Aplikasi",
        "Sesuai Panduan bagian 6D, MongoDB berfungsi di bagian hilir sebagai penyimpan dokumen JSON hasil olahan HDFS dan Spark.",
        17,
        TOTAL,
    )

    add_num_card(
        s17, 0.62, 1.48, 5.72, 1.56, "?", C_COBALT,
        "Kenapa Tetap Pakai MongoDB di Samping HDFS?",
        "HDFS dan Spark unggul untuk pengolahan data besar secara massal (batch). Setelah selesai, ringkasannya ditaruh di MongoDB (database uas_bigdata) agar dasbor atau API bisa membaca satu topik dalam hitungan milidetik.",
        fill_color=C_CARD_BLUE, title_size=12.0, body_size=10.5,
    )
    add_num_card(
        s17, 0.62, 3.18, 5.72, 1.72, "1", C_BLUE,
        "Koleksi issue_summaries (5 Dokumen)",
        "Menyimpan active_days, peak_date, peak_volume, discussion_ratio, dan decay_rate_3d_pct tiap topik. Operasi baca diuji dengan:\ndb.issue_summaries.find().sort({peak_volume: -1})",
        fill_color=C_SLATE_BG, title_size=12.0, body_size=10.4,
    )
    add_num_card(
        s17, 0.62, 5.04, 5.72, 1.88, "2", C_TEAL,
        "Koleksi ml_predictions (250 Dokumen Sampel)",
        "Memuat sampel prediksi RandomForestClassifier (actual_class vs predicted_class). Diuji lewat insertMany(), countDocuments(), dan pipeline agregasi $group yang mengembalikan seluruh 9 grup perbandingan secara utuh.",
        fill_color=C_CARD_TEAL, title_size=12.0, body_size=10.4,
    )

    add_picture_fitted(s17, SHOT_DIR / "shot4_mongodb_verify.png", 6.56, 1.48, 6.14, 5.44, frame_bg=C_TERM_BG, border_color=C_DARK, rounded=True)

    set_notes(s17, "Shobrun: jelaskan peran MongoDB sebagai penyimpan hilir, dua koleksi di uas_bigdata, serta bukti tulis dan agregasi $group.")

    # =========================================================================
    # SLIDE 18: KESIMPULAN, BATASAN JUJUR, & ARAH PENGEMBANGAN
    # =========================================================================
    s18 = prs.slides.add_slide(blank)
    add_header(
        s18,
        "04 / EVALUASI & KESIMPULAN",
        C_COPPER,
        "Simpulan Utama, Catatan Batasan, dan Rencana Pengembangan",
        "Rangkuman temuan dari 40.000 rekaman beserta evaluasi jujur mengenai batas teknis yang masih perlu ditingkatkan.",
        18,
        TOTAL,
        bg_color=C_SLATE_BG,
    )

    # Top row: 2 Conclusion cards
    add_num_card(
        s18, 0.62, 1.48, 5.92, 2.15, "C1", C_COBALT,
        "Simpulan 1 — Siklus Atensi Terbukti Kontras Antar Domain",
        "Alur HDFS + Spark SQL sukses mengolah 40.000 baris lintas platform. Topik politik mendadak (Pengunduran Gibran & Prabowo disadap) merosot 72-84% hanya dalam 3 hari, sementara isu lingkungan tahunan karhutla bertahan 744 hari aktif (40,5% arsip 2021-Sept 2026) dengan penurunan paling landai (35,73%) dan sentimen terendah (-0,4733).",
        fill_color=C_WHITE, title_size=12.5, body_size=10.7,
    )
    add_num_card(
        s18, 6.78, 1.48, 5.92, 2.15, "C2", C_TEAL,
        "Simpulan 2 — Performa MLlib Stabil & MongoDB Terverifikasi",
        "RandomForestClassifier meraih akurasi uji 97,09% (F1 = 0,9708) tanpa memakai kolom kata kunci, sedangkan GBTRegressor mencapai R² 0,5229 (RMSE 1,5543) untuk menaksir interaksi likes. Keduanya membaik saat skala dinaikkan dari 10k ke 40k baris, dan seluruh ringkasan terverifikasi di MongoDB.",
        fill_color=C_WHITE, title_size=12.5, body_size=10.7,
    )

    # Bottom left: 3 Honest Limitations
    add_rect(s18, 0.62, 3.82, 7.65, 3.12, fill_color=C_CARD_RED, line_color=C_BORDER, rounded=True, radius=0.05)
    tb18_l = add_textbox(s18, 0.84, 3.94, 7.22, 2.88)
    add_para(tb18_l.text_frame, "Tiga Batasan Teknis yang Kami Catat Secara Jujur", font_name=FONT_HEAD, font_size=13.0, bold=True, color=C_COPPER, space_after=8, first=True)
    add_mixed_para(
        tb18_l.text_frame,
        [("1. Pelabelan Empiris per Kata Kunci: ", True, False, C_DARK, None),
         ("Label tiga kelas diturunkan dari active_days lima topik uji, sehingga model ikut menangkap kosakata khas topiknya. Pengujian topik baru perlu ambang deret waktu murni.", False, False, None, None)],
        font_size=10.8, space_after=7,
    )
    add_mixed_para(
        tb18_l.text_frame,
        [("2. Leksikon Sentimen Statis: ", True, False, C_DARK, None),
         ("Kamus 30 kata positif dan 38 kata negatif belum mampu mendeteksi sarkasme atau sindiran halus pada komentar YouTube berbahasa Indonesia.", False, False, None, None)],
        font_size=10.8, space_after=7,
    )
    add_mixed_para(
        tb18_l.text_frame,
        [("3. Batas Memori VM Lokal (3,45 GiB): ", True, False, C_DARK, None),
         ("Pelatihan dijalankan pada mode local[4] agar JVM stabil sehingga butuh 196,01 detik di skala 40k. Klaster fisik multinode akan mempercepat proses ini jauh lebih singkat.", False, False, None, None)],
        font_size=10.8, space_after=0,
    )

    # Bottom right: Future work
    add_num_card(
        s18, 8.48, 3.82, 4.22, 3.12, ">>", C_COBALT,
        "Arah Pengembangan Lanjutan",
        "1. Memakai model bahasa IndoBERT agar analisis sentimen mampu memahami konteks sarkasme dan bahasa gaul lokal.\n\n"
        "2. Mengaktifkan Spark Structured Streaming yang terhubung ke Apache Kafka (kontainer sudah tersedia di klaster kami) untuk memantau lonjakan isu secara waktu nyata.",
        fill_color=C_CARD_BLUE, title_size=12.5, body_size=10.8,
    )

    set_notes(s18, "Shobrun: tutup pembahasan materi dengan kesimpulan, 3 keterbatasan riset secara jujur, dan arah pengembangan.")

    # =========================================================================
    # SLIDE 19: PEMBAGIAN KONTRIBUSI (CRediT) & KESIAPAN DEMO PROGRAM
    # =========================================================================
    s19 = prs.slides.add_slide(blank)
    add_header(
        s19,
        "04 / TIM & DEMONSTRASI LANGSUNG",
        C_DARK,
        "Pembagian Kontribusi Anggota (CRediT) & Berkas Siap Demo",
        "Seluruh anggota siap menjelaskan bagian masing-masing dan mendemonstrasikan pipeline dari HDFS hingga MongoDB.",
        19,
        TOTAL,
    )

    team_cards = [
        ("1", C_COBALT, "Muhammad Anwar Ismail", "NIM 24051204161",
         "• Mengelola klaster Docker (11 layanan) dan penyimpanan HDFS.\n"
         "• Mengembangkan pipeline PySpark MLlib, uji skala 10k-40k, dan integrasi MongoDB.\n"
         "• Menyusun draf artikel ilmiah dan grafik hasil."),
        ("2", C_BLUE, "Ramzi Pandu Maarif", "NIM 24051204148",
         "• Merancang kajian teori Issue Attention Cycle (Downs, 1972).\n"
         "• Mengurasi dataset 40.000 baris dan memvalidasi statistik siklus atensi.\n"
         "• Menyunting konsistensi isi materi serta validasi angka hari aktif."),
        ("3", C_TEAL, "Adam Rahmatullah", "NIM 24051204162",
         "• Menjalankan akuisisi data 5 topik lewat aplikasi jinwoo-crawl.\n"
         "• Memastikan kepatuhan etika publik dan UU PDP No. 27 Tahun 2022.\n"
         "• Menyiapkan fitur pemodelan dan analisis uji skalabilitas."),
        ("4", C_COPPER, "Ahmad Ramadhan Shobrunjamil", "NIM 24051204168",
         "• Melakukan kurasi data dan pemisahan entitas induk vs komentar.\n"
         "• Menganalisis perbandingan lintas platform serta korelasi sentimen.\n"
         "• Meninjau kesesuaian naskah artikel dan paparan akhir."),
    ]
    for idx, (num, col, nm, nim, desc) in enumerate(team_cards):
        tx = 0.62 + idx * 3.08
        add_rect(s19, tx, 1.48, 2.86, 3.65, fill_color=C_SLATE_BG, line_color=C_BORDER, rounded=True, radius=0.05)
        add_pill(s19, tx + 0.16, 1.64, 0.34, 0.32, num, fill_color=col, font_size=10.5, font_name=FONT_HEAD)
        add_textbox(s19, tx + 0.58, 1.60, 2.14, 0.50, nm, font_name=FONT_HEAD, font_size=11.3, bold=True, color=C_DARK, line_spacing=1.08)
        add_textbox(s19, tx + 0.16, 2.16, 2.54, 0.26, nim, font_size=10.0, bold=True, color=col)
        add_rect(s19, tx + 0.16, 2.46, 2.54, 0.012, fill_color=C_BORDER)
        add_textbox(s19, tx + 0.16, 2.56, 2.54, 2.46, desc, font_size=10.2, color=C_INK, line_spacing=1.22)

    # Bottom dark demo panel
    add_rect(s19, 0.62, 5.28, 12.08, 1.66, fill_color=C_DARK, line_color=C_COBALT, rounded=True, radius=0.04)
    tb19 = add_textbox(s19, 0.85, 5.38, 11.6, 1.48)
    add_para(tb19.text_frame, "Daftar Berkas & Skrip Siap Demo (Direktori D:\\Semester 5\\Big Data\\UAS)", font_name=FONT_HEAD, font_size=12.5, bold=True, color=C_AMBER_BRIGHT, space_after=6, first=True)
    add_para(tb19.text_frame, "• Dataset & Kurasi   :  uas_dataset_40k.json (46,5 MB NDJSON)  |  scripts/build_dataset_40k.py", font_name=FONT_MONO, font_size=10.5, color=C_WHITE, space_after=4)
    add_para(tb19.text_frame, "• Pipeline Big Data  :  scripts/uas_spark_pipeline.py  (HDFS -> Spark SQL -> MLlib Benchmark)", font_name=FONT_MONO, font_size=10.5, color=C_WHITE, space_after=4)
    add_para(tb19.text_frame, "• NoSQL & Artikel    :  scripts/mongo_load_verify.js  |  Draft_Artikel_UAS_BigData_Kelompok2.docx", font_name=FONT_MONO, font_size=10.5, color=C_WHITE, space_after=0)

    set_notes(s19, "Seluruh tim: paparan selesai, persilakan dosen menyampaikan pertanyaan atau meminta demo langsung.")

    audit_human_style(prs)

    try:
        prs.save(str(OUT_PPTX))
        print(f"SAVED PPTX: {OUT_PPTX} ({OUT_PPTX.stat().st_size:,} bytes), slides={len(prs.slides)}")
    except PermissionError:
        prs.save(str(FALLBACK_PPTX))
        print(f"LOCKED ORIGINAL ({OUT_PPTX.name} sedang terbuka di PowerPoint). SAVED FALLBACK: {FALLBACK_PPTX} ({FALLBACK_PPTX.stat().st_size:,} bytes), slides={len(prs.slides)}")


if __name__ == "__main__":
    build_deck()
