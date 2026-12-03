from __future__ import annotations

from copy import deepcopy
from pathlib import Path
import re
import shutil
import zipfile
from lxml import etree
import docx
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Inches, Pt, RGBColor

TEMPLATE_PATH = Path(r"d:\Semester 5\Big Data\UAS\Template Artikel\Template Journal IJADIS 2026.docx")
OUT_DOCX = Path(r"d:\Semester 5\Big Data\UAS\Draft_Artikel_UAS_BigData_Kelompok2.docx")
LEGACY_OUT_DOCX = Path(r"d:\Semester 5\Big Data\UAS\Draft_Artikel_UAS_BigData_Kelompok2_IJADIS2026.docx")
FIG_DIR = Path(r"d:\Semester 5\Big Data\UAS\Figures")
SHOT_DIR = Path(r"d:\Semester 5\Big Data\UAS\Screenshots")


def set_run_font(run, size_pt: float, bold: bool = False, italic: bool = False, superscript: bool = False) -> None:
    run.font.name = "Times New Roman"
    run.font.size = Pt(size_pt)
    run.bold = bold
    run.italic = italic
    run.font.color.rgb = RGBColor(0, 0, 0)
    rpr = run._r.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    for attr in ("ascii", "hAnsi", "eastAsia", "cs"):
        rfonts.set(qn(f"w:{attr}"), "Times New Roman")
    if superscript:
        va = rpr.find(qn("w:vertAlign"))
        if va is None:
            va = OxmlElement("w:vertAlign")
            rpr.append(va)
        va.set(qn("w:val"), "superscript")
    lang = rpr.find(qn("w:lang"))
    if lang is None:
        lang = OxmlElement("w:lang")
        rpr.append(lang)
    lang.set(qn("w:val"), "id-ID")


def clear_paragraph_runs(p, keep_drawings: bool = False) -> None:
    p_el = p._p
    for child in list(p_el):
        if child.tag == qn("w:pPr"):
            continue
        if keep_drawings and (
            child.xpath(".//*[local-name()='drawing' or local-name()='pict' or local-name()='AlternateContent']")
        ):
            continue
        p_el.remove(child)


def add_body_p(doc: docx.Document, text_parts: list[tuple[str, bool, bool]] | str, indent: bool = True, space_after_pt: float = 0) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf = p.paragraph_format
    pf.first_line_indent = Inches(0.5) if indent else Inches(0)
    pf.space_before = Pt(0)
    pf.space_after = Pt(space_after_pt)
    pf.line_spacing = 1.0
    if isinstance(text_parts, str):
        r = p.add_run(text_parts)
        set_run_font(r, 11.0)
    else:
        for txt, b, i in text_parts:
            r = p.add_run(txt)
            set_run_font(r, 11.0, bold=b, italic=i)


def add_numbered_h1(doc: docx.Document, title: str, ref_p10_pPr) -> None:
    p = doc.add_paragraph()
    p._p.insert(0, deepcopy(ref_p10_pPr))
    # remove original copied pPr if python-docx already added one
    pprs = p._p.findall(qn("w:pPr"))
    for extra in pprs[1:]:
        p._p.remove(extra)
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(title)
    set_run_font(r, 11.0, bold=True)


def add_plain_h1(doc: docx.Document, title: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(title)
    set_run_font(r, 11.0, bold=True)


def add_h2(doc: docx.Document, title: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(7)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(title)
    set_run_font(r, 11.0, bold=True)


def add_table_caption(doc: docx.Document, num: int, desc: str) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    r1 = p.add_run(f"Tabel {num}. ")
    set_run_font(r1, 9.5, bold=True)
    r2 = p.add_run(desc)
    set_run_font(r2, 9.5, bold=False)


def add_figure_block(doc: docx.Document, img_path: Path, fig_num: int, caption: str, width_cm: float = 14.5) -> None:
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(5)
    p_img.paragraph_format.space_after = Pt(2)
    p_img.paragraph_format.keep_with_next = True
    run_img = p_img.add_run()
    inline = run_img.add_picture(str(img_path), width=Cm(width_cm))
    # Prevent wp:docPr id collisions with template header3.xml (id=10) / header1.xml (id=3)
    unique_id = 1000 + fig_num
    inline._inline.docPr.set("id", str(unique_id))
    inline._inline.docPr.set("name", f"Figure_{fig_num}")
    for cnv in inline._inline.xpath(".//*[local-name()='cNvPr']"):
        cnv.set("id", str(2000 + fig_num))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(0)
    p_cap.paragraph_format.space_after = Pt(5)
    r1 = p_cap.add_run(f"Gambar {fig_num}. ")
    set_run_font(r1, 9.5, bold=True)
    r2 = p_cap.add_run(caption)
    set_run_font(r2, 9.5, bold=False)


def add_ijadis_table(doc: docx.Document, headers: list[str], rows: list[list[str]], col_widths_cm: list[float], aligns: list[WD_ALIGN_PARAGRAPH] | None = None, font_pt: float = 8.5) -> None:
    tbl = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False

    # Open horizontal borders style matching Template Journal IJADIS T1, preserving OOXML CT_TblPr order:
    # tblW -> jc -> tblBorders -> tblLayout -> tblLook
    tblPr = tbl._tbl.tblPr
    existing_b = tblPr.find(qn("w:tblBorders"))
    if existing_b is not None:
        tblPr.remove(existing_b)
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="single" w:sz="6" w:space="0" w:color="000000"/>'
        '<w:left w:val="nil"/>'
        '<w:bottom w:val="single" w:sz="6" w:space="0" w:color="000000"/>'
        '<w:right w:val="nil"/>'
        '<w:insideH w:val="nil"/>'
        '<w:insideV w:val="nil"/>'
        '</w:tblBorders>'
    )
    tbl_layout = tblPr.find(qn("w:tblLayout"))
    tbl_look = tblPr.find(qn("w:tblLook"))
    anchor = tbl_layout if tbl_layout is not None else tbl_look
    if anchor is not None:
        anchor.addprevious(borders)
    else:
        tblPr.append(borders)

    # Subtle bottom rule under header row; preserve OOXML CT_TcPr order: tcW -> tcBorders -> tcMar -> vAlign
    for ci, htxt in enumerate(headers):
        cell = tbl.cell(0, ci)
        cell.width = Cm(col_widths_cm[ci])
        tcPr = cell._tc.get_or_add_tcPr()
        tcPr.append(parse_xml(
            f'<w:tcBorders {nsdecls("w")}>'
            '<w:top w:val="single" w:sz="6" w:space="0" w:color="000000"/>'
            '<w:left w:val="nil"/>'
            '<w:bottom w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
            '<w:right w:val="nil"/>'
            '</w:tcBorders>'
        ))
        tcPr.append(parse_xml(
            f'<w:tcMar {nsdecls("w")}>'
            '<w:top w:w="60" w:type="dxa"/><w:bottom w:w="60" w:type="dxa"/>'
            '<w:left w:w="70" w:type="dxa"/><w:right w:w="70" w:type="dxa"/>'
            '</w:tcMar>'
        ))
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if (aligns is None or aligns[ci] != WD_ALIGN_PARAGRAPH.LEFT) else WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(htxt)
        set_run_font(r, font_pt, bold=True)

    # Keep header row together on page splits
    trPr0 = tbl.rows[0]._tr.get_or_add_trPr()
    trPr0.append(OxmlElement("w:tblHeader"))
    trPr0.append(OxmlElement("w:cantSplit"))

    for ri, row_data in enumerate(rows, start=1):
        trPr = tbl.rows[ri]._tr.get_or_add_trPr()
        trPr.append(OxmlElement("w:cantSplit"))
        is_last = (ri == len(rows))
        for ci, val in enumerate(row_data):
            cell = tbl.cell(ri, ci)
            cell.width = Cm(col_widths_cm[ci])
            tcPr = cell._tc.get_or_add_tcPr()
            if is_last:
                tcPr.append(parse_xml(
                    f'<w:tcBorders {nsdecls("w")}>'
                    '<w:top w:val="nil"/><w:left w:val="nil"/>'
                    '<w:bottom w:val="single" w:sz="6" w:space="0" w:color="000000"/>'
                    '<w:right w:val="nil"/>'
                    '</w:tcBorders>'
                ))
            else:
                tcPr.append(parse_xml(
                    f'<w:tcBorders {nsdecls("w")}>'
                    '<w:top w:val="nil"/><w:left w:val="nil"/>'
                    '<w:bottom w:val="single" w:sz="2" w:space="0" w:color="E5E5E5"/>'
                    '<w:right w:val="nil"/>'
                    '</w:tcBorders>'
                ))
            tcPr.append(parse_xml(
                f'<w:tcMar {nsdecls("w")}>'
                '<w:top w:w="45" w:type="dxa"/><w:bottom w:w="45" w:type="dxa"/>'
                '<w:left w:w="70" w:type="dxa"/><w:right w:w="70" w:type="dxa"/>'
                '</w:tcMar>'
            ))
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = cell.paragraphs[0]
            al = aligns[ci] if aligns else WD_ALIGN_PARAGRAPH.CENTER
            p.alignment = al
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            if not is_last:
                p.paragraph_format.keep_with_next = True
            r = p.add_run(val)
            set_run_font(r, font_pt, bold=(ci == 0 and "RandomForest" in val))

    # Also keep header row attached to first data row so small tables don't orphan
    for ci in range(len(headers)):
        tbl.cell(0, ci).paragraphs[0].paragraph_format.keep_with_next = True

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_before = Pt(0)
    spacer.paragraph_format.space_after = Pt(4)


def add_ref_item(doc: docx.Document, parts: list[tuple[str, bool, bool]], ref_p56_pPr) -> None:
    p = doc.add_paragraph()
    p._p.insert(0, deepcopy(ref_p56_pPr))
    pprs = p._p.findall(qn("w:pPr"))
    for extra in pprs[1:]:
        p._p.remove(extra)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.0
    for txt, b, i in parts:
        r = p.add_run(txt)
        set_run_font(r, 9.0, bold=b, italic=i)


def update_t0_cell_lines(cell, lines: list[tuple[str, float, bool, bool, WD_ALIGN_PARAGRAPH, float, float]]) -> None:
    """Replace paragraphs inside a T0 cell cleanly while keeping cell properties intact."""
    tc = cell._tc
    for p in list(tc.findall(qn("w:p"))):
        tc.remove(p)
    for txt, sz, b, it, align, sb, sa in lines:
        p = OxmlElement("w:p")
        tc.append(p)
        pPr = OxmlElement("w:pPr")
        p.append(pPr)
        sp = OxmlElement("w:spacing")
        sp.set(qn("w:before"), str(int(sb * 20)))
        sp.set(qn("w:after"), str(int(sa * 20)))
        pPr.append(sp)
        jc = OxmlElement("w:jc")
        jc.set(qn("w:val"), {
            WD_ALIGN_PARAGRAPH.LEFT: "left",
            WD_ALIGN_PARAGRAPH.CENTER: "center",
            WD_ALIGN_PARAGRAPH.RIGHT: "right",
            WD_ALIGN_PARAGRAPH.JUSTIFY: "both",
        }[align])
        pPr.append(jc)
        r = docx.text.paragraph.Paragraph(p, cell).add_run(txt)
        set_run_font(r, sz, bold=b, italic=it)


def build_article() -> None:
    doc = docx.Document(str(TEMPLATE_PATH))

    # Capture reference pPr templates BEFORE clearing placeholder paragraphs
    ref_p10_pPr = deepcopy(doc.paragraphs[10]._p.pPr)  # Numbered H1 (numId=15)
    ref_p56_pPr = deepcopy(doc.paragraphs[56]._p.pPr)  # IEEE Reference item (numId=17)

    # 1. Update Header / Footer & Document Properties (cleanly strip all template branding and em-dashes)
    cp = doc.core_properties
    cp.title = "Pemodelan Siklus Atensi Isu Publik Lintas Platform pada Skala Big Data"
    cp.subject = "Proyek Akhir Big Data, Program Studi S1 Teknik Informatika UNESA"
    cp.author = "Muhammad Anwar Ismail, Ramzi Pandu Maarif, Adam Rahmatullah, Ahmad Ramadhan Shobrunjamil"
    cp.keywords = "Siklus Atensi Isu, Big Data, Hadoop HDFS, Apache Spark MLlib, MongoDB"
    cp.comments = "Draf Artikel Proyek Akhir Mata Kuliah Big Data Kelompok 2 TIE24 (2026)"
    cp.last_modified_by = "Kelompok 2 TIE24 UNESA"

    sec = doc.sections[0]
    for p in sec.first_page_header.paragraphs:
        if "International Journal" in p.text:
            clear_paragraph_runs(p, keep_drawings=True)
            r = p.add_run("Proyek Akhir Mata Kuliah Big Data, Program Studi S1 Teknik Informatika")
            set_run_font(r, 9.0, bold=True)
        elif "Vol." in p.text:
            clear_paragraph_runs(p, keep_drawings=True)
            r = p.add_run("Fakultas Teknik, Universitas Negeri Surabaya (Semester 5, Tahun 2026)")
            set_run_font(r, 8.0)
        elif "ISSN" in p.text:
            clear_paragraph_runs(p, keep_drawings=True)
            r = p.add_run("Kelompok 2 (Kelas TIE24), Laporan Artikel Ilmiah\t\t\t1")
            set_run_font(r, 8.0)
    for p in sec.first_page_footer.paragraphs:
        if p.text.strip():
            clear_paragraph_runs(p, keep_drawings=True)
            r = p.add_run("Universitas Negeri Surabaya, Program Studi S1 Teknik Informatika (Kelompok 2 TIE24, 2026)")
            set_run_font(r, 8.5, italic=True)
    for p in sec.header.paragraphs:
        if "ISSN" in p.text:
            clear_paragraph_runs(p, keep_drawings=True)
            r = p.add_run("Proyek Akhir Big Data, Kelompok 2 TIE24 (Universitas Negeri Surabaya)\t\t")
            set_run_font(r, 8.0)
    for p in sec.even_page_header.paragraphs:
        if "ISSN" in p.text:
            clear_paragraph_runs(p, keep_drawings=True)
            r = p.add_run("\t\t\tProyek Akhir Big Data, Universitas Negeri Surabaya")
            set_run_font(r, 8.0)
    for p in sec.footer.paragraphs:
        if p.text.strip():
            clear_paragraph_runs(p, keep_drawings=True)
            r = p.add_run("Pemodelan Siklus Atensi Isu Publik Lintas Platform pada Ekosistem HDFS, Spark MLlib, dan MongoDB (Ismail, dkk.)")
            set_run_font(r, 8.0, italic=True)
    for p in sec.even_page_footer.paragraphs:
        if p.text.strip():
            clear_paragraph_runs(p, keep_drawings=True)
            r = p.add_run("Program Studi S1 Teknik Informatika, Fakultas Teknik, Universitas Negeri Surabaya (2026)")
            set_run_font(r, 8.0, italic=True)

    # 2. Update P00 (Title) & P03-P05 (Authors + Affiliations + NIMs)
    p0 = doc.paragraphs[0]
    clear_paragraph_runs(p0)
    p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_title = p0.add_run(
        "Pemodelan Siklus Atensi Isu Publik Lintas Platform pada Skala Big Data "
        "Menggunakan Hadoop HDFS, Apache Spark MLlib, dan MongoDB"
    )
    set_run_font(r_title, 15.0, bold=True)

    p3 = doc.paragraphs[3]
    clear_paragraph_runs(p3)
    p3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    authors = [
        ("Muhammad Anwar Ismail", "1"),
        ("Ramzi Pandu Maarif", "1"),
        ("Adam Rahmatullah", "1"),
        ("Ahmad Ramadhan Shobrunjamil", "1"),
    ]
    for idx_a, (name, sup) in enumerate(authors):
        r_n = p3.add_run(name)
        set_run_font(r_n, 10.0, bold=True)
        r_s = p3.add_run(sup)
        set_run_font(r_s, 10.0, bold=True, superscript=True)
        if idx_a < len(authors) - 1:
            r_c = p3.add_run(", ")
            set_run_font(r_c, 10.0, bold=True)

    p4 = doc.paragraphs[4]
    clear_paragraph_runs(p4)
    p4.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_s4 = p4.add_run("1")
    set_run_font(r_s4, 9.0, superscript=True)
    r_aff = p4.add_run(
        "Program Studi S1 Teknik Informatika, Fakultas Teknik, Universitas Negeri Surabaya, Surabaya, Indonesia"
    )
    set_run_font(r_aff, 9.0)

    p5 = doc.paragraphs[5]
    clear_paragraph_runs(p5)
    p5.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_nims = p5.add_run(
        "NIM: 24051204161 (M. A. Ismail), 24051204148 (R. P. Maarif), 24051204162 (A. Rahmatullah), 24051204168 (A. R. Shobrunjamil)"
    )
    set_run_font(r_nims, 8.5, italic=True)

    # 3. Update Table 0 (Article Info & Abstract Box) cleanly in-place while preserving CC BY-SA logo
    t0 = doc.tables[0]
    update_t0_cell_lines(t0.cell(0, 0), [
        ("Informasi Artikel", 9.5, True, False, WD_ALIGN_PARAGRAPH.LEFT, 4, 2),
    ])
    update_t0_cell_lines(t0.cell(0, 2), [
        ("ABSTRAK", 10.0, True, False, WD_ALIGN_PARAGRAPH.LEFT, 4, 2),
    ])
    update_t0_cell_lines(t0.cell(1, 0), [
        ("Status Dokumen:", 9.0, True, True, WD_ALIGN_PARAGRAPH.LEFT, 4, 3),
        ("Draf Artikel Ilmiah", 8.5, False, False, WD_ALIGN_PARAGRAPH.LEFT, 0, 1),
        ("Proyek Akhir Big Data", 8.5, False, False, WD_ALIGN_PARAGRAPH.LEFT, 0, 1),
        ("Kelas TIE24 (Kelompok 2)", 8.5, False, False, WD_ALIGN_PARAGRAPH.LEFT, 0, 1),
        ("Semester 5, Tahun 2026", 8.5, False, False, WD_ALIGN_PARAGRAPH.LEFT, 0, 4),
    ])

    # R1/R2 col 2 are merged in IJADIS T0 (check cell _tc id)
    abstract_text = (
        "Perhatian publik di media berita daring dan media sosial berubah cepat mengikuti pola Siklus Atensi Isu yang dikemukakan Anthony Downs. "
        "Penelitian ini merancang alur analitik Big Data menggunakan Hadoop HDFS, Apache Spark (Spark SQL dan MLlib), serta MongoDB untuk memetakan "
        "siklus perhatian lima isu berbeda, yaitu Pengunduran Gibran, Prabowo disadap, GTA VI, Jen-Hsun Huang, dan karhutla. Sebanyak 58.549 rekaman "
        "awal yang dikumpulkan melalui API YouTube serta portal berita GDELT dan RSS disaring secara berstrata menjadi tepat 40.000 baris unik "
        "(8.000 baris per topik dalam format NDJSON 46,5 MB pada HDFS). Eksekusi kueri Spark SQL selama 17,936 detik memperlihatkan perbedaan masa aktif "
        "yang jelas antarisu. Topik politik Pengunduran Gibran memuncak pada 2.555 rekaman per hari, lalu turun 84,38% dalam tiga hari. Sebaliknya, "
        "isu lingkungan karhutla bertahan aktif selama 744 hari dengan penurunan pascapuncak 35,73%, rerata sentimen paling negatif (-0,4733), serta "
        "rasio diskusi komentar yang rendah (0,78 kali). Pada pengujian Spark MLlib dengan fitur TF-IDF dan metadata interaksi, RandomForestClassifier "
        "mencapai akurasi uji 97,09% (F1 = 0,9708), lebih tinggi dibanding LogisticRegression (95,08%) dan NaiveBayes (86,47%). Untuk tugas regresi "
        "nilai log1p(likes), GBTRegressor memperoleh RMSE 1,5543 dan R\u00b2 0,5229. Uji skala pada 10.000, 25.000, hingga 40.000 data menunjukkan peningkatan "
        "performa model yang stabil serta keterbacaan penuh hasil ringkasan di MongoDB."
    )
    update_t0_cell_lines(t0.cell(1, 2), [
        (abstract_text, 9.0, False, False, WD_ALIGN_PARAGRAPH.JUSTIFY, 4, 4),
    ])

    # R2/R3 col 0 are merged for Keywords
    update_t0_cell_lines(t0.cell(2, 0), [
        ("Kata Kunci:", 9.0, True, True, WD_ALIGN_PARAGRAPH.LEFT, 4, 3),
        ("Siklus Atensi Isu", 8.5, False, False, WD_ALIGN_PARAGRAPH.LEFT, 0, 1),
        ("Big Data", 8.5, False, False, WD_ALIGN_PARAGRAPH.LEFT, 0, 1),
        ("Hadoop HDFS", 8.5, False, False, WD_ALIGN_PARAGRAPH.LEFT, 0, 1),
        ("Spark MLlib", 8.5, False, False, WD_ALIGN_PARAGRAPH.LEFT, 0, 1),
        ("MongoDB", 8.5, False, False, WD_ALIGN_PARAGRAPH.LEFT, 0, 4),
    ])

    # R3 col 2: remove leftover CC BY-SA text and badge image; extend Abstract vertical merge cleanly
    cc_tc = t0.cell(3, 2)._tc
    for p in list(cc_tc.findall(qn("w:p"))):
        cc_tc.remove(p)
    cc_tc.append(OxmlElement("w:p"))
    cc_tcPr = cc_tc.get_or_add_tcPr()
    if cc_tcPr.find(qn("w:vMerge")) is None:
        vm = OxmlElement("w:vMerge")
        tc_borders = cc_tcPr.find(qn("w:tcBorders"))
        if tc_borders is not None:
            tc_borders.addprevious(vm)
        else:
            cc_tcPr.append(vm)

    # R4 Corresponding Authors (include all 4 group members cleanly for course grading)
    update_t0_cell_lines(t0.cell(4, 0), [
        ("Penulis Korespondensi (Seluruh Anggota Kelompok 2):", 9.0, True, True, WD_ALIGN_PARAGRAPH.LEFT, 4, 2),
        ("Muhammad Anwar Ismail (NIM 24051204161), Ramzi Pandu Maarif (NIM 24051204148),", 8.5, False, False, WD_ALIGN_PARAGRAPH.LEFT, 0, 1),
        ("Adam Rahmatullah (NIM 24051204162), Ahmad Ramadhan Shobrunjamil (NIM 24051204168)", 8.5, False, False, WD_ALIGN_PARAGRAPH.LEFT, 0, 1),
        ("Program Studi S1 Teknik Informatika, Fakultas Teknik, Universitas Negeri Surabaya", 8.5, False, False, WD_ALIGN_PARAGRAPH.LEFT, 0, 1),
        ("Jl. Ketintang, Gayungan, Surabaya 60231, Jawa Timur, Indonesia (Kelas TIE24)", 8.5, False, False, WD_ALIGN_PARAGRAPH.LEFT, 0, 4),
    ])

    # 4. Remove placeholder template paragraphs from index 10 onward AND placeholder tables T1, T2
    body = doc.element.body
    # Locate T0 in body children so we keep everything up to and including P09 (index 9) + T0
    p10_el = doc.paragraphs[10]._p
    body_children = list(body)
    start_remove_idx = body_children.index(p10_el)
    for child in body_children[start_remove_idx:]:
        if child.tag != qn("w:sectPr"):
            body.remove(child)

    # =========================================================================
    # SECTION 1: PENDAHULUAN
    # =========================================================================
    add_numbered_h1(doc, "PENDAHULUAN", ref_p10_pPr)

    add_body_p(doc, [
        ("Arus pemberitaan di portal berita daring dan unggahan video pada media sosial kini bergerak sangat cepat dalam membentuk perhatian "
         "masyarakat. Sejak tahun 1972, ", False, False),
        ("Anthony Downs", False, True),
        (" menjelaskan dinamika tersebut lewat kerangka ", False, False),
        ("Issue Attention Cycle", False, True),
        (" yang terdiri atas lima tahapan utama: tahap pra-masalah (", False, False),
        ("pre-problem", False, True),
        ("), kemunculan isu yang langsung menyita sorotan publik (", False, False),
        ("alarmed discovery", False, True),
        ("), kesadaran terhadap besarnya biaya penyelesaian masalah, penurunan minat masyarakat perlahan (", False, False),
        ("gradual decline", False, True),
        ("), dan fase pasca-masalah (", False, False),
        ("post-problem", False, True),
        (") [1]. Pola naik turun perhatian semacam ini sangat berguna dipetakan untuk kebutuhan pemantauan opini publik serta pengelolaan komunikasi krisis.", False, False),
    ])

    add_body_p(doc, (
        "Sebagian besar studi terdahulu masih membahas teori Downs pada ruang lingkup sempit dengan jumlah sampel kecil, padahal wacana publik "
        "hari ini berlangsung bersamaan di berbagai kanal digital. Dari portal berita muncul teks berita ringkas berstruktur tetap, sementara dari "
        "YouTube lahir video berjuta penonton lengkap dengan ribuan komentar audiens yang beragam. Kondisi data semacam ini memenuhi karakter "
        "Big Data (Volume, Variety, Velocity, dan Veracity). Karena tanggal muncul tiap peristiwa di lapangan selalu berbeda, kurva harian pun "
        "perlu disejajarkan menurut jarak hari ke titik puncaknya supaya isu musiman maupun isu viral dadakan bisa diukur dengan patokan waktu yang sama."
    ))

    add_body_p(doc, [
        ("Penelitian ini merancang sistem analitik Big Data terdistribusi yang menggabungkan ", False, False),
        ("Hadoop Distributed File System (HDFS)", False, False),
        (" sebagai media simpan tahan gangguan (", False, False),
        ("fault-tolerant", False, True),
        (") [5], ", False, False),
        ("Apache Spark (Spark SQL dan MLlib)", False, False),
        (" untuk agregasi serta pemodelan prediktif [3], [4], dan ", False, False),
        ("MongoDB", False, False),
        (" untuk menyimpan hasil akhir dalam dokumen NoSQL [8]. Kami menghimpun 40.000 rekaman terkurasi dari lima topik yang kontras "
         "sifat pemberitaannya, yaitu ", False, False),
        ("GTA VI", False, True),
        (" (hiburan gim global), ", False, False),
        ("Jen-Hsun Huang", False, True),
        (" (figur teknologi kecerdasan buatan), ", False, False),
        ("Pengunduran Gibran", False, True),
        (" dan ", False, False),
        ("Prabowo disadap", False, True),
        (" (wacana politik nasional), serta ", False, False),
        ("karhutla", False, True),
        (" (bencana kabut asap tahunan). Melalui korpus tersebut, artikel ini membahas bentuk kurva serta kecepatan turunnya perhatian pascapuncak, "
         "perbedaan interaksi antara portal berita dan YouTube berikut pengaruh sentimen terhadap ", False, False),
        ("likes", False, True),
        (", serta hasil uji klasifikasi, regresi keterlibatan, dan uji skala komputasi Spark pada ukuran 10.000, 25.000, dan 40.000 rekaman.", False, False),
    ])

    # =========================================================================
    # SECTION 2: METODE PENELITIAN
    # =========================================================================
    add_numbered_h1(doc, "METODE PENELITIAN", ref_p10_pPr)

    add_h2(doc, "2.1. Akuisisi Data Multi-Platform, Kurasi 40.000 Rekaman, dan Kepatuhan Privasi")
    add_body_p(doc, [
        ("Pengumpulan data dikerjakan dengan perkakas ", False, False),
        ("jinwoo-crawl", False, True),
        (" yang menarik data publik dari ", False, False),
        ("YouTube Data API v3", False, False),
        (" [7] dan kanal berita ", False, False),
        ("GDELT serta RSS Berita", False, False),
        (" [6]. Tahap awal menghimpun 58.549 rekaman dengan 58.547 alamat ", False, False),
        ("canonical_url", False, True),
        (" unik (49.997 baris dari YouTube API dan 8.552 artikel berita). Untuk menyesuaikan ukuran kajian terukur antara 20.000 hingga 50.000 baris "
         "serta menjaga jumlah sampel yang seimbang di setiap topik, skrip ", False, False),
        ("build_dataset_40k.py", False, True),
        (" menyaring korpus menjadi tepat 40.000 baris (masing-masing 8.000 baris untuk kelima topik). Hasil akhirnya disimpan ke dalam format NDJSON "
         "berukuran 46,5 MB pada HDFS dan salinan CSV sebesar 24,04 MB.", False, False),
    ])

    add_body_p(doc, [
        ("Untuk topik ", False, False),
        ("karhutla", False, True),
        (" yang arsip beritanya jauh lebih banyak pada tahun tertentu, penyaringan dilakukan berdasarkan strata tahun publikasi agar catatan "
         "periode 2021 hingga 2026 tetap merata. Pengumpulan data hanya membaca informasi yang terbuka untuk publik dan tidak mengambil ", False, False),
        ("cookie", False, True),
        (" akun pribadi maupun rincian identitas sensitif guna mematuhi ", False, False),
        ("Undang-Undang Nomor 27 Tahun 2022 tentang Pelindungan Data Pribadi (UU PDP)", False, False),
        (" [2]. Di tahap persiapan analisis, baris konten induk (", False, False),
        ("is_parent = 1", False, True),
        (" untuk artikel berita dan video YouTube) dipisahkan dari komentar pengguna (", False, False),
        ("is_parent = 0", False, True),
        (") supaya perhitungan rata-rata jumlah tayangan video tidak tercampur dengan metrik komentar.", False, False),
    ])

    add_h2(doc, "2.2. Arsitektur Klaster HDFS, Apache Spark, dan MongoDB")
    add_body_p(doc, [
        ("Eksperimen dijalankan di klaster Docker (Docker Engine 29.8.0 pada WSL2 dengan 8 vCPU dan alokasi memori virtual 3,45 GiB) yang "
         "memuat 11 kontainer terhubung: ", False, False),
        ("namenode, datanode1, datanode2, resourcemanager, nodemanager1, nodemanager2, spark-master, spark-worker-1, spark-worker-2, mongodb-praktikum, dan kafka", False, True),
        (". Berkas ", False, False),
        ("uas_dataset_40k.json", False, True),
        (" disalin ke direktori HDFS ", False, False),
        ("hdfs://namenode:8020/user/bigdata/uas/raw/", False, True),
        (" dengan dukungan dua DataNode aktif berkapasitas klaster 1,97 TB. Selama pelatihan Spark MLlib pada skala penuh 40.000 baris, eksekusi "
         "difokuskan pada HDFS inti bersama ", False, False),
        ("spark-master", False, True),
        (" memakai parameter ", False, False),
        ("--master 'local[4]' --driver-memory 1280m", False, True),
        (" supaya memori JVM tetap stabil. Layanan ", False, False),
        ("mongodb-praktikum", False, True),
        (" dihidupkan menyusul pada fase penyimpanan dan pembacaan NoSQL.", False, False),
    ])

    add_h2(doc, "2.3. Prapemrosesan Teks, Spark SQL, Rekayasa Fitur, dan Model MLlib")
    add_body_p(doc, [
        ("Skrip PySpark terlebih dahulu membuang duplikasi ", False, False),
        ("canonical_url", False, True),
        (", memecah stempel waktu ", False, False),
        ("published_at", False, True),
        (" menjadi kolom ", False, False),
        ("pub_date", False, True),
        (" dan ", False, False),
        ("pub_hour", False, True),
        (", lalu mengambil angka interaksi (", False, False),
        ("views", False, True),
        (", ", False, False),
        ("likes", False, True),
        (") serta menghitung panjang karakter judul dan isi konten. Karena rekaman API YouTube membawa nilai sentimen awal nol (", False, False),
        ("missing baseline", False, True),
        ("), tim menambahkan skoring ulang sentimen dwibahasa Indonesia dan Inggris memakai leksikon berisi 30 kata positif dan 38 kata negatif "
         "berdasarkan rumus berikut:", False, False),
    ])

    add_body_p(doc, (
        "recomputed_sentiment = (N_pos - N_neg) / (N_pos + N_neg + 1,0)"
    ), indent=False, space_after_pt=4)

    add_body_p(doc, [
        ("Skor tersebut selanjutnya dikelompokkan menjadi kelas ", False, False),
        ("Positif", False, True),
        (" (> 0,05), ", False, False),
        ("Negatif", False, True),
        (" (< -0,05), dan ", False, False),
        ("Netral", False, True),
        (" (antara -0,05 sampai 0,05). Setelah tahap prapemrosesan selesai, kueri Spark SQL dijalankan untuk tiga tujuan utama: menghitung jarak hari "
         "dari puncak lewat ", False, False),
        ("day_from_peak = datediff(pub_date, peak_date)", False, True),
        (" beserta volume hariannya, membandingkan rasio komentar dan laju penurunan pascapuncak (", False, False),
        ("decay_rate_3d_pct", False, True),
        (" untuk hari ke-1 sampai ke-3 serta ", False, False),
        ("decay_rate_7d_pct", False, True),
        (" untuk hari ke-4 sampai ke-7), dan menguji hubungan sebaran media dengan sentimen terhadap interaksi audiens. Keluaran agregasi SQL lalu "
         "ditulis ke HDFS dalam bentuk Parquet (", False, False),
        ("daily_cycles.parquet", False, True),
        (" dan ", False, False),
        ("keyword_lifecycle.parquet", False, True),
        (").", False, False),
    ])

    add_body_p(doc, [
        ("Untuk kebutuhan pelatihan Spark MLlib, rekaman diberi label tiga kategori rentang hidup isu berdasarkan total hari aktif (", False, False),
        ("active_days", False, True),
        ("): Kelas 0 ", False, False),
        ("Viral Akut Singkat", False, True),
        (" (< 100 hari; ", False, False),
        ("Prabowo disadap", False, True),
        (" 42 hari), Kelas 1 ", False, False),
        ("Sorotan Menengah", False, True),
        (" (100 sampai 300 hari; ", False, False),
        ("GTA VI", False, True),
        (" 152 hari dan ", False, False),
        ("Pengunduran Gibran", False, True),
        (" 219 hari), serta Kelas 2 ", False, False),
        ("Berkelanjutan", False, True),
        (" (> 300 hari; ", False, False),
        ("Jen-Hsun Huang", False, True),
        (" 474 hari dan ", False, False),
        ("karhutla", False, True),
        (" 744 hari). Fitur input berasal dari vektor teks ", False, False),
        ("Tokenizer -> HashingTF (512 fitur) -> IDF (minDocFreq=3)", False, True),
        (" yang digabungkan bersama sembilan kolom numerik dan kategori (", False, False),
        ("platform_idx, type_idx, headline_length, content_length, word_count, recomputed_sentiment, pub_hour, log_views, log_likes", False, True),
        ("). Nama kata kunci sengaja dikeluarkan dari fitur agar model tidak menghafal label (", False, False),
        ("data leakage", False, True),
        ("). Pembagian latih dan uji mengikuti proporsi 80:20 (", False, False),
        ("seed=42", False, True),
        (") pada tiga model klasifikasi (", False, False),
        ("RandomForestClassifier", False, True),
        (" 50 pohon dengan ", False, False),
        ("maxDepth=10", False, True),
        (", ", False, False),
        ("LogisticRegression", False, True),
        (" dengan ", False, False),
        ("maxIter=50", False, True),
        (", dan ", False, False),
        ("NaiveBayes", False, True),
        (" memakai fitur logaritmik non-negatif beserta ", False, False),
        ("sentiment_nonneg = (sent+1)/2", False, True),
        (") dan dua model regresi target ", False, False),
        ("log1p(likes)", False, True),
        (" tanpa memasukkan ", False, False),
        ("likes", False, True),
        (" ke dalam input (", False, False),
        ("GBTRegressor", False, True),
        (" 30 iterasi dengan ", False, False),
        ("maxDepth=6", False, True),
        (" dan ", False, False),
        ("LinearRegression", False, True),
        ("). Uji performa diulang pada 10.000, 25.000, dan 40.000 rekaman.", False, False),
    ])

    # =========================================================================
    # SECTION 3: HASIL DAN PEMBAHASAN
    # =========================================================================
    add_numbered_h1(doc, "HASIL DAN PEMBAHASAN", ref_p10_pPr)

    add_h2(doc, "3.1. Implementasi Klaster HDFS dan Eksekusi Spark SQL")
    add_body_p(doc, [
        ("Gambar 1 menunjukkan seluruh 11 kontainer klaster Hadoop, Spark, MongoDB, dan Kafka berjalan aktif pada jaringan ", False, False),
        ("mingguke-12_bigdata-net", False, True),
        (". Berkas ", False, False),
        ("uas_dataset_40k.json", False, True),
        (" berukuran 46,5 MB berhasil masuk ke HDFS dan tersebar ke dua DataNode hidup (", False, False),
        ("datanode1", False, True),
        (" dan ", False, False),
        ("datanode2", False, True),
        (") dari total kapasitas penyimpanan 1,97 TB dengan pemakaian blok sebesar 94,30 MB. PySpark membaca file NDJSON langsung dari HDFS dan "
         "menyelesaikan seluruh tahap prapemrosesan 40.000 rekaman dalam waktu ", False, False),
        ("31,629 detik", True, False),
        (". Tidak ada satu baris pun yang gugur karena seluruh rekaman sudah lolos validasi sebelum diunggah.", False, False),
    ])

    add_figure_block(
        doc,
        SHOT_DIR / "shot1_cluster_hdfs_ingest.png",
        1,
        "Status 11 kontainer klaster Docker dan verifikasi unggahan dataset 40.000 baris (46,5 MB) pada HDFS beserta laporan dua DataNode aktif.",
    )

    add_figure_block(
        doc,
        SHOT_DIR / "shot2_spark_sql_results.png",
        2,
        "Keluaran terminal Spark SQL yang memperlihatkan validasi 40.000 baris bersih, ringkasan siklus atensi, komposisi platform, keragaman media, dan hubungan sentimen dengan interaksi.",
    )

    add_h2(doc, "3.2. Dinamika Siklus Atensi Isu, Lintas Platform, dan Sentimen Publik")
    add_body_p(doc, [
        ("Data pada Tabel 1, Gambar 2, dan Gambar 3 memperlihatkan pola siklus perhatian yang berbeda jauh antar topik. Topik politik ", False, False),
        ("Pengunduran Gibran", False, True),
        (" meraih puncak harian tertinggi sebesar 2.555 rekaman pada 12 November 2026, kemudian turun drastis sebesar ", False, False),
        ("84,38%", True, False),
        (" dalam tiga hari dan ", False, False),
        ("90,18%", True, False),
        (" setelah tujuh hari. Gejala serupa terlihat pada topik ", False, False),
        ("Prabowo disadap", False, True),
        (" yang hanya berumur 42 hari aktif dengan puncak 2.291 rekaman (4 November 2026) serta penurunan tiga hari sebesar ", False, False),
        ("72,37%", True, False),
        (". Kedua kasus tersebut masuk kelompok ", False, False),
        ("Viral Akut Singkat", False, True),
        (" karena ledakan diskusi sensasional mereda cepat begitu muncul kabar baru di ruang publik.", False, False),
    ])

    add_table_caption(doc, 1, "Ringkasan Siklus Atensi, Rasio Diskusi, dan Laju Penurunan Pascapuncak per Topik (Spark SQL, N = 40.000)")
    add_ijadis_table(
        doc,
        ["Kata Kunci Isu", "Hari Aktif", "Tgl Puncak", "Vol. Puncak", "Induk", "Komentar", "Rasio Diskusi", "Decay 3H (%)", "Decay 7H (%)", "Kelas Siklus"],
        [
            ["Pengunduran Gibran", "219", "2026-11-12", "2.555", "1.235", "6.765", "5,48x", "84,38", "90,18", "Menengah"],
            ["Prabowo disadap", "42", "2026-11-04", "2.291", "699", "7.301", "10,44x", "72,37", "88,28", "Viral Akut"],
            ["GTA VI", "152", "2026-11-19", "1.664", "679", "7.321", "10,78x", "55,05", "70,94", "Menengah"],
            ["Jen-Hsun Huang", "474", "2026-11-13", "898", "504", "7.496", "14,87x", "53,16", "88,17", "Berkelanjutan"],
            ["karhutla", "744", "2026-10-17", "347", "4.500", "3.500", "0,78x", "35,73", "49,50", "Berkelanjutan"],
        ],
        col_widths_cm=[2.35, 1.05, 1.55, 1.30, 1.05, 1.55, 1.25, 1.25, 1.25, 2.20],
        aligns=[
            WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.CENTER,
            WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT,
            WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT,
            WD_ALIGN_PARAGRAPH.CENTER,
        ],
        font_pt=8.0,
    )

    add_body_p(doc, [
        ("Berbeda dari dua topik politik di atas, isu ", False, False),
        ("karhutla", False, True),
        (" mencerminkan persoalan lingkungan menahun dengan rentang hari aktif terpanjang (744 hari dari tahun 2021 hingga 2026). Puncak hariannya "
         "paling rendah pada angka 347 rekaman (17 Oktober 2026) dan penurunan perhatian pascapuncaknya juga paling lambat, yakni ", False, False),
        ("35,73%", True, False),
        (" pada hari H+1 sampai H+3 serta ", False, False),
        ("49,50%", True, False),
        (" pada H+4 sampai H+7. Pada isu hiburan ", False, False),
        ("GTA VI", False, True),
        (", penurunan volume masih tertahan pada 55,05% (3 hari) dan 70,94% (7 hari) karena kabar rilis gim memicu komentar audiens hingga ", False, False),
        ("10,78 kali", False, False),
        (" lipat jumlah posting induknya. Sementara itu, topik ", False, False),
        ("Jen-Hsun Huang", False, True),
        (" mencatat rasio diskusi tertinggi sebesar ", False, False),
        ("14,87 kali", True, False),
        (" dan sempat naik kembali membentuk gelombang kedua pada H+10 serta H+11 (", False, False),
        ("norm_attention", False, True),
        (" 0,4410 dan 0,5535) mengikuti berita industri semikonduktor AI.", False, False),
    ])

    add_figure_block(
        doc,
        FIG_DIR / "fig1_issue_attention_cycle.png",
        3,
        "(a) Kurva Issue Attention Cycle ternormalisasi pada jendela t dalam [-14, +14] dari hari puncak dan (b) perbandingan penurunan volume 3 hari vs 7 hari beserta rasio diskusi.",
    )

    add_body_p(doc, [
        ("Tabel 2 dan Gambar 4 memperlihatkan perbedaan sumber kanal serta polaritas emosi tiap isu sesudah entitas induk dipisahkan dari komentar. "
         "Video bertopik ", False, False),
        ("GTA VI", False, True),
        (" mencatat rata-rata jangkauan YouTube tertinggi sebesar ", False, False),
        ("2.521.335,18 tayangan", True, False),
        (" dan ", False, False),
        ("48.016,09 likes", True, False),
        (" per video (tersebar di 370 kanal atau media induk unik) dengan sentimen positif (+0,0782). Di sisi lain, pemberitaan ", False, False),
        ("karhutla", False, True),
        (" sangat bertumpu pada artikel media berita (4.000 berita dari 65 portal GDELT dan RSS berbanding 3.500 komentar YouTube, sehingga rasio "
         "diskusi hanya 0,78 kali) dan menghasilkan skor sentimen paling negatif (", False, False),
        ("-0,4733", True, False),
        (", dengan 6.917 dari 8.000 baris masuk kategori negatif). Pengelompokan seluruh 40.000 baris menunjukkan bahwa rekaman bernada ", False, False),
        ("Positif", False, True),
        (" (5.609 baris) menerima rata-rata ", False, False),
        ("1.725,28 likes", True, False),
        (" dengan panjang konten 269,1 karakter, jauh di atas kelompok ", False, False),
        ("Netral", False, True),
        (" (18.688 baris, 1.124,60 likes) dan ", False, False),
        ("Negatif", False, True),
        (" (15.703 baris, 182,36 likes) yang banyak diisi artikel portal berita bernilai likes bawaan nol.", False, False),
    ])

    add_table_caption(doc, 2, "Perbandingan Sumber Platform, Keterlibatan Video YouTube, dan Distribusi Sentimen Leksikon (N = 40.000)")
    add_ijadis_table(
        doc,
        ["Kata Kunci Isu", "News Art.", "YT Video", "YT Komen", "Media Induk Unik", "Rerata Views Video", "Rerata Likes Video", "Sentimen Rerata", "Neg / Neu / Pos"],
        [
            ["GTA VI", "228", "451", "7.321", "370", "2.521.335,18", "48.016,09", "+0,0782", "535 / 5.721 / 1.744"],
            ["Jen-Hsun Huang", "12", "492", "7.496", "346", "663.633,25", "9.900,63", "-0,0295", "1.468 / 5.539 / 993"],
            ["Pengunduran Gibran", "737", "498", "6.765", "248", "184.034,50", "1.289,11", "-0,0338", "2.401 / 3.692 / 1.907"],
            ["Prabowo disadap", "205", "494", "7.301", "277", "192.272,26", "1.516,35", "-0,2294", "4.382 / 2.788 / 830"],
            ["karhutla", "4.000", "500", "3.500", "267", "104.230,77", "1.257,97", "-0,4733", "6.917 / 948 / 135"],
        ],
        col_widths_cm=[2.6, 1.15, 1.1, 1.25, 1.4, 2.0, 1.85, 1.45, 2.6],
        aligns=[
            WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT,
            WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT,
            WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.CENTER,
        ],
        font_pt=8.0,
    )

    add_figure_block(
        doc,
        FIG_DIR / "fig2_platform_sentiment_engagement.png",
        4,
        "(a) Komposisi artikel berita, video induk, dan komentar publik per topik serta (b) sebaran polaritas sentimen dwibahasa beserta rerata likes.",
    )

    add_h2(doc, "3.3. Evaluasi Model Klasifikasi Siklus Atensi dan Regresi Interaksi Spark MLlib")
    add_body_p(doc, [
        ("Pada eksperimen klasifikasi tiga fase siklus atensi di skala penuh 40.000 baris (Tabel 3 dan Gambar 5), ", False, False),
        ("RandomForestClassifier", False, True),
        (" mencatat hasil tertinggi dengan akurasi uji ", False, False),
        ("97,09%", True, False),
        (", presisi 0,9710, recall 0,9709, dan skor F1 ", False, False),
        ("0,9708", True, False),
        (". Seluruh proses latih dan evaluasinya selesai dalam 33,134 detik. Model ", False, False),
        ("LogisticRegression", False, True),
        (" menyusul di posisi kedua dengan akurasi 95,08% (F1 = 0,9508) dengan waktu eksekusi lebih lama, yaitu 63,073 detik. Di lain pihak, ", False, False),
        ("NaiveBayes", False, True),
        (" berjalan paling singkat dalam 2,230 detik dengan akurasi 86,47% karena mengasumsikan independensi penuh antar fitur TF-IDF dan fitur numerik.", False, False),
    ])

    add_body_p(doc, [
        ("Matriks konfusi Random Forest untuk ", False, False),
        ("7.865 baris data uji", False, False),
        (" (Gambar 5b) memperlihatkan kesalahan klasifikasi yang kecil pada ketiga kelas. Pada Kelas 0 (", False, False),
        ("Viral Akut Singkat", False, True),
        ("), 1.506 dari 1.591 rekaman tertebak tepat (recall ", False, False),
        ("94,66%", True, False),
        ("). Kelas 1 (", False, False),
        ("Sorotan Menengah", False, True),
        (") mencapai 3.126 tebakan benar dari 3.175 data (recall ", False, False),
        ("98,46%", True, False),
        ("), sedangkan Kelas 2 (", False, False),
        ("Berkelanjutan", False, True),
        (") menebak benar 3.004 dari 3.099 data (recall ", False, False),
        ("96,93%", True, False),
        ("). Untuk prediksi intensitas interaksi ", False, False),
        ("log1p(likes)", False, True),
        (", ", False, False),
        ("GBTRegressor", False, True),
        (" mendapatkan nilai kesalahan RMSE ", False, False),
        ("1,5543", True, False),
        (", MAE 1,1434, dan R\u00b2 ", False, False),
        ("0,5229", True, False),
        (". Hasil tersebut lebih akurat dibanding ", False, False),
        ("LinearRegression", False, True),
        (" (RMSE 1,6328 dan R\u00b2 0,4735) karena model pohon bertingkat lebih luwes memetakan interaksi non-linear antara panjang teks, log jumlah "
         "penayangan, dan polaritas komentar.", False, False),
    ])

    add_table_caption(doc, 3, "Perbandingan Kinerja Model Klasifikasi dan Regresi Spark MLlib pada Skala Penuh (N = 40.000)")
    add_ijadis_table(
        doc,
        ["Tugas Pemodelan", "Algoritma Spark MLlib", "Metrik Utama 1", "Metrik Utama 2", "Metrik Utama 3", "Waktu Latih & Uji (dtk)"],
        [
            ["Klasifikasi 3-Kelas", "RandomForestClassifier (50 trees)", "Akurasi = 97,09%", "Presisi = 0,9710", "F1-Score = 0,9708", "33,134"],
            ["Klasifikasi 3-Kelas", "LogisticRegression (maxIter=50)", "Akurasi = 95,08%", "Presisi = 0,9508", "F1-Score = 0,9508", "63,073"],
            ["Klasifikasi 3-Kelas", "NaiveBayes (smoothing=1,0)", "Akurasi = 86,47%", "Presisi = 0,8758", "F1-Score = 0,8663", "2,230"],
            ["Regresi log1p(likes)", "GBTRegressor (maxIter=30)", "RMSE = 1,5543", "MAE = 1,1434", "R\u00b2 = 0,5229", "48,488"],
            ["Regresi log1p(likes)", "LinearRegression (reg=0,1)", "RMSE = 1,6328", "MAE = 1,2433", "R\u00b2 = 0,4735", "1,465"],
        ],
        col_widths_cm=[2.6, 3.8, 2.3, 2.3, 2.3, 2.2],
        aligns=[
            WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER,
            WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.RIGHT,
        ],
        font_pt=8.2,
    )

    add_figure_block(
        doc,
        FIG_DIR / "fig3_mllib_evaluation_cm.png",
        5,
        "(a) Perbandingan akurasi dan weighted F1-score tiga model klasifikasi (N = 40.000) serta (b) Confusion Matrix Random Forest pada 7.865 data uji.",
    )

    add_h2(doc, "3.4. Uji Skalabilitas Data (10.000 vs 25.000 vs 40.000) dan Integrasi MongoDB")
    add_body_p(doc, [
        ("Hasil pengujian pada tiga ukuran sampel di Tabel 4, Gambar 6, serta log eksekusi Gambar 7 memperlihatkan perilaku komputasi ketika volume "
         "data diperbesar empat kali lipat. Kueri agregasi Spark SQL tetap selesai di bawah satu detik pada seluruh ukuran uji (0,421 detik pada "
         "10.000 baris, 0,993 detik pada 25.000 baris, dan 0,629 detik pada 40.000 baris berkat pemanfaatan ", False, False),
        ("cache", False, True),
        (" memori). Total durasi pelatihan kelima model MLlib naik dari ", False, False),
        ("64,559 detik", False, False),
        (" (10.000) dan ", False, False),
        ("82,735 detik", False, False),
        (" (25.000) menjadi ", False, False),
        ("196,014 detik", False, False),
        (" (40.000). Penambahan sampel ini turut mendongkrak ketepatan prediksi, terlihat dari akurasi Random Forest yang naik dari 96,56% "
         "ke ", False, False),
        ("97,09%", True, False),
        (" serta skor R\u00b2 GBTRegressor yang membaik dari 0,4493 (RMSE 1,6378) menjadi ", False, False),
        ("0,5229 (RMSE 1,5543)", True, False),
        (".", False, False),
    ])

    add_table_caption(doc, 4, "Hasil Benchmark Waktu Komputasi dan Performa Model pada Tiga Skala Ukuran Data")
    add_ijadis_table(
        doc,
        ["Skala Data", "SQL Agg (dtk)", "Total MLlib (dtk)", "RF Akurasi", "LR Akurasi", "NB Akurasi", "GBT R\u00b2", "GBT RMSE", "LinReg R\u00b2"],
        [
            ["10.000 baris", "0,421", "64,559", "96,56%", "94,85%", "87,35%", "0,4493", "1,6378", "0,4248"],
            ["25.000 baris", "0,993", "82,735", "96,46%", "95,14%", "87,66%", "0,4689", "1,5967", "0,4219"],
            ["40.000 baris", "0,629", "196,014", "97,09%", "95,08%", "86,47%", "0,5229", "1,5543", "0,4735"],
        ],
        col_widths_cm=[2.1, 1.55, 1.75, 1.65, 1.65, 1.65, 1.55, 1.75, 1.65],
        aligns=[WD_ALIGN_PARAGRAPH.CENTER] + [WD_ALIGN_PARAGRAPH.RIGHT] * 8,
        font_pt=8.2,
    )

    add_figure_block(
        doc,
        FIG_DIR / "fig4_scale_benchmark_regression.png",
        6,
        "(a) Perbandingan waktu latih MLlib terhadap akurasi Random Forest dan (b) perkembangan performa regresi GBT vs Linear Regression pada skala 10k, 25k, dan 40k.",
    )

    add_figure_block(
        doc,
        SHOT_DIR / "shot3_mllib_benchmark_hdfs_out.png",
        7,
        "Log eksekusi benchmark MLlib pada skala 10.000, 25.000, dan 40.000 baris (exit code 0) serta daftar tiga berkas Parquet keluaran pada HDFS.",
    )

    add_body_p(doc, [
        ("Ringkasan lima siklus isu (", False, False),
        ("issue_summaries", False, True),
        (") dan 250 sampel hasil prediksi Random Forest (", False, False),
        ("ml_predictions", False, True),
        (") kemudian disimpan ke dalam basis data MongoDB ", False, False),
        ("uas_bigdata", False, True),
        (" memakai skrip ", False, False),
        ("mongo_load_verify.js", False, True),
        (" (Gambar 8). Pengujian baca ulang dengan pengurutan dan agregasi ", False, False),
        ("$group", False, True),
        (" mengembalikan seluruh 5 dokumen ringkasan serta 250 dokumen prediksi tanpa ada yang hilang, sehingga hasil olahan Spark siap langsung "
         "dikonsumsi oleh layanan API maupun dasbor pemantauan.", False, False),
    ])

    add_figure_block(
        doc,
        SHOT_DIR / "shot4_mongodb_verify.png",
        8,
        "Bukti operasi simpan (insertMany) dan baca ulang (find serta agregasi $group) pada koleksi issue_summaries dan ml_predictions di MongoDB.",
        width_cm=12.6,
    )

    add_h2(doc, "3.5. Keterbatasan Penelitian")
    add_body_p(doc, (
        "Eksperimen ini memiliki beberapa batasan teknis yang perlu diperhatikan. Target tiga kelas siklus atensi masih disusun berdasarkan "
        "rentang hari aktif empiris tiap kata kunci, sehingga tingginya akurasi Random Forest (97,09%) ikut menangkap ciri kosakata khas dari kelima "
        "topik uji. Pengujian pada isu lain di luar lima topik tersebut nantinya memerlukan skema pelabelan berbasis ambang tren deret waktu murni. "
        "Di samping itu, skoring sentimen masih mengandalkan daftar kata statis dwibahasa sehingga belum bisa mengenali komentar bernada sarkasme atau "
        "sindiran halus. Dari sisi perangkat keras, pelatihan Spark dikerjakan pada mode lokal dalam batas memori virtual 3,45 GiB menggunakan "
        "empat utas pekerja, sehingga durasi latih 196,014 detik pada 40.000 data dapat ditekan lebih cepat jika berjalan di klaster fisik multinode."
    ))

    # =========================================================================
    # SECTION 4: KESIMPULAN
    # =========================================================================
    add_numbered_h1(doc, "KESIMPULAN", ref_p10_pPr)

    add_body_p(doc, [
        ("Integrasi ", False, False),
        ("Hadoop HDFS, Apache Spark SQL/MLlib, dan MongoDB", False, False),
        (" berjalan baik dalam mengolah 40.000 rekaman lintas platform untuk memetakan ", False, False),
        ("Issue Attention Cycle", False, True),
        (" lima topik berbeda. Pada analisis deskriptif Spark SQL, isu politik dadakan seperti ", False, False),
        ("Pengunduran Gibran", False, True),
        (" (puncak 2.555 baris/hari, turun 84,38% dalam tiga hari) dan ", False, False),
        ("Prabowo disadap", False, True),
        (" (42 hari aktif, turun 72,37%) meroket singkat lalu mereda cepat. Sebaliknya, isu ekologis tahunan seperti ", False, False),
        ("karhutla", False, True),
        (" aktif sampai 744 hari dengan penurunan pascapuncak 35,73%, didominasi 4.000 artikel berita serta rerata sentimen terendah (-0,4733). "
         "Sementara itu, topik gim ", False, False),
        ("GTA VI", False, True),
        (" memimpin jumlah tayangan dan ", False, False),
        ("likes", False, True),
        (" di YouTube (2,52 juta views dan 48,0 ribu likes per video), sejalan dengan temuan bahwa konten bersentimen positif meraih rata-rata likes "
         "tertinggi di keseluruhan korpus (1.725,28 likes).", False, False),
    ])

    add_body_p(doc, [
        ("Pada sisi pembelajaran mesin Spark MLlib, ", False, False),
        ("RandomForestClassifier", False, True),
        (" memberikan akurasi uji tertinggi sebesar ", False, False),
        ("97,09%", True, False),
        (" (F1 = 0,9708) untuk klasifikasi fase siklus atensi, sedangkan ", False, False),
        ("GBTRegressor", False, True),
        (" mencapai R\u00b2 ", False, False),
        ("0,5229", True, False),
        (" dengan RMSE 1,5543 dalam memprediksi intensitas interaksi. Kedua model tersebut mengalami peningkatan akurasi dan kestabilan seiring "
         "bertambahnya ukuran data dari 10.000 hingga 40.000 rekaman. Pada penelitian selanjutnya, deteksi sentimen dapat ditingkatkan dengan model "
         "bahasa ", False, False),
        ("IndoBERT", False, True),
        (" agar mampu memahami sarkasme, lalu digabungkan bersama ", False, False),
        ("Spark Structured Streaming dan Kafka", False, True),
        (" untuk memantau puncak atensi isu publik secara waktu nyata.", False, False),
    ])

    # =========================================================================
    # END MATTER SECTIONS
    # =========================================================================
    add_plain_h1(doc, "UCAPAN TERIMA KASIH")
    add_body_p(doc, (
        "Penulis menyampaikan terima kasih kepada dosen pengampu mata kuliah Big Data pada Program Studi S1 Teknik Informatika, Fakultas Teknik, "
        "Universitas Negeri Surabaya atas bimbingan penyusunan arsitektur sistem, serta kepada seluruh anggota Kelompok 2 TIE24 atas kerja sama "
        "selama proses pengumpulan data, kurasi, dan pengujian klaster."
    ))

    add_plain_h1(doc, "KONFLIK KEPENTINGAN")
    add_body_p(doc, (
        "Seluruh penulis menyatakan tidak memiliki konflik kepentingan finansial maupun non-finansial yang memengaruhi penyusunan dan pelaporan "
        "hasil penelitian ini."
    ))

    add_plain_h1(doc, "KETERSEDIAAN DATA")
    add_body_p(doc, [
        ("Dataset terkurasi 40.000 rekaman (", False, False),
        ("uas_dataset_40k.json", False, True),
        (" dan ", False, False),
        ("uas_dataset_40k.csv", False, True),
        ("), skrip PySpark (", False, False),
        ("uas_spark_pipeline.py", False, True),
        ("), skrip MongoDB (", False, False),
        ("mongo_load_verify.js", False, True),
        ("), beserta seluruh berkas keluaran uji tersimpan pada repositori lokal Kelompok 2 serta direktori HDFS klaster penelitian dan hanya memuat "
         "data publik non-sensitif selaras dengan UU No. 27 Tahun 2022.", False, False),
    ])

    add_plain_h1(doc, "KONTRIBUSI PENULIS (CRediT)")
    add_body_p(doc, [
        ("Pembagian kontribusi penulis anggota Kelompok 2 mengikuti taksonomi CRediT sebagai berikut: ", False, False),
        ("Muhammad Anwar Ismail (24051204161)", True, False),
        (": Perancangan konsep, metodologi, pengelolaan infrastruktur Docker, HDFS, Spark MLlib, MongoDB, penulisan draf awal, dan visualisasi. ", False, False),
        ("Ramzi Pandu Maarif (24051204148)", True, False),
        (": Kurasi data, kajian teori Issue Attention Cycle, validasi statistik, dan penyuntingan naskah. ", False, False),
        ("Adam Rahmatullah (24051204162)", True, False),
        (": Akuisisi data lintas platform, pemeriksaan kepatuhan UU PDP, penyusunan fitur, dan pengujian skala. ", False, False),
        ("Ahmad Ramadhan Shobrunjamil (24051204168)", True, False),
        (": Kurasi data, analisis perbandingan platform dan sentimen, peninjauan teknis, serta penyempurnaan akhir naskah.", False, False),
    ])

    add_plain_h1(doc, "DAFTAR PUSTAKA")
    refs = [
        [
            ('A. Downs, "Up and down with ecology: the \'issue-attention cycle\',"', False, False),
            (" Public Interest", False, True),
            (", vol. 28, pp. 38-50, 1972.", False, False),
        ],
        [
            ("Republik Indonesia, ", False, False),
            ("Undang-Undang Nomor 27 Tahun 2022 tentang Pelindungan Data Pribadi", False, True),
            (", Lembaran Negara Republik Indonesia Tahun 2022 Nomor 196, Jakarta, 2022.", False, False),
        ],
        [
            ('M. Zaharia et al., "Apache Spark: A Unified Engine for Big Data Processing," ', False, False),
            ("Communications of the ACM", False, True),
            (", vol. 59, no. 11, pp. 56-65, Nov. 2016.", False, False),
        ],
        [
            ('X. Meng et al., "MLlib: Machine Learning in Apache Spark," ', False, False),
            ("Journal of Machine Learning Research (JMLR)", False, True),
            (", vol. 17, no. 34, pp. 1-7, 2016.", False, False),
        ],
        [
            ('K. Shvachko, H. Kuang, S. Radia, and R. Chansler, "The Hadoop Distributed File System," in ', False, False),
            ("Proc. IEEE 26th Symposium on Mass Storage Systems and Technologies (MSST)", False, True),
            (", Incline Village, NV, USA, 2010, pp. 1-10.", False, False),
        ],
        [
            ('K. Leetaru and P. A. Schrodt, "GDELT: Global Data on Events, Location, and Tone, 1979-2012," presented at the ', False, False),
            ("ISA Annual Convention", False, True),
            (", San Francisco, CA, USA, 2013.", False, False),
        ],
        [
            ('Google LLC, "YouTube Data API (v3) Overview," ', False, False),
            ("Google for Developers Documentation", False, True),
            (", 2026. [Daring]. Tersedia pada: https://developers.google.com/youtube/v3", False, False),
        ],
        [
            ('MongoDB Inc., "MongoDB Manual: Aggregation Operations and Document Storage," ', False, False),
            ("MongoDB Documentation", False, True),
            (", 2026. [Daring]. Tersedia pada: https://www.mongodb.com/docs/manual/", False, False),
        ],
    ]
    for rparts in refs:
        add_ref_item(doc, rparts, ref_p56_pPr)

    OUT_DOCX.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(OUT_DOCX))
    clean_docx_remnants(OUT_DOCX)
    print(f"SAVED ARTICLE DOCX: {OUT_DOCX} ({OUT_DOCX.stat().st_size:,} bytes)")
    try:
        shutil.copy2(str(OUT_DOCX), str(LEGACY_OUT_DOCX))
        print(f"SYNCED LEGACY PATH: {LEGACY_OUT_DOCX}")
    except PermissionError:
        print(f"SKIPPED LEGACY PATH (file open in Word): {LEGACY_OUT_DOCX}")


def clean_docx_remnants(docx_path: Path) -> None:
    """Remove unused template media/embeddings, orphaned rels, and IJADIS Company metadata."""
    tmp_path = docx_path.with_suffix(".tmp.docx")
    with zipfile.ZipFile(docx_path, "r") as zin:
        doc_xml = zin.read("word/document.xml")
        doc_root = etree.fromstring(doc_xml)
        used_rids = set(doc_root.xpath("//@*[local-name()='embed' or local-name()='id']"))

        rels_xml = zin.read("word/_rels/document.xml.rels")
        rels_root = etree.fromstring(rels_xml)
        drop_targets = set()
        for rel in list(rels_root):
            rid = rel.get("Id")
            tgt = rel.get("Target", "")
            if (tgt.startswith("media/") or tgt.startswith("embeddings/")) and rid not in used_rids:
                drop_targets.add("word/" + tgt)
                rels_root.remove(rel)
        new_rels_xml = etree.tostring(rels_root, xml_declaration=True, encoding="UTF-8", standalone="yes")

        app_xml = zin.read("docProps/app.xml").decode("utf-8")
        app_xml = re.sub(r"<Company>.*?</Company>", "<Company>Universitas Negeri Surabaya</Company>", app_xml)

        with zipfile.ZipFile(tmp_path, "w", compression=zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                nm = item.filename
                if nm in drop_targets:
                    continue
                if nm == "word/_rels/document.xml.rels":
                    zout.writestr(item, new_rels_xml)
                elif nm == "docProps/app.xml":
                    zout.writestr(item, app_xml.encode("utf-8"))
                else:
                    zout.writestr(item, zin.read(nm))
    shutil.move(str(tmp_path), str(docx_path))


if __name__ == "__main__":
    build_article()
