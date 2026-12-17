# -*- coding: utf-8 -*-
"""A shorter, plainer version of the von Neumann report."""

from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

OUT = Path(r"C:\Users\29056\Desktop\RE0\冯诺依曼体系结构_个人报告_简约版.docx")

BLACK = RGBColor(0x00, 0x00, 0x00)
GRAY = RGBColor(0x55, 0x55, 0x55)
BODY_CN = "宋体"
BODY_EN = "Times New Roman"
HEAD_CN = "黑体"
HEAD_EN = "Arial"


def set_font(run, cn=BODY_CN, en=BODY_EN, size=12, bold=None, color=BLACK):
    run.font.name = en
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    run.font.color.rgb = color
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:ascii"), en)
    rfonts.set(qn("w:hAnsi"), en)
    rfonts.set(qn("w:eastAsia"), cn)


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


def rule(paragraph, color="000000", size=6, space=3):
    ppr = paragraph._p.get_or_add_pPr()
    pbdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), str(size))
    bottom.set(qn("w:space"), str(space))
    bottom.set(qn("w:color"), color)
    pbdr.append(bottom)
    ppr.append(pbdr)


doc = Document()

normal = doc.styles["Normal"]
style_fonts(normal, BODY_CN, BODY_EN)
normal.font.size = Pt(12)
normal.font.color.rgb = BLACK
normal.paragraph_format.line_spacing = 1.5
normal.paragraph_format.first_line_indent = Pt(24)
normal.paragraph_format.space_before = Pt(0)
normal.paragraph_format.space_after = Pt(0)
normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

for section in doc.sections:
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.54)
    section.bottom_margin = Cm(2.54)
    section.left_margin = Cm(2.8)
    section.right_margin = Cm(2.8)

# Title block
course = doc.add_paragraph()
course.alignment = WD_ALIGN_PARAGRAPH.CENTER
course.paragraph_format.space_before = Pt(18)
course.paragraph_format.space_after = Pt(4)
run = course.add_run("计算机系统结构 · 个人作业")
set_font(run, size=10.5, color=GRAY)

title = doc.add_paragraph()
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
title.paragraph_format.space_before = Pt(6)
title.paragraph_format.space_after = Pt(4)
run = title.add_run("冯·诺依曼体系结构的理解")
set_font(run, cn=HEAD_CN, en=HEAD_EN, size=20, bold=True, color=BLACK)

meta = doc.add_paragraph()
meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
meta.paragraph_format.space_before = Pt(6)
meta.paragraph_format.space_after = Pt(10)
run = meta.add_run("姓名：____________　学号：____________　班级：____________")
set_font(run, size=10.5, color=GRAY)

line = doc.add_paragraph()
line.paragraph_format.space_before = Pt(0)
line.paragraph_format.space_after = Pt(10)
rule(line)


def h(text):
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    set_font(run, cn=HEAD_CN, en=HEAD_EN, size=14, bold=True, color=BLACK)
    return p


def body(text):
    p = doc.add_paragraph(style="Normal")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    run = p.add_run(text)
    set_font(run, size=12, color=BLACK)
    return p


h("一、引子")

body("1946 年公开的 ENIAC 约有一万八千只电子管。它当然能算弹道，但换一道题，往往要重新插拔成百上千根线缆、拨动一排排开关，几天时间就耗在“把新题目接进机器”上。它的“程序”并不在机器里，而在接线板和维护人员的手里。")

body("1945 年 6 月，冯·诺依曼在《EDVAC 报告草案》里提出另一种安排：把指令也变成二进制代码，和数据一起放进存储器，控制器按顺序取指、解释、执行。这个变化把“改变计算任务”的成本从电工的接线，转移到了程序员写下的符号序列上。我对它的第一理解是：它并不是在规定五个部件怎么摆，而是在规定“程序放在哪里”。")

h("二、存储程序：把程序变成数据")

body("输入、输出、存储器、运算器、控制器，这五个部件只是骨架；真正的灵魂是“存储程序”。指令和数据一样，都是存储器里的二进制字，都有地址，都可以被读写。")

body("这带来两个后果。第一，机器可以“解释”而不是“定制”：同一套电路，装入不同的指令序列，就变成计算不同问题的机器，硬件不必为每个任务重新设计。第二，程序可以修改程序：编译器把高级语言翻译成指令，链接器把指令拼起来，操作系统在内存里搬运指令，JIT 在运行时生成指令——这些都建立在“代码也是数据”之上。代价是，指令和数据共用存储器与总线，取指和取数不能同时进行。")

h("三、瓶颈与补丁")

body("在单总线结构里，任意时刻只能有一对部件使用总线。CPU 取一条指令要访存，取一个操作数要访存，写回结果还可能访存；而存储器速度远低于运算器。CPU 越快，等待的时间占比越高，这就是“冯·诺依曼瓶颈”。Backus 在 1977 年的图灵奖演讲里把它概括为：搬运压倒了计算。")

body("现代计算机的多数设计都在给“搬运”减负：缓存把常用数据搬到 CPU 旁边；流水线让不同指令的阶段重叠；乱序执行在等待时先做别的活；多核多开几条路；SIMD 与 GPU 一次搬一批；近存计算把仓库搬到厨房旁边。但它们改变的是“实现”，不是程序员看到的模型：我们仍然假设指令一条接一条执行、内存是一个可以按地址访问的大数组。哈佛结构也没有消失，而是退到了 L1 的 I-Cache 与 D-Cache 里。")

h("四、我的理解：三次交换")

body("第一，用“解释”换“通用”。硬件不再为每个任务定制，代价是取指、译码的开销，以及指令集这个中间层。")

body("第二，用“搬运”换“简单”。指令和数据共用存储器和总线，结构简单、成本低、容易扩展，代价是带宽瓶颈和访存延迟。")

body("第三，用“顺序”换“可编程”。程序员只需描述“先做什么、后做什么”，不必描述并行；代价是并行度受限，现代硬件不得不用乱序、多线程、向量化去“找回”并行。")

body("还有一面：代码即数据，既是能力的来源，也是安全问题的来源。缓冲区溢出、代码注入、JIT 喷射，本质上都是存储器里的字节既可以被当作数据，也可以被当作指令；NX 位、W^X、控制流完整性（CFI）是在给这条边界打补丁。")

body("所以我不认为它“死了”。AI 加速器的内层循环可以走数据流、脉动阵列，但整个任务仍由主机 CPU 用存储程序的方式编排。更准确地说，冯·诺依曼结构从“计算的全部”退到了“计算的编排层”。")

h("五、结语")

body("冯·诺依曼结构更像一份“语义契约”：程序以数据的形式存放在可寻址的存储器里，控制器按顺序解释执行。总线多宽、缓存几级、几个核、是否乱序，都是实现。约定未变，实现一直在变；计算机体系结构的进步，很多时候不是推翻契约，而是在契约的边缘不断地讨价还价。")

# References
ref_head = doc.add_paragraph()
ref_head.paragraph_format.first_line_indent = Pt(0)
ref_head.paragraph_format.space_before = Pt(18)
ref_head.paragraph_format.space_after = Pt(4)
run = ref_head.add_run("参考文献")
set_font(run, cn=HEAD_CN, en=HEAD_EN, size=12, bold=True, color=BLACK)

refs = [
    "[1] von Neumann J. First Draft of a Report on the EDVAC[R]. Moore School of Electrical Engineering, University of Pennsylvania, 1945.",
    "[2] Backus J. Can Programming Be Liberated from the von Neumann Style?[J]. Communications of the ACM, 1978, 21(8): 613-641.",
    "[3] Patterson D A, Hennessy J L. Computer Organization and Design: The Hardware/Software Interface[M]. 5th ed. Morgan Kaufmann, 2014.",
]
for ref in refs:
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.64)
    p.paragraph_format.first_line_indent = Cm(-0.64)
    p.paragraph_format.line_spacing = 1.2
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(2)
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = p.add_run(ref)
    set_font(run, size=10, color=GRAY)

props = doc.core_properties
props.title = "冯·诺依曼体系结构的理解"
props.subject = "计算机系统结构个人作业（简约版）"
props.author = ""
props.keywords = "冯·诺依曼结构；存储程序；冯·诺依曼瓶颈"

doc.save(OUT)
print("saved")
