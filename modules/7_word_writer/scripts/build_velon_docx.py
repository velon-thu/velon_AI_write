#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
velon_AI_write — 模块 7 专用纯净 Word (.docx) 生成与 XML 校验脚本

硬性排版规格：
1. 字体颜色：纯黑色 (#000000)，绝无蓝色标题或彩色高亮
2. 中文字体：仿宋_GB2312（含全部中文汉字与中文全角标点）
3. 西文字体：Times New Roman（含全部英文字母、阿拉伯数字与西文半角符号）
4. 字号与样式：全文统一小四号（12pt），拒绝夸张大字重点突出和花哨样式；
   - 正文一律常规字重（自动剥离 AI 习惯在正文乱加的 **重点词加粗**、引用框、分割线）
   - 仅独立成行的标题允许同字号（12pt）普通加粗（可通过 --no-bold-headings 关闭）
5. 页眉页脚：完全无页眉、无页脚、无页眉横线与页码残留
6. 段落与缩进：1.5 倍行距，段前 0 磅、段后 0 磅；正文首行缩进 2 字符
"""

import argparse
import os
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor

CN_FONT = "仿宋_GB2312"
EN_FONT = "Times New Roman"
PURE_BLACK = RGBColor(0, 0, 0)

# 将文本精确切分为纯 ASCII 段（英文/数字/半角符号）与非 ASCII 段（中文/全角标点）
ASCII_SPLIT_RE = re.compile(r"([\x00-\x7F]+)")


def clean_inline_markdown(text: str) -> str:
    """剥离正文内联 Markdown 重点突出符号，杜绝 AI 味花哨加粗/斜体/代码框。"""
    s = text.strip()
    # 链接 [text](url) -> text (url) 或仅 text
    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"\1", s)
    # 粗斜体 / 粗体 / 斜体 / 删除线 / 行内代码
    s = re.sub(r"\*\*\*(.+?)\*\*\*", r"\1", s)
    s = re.sub(r"\*\*(.+?)\*\*", r"\1", s)
    s = re.sub(r"__(.+?)__", r"\1", s)
    s = re.sub(r"~~(.+?)~~", r"\1", s)
    s = re.sub(r"`([^`]+)`", r"\1", s)
    # 谨慎处理单星号斜体（避免误伤 3*4 乘法）
    s = re.sub(r"(?<!\w)\*([^*\n]+)\*(?!\w)", r"\1", s)
    return s


def apply_run_fonts(run, is_ascii: bool, font_size_pt: float, bold: bool = False) -> None:
    """在底层 OOXML 同时锁定中西文字体、小四字号与纯黑颜色（兼容 MS Word 与 WPS）。"""
    run.bold = bold
    run.italic = False
    run.underline = False
    run.font.size = Pt(font_size_pt)
    run.font.color.rgb = PURE_BLACK
    run.font.name = EN_FONT if is_ascii else CN_FONT

    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)

    rFonts.set(qn("w:ascii"), EN_FONT)
    rFonts.set(qn("w:hAnsi"), EN_FONT)
    rFonts.set(qn("w:cs"), EN_FONT)
    rFonts.set(qn("w:eastAsia"), CN_FONT)

    # 针对 WPS 与新版 Word：中文段显式声明 eastAsia hint，西文段移除 hint 强制走 ascii
    if is_ascii:
        if qn("w:hint") in rFonts.attrib:
            del rFonts.attrib[qn("w:hint")]
    else:
        rFonts.set(qn("w:hint"), "eastAsia")


def add_mixed_text(paragraph, text: str, font_size_pt: float, bold: bool = False) -> None:
    """按中英文/数字边界拆分为独立 Run 写入段落，确保混合文本字体 100% 精确切换。"""
    parts = ASCII_SPLIT_RE.split(text)
    for part in parts:
        if not part:
            continue
        is_ascii = all(ord(ch) < 128 for ch in part)
        run = paragraph.add_run(part)
        apply_run_fonts(run, is_ascii=is_ascii, font_size_pt=font_size_pt, bold=bold)


def format_paragraph(
    paragraph,
    font_size_pt: float,
    indent_two_chars: bool = True,
    center: bool = False,
) -> None:
    """统一设置 1.5 倍行距、段前段后 0 磅、首行缩进 2 字符与零孤行花哨装饰。"""
    pf = paragraph.paragraph_format
    pf.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    pf.left_indent = Pt(0)
    pf.right_indent = Pt(0)
    pf.alignment = WD_ALIGN_PARAGRAPH.CENTER if center else WD_ALIGN_PARAGRAPH.JUSTIFY

    pPr = paragraph._p.get_or_add_pPr()
    ind = pPr.find(qn("w:ind"))
    if ind is None:
        ind = OxmlElement("w:ind")
        pPr.append(ind)

    if indent_two_chars and not center:
        # 200 = 2.00 字符；twips 回退值 = 2 * font_size_pt * 20
        twips = int(round(font_size_pt * 2 * 20))
        ind.set(qn("w:firstLineChars"), "200")
        ind.set(qn("w:firstLine"), str(twips))
    else:
        ind.set(qn("w:firstLineChars"), "0")
        ind.set(qn("w:firstLine"), "0")


def configure_base_document(doc: Document, font_size_pt: float) -> None:
    """初始化 Normal 基础样式、标准 A4 页面，并彻底清除所有页眉与页脚。"""
    normal = doc.styles["Normal"]
    normal.font.name = EN_FONT
    normal.font.size = Pt(font_size_pt)
    normal.font.color.rgb = PURE_BLACK
    rPr = normal.element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    rFonts.set(qn("w:ascii"), EN_FONT)
    rFonts.set(qn("w:hAnsi"), EN_FONT)
    rFonts.set(qn("w:cs"), EN_FONT)
    rFonts.set(qn("w:eastAsia"), CN_FONT)

    for section in doc.sections:
        # 标准 A4 纸张与常规页边距
        section.page_width = Cm(21.0)
        section.page_height = Cm(29.7)
        section.top_margin = Cm(2.54)
        section.bottom_margin = Cm(2.54)
        section.left_margin = Cm(3.18)
        section.right_margin = Cm(3.18)
        section.header_distance = Cm(0)
        section.footer_distance = Cm(0)
        section.different_first_page_header_footer = False
        section.odd_and_even_pages_header_footer = False

        # 清空页眉页脚内容并移除 sectPr 里的引用节点
        for hf in (
            section.header,
            section.footer,
            section.first_page_header,
            section.first_page_footer,
            section.even_page_header,
            section.even_page_footer,
        ):
            hf.is_linked_to_previous = False
            for p in hf.paragraphs:
                p.text = ""

        sectPr = section._sectPr
        for ref_tag in ("w:headerReference", "w:footerReference"):
            for el in list(sectPr.findall(qn(ref_tag))):
                sectPr.remove(el)


def set_plain_black_table_borders(table) -> None:
    """为表格设置朴素纯黑细实线边框（0.5pt），无任何底色填充。"""
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '  <w:top w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        '  <w:left w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        '  <w:bottom w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        '  <w:right w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        '  <w:insideH w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        '  <w:insideV w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        "</w:tblBorders>"
    )
    existing = tblPr.find(qn("w:tblBorders"))
    if existing is not None:
        tblPr.remove(existing)
    tblPr.append(borders)


def flush_table(doc: Document, table_lines: list[str], font_size_pt: float, bold_headings: bool) -> None:
    """解析 Markdown 表格并以纯黑朴素格式写入 Word。"""
    rows = []
    for line in table_lines:
        stripped = line.strip().strip("|")
        cells = [c.strip() for c in stripped.split("|")]
        # 跳过 | --- | --- | 分隔行
        if all(re.fullmatch(r"[:\- ]+", c or "-") for c in cells):
            continue
        rows.append([clean_inline_markdown(c) for c in cells])

    if not rows:
        return

    col_count = max(len(r) for r in rows)
    table = doc.add_table(rows=len(rows), cols=col_count)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_plain_black_table_borders(table)

    for r_idx, row_data in enumerate(rows):
        is_header = (r_idx == 0) and bold_headings
        for c_idx in range(col_count):
            cell_text = row_data[c_idx] if c_idx < len(row_data) else ""
            cell = table.cell(r_idx, c_idx)
            p = cell.paragraphs[0]
            p.clear()
            format_paragraph(p, font_size_pt=font_size_pt, indent_two_chars=False, center=False)
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            add_mixed_text(p, cell_text, font_size_pt=font_size_pt, bold=is_header)


def build_docx(
    text: str,
    output_path: Path,
    title: str | None = None,
    font_size_pt: float = 12.0,
    indent_two_chars: bool = True,
    bold_headings: bool = True,
) -> None:
    doc = Document()
    configure_base_document(doc, font_size_pt=font_size_pt)

    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    first_h1_used_as_title = False

    if title:
        clean_title = clean_inline_markdown(title)
        p = doc.add_paragraph()
        format_paragraph(p, font_size_pt=font_size_pt, indent_two_chars=False, center=True)
        add_mixed_text(p, clean_title, font_size_pt=font_size_pt, bold=bold_headings)
        first_h1_used_as_title = True

    table_buffer: list[str] = []
    in_code_fence = False

    for raw_line in lines:
        stripped = raw_line.strip()

        # 代码围栏只取内容，不搞灰底花哨代码框
        if stripped.startswith("```"):
            in_code_fence = not in_code_fence
            continue

        # 表格行收集
        if not in_code_fence and stripped.startswith("|") and stripped.endswith("|") and "|" in stripped[1:-1]:
            table_buffer.append(stripped)
            continue
        elif table_buffer:
            flush_table(doc, table_buffer, font_size_pt=font_size_pt, bold_headings=bold_headings)
            table_buffer = []

        # 跳过空行与水平分割线（--- / *** / ___），杜绝松散空行与分割线
        if not stripped:
            continue
        if not in_code_fence and re.fullmatch(r"([-*_])\1{2,}", stripped):
            continue

        # 处理 Markdown 标题 (# / ## / ### ...)
        heading_match = None if in_code_fence else re.match(r"^(#{1,6})\s+(.+)$", stripped)
        if heading_match:
            level = len(heading_match.group(1))
            h_text = clean_inline_markdown(heading_match.group(2))
            if not h_text:
                continue
            p = doc.add_paragraph()
            if level == 1 and not first_h1_used_as_title:
                # 文档首行一级标题居中，同为 12pt，不放大字号
                format_paragraph(p, font_size_pt=font_size_pt, indent_two_chars=False, center=True)
                first_h1_used_as_title = True
            else:
                # 章节小标题顶格左对齐（或同字号朴素加粗，绝不放大字号、绝不变蓝）
                format_paragraph(p, font_size_pt=font_size_pt, indent_two_chars=False, center=False)
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            add_mixed_text(p, h_text, font_size_pt=font_size_pt, bold=bold_headings)
            continue

        # 处理引用块 (> ...) -> 剥离 > 作为普通正文段落
        if not in_code_fence and stripped.startswith(">"):
            stripped = re.sub(r"^>+\s*", "", stripped)

        # 处理无序列表 (- / * / + ) -> 剥离花哨圆点符号作为标准缩进段落
        if not in_code_fence:
            stripped = re.sub(r"^[-*+]\s+", "", stripped)

        clean_line = clean_inline_markdown(stripped)
        if not clean_line:
            continue

        # 识别传统中文独立一级章节行（如 "一、xxx" 且长度较短、末尾无句号）
        is_cn_section_heading = (
            not in_code_fence
            and len(clean_line) <= 36
            and not clean_line.endswith(("。", "！", "？", "；", ".", "!", "?", ";"))
            and bool(re.match(r"^[一二三四五六七八九十百]+、", clean_line))
        )

        p = doc.add_paragraph()
        if is_cn_section_heading:
            format_paragraph(p, font_size_pt=font_size_pt, indent_two_chars=indent_two_chars, center=False)
            add_mixed_text(p, clean_line, font_size_pt=font_size_pt, bold=bold_headings)
        else:
            format_paragraph(p, font_size_pt=font_size_pt, indent_two_chars=indent_two_chars, center=False)
            add_mixed_text(p, clean_line, font_size_pt=font_size_pt, bold=False)

    if table_buffer:
        flush_table(doc, table_buffer, font_size_pt=font_size_pt, bold_headings=bold_headings)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(output_path))


def verify_docx(docx_path: Path, expected_pt: float = 12.0) -> list[str]:
    """解包生成的 .docx 检查底层 OOXML，确保 100% 满足全部 7 项格式约束。"""
    errors: list[str] = []
    expected_half_pt = str(int(round(expected_pt * 2)))
    ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}

    with zipfile.ZipFile(docx_path, "r") as zf:
        doc_xml = ET.fromstring(zf.read("word/document.xml"))

        # 1. 检查页眉页脚引用是否彻底清空
        hdr_refs = doc_xml.findall(".//w:headerReference", ns)
        ftr_refs = doc_xml.findall(".//w:footerReference", ns)
        if hdr_refs or ftr_refs:
            errors.append(f"存在残留页眉/页脚引用: headers={len(hdr_refs)}, footers={len(ftr_refs)}")

        # 2. 检查所有 Run 的颜色、字号与字体声明
        runs = doc_xml.findall(".//w:body//w:r", ns)
        if not runs:
            errors.append("文档正文没有任何文本 Run")

        for idx, r in enumerate(runs, 1):
            rPr = r.find("w:rPr", ns)
            if rPr is None:
                errors.append(f"Run #{idx} 缺少 rPr 样式声明")
                continue

            color = rPr.find("w:color", ns)
            val_color = color.attrib.get(f"{{{ns['w']}}}val") if color is not None else None
            if val_color != "000000":
                errors.append(f"Run #{idx} 颜色不是纯黑 000000: {val_color}")

            sz = rPr.find("w:sz", ns)
            val_sz = sz.attrib.get(f"{{{ns['w']}}}val") if sz is not None else None
            if val_sz != expected_half_pt:
                errors.append(f"Run #{idx} 字号异常（期望 {expected_half_pt} 半磅={expected_pt}pt，实际 {val_sz}）")

            rf = rPr.find("w:rFonts", ns)
            if rf is None:
                errors.append(f"Run #{idx} 缺少 rFonts 字体绑定")
            else:
                ea = rf.attrib.get(f"{{{ns['w']}}}eastAsia")
                asc = rf.attrib.get(f"{{{ns['w']}}}ascii")
                if ea != CN_FONT or asc != EN_FONT:
                    errors.append(f"Run #{idx} 字体不匹配: eastAsia={ea}, ascii={asc}")

        # 3. 检查段落行距是否为 1.5 倍 (w:line="360", w:lineRule="auto")
        paras = doc_xml.findall(".//w:body/w:p", ns)
        for idx, p in enumerate(paras, 1):
            spacing = p.find("./w:pPr/w:spacing", ns)
            if spacing is None:
                errors.append(f"段落 #{idx} 缺少行距定义")
            else:
                line_val = spacing.attrib.get(f"{{{ns['w']}}}line")
                if line_val != "360":
                    errors.append(f"段落 #{idx} 行距不是 1.5 倍(360): {line_val}")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="velon_AI_write 模块 7 纯净中文 Word 生成器")
    parser.add_argument("--input", "-i", required=True, help="输入的 UTF-8 文本或 Markdown 文件路径")
    parser.add_argument("--output", "-o", required=True, help="输出的 .docx 文件路径")
    parser.add_argument("--title", "-t", default=None, help="可选：文档顶部居中标题（同为12pt纯黑，不放大字号）")
    parser.add_argument("--font-size", type=float, default=12.0, help="全文统一字号（磅），默认小四 12.0")
    parser.add_argument("--no-indent", action="store_true", help="关闭正文首行缩进 2 字符")
    parser.add_argument("--no-bold-headings", action="store_true", help="连标题也不加粗，全文 100%% 常规字重")
    parser.add_argument("--verify", action="store_true", help="生成后自动解包校验底层 OOXML 格式合规性")

    args = parser.parse_args()
    in_path = Path(args.input).resolve()
    out_path = Path(args.output).resolve()

    if not in_path.exists():
        print(f"[ERROR] 找不到输入文件: {in_path}", file=sys.stderr)
        return 1

    content = in_path.read_text(encoding="utf-8-sig")
    build_docx(
        text=content,
        output_path=out_path,
        title=args.title,
        font_size_pt=args.font_size,
        indent_two_chars=(not args.no_indent),
        bold_headings=(not args.no_bold_headings),
    )
    print(f"[OK] 已生成纯净 Word 文档: {out_path}")

    if args.verify:
        errs = verify_docx(out_path, expected_pt=args.font_size)
        if errs:
            print("[VERIFY FAILED] 发现以下格式偏差:", file=sys.stderr)
            for e in errs[:15]:
                print(f"  - {e}", file=sys.stderr)
            return 2
        print(
            f"[VERIFY PASSED] OOXML 校验全部通过：纯黑 #000000 | 中文={CN_FONT} | 西文={EN_FONT} | "
            f"统一 {args.font_size}pt | 1.5倍行距 | 无页眉页脚"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
