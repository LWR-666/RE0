# -*- coding: utf-8 -*-
"""Generate the von Neumann architecture report as a DOCX."""

from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

BASE = Path(r"C:\Users\29056\Desktop\RE0")
SRC = BASE / "neumann-report-src"
OUT = BASE / "冯诺依曼体系结构_个人报告.docx"
FIG = SRC / "figure1.png"

INK = RGBColor(0x1F, 0x29, 0x37)
NAVY = RGBColor(0x1F, 0x38, 0x64)
MUTED = RGBColor(0x59, 0x5F, 0x6B)
ACCENT = RGBColor(0x2F, 0x55, 0x97)

BODY_CN = "宋体"
BODY_EN = "Times New Roman"
HEAD_CN = "黑体"
HEAD_EN = "Arial"


def set_run_font(run, cn=BODY_CN, en=BODY_EN, size=12, bold=None, color=None):
    run.font.name = en
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if color is not None:
        run.font.color.rgb = color
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:ascii"), en)
    rfonts.set(qn("w:hAnsi"), en)
    rfonts.set(qn("w:eastAsia"), cn)
    lang = OxmlElement("w:lang")
    lang.set(qn("w:val"), "en-US")
    lang.set(qn("w:eastAsia"), "zh-CN")
    rpr.append(lang)


def style_fonts(style, cn, en):
    style.font.name = en
    rpr = style.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:ascii"), en)
    rfonts.set(qn("w:hAnsi"), en)
    rfonts.set(qn("w:eastAsia"), cn)


def para_border(paragraph, edge="bottom", color="1F3864", size=6, space=4):
    ppr = paragraph._p.get_or_add_pPr()
    pbdr = ppr.find(qn("w:pBdr"))
    if pbdr is None:
        pbdr = OxmlElement("w:pBdr")
        ppr.append(pbdr)
    el = OxmlElement(f"w:{edge}")
    el.set(qn("w:val"), "single")
    el.set(qn("w:sz"), str(size))
    el.set(qn("w:space"), str(space))
    el.set(qn("w:color"), color)
    pbdr.append(el)


def shade_paragraph(paragraph, fill):
    ppr = paragraph._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    ppr.append(shd)


def shade_cell(cell, fill):
    tcpr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tcpr.append(shd)


def set_cell_margins(table, top=60, bottom=60, left=90, right=90):
    tblpr = table._tbl.tblPr
    mar = OxmlElement("w:tblCellMar")
    for edge, value in (("top", top), ("left", left), ("bottom", bottom), ("right", right)):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:w"), str(value))
        el.set(qn("w:type"), "dxa")
        mar.append(el)
    tblpr.append(mar)


def table_borders(table, color="B4C6E7", size=4):
    tblpr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), str(size))
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), color)
        borders.append(el)
    tblpr.append(borders)


def add_rich(paragraph, text, size=12, color=INK, cn=BODY_CN, en=BODY_EN):
    """Add text with **bold** segments."""
    parts = text.split("**")
    for index, part in enumerate(parts):
        if not part:
            continue
        run = paragraph.add_run(part)
        set_run_font(run, cn=cn, en=en, size=size, bold=index % 2 == 1, color=color)


def body(doc, text):
    import re

    text = re.sub(r"(?<=\d) +(?=[年月日])", "", text)
    text = re.sub(r"(?<=[年月日]) +(?=\d)", "", text)
    text = re.sub(r"(?<=[\u4e00-\u9fff]) +(?=\d)", "", text)
    text = re.sub(r"(?<=\d) +(?=[\u4e00-\u9fff])", "", text)
    p = doc.add_paragraph(style="Normal")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    add_rich(p, text)
    return p


def h1(doc, text):
    p = doc.add_paragraph(style="Heading 1")
    run = p.add_run(text)
    set_run_font(run, cn=HEAD_CN, en=HEAD_EN, size=16, bold=True, color=NAVY)
    return p


def h2(doc, text):
    p = doc.add_paragraph(style="Heading 2")
    run = p.add_run(text)
    set_run_font(run, cn=HEAD_CN, en=HEAD_EN, size=13, bold=True, color=NAVY)
    return p


def caption(doc, text):
    p = doc.add_paragraph(style="Caption")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(text)
    set_run_font(run, size=10.5, color=MUTED)
    return p


def add_table(doc, headers, rows, widths, caption_text):
    caption(doc, caption_text)
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    for i, width in enumerate(widths):
        table.columns[i].width = Cm(width)
    table_borders(table)
    set_cell_margins(table)

    header_cells = table.rows[0].cells
    for i, head in enumerate(headers):
        cell = header_cells[i]
        cell.width = Cm(widths[i])
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        shade_cell(cell, "1F3864")
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Pt(0)
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        run = p.add_run(head)
        set_run_font(run, cn=HEAD_CN, en=HEAD_EN, size=10.5, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF))

    trpr = table.rows[0]._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    trpr.append(tbl_header)

    for r_index, row_data in enumerate(rows):
        row = table.add_row()
        row.height = Cm(0.72)
        cells = row.cells
        for i, value in enumerate(row_data):
            cell = cells[i]
            cell.width = Cm(widths[i])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            if r_index % 2 == 1:
                shade_cell(cell, "F2F5FB")
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if i > 0 else WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.first_line_indent = Pt(0)
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.line_spacing = 1.15
            run = p.add_run(value)
            set_run_font(run, size=10.5, bold=(i == 0), color=INK)

    # spacer after table
    tail = doc.add_paragraph()
    tail.paragraph_format.space_before = Pt(0)
    tail.paragraph_format.space_after = Pt(0)
    tail.paragraph_format.line_spacing = 0.8
    return table


def add_code(doc, lines):
    p = doc.add_paragraph(style="Normal")
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.left_indent = Cm(0.8)
    p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.line_spacing = 1.25
    shade_paragraph(p, "F4F6FA")
    para_border(p, "left", "2F5597", size=18, space=8)
    for i, line in enumerate(lines):
        if i:
            p.add_run().add_break()
        run = p.add_run(line)
        set_run_font(run, cn="宋体", en="Consolas", size=10, color=RGBColor(0x24, 0x35, 0x4F))


def add_page_number(paragraph):
    run = paragraph.add_run()
    set_run_font(run, size=10)
    fld_char1 = OxmlElement("w:fldChar")
    fld_char1.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    fld_char2 = OxmlElement("w:fldChar")
    fld_char2.set(qn("w:fldCharType"), "end")
    run._r.append(fld_char1)
    run._r.append(instr)
    run._r.append(fld_char2)


doc = Document()

# ----- base styles -----
normal = doc.styles["Normal"]
style_fonts(normal, BODY_CN, BODY_EN)
normal.font.size = Pt(12)
normal.font.color.rgb = INK
normal.paragraph_format.line_spacing = 1.5
normal.paragraph_format.first_line_indent = Pt(24)
normal.paragraph_format.space_before = Pt(0)
normal.paragraph_format.space_after = Pt(0)
normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

h1_style = doc.styles["Heading 1"]
style_fonts(h1_style, HEAD_CN, HEAD_EN)
h1_style.font.size = Pt(16)
h1_style.font.bold = True
h1_style.font.color.rgb = NAVY
h1_style.paragraph_format.space_before = Pt(18)
h1_style.paragraph_format.space_after = Pt(8)
h1_style.paragraph_format.line_spacing = 1.3
h1_style.paragraph_format.keep_with_next = True

h2_style = doc.styles["Heading 2"]
style_fonts(h2_style, HEAD_CN, HEAD_EN)
h2_style.font.size = Pt(13)
h2_style.font.bold = True
h2_style.font.color.rgb = NAVY
h2_style.paragraph_format.space_before = Pt(12)
h2_style.paragraph_format.space_after = Pt(4)
h2_style.paragraph_format.line_spacing = 1.3
h2_style.paragraph_format.keep_with_next = True

for sec in doc.sections:
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(2.54)
    sec.bottom_margin = Cm(2.54)
    sec.left_margin = Cm(3.0)
    sec.right_margin = Cm(2.5)
    sec.header_distance = Cm(1.5)
    sec.footer_distance = Cm(1.5)

# ----- cover -----
cover_spacer = doc.add_paragraph()
cover_spacer.paragraph_format.space_before = Pt(64)

course = doc.add_paragraph()
course.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = course.add_run("计算机系统结构 · 个人作业")
set_run_font(run, cn=HEAD_CN, en=HEAD_EN, size=12, color=MUTED)

gap = doc.add_paragraph()
gap.paragraph_format.space_before = Pt(40)

title = doc.add_paragraph()
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = title.add_run("把说明书放进抽屉里")
set_run_font(run, cn=HEAD_CN, en=HEAD_EN, size=30, bold=True, color=NAVY)

subtitle = doc.add_paragraph()
subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
subtitle.paragraph_format.space_before = Pt(10)
run = subtitle.add_run("——我对冯·诺依曼体系结构的理解")
set_run_font(run, cn=BODY_CN, en=BODY_EN, size=15, color=MUTED)

rule = doc.add_paragraph()
rule.alignment = WD_ALIGN_PARAGRAPH.CENTER
rule.paragraph_format.space_before = Pt(16)
rule.paragraph_format.space_after = Pt(0)
rule.paragraph_format.left_indent = Cm(2.6)
rule.paragraph_format.right_indent = Cm(2.6)
para_border(rule, "bottom", "1F3864", size=10, space=1)

info_gap = doc.add_paragraph()
info_gap.paragraph_format.space_before = Pt(72)

for label in ("姓名：________________", "学号：________________", "班级：________________"):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.first_line_indent = Pt(0)
    run = p.add_run(label)
    set_run_font(run, size=13, color=INK)

date = doc.add_paragraph()
date.alignment = WD_ALIGN_PARAGRAPH.CENTER
date.paragraph_format.space_before = Pt(48)
run = date.add_run("2026年10月")
set_run_font(run, size=12, color=MUTED)

# ----- body section -----
body_sec = doc.add_section(WD_SECTION.NEW_PAGE)
body_sec.top_margin = Cm(2.54)
body_sec.bottom_margin = Cm(2.54)
body_sec.left_margin = Cm(3.0)
body_sec.right_margin = Cm(2.5)
body_sec.header_distance = Cm(1.4)
body_sec.footer_distance = Cm(1.4)

pg_num = OxmlElement("w:pgNumType")
pg_num.set(qn("w:start"), "1")
_cols = body_sec._sectPr.find(qn("w:cols"))
if _cols is not None:
    _cols.addprevious(pg_num)
else:
    body_sec._sectPr.append(pg_num)

# header
header = body_sec.header
header.is_linked_to_previous = False
hp = header.paragraphs[0]
hp.alignment = WD_ALIGN_PARAGRAPH.CENTER
hp.paragraph_format.space_after = Pt(2)
run = hp.add_run("计算机系统结构 · 个人作业　|　把说明书放进抽屉里")
set_run_font(run, size=9, color=MUTED)
para_border(hp, "bottom", "BFBFBF", size=4, space=2)

# footer
footer = body_sec.footer
footer.is_linked_to_previous = False
fp = footer.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = fp.add_run("— ")
set_run_font(run, size=10, color=MUTED)
add_page_number(fp)
run = fp.add_run(" —")
set_run_font(run, size=10, color=MUTED)

# ----- content -----
h1(doc, "一、引子：从一台“要重新接线”的机器说起")

body(doc, "1946 年公开的 ENIAC 是一个庞然大物：约一万八千只电子管，占地一百多平方米。它当然能算弹道，但换一道题，往往要重新插拔成百上千根线缆、拨动一排排开关，几天时间就耗在“把新题目接进机器”上。换句话说，ENIAC 的“程序”并不在机器里面，而在机器外面——在接线板和维护人员的手里。")

body(doc, "1945 年 6 月，冯·诺依曼在《EDVAC 报告草案》里提出了另一种安排：把指令也变成二进制代码，和数据一起放进存储器。机器运行时，控制器按顺序从存储器里取出指令、解释并执行。这个想法今天听起来平淡，因为我们已经习惯了“装软件”；但在当时，它把“改变计算任务”的成本从电工的接线，转移到了程序员写下的符号序列上。")

body(doc, "我第一次认真想这件事时，觉得它不太像一个“体系结构”，更像一条关于“程序放在哪里”的约定。恰恰是这条约定，让计算机从一台专用设备变成通用机器。后面所有的缓存、流水线、多核、GPU，都是在这条约定之上做文章。")

h1(doc, "二、它真正规定了什么")

h2(doc, "（一）五个部件只是骨架")

body(doc, "冯·诺依曼的描述把计算机分成输入、输出、存储器、运算器、控制器五个部分。今天看，这个划分朴素得近乎常识，但它提供了一套描述数据通路的语言：指令从哪里来，操作数在哪里，结果回到哪里，谁来决定下一步。原始草案以运算器为中心，现代机器更多以存储器为中心，五部件的边界也被缓存、DMA、多核搅得很模糊；可只要讨论“取指—译码—执行—写回”，我们仍然在用它。")

body(doc, "需要说明的是，这份 1945 年的草案只署了冯·诺依曼一个人的名字，存储程序的思想很大程度上是 ENIAC 团队、图灵 1936 年的通用图灵机以及当时若干讨论交汇的结果；“冯·诺依曼结构”这个叫法也是后来才流行起来的。把功劳全部归给一个人，反而会遮住这个想法真正的分量：它是一群人在工程压力下达成的一条共识。")

h2(doc, "（二）存储程序才是灵魂")

body(doc, "真正革命的是“存储程序”：指令和数据一样，都是存储器里的二进制字，都有地址，都可以被读写。由此产生两个后果。")

body(doc, "第一，机器可以“解释”而不是“定制”。同一套电路，装入不同的指令序列，就变成计算不同问题的机器；硬件不必为每个任务重新设计。第二，程序可以修改程序：编译器把高级语言翻译成指令，链接器把指令拼起来，操作系统在内存里搬运指令，JIT 在运行时生成指令——这些都建立在“代码也是数据”之上。")

h2(doc, "（三）二进制、地址和顺序执行")

body(doc, "二进制让逻辑门、存储单元和运算规则统一；线性地址让“从哪里取”变成一个数字；顺序执行让控制器只需要一个程序计数器（PC）。三者合在一起，把“计算”压缩成一个极简的循环：")

add_code(doc, [
    "取指：  IR ← Mem[PC]；PC ← PC + 1",
    "译码：  控制器解释 IR",
    "执行：  ALU 对操作数做运算",
    "访存：  需要时读 / 写 Mem",
    "写回：  结果写回寄存器",
])

body(doc, "这段伪代码几乎没有“智能”，但它是图灵机的一种可工程化实现：只要存储器足够大、指令集足够表达，任何可计算的问题都能被编码进去。")

h1(doc, "三、它为什么赢了：通用性是一种经济学")

body(doc, "与冯·诺依曼结构相对的是哈佛结构：指令和数据分开存储、分开走总线，取指和取数可以同时进行。数字信号处理器（DSP）长期采用哈佛结构，因为它的任务稳定、实时性要求高。那为什么通用计算机没有走这条路？")

body(doc, "我的理解是，冯·诺依曼结构做了一笔交易：牺牲一部分带宽和并行性，换取“程序可以任意改写”的灵活性。指令和数据共用存储器，意味着一条指令可以被当作数据来检查、复制、加密，甚至被另一个程序生成；反过来，数据也可以被当作指令执行——这正是解释器、虚拟机、JIT 和插件系统的基础。哈佛结构把这条路堵死了：指令存储器里的内容不能随便当数据用，程序的灵活性就受限。")

body(doc, "一旦灵活性成为卖点，软件生态就会形成正反馈：同一份二进制可以在不同厂商、不同代的机器上运行，编译器、库、操作系统越积越厚，用户越不愿意换架构。今天 x86 能活这么久，靠的不只是性能，更是这套“向后兼容”的复利。")

body(doc, "哈佛结构并没有消失，它退到了缓存层：现代 CPU 的 L1 缓存通常分为指令缓存（I-Cache）和数据缓存（D-Cache），物理上是分开的，但程序员看到的仍是一个统一的地址空间。这种“改进哈佛结构”说明了一件事：体系结构的胜负，不只看某条通路快不快，还要看它给软件留下了多大的回旋余地。")

add_table(
    doc,
    ["对比维度", "冯·诺依曼结构", "哈佛结构"],
    [
        ["指令与数据", "共用同一存储器与地址空间", "分开存储，各有地址空间"],
        ["总线", "共用一组总线，分时复用", "可各自独立总线"],
        ["取指与取数", "不能同时进行", "可以并行进行"],
        ["程序灵活性", "高，代码可当数据读写", "低，指令存储器通常只读"],
        ["典型场景", "通用 CPU、PC、服务器", "DSP、单片机、部分加速器"],
    ],
    [3.0, 6.2, 6.2],
    "表 1　冯·诺依曼结构与哈佛结构的对比",
)

h1(doc, "四、它付出的代价：搬运")

body(doc, "存储程序带来通用性，也带来一个绕不开的问题：指令和数据都要从存储器里搬。")

body(doc, "在单总线结构里，CPU、主存和 I/O 共享一组地址线、数据线和控制线；任意时刻只能有一对部件使用总线。CPU 取一条指令要访存，取一个操作数要访存，写回结果还可能访存；而存储器速度远低于运算器。CPU 越快，等待的时间占比越高。这就是“冯·诺依曼瓶颈”。")

body(doc, "Backus 在 1977 年的图灵奖演讲里把这件事说得更尖锐：程序被写成一条条“从内存搬到寄存器、算一下、再搬回去”的指令，真正用于计算的时间远少于搬运的时间。他把这称为“冯·诺依曼瓶颈”，并由此出发去设想函数式编程。")

body(doc, "用厨房打比方：厨师的手速再快，也要等食材从仓库运来；如果菜谱和食材还共用一部电梯，电梯就成了上限。现代计算机的很多设计，本质上都在给这部电梯减负。")

pic = doc.add_paragraph()
pic.alignment = WD_ALIGN_PARAGRAPH.CENTER
pic.paragraph_format.space_before = Pt(6)
pic.paragraph_format.space_after = Pt(2)
pic.paragraph_format.first_line_indent = Pt(0)
pic.add_run().add_picture(str(FIG), width=Cm(15.2))
caption(doc, "图 1　冯·诺依曼结构的单总线示意（作者自绘）")

h1(doc, "五、现代计算机：在瓶颈上打补丁")

body(doc, "**缓存**：把最近用到的指令和数据搬到 CPU 旁边，用局部性换时间。命中率越高，访存越少；但缓存一致性、容量和成本又成了新问题。")

body(doc, "**流水线**：把取指、译码、执行、访存、写回拆成多级，让不同指令的不同阶段重叠。理想情况下每个周期完成一条指令；但数据冒险、控制冒险、结构冒险需要旁路、停顿和分支预测来兜底。")

body(doc, "**乱序与超标量**：在等待某条指令的操作数时，先执行后面不相关的指令；退休阶段再按程序顺序提交，保证程序员看到的语义不变。")

body(doc, "**多核与多线程**：既然单条流水线很难更快，就多开几条；但共享内存带来缓存一致性、伪共享和同步开销。")

body(doc, "**SIMD 与 GPU**：一条指令处理一批数据，用规则性换带宽；GPU 更是把大量简单的执行单元堆在一起，靠并行掩盖延迟。")

body(doc, "**近存计算与 HBM**：干脆把“仓库”搬到“厨房”旁边，减少搬运距离。")

body(doc, "这些技术有一个共同点：它们改变的是“实现”，不是“程序员看到的模型”。我写 C 或 Python 时，仍然假设指令一条接一条执行、内存是一个可以按地址访问的大数组。即使 CPU 内部乱序执行、预测执行，提交仍然按程序顺序——这是为了保住冯·诺依曼的语义。换句话说，现代处理器是“用一堆复杂机制去模拟一台简单的冯·诺依曼机”。")

add_table(
    doc,
    ["技术", "缓解的问题", "新付出的代价"],
    [
        ["多级缓存", "访存延迟与带宽不足", "一致性、容量、命中率"],
        ["流水线", "指令串行等待", "冒险、分支预测失败"],
        ["乱序 / 超标量", "数据依赖导致的停顿", "硬件复杂度、功耗"],
        ["多核 / 多线程", "单核频率停滞", "一致性、同步、伪共享"],
        ["SIMD / GPU", "数据并行度不足", "编程模型、规则性要求"],
        ["近存 / HBM", "内存墙", "封装成本、散热"],
    ],
    [3.6, 5.9, 5.9],
    "表 2　现代处理器围绕“搬运”的常见补丁",
)

h1(doc, "六、它开始不够用的地方")

body(doc, "在数据密集、规则性强的场景里，冯·诺依曼结构的低效被放大。数据流架构让指令在操作数就绪时执行，不再依赖 PC 顺序；脉动阵列（如 TPU 中的矩阵乘法单元）让权重固定在片上，数据像水流一样穿过计算单元，减少取指和搬运；神经形态芯片用事件驱动、存算一体的方式模仿神经元。这些结构在不同的侧面上绕开了“取指—执行”循环。")

body(doc, "但我不认为这意味着冯·诺依曼结构“死了”。以 AI 加速器为例：矩阵乘法的内层循环确实不再走传统的取指流程，但整个任务仍由主机 CPU 用存储程序的方式编排——加载权重、分配缓冲区、启动内核、检查结果。权重是数据，内核是程序，只是“内层”交给了专用硬件。更准确的说法是：冯·诺依曼结构从“计算的全部”退到了“计算的编排层”。")

h1(doc, "七、我的理解：三次交换")

body(doc, "写到这里，我把它归纳为三次交换。")

body(doc, "第一，**用“解释”换“通用”**。硬件不再为每个任务定制，而是解释指令；代价是取指、译码的开销，以及指令集这个“中间层”的存在。")

body(doc, "第二，**用“搬运”换“简单”**。指令和数据共用存储器和总线，结构简单、成本低、容易扩展；代价是带宽瓶颈和访存延迟。")

body(doc, "第三，**用“顺序”换“可编程”**。程序员只需描述“先做什么、后做什么”，不必描述并行；代价是并行度受限，现代硬件不得不用乱序、多线程、向量化去“找回”并行。")

body(doc, "还有一点我越想越有意思：代码即数据，既是能力的来源，也是安全问题的来源。缓冲区溢出、代码注入、JIT 喷射，本质上都是“存储器里的字节既可以被当作数据，也可以被当作指令”；NX 位、W^X、控制流完整性（CFI）则是在给这条边界打补丁。冯·诺依曼结构不仅把“通用”带进了计算机，也把“信任”问题带了进来——只要程序和数据共享一个地址空间，这种风险就无法被彻底消除，只能被管理。")

body(doc, "如果让我用一句话概括：冯·诺依曼结构是一台“读说明书的机器”，它把说明书和材料放在同一个抽屉里；它的全部力量和全部麻烦，都来自这个抽屉。")

h1(doc, "八、结语")

body(doc, "今天再谈冯·诺依曼结构，不是为了怀旧，而是为了分清“哪些是约定，哪些是实现”。约定是：程序以数据的形式存放在可寻址的存储器里，控制器按顺序解释执行。实现是：总线多宽、缓存几级、几个核、是否乱序。约定未变，实现一直在变；理解了这一点，就不会把缓存、多核、GPU 当成对冯·诺依曼的否定，也不会把它当成一个过时的名词。")

body(doc, "它更像是一种“语义契约”：底下的硬件可以千变万化，但只要还遵守这份契约，我们就能用同一种方式写程序、调试、移植。计算机体系结构的进步，很多时候不是推翻契约，而是在契约的边缘不断地讨价还价。")

# ----- references -----
ref_heading = doc.add_paragraph()
ref_heading.paragraph_format.space_before = Pt(22)
ref_heading.paragraph_format.space_after = Pt(6)
ref_heading.paragraph_format.first_line_indent = Pt(0)
run = ref_heading.add_run("参考文献")
set_run_font(run, cn=HEAD_CN, en=HEAD_EN, size=14, bold=True, color=NAVY)
para_border(ref_heading, "bottom", "D0D7E5", size=6, space=2)

refs = [
    "[1] von Neumann J. First Draft of a Report on the EDVAC[R]. Moore School of Electrical Engineering, University of Pennsylvania, 1945.",
    "[2] Turing A M. On Computable Numbers, with an Application to the Entscheidungsproblem[J]. Proceedings of the London Mathematical Society, 1936, s2-42(1): 230-265.",
    "[3] Backus J. Can Programming Be Liberated from the von Neumann Style? A Functional Style and Its Algebra of Programs[J]. Communications of the ACM, 1978, 21(8): 613-641.",
    "[4] Patterson D A, Hennessy J L. Computer Organization and Design: The Hardware/Software Interface[M]. 5th ed. Morgan Kaufmann, 2014.",
    "[5] Hennessy J L, Patterson D A. Computer Architecture: A Quantitative Approach[M]. 6th ed. Morgan Kaufmann, 2017.",
]
for ref in refs:
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.74)
    p.paragraph_format.first_line_indent = Cm(-0.74)
    p.paragraph_format.line_spacing = 1.25
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(3)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    run = p.add_run(ref)
    set_run_font(run, size=10.5, color=MUTED)

props = doc.core_properties
props.title = "把说明书放进抽屉里——我对冯·诺依曼体系结构的理解"
props.subject = "计算机系统结构个人作业"
props.author = ""
props.keywords = "冯·诺依曼结构; 存储程序; 冯·诺依曼瓶颈; 哈佛结构"
props.comments = "个人作业报告"

doc.save(OUT)
print(OUT)
print("paragraphs:", len(doc.paragraphs))
