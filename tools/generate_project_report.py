from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.oxml.shared import OxmlElement as SharedOxmlElement
from docx.shared import Cm, Inches, Pt, RGBColor
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = ROOT / "项目报告输出"
IMAGES_DIR = OUTPUT_DIR / "images"
DOCX_PATH = OUTPUT_DIR / "医院患者病历综合管理系统项目报告-目录无底色版.docx"

PAGE_WIDTH_IN = 6.5
CONTENT_WIDTH = Inches(PAGE_WIDTH_IN)


@dataclass
class TocItem:
    level: int
    title: str
    page: int


def ensure_dirs() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)


def set_run_font(run, size: float, *, bold: bool = False, color: str = "000000", name: str = "Arial") -> None:
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:ascii"), name)
    run._element.rPr.rFonts.set(qn("w:hAnsi"), name)
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    run.font.size = Pt(size)
    run.bold = bold
    run.font.color.rgb = RGBColor.from_string(color)


def configure_page(doc: Document) -> None:
    section = doc.sections[0]
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)
    section.header_distance = Inches(0.5)
    section.footer_distance = Inches(0.5)


def style_document(doc: Document) -> None:
    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Arial"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    normal.font.size = Pt(11)
    normal.paragraph_format.space_after = Pt(8)
    normal.paragraph_format.line_spacing = 1.15

    for style_name, size, before, after, color in [
        ("Heading 1", 15, 18, 6, "000000"),
        ("Heading 2", 14, 14, 4, "000000"),
        ("Heading 3", 12, 10, 3, "434343"),
    ]:
        style = styles[style_name]
        style.font.name = "宋体" if style_name == "Heading 1" else "Arial"
        style._element.rPr.rFonts.set(qn("w:ascii"), "Arial")
        style._element.rPr.rFonts.set(qn("w:hAnsi"), "Arial")
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
        style.font.size = Pt(size)
        style.font.bold = True if style_name == "Heading 1" else False
        style.font.color.rgb = RGBColor.from_string(color)
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)
        style.paragraph_format.line_spacing = 1.15


def add_title_page(doc: Document) -> None:
    for _ in range(4):
        doc.add_paragraph("")
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("医院患者病历综合管理系统")
    set_run_font(run, 24, bold=True)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("项目设计报告")
    set_run_font(run, 20)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("Python 程序设计大作业")
    set_run_font(run, 12, color="444444")

    for _ in range(4):
        doc.add_paragraph("")

    info = [
        ("院别", ""),
        ("专业", ""),
        ("班级", ""),
        ("姓名", ""),
        ("学号", ""),
        ("指导教师", ""),
        ("完成日期", "2026 年 6 月 23 日"),
    ]
    table = doc.add_table(rows=len(info), cols=3)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_widths(table, [Cm(3.3), Cm(0.8), Cm(8.9)])
    for i, (k, v) in enumerate(info):
        left = table.cell(i, 0)
        mid = table.cell(i, 1)
        right = table.cell(i, 2)
        set_cell_text(left, k, align=WD_ALIGN_PARAGRAPH.RIGHT, size=12)
        set_cell_text(mid, "：", align=WD_ALIGN_PARAGRAPH.CENTER, size=12)
        set_cell_text(right, v if v else " ", align=WD_ALIGN_PARAGRAPH.LEFT, size=12)
        for cell in (left, mid, right):
            set_cell_border(
                cell,
                top={"val": "nil"},
                bottom={"val": "nil"},
                left={"val": "nil"},
                right={"val": "nil"},
            )
        set_cell_border(
            right,
            bottom={"val": "single", "sz": 8, "space": 0, "color": "7F7F7F"},
        )

    doc.add_paragraph("")
    meta = [
        ("课程名称", "Python 程序设计大作业"),
        ("项目类型", "前后端分离 Web 管理系统"),
        ("后端技术", "FastAPI + SQLAlchemy + MySQL"),
        ("前端技术", "Vue3 + TypeScript + Element Plus"),
    ]
    table = doc.add_table(rows=len(meta), cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_widths(table, [Cm(4.2), Cm(9.8)])
    for i, (k, v) in enumerate(meta):
        left = table.cell(i, 0)
        right = table.cell(i, 1)
        fill_cell(left, "F7E4E4")
        set_cell_text(left, k, align=WD_ALIGN_PARAGRAPH.CENTER, size=11)
        set_cell_text(right, v, align=WD_ALIGN_PARAGRAPH.LEFT, size=11)
    doc.add_page_break()


def add_toc_page(doc: Document, toc_items: Iterable[TocItem]) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("目 录")
    set_run_font(run, 18, bold=True)
    p.paragraph_format.space_after = Pt(18)

    for item in toc_items:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(0.6 if item.level == 1 else 1.1)
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(4)
        title_run = p.add_run(item.title)
        set_run_font(title_run, 12 if item.level == 1 else 11)
        add_tab_stop_with_leader(p)
        p.add_run("\t")
        page_run = p.add_run(str(item.page))
        set_run_font(page_run, 11)

    doc.add_page_break()


def add_tab_stop_with_leader(paragraph) -> None:
    p_pr = paragraph._p.get_or_add_pPr()
    tabs = p_pr.find(qn("w:tabs"))
    if tabs is None:
        tabs = OxmlElement("w:tabs")
        p_pr.append(tabs)
    tab = OxmlElement("w:tab")
    tab.set(qn("w:val"), "right")
    tab.set(qn("w:leader"), "dot")
    tab.set(qn("w:pos"), "9000")
    tabs.append(tab)


def add_shading(paragraph, fill: str) -> None:
    p_pr = paragraph._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    p_pr.append(shd)


def heading(doc: Document, text: str, level: int) -> None:
    if level == 1 and len(doc.paragraphs) > 0:
        last_text = "".join(run.text for run in doc.paragraphs[-1].runs).strip()
        if last_text:
            doc.add_page_break()
    p = doc.add_paragraph(style=f"Heading {level}")
    p.add_run(text)


def para(doc: Document, text: str, *, first_line_indent: bool = True) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.space_after = Pt(6)
    if first_line_indent:
        p.paragraph_format.first_line_indent = Cm(0.74)
    run = p.add_run(text)
    set_run_font(run, 11)


def bullet_list(doc: Document, items: Iterable[str]) -> None:
    for item in items:
        p = doc.add_paragraph(style="Normal")
        p.paragraph_format.left_indent = Cm(0.6)
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.space_after = Pt(4)
        run = p.add_run(f"● {item}")
        set_run_font(run, 11)


def add_figure(doc: Document, image_path: Path, caption: str, width: Inches = CONTENT_WIDTH) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run()
    r.add_picture(str(image_path), width=width)
    cp = doc.add_paragraph()
    cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cp.paragraph_format.space_before = Pt(2)
    cp.paragraph_format.space_after = Pt(8)
    run = cp.add_run(caption)
    set_run_font(run, 10, color="555555")


def set_table_widths(table, widths) -> None:
    table.autofit = False
    for row in table.rows:
        for idx, width in enumerate(widths):
            row.cells[idx].width = width


def fill_cell(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = SharedOxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_cell_border(cell, **kwargs) -> None:
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_borders = tc_pr.first_child_found_in("w:tcBorders")
    if tc_borders is None:
        tc_borders = OxmlElement("w:tcBorders")
        tc_pr.append(tc_borders)

    for edge in ("left", "top", "right", "bottom"):
        edge_data = kwargs.get(edge)
        if not edge_data:
            continue
        element = tc_borders.find(qn(f"w:{edge}"))
        if element is None:
            element = OxmlElement(f"w:{edge}")
            tc_borders.append(element)
        for key in ("val", "sz", "space", "color"):
            if key in edge_data:
                element.set(qn(f"w:{key}"), str(edge_data[key]))


def set_cell_text(cell, text: str, *, bold: bool = False, align=WD_ALIGN_PARAGRAPH.LEFT, size: float = 10.5) -> None:
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = align
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run(text)
    set_run_font(run, size, bold=bold)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def add_table_title(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = p.add_run(text)
    set_run_font(run, 10.5, bold=True)
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)


def add_data_table(doc: Document, headers: list[str], rows: list[list[str]], widths_cm: list[float]) -> None:
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_widths(table, [Cm(v) for v in widths_cm])
    for i, header in enumerate(headers):
        cell = table.rows[0].cells[i]
        fill_cell(cell, "F3F3F3")
        set_cell_text(cell, header, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
    for row in rows:
        tr = table.add_row()
        for i, value in enumerate(row):
            align = WD_ALIGN_PARAGRAPH.CENTER if i == 0 else WD_ALIGN_PARAGRAPH.LEFT
            set_cell_text(tr.cells[i], value, align=align)
    doc.add_paragraph("")


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    candidates = [
        "C:/Windows/Fonts/msyh.ttc",
        "C:/Windows/Fonts/simhei.ttf",
        "C:/Windows/Fonts/simsun.ttc",
        "C:/Windows/Fonts/arial.ttf",
    ]
    for candidate in candidates:
        path = Path(candidate)
        if path.exists():
            try:
                return ImageFont.truetype(str(path), size=size)
            except Exception:
                continue
    return ImageFont.load_default()


def draw_centered(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], text: str, ft, fill="black") -> None:
    bbox = draw.multiline_textbbox((0, 0), text, font=ft, spacing=4, align="center")
    w = bbox[2] - bbox[0]
    h = bbox[3] - bbox[1]
    x = box[0] + (box[2] - box[0] - w) / 2
    y = box[1] + (box[3] - box[1] - h) / 2
    draw.multiline_text((x, y), text, font=ft, fill=fill, spacing=4, align="center")


def box(draw, xy, text, *, fill="white", outline="#6B7A90", radius=18, text_size=24) -> None:
    draw.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=3)
    draw_centered(draw, xy, text, font(text_size))


def arrow(draw, start, end, *, fill="#53657D", width=4) -> None:
    draw.line([start, end], fill=fill, width=width)
    dx = end[0] - start[0]
    dy = end[1] - start[1]
    if dx == 0 and dy == 0:
        return
    import math

    angle = math.atan2(dy, dx)
    length = 16
    left = (
        end[0] - length * math.cos(angle - math.pi / 6),
        end[1] - length * math.sin(angle - math.pi / 6),
    )
    right = (
        end[0] - length * math.cos(angle + math.pi / 6),
        end[1] - length * math.sin(angle + math.pi / 6),
    )
    draw.polygon([end, left, right], fill=fill)


def generate_architecture_diagram() -> Path:
    path = IMAGES_DIR / "system_architecture.png"
    img = Image.new("RGB", (1800, 1000), "white")
    draw = ImageDraw.Draw(img)
    draw.rectangle((0, 0, 1800, 120), fill="#E9F0FB")
    draw_centered(draw, (0, 0, 1800, 120), "医院患者病历综合管理系统总体架构图", font(34, True))

    left_x, right_x = 100, 640
    y_positions = [180, 370, 560]
    boxes = [
        ((left_x, y_positions[0], left_x + 420, y_positions[0] + 110), "前端表示层\nVue3 + TypeScript + Element Plus", "#FDF5F5"),
        ((left_x, y_positions[1], left_x + 420, y_positions[1] + 110), "接口控制层\nFastAPI Router + Pydantic 校验", "#F7F7FF"),
        ((left_x, y_positions[2], left_x + 420, y_positions[2] + 110), "业务服务层\nPatient / Doctor / Medical / Bill Service", "#F5FBF5"),
        ((right_x, 260, right_x + 460, 390), "数据访问层\nSQLAlchemy ORM + Session 管理", "#FFF8EC"),
        ((right_x, 500, right_x + 460, 630), "数据存储层\nMySQL 8.0\nhospital_db", "#EEF9FF"),
        ((1180, 260, 1670, 390), "安全与通用能力\nJWT 鉴权 / CORS / 统一响应 / 全局异常 / 操作日志", "#F9F2FF"),
    ]
    for xy, text, fill in boxes:
        box(draw, xy, text, fill=fill)

    arrow(draw, (310, 290), (310, 370))
    arrow(draw, (310, 480), (310, 560))
    arrow(draw, (520, 615), (640, 565))
    arrow(draw, (870, 390), (870, 500))
    arrow(draw, (1060, 325), (1180, 325))

    note = (
        "管理员角色：用户管理、医生管理、排班管理、日志审计、统计分析\n"
        "医生角色：患者档案、病历管理、检查检验、账单查看与结算"
    )
    draw.rounded_rectangle((102, 760, 1698, 920), radius=20, fill="#FAFAFA", outline="#C0C0C0", width=2)
    draw.multiline_text((140, 800), note, font=font(24), fill="black", spacing=10)
    img.save(path)
    return path


def generate_er_diagram() -> Path:
    path = IMAGES_DIR / "er_diagram.png"
    img = Image.new("RGB", (1900, 1200), "white")
    draw = ImageDraw.Draw(img)
    draw.rectangle((0, 0, 1900, 110), fill="#F7EFEF")
    draw_centered(draw, (0, 0, 1900, 110), "系统核心实体关系图（ER 图）", font(34, True))

    entities = {
        "sys_user": (80, 170, 420, 380, "#F7F1FF", "sys_user\nid, username, password\nreal_name, role, phone"),
        "doctor": (520, 170, 860, 380, "#EEF7FF", "doctor\nid, real_name, department\ntitle, phone, work_year"),
        "patient": (80, 500, 420, 760, "#FFF8ED", "patient\nid, name, age, gender\nid_card, phone, address"),
        "schedule": (980, 150, 1340, 380, "#F1FFF6", "doctor_schedule\nid, doctor_id, duty_date\nduty_period, room"),
        "medical": (520, 520, 900, 820, "#FFF4F4", "medical_record\nid, patient_id, doctor_id\nmain_complaint, diagnosis\nvisit_date"),
        "check": (1040, 520, 1380, 760, "#EFFBFF", "check_record\nid, medical_id, check_item\nresult, check_doctor, check_time"),
        "bill": (1480, 520, 1820, 760, "#FFFCEC", "bill\nid, patient_id, medical_id\nfee fields, total_money\nstatus, pay_time"),
        "history": (80, 860, 420, 1080, "#F8F8F8", "patient_history / case / file\n基础病史、历史病历、附件资料"),
        "log": (1480, 170, 1820, 380, "#F9F3FF", "operation_log\nid, user_id, operate_type\ncontent, operate_time, ip"),
    }
    for _, xy_fill_text in entities.items():
        x1, y1, x2, y2, fill, text = xy_fill_text
        box(draw, (x1, y1, x2, y2), text, fill=fill, text_size=24)

    def relation(a, b, label):
        ax1, ay1, ax2, ay2, *_ = entities[a]
        bx1, by1, bx2, by2, *_ = entities[b]
        start = ((ax1 + ax2) // 2, ay2 if ay2 < by1 else ay1)
        end = ((bx1 + bx2) // 2, by1 if ay2 < by1 else by2)
        if abs(start[0] - end[0]) > abs(start[1] - end[1]):
            start = (ax2 if ax2 < bx1 else ax1, (ay1 + ay2) // 2)
            end = (bx1 if ax2 < bx1 else bx2, (by1 + by2) // 2)
        arrow(draw, start, end)
        tx = (start[0] + end[0]) // 2
        ty = (start[1] + end[1]) // 2 - 24
        draw.text((tx, ty), label, font=font(18), fill="#333333")

    relation("sys_user", "log", "1:N")
    relation("doctor", "schedule", "1:N")
    relation("doctor", "medical", "1:N")
    relation("patient", "medical", "1:N")
    relation("medical", "check", "1:N")
    relation("medical", "bill", "1:N")
    relation("patient", "bill", "1:N")
    relation("patient", "history", "1:N")
    img.save(path)
    return path


def generate_flow_diagram() -> Path:
    path = IMAGES_DIR / "business_flow.png"
    img = Image.new("RGB", (1800, 980), "white")
    draw = ImageDraw.Draw(img)
    draw.rectangle((0, 0, 1800, 110), fill="#EEF6FF")
    draw_centered(draw, (0, 0, 1800, 110), "患者就诊业务流程图", font(34, True))

    steps = [
        ("用户登录", (120, 180, 400, 290), "#FFF7F0"),
        ("患者建档\n与病史登记", (480, 180, 790, 320), "#F5F9FF"),
        ("医生接诊\n创建病历", (900, 180, 1190, 320), "#F7FFF6"),
        ("检查检验\n录入结果", (1300, 180, 1600, 320), "#FFF8F8"),
        ("自动生成账单", (480, 470, 790, 590), "#FFFDEE"),
        ("账单结算", (900, 470, 1190, 590), "#EEF9FF"),
        ("统计分析与日志审计", (1300, 470, 1650, 610), "#F7F1FF"),
    ]
    for text, xy, fill in steps:
        box(draw, xy, text, fill=fill)

    arrow(draw, (400, 235), (480, 235))
    arrow(draw, (790, 250), (900, 250))
    arrow(draw, (1190, 250), (1300, 250))
    arrow(draw, (1450, 320), (1450, 470))
    arrow(draw, (1300, 530), (1190, 530))
    arrow(draw, (900, 530), (790, 530))
    arrow(draw, (635, 470), (635, 320))

    decision = (1010, 710, 1280, 860)
    draw.polygon([(1145, 700), (1280, 785), (1145, 870), (1010, 785)], fill="#FAFAFA", outline="#6B7A90")
    draw_centered(draw, decision, "是否完成\n费用结算？", font(24))
    arrow(draw, (1145, 590), (1145, 700))
    arrow(draw, (1280, 785), (1510, 785))
    draw.text((1360, 745), "是：进入统计", font=font(18), fill="#333333")
    arrow(draw, (1010, 785), (840, 785))
    draw.text((790, 745), "否：返回账单处理", font=font(18), fill="#333333")
    img.save(path)
    return path


def add_page_number_footer(section) -> None:
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.text = ""
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = "PAGE"
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run = p.add_run()
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_end)
    set_run_font(run, 10, color="666666")


def build_report() -> None:
    ensure_dirs()
    architecture = generate_architecture_diagram()
    er = generate_er_diagram()
    flow = generate_flow_diagram()

    doc = Document()
    configure_page(doc)
    style_document(doc)
    add_title_page(doc)

    toc = [
        TocItem(1, "1 系统简介", 3),
        TocItem(2, "1.1 系统背景", 3),
        TocItem(2, "1.2 功能架构", 3),
        TocItem(2, "1.3 环境配置", 4),
        TocItem(1, "2 需求设计", 5),
        TocItem(2, "2.1 系统实体关系图", 5),
        TocItem(2, "2.2 数据定义", 6),
        TocItem(2, "2.3 面向对象模型", 9),
        TocItem(2, "2.4 类图", 10),
        TocItem(1, "3 详细设计", 11),
        TocItem(2, "3.1 患者档案模块设计", 11),
        TocItem(2, "3.2 医生与排班模块设计", 12),
        TocItem(2, "3.3 病历、检验与账单模块设计", 13),
        TocItem(1, "4 系统测试", 15),
        TocItem(2, "4.1 测试目的", 15),
        TocItem(2, "4.2 测试方法", 15),
        TocItem(2, "4.3 测试内容", 16),
        TocItem(2, "4.4 测试结果", 17),
    ]
    add_toc_page(doc, toc)

    heading(doc, "1 系统简介", 1)
    heading(doc, "1.1 系统背景", 2)
    para(
        doc,
        "医院患者病历综合管理系统面向门诊患者信息管理、医生业务处理和医疗收费管理场景，目标是解决传统人工登记效率低、病历分散、排班易冲突、收费统计不及时等问题。系统采用前后端分离架构，实现患者建档、病史维护、医生排班、病历管理、检查检验、账单结算和统计分析等核心业务，适合作为医院信息化课程设计项目。"
    )
    para(
        doc,
        "从代码实现上看，后端基于 FastAPI 构建 REST API，使用 SQLAlchemy 对 MySQL 数据库进行对象化访问；前端基于 Vue3、TypeScript 和 Element Plus 进行页面构建，结合 ECharts 展示就诊趋势和科室收入统计。系统同时设计了管理员与医生两类角色，支持权限隔离与操作日志追踪。"
    )

    heading(doc, "1.2 功能架构", 2)
    bullet_list(
        doc,
        [
            "系统管理：登录认证、用户管理、角色识别、操作日志审计。",
            "患者管理：患者基本信息维护、病史登记、历史病历录入、附件上传与下载、Excel 导出。",
            "医生管理：医生档案维护、个人工作台、排班管理与冲突校验。",
            "病历管理：门诊病历创建、复诊修改、打印数据组织、医生范围控制。",
            "检查检验：检查记录录入、报告查看、导出检查单。",
            "费用管理：自动生成账单、账单修改、账单结算、收费统计。",
            "统计分析：首页汇总指标、月度就诊量趋势、科室收入分布。"
        ],
    )
    add_figure(doc, architecture, "图 1-1 系统总体架构图")

    heading(doc, "1.3 环境配置", 2)
    add_table_title(doc, "表 1-1 系统运行环境")
    add_data_table(
        doc,
        ["类别", "配置内容"],
        [
            ["开发语言", "Python 3.9+、TypeScript 5.x"],
            ["后端框架", "FastAPI 0.116、SQLAlchemy 2.0、PyJWT、Pydantic 2.x"],
            ["前端框架", "Vue 3.5、Vite 4、Element Plus 2.x、Pinia、Vue Router"],
            ["数据库", "MySQL 8.0，字符集 utf8mb4，存储引擎 InnoDB"],
            ["图表与导出", "ECharts 6、openpyxl、xlsx"],
            ["部署方式", "本地 Python 虚拟环境或 Docker Compose 启动 MySQL/后端服务"],
        ],
        [3.2, 12.3],
    )

    heading(doc, "2 需求设计", 1)
    heading(doc, "2.1 系统实体关系图", 2)
    para(
        doc,
        "系统以患者、医生、病历、检查检验、账单和操作日志为核心对象。患者与病历、病史、附件之间存在一对多关系；医生与排班、病历之间也存在一对多关系；病历进一步关联检查检验记录和账单记录。该结构能够完整支撑门诊就诊全流程的数据闭环。"
    )
    add_figure(doc, er, "图 2-1 医院患者病历综合管理系统 ER 图")

    heading(doc, "2.2 数据定义", 2)
    para(
        doc,
        "数据库名称为 hospital_db，所有核心业务表均统一设置主键 id、逻辑删除字段 is_delete、创建时间 create_time 和更新时间 update_time。部分字段设置唯一索引或联合唯一约束，以保证手机号、身份证号、排班记录等数据的一致性。"
    )

    add_table_title(doc, "表 2-1 核心数据表一览")
    add_data_table(
        doc,
        ["表名", "说明", "关键字段"],
        [
            ["sys_user", "系统用户表", "username, password, role, phone"],
            ["patient", "患者基本信息表", "name, age, gender, id_card, phone"],
            ["patient_history", "患者基础病史表", "patient_id, allergy, past_illness"],
            ["patient_history_case", "患者历史就诊病历表", "visit_date, hospital, diagnosis"],
            ["patient_history_file", "患者历史资料附件表", "original_name, stored_name, category"],
            ["doctor", "医生信息表", "real_name, department, title, phone"],
            ["doctor_schedule", "医生排班表", "doctor_id, duty_date, duty_period, room"],
            ["medical_record", "门诊病历表", "patient_id, doctor_id, diagnosis, visit_date"],
            ["check_record", "检查检验表", "medical_id, check_item, result, check_time"],
            ["bill", "费用账单表", "medical_id, fee fields, total_money, status"],
            ["operation_log", "操作日志表", "user_id, operate_type, content, ip"],
        ],
        [3.1, 4.0, 8.4],
    )

    add_table_title(doc, "表 2-2 patient 表字段设计")
    add_data_table(
        doc,
        ["字段名", "类型", "说明", "约束"],
        [
            ["id", "bigint", "患者主键", "PK，自增"],
            ["name", "varchar(50)", "患者姓名", "非空"],
            ["age", "int", "年龄", "非空"],
            ["gender", "varchar(10)", "性别", "非空"],
            ["id_card", "varchar(18)", "身份证号", "唯一、非空"],
            ["phone", "varchar(11)", "联系电话", "唯一、非空"],
            ["address", "varchar(255)", "住址", "非空"],
            ["create_time", "datetime", "创建时间", "自动填充"],
            ["update_time", "datetime", "更新时间", "自动更新"],
            ["is_delete", "int", "逻辑删除标记", "0 正常 / 1 删除"],
        ],
        [2.5, 3.1, 5.0, 5.0],
    )

    add_table_title(doc, "表 2-3 medical_record 与 bill 表关键字段设计")
    add_data_table(
        doc,
        ["表名", "字段", "类型", "业务含义"],
        [
            ["medical_record", "patient_id", "bigint", "关联患者"],
            ["medical_record", "doctor_id", "bigint", "关联接诊医生"],
            ["medical_record", "main_complaint", "text", "主诉"],
            ["medical_record", "diagnosis", "text", "诊断结果"],
            ["medical_record", "treatment_plan", "text", "治疗方案"],
            ["medical_record", "doctor_advice", "text", "医嘱"],
            ["bill", "register_fee/check_fee/medicine_fee/treat_fee", "float", "各项费用分项"],
            ["bill", "total_money", "float", "总金额，后端计算汇总"],
            ["bill", "status", "varchar(20)", "未结算/已结算"],
            ["bill", "pay_time", "datetime", "结算时间"],
        ],
        [2.8, 4.2, 2.8, 5.8],
    )

    heading(doc, "2.3 面向对象模型", 2)
    para(
        doc,
        "系统在后端采用典型的分层式面向对象设计。Model 层负责数据库实体映射，Schema 层负责请求与响应的数据校验，Service 层负责封装业务规则，API Router 层负责接收 HTTP 请求并组织统一返回结果。各业务对象之间通过依赖注入与服务调用完成协作，使代码职责清晰、便于扩展。"
    )
    bullet_list(
        doc,
        [
            "SysUser 对象负责登录认证与角色权限区分。",
            "Patient、PatientHistory、PatientHistoryCase、PatientHistoryFile 共同描述患者档案域模型。",
            "Doctor 与 DoctorSchedule 构成医生资源与排班管理模型。",
            "MedicalRecord、CheckRecord、Bill 构成就诊、检验与收费处理模型。",
            "OperationLog 作为系统审计对象，对新增、修改、删除等关键行为进行留痕。",
        ]
    )

    heading(doc, "2.4 类图", 2)
    add_table_title(doc, "表 2-4 主要类与职责对应关系")
    add_data_table(
        doc,
        ["层次", "代表类/文件", "职责说明"],
        [
            ["Model 层", "entities.py", "定义用户、患者、医生、病历、账单等 ORM 实体"],
            ["Schema 层", "patient.py / doctor.py / medical.py 等", "定义请求参数、分页结构、字段校验规则"],
            ["Service 层", "patient_service.py / doctor_service.py / medical_service.py", "封装业务规则、权限范围、日志写入"],
            ["Router 层", "api/routes/*.py", "对外提供 RESTful 接口，并进行依赖注入"],
            ["Core 层", "config.py / deps.py / security.py", "配置管理、数据库会话、JWT 鉴权、异常处理"],
        ],
        [2.8, 6.0, 6.8],
    )

    heading(doc, "3 详细设计", 1)
    heading(doc, "3.1 患者档案模块设计", 2)
    para(
        doc,
        "患者档案模块是系统的基础模块，支持患者基本信息维护、基础病史登记、历史就诊病历录入和病史附件上传。患者信息录入时，系统对手机号和身份证号进行唯一性校验；删除患者时，服务层会检测是否已存在关联病历、账单或检验记录，从而防止误删关键业务数据。"
    )
    para(
        doc,
        "此外，patient_archive_service 提供历史病历与附件的扩展能力，附件支持 PDF、PNG、JPG、JPEG 等格式，并限制单文件大小不超过 10MB。医生角色仅能查看和操作与本人相关患者的数据，管理员可进行全量管理。"
    )
    add_figure(doc, flow, "图 3-1 患者就诊业务流程图")

    heading(doc, "3.2 医生与排班模块设计", 2)
    para(
        doc,
        "医生模块主要包括医生档案管理、医生个人工作台以及排班管理。医生信息包含姓名、科室、职称、手机号和从业年限，系统会自动判断医生手机号是否已绑定系统账号，避免误删已绑定账号的医生档案。"
    )
    para(
        doc,
        "排班模块通过 doctor_schedule 表实现，结合数据库联合唯一约束和 Service 层业务校验，确保同一医生在同一天同一时间段内不可重复排班。管理员可以进行排班增删改查，医生则只能在“我的排班”中查看自己的排班记录。"
    )
    add_table_title(doc, "表 3-1 医生排班模块关键业务规则")
    add_data_table(
        doc,
        ["规则编号", "业务规则说明"],
        [
            ["R1", "创建排班前必须校验医生档案是否存在且未被逻辑删除。"],
            ["R2", "同一 doctor_id + duty_date + duty_period 不允许重复。"],
            ["R3", "修改排班时若更换医生或时间段，仍需重新执行冲突校验。"],
            ["R4", "取消排班采用逻辑删除方式，不直接物理删除数据库记录。"],
            ["R5", "医生角色通过手机号映射医生档案，只允许查看个人排班。"],
        ],
        [2.4, 13.0],
    )

    heading(doc, "3.3 病历、检验与账单模块设计", 2)
    para(
        doc,
        "病历模块负责记录患者本次就诊的主诉、诊断、治疗方案和医嘱，是业务流程的核心。创建病历时，系统会同步自动生成一条未结算账单，并将挂号费、检查费、药费、治疗费汇总到 total_money 字段。这样可保证就诊信息和收费信息的一致性。"
    )
    para(
        doc,
        "检查检验模块与病历强关联，新增检验记录前必须确认对应病历存在；医生仅能操作本人病历下的检验数据。费用模块提供账单分页查询、结算、统计和导出功能，账单结算后会记录 pay_time，用于按日和按月进行收入统计分析。"
    )
    add_table_title(doc, "表 3-2 病历与收费模块接口设计概览")
    add_data_table(
        doc,
        ["模块", "接口示例", "功能说明"],
        [
            ["病历管理", "GET /api/medical、POST /api/medical", "分页查询病历、新建病历、自动生成账单"],
            ["病历维护", "PUT /api/medical/{id}、GET /api/medical/print/{id}", "复诊修改与打印数据组织"],
            ["检查检验", "GET /api/check、POST /api/check", "录入检查项目与结果"],
            ["账单管理", "GET /api/bill、PUT /api/bill/{id}/pay", "查询账单并执行结算"],
            ["统计分析", "GET /api/stat/summary、/visit、/department_income", "首页汇总、月度趋势与科室收入"],
        ],
        [2.8, 5.4, 7.2],
    )

    heading(doc, "4 系统测试", 1)
    heading(doc, "4.1 测试目的", 2)
    para(
        doc,
        "系统测试的目的是验证医院患者病历综合管理系统在主要业务流程下是否运行稳定，功能是否符合需求文档描述，数据库约束和权限控制是否有效，同时检查前后端交互是否正确、响应格式是否统一。"
    )

    heading(doc, "4.2 测试方法", 2)
    para(
        doc,
        "本项目采用黑盒测试与接口联调相结合的方法。前端层面通过实际页面操作验证录入、查询、删除和导出功能；后端层面通过 Swagger 文档与浏览器请求验证接口入参、返回结果和异常处理；数据库层面通过业务操作验证唯一性约束、逻辑删除及关联数据约束是否生效。"
    )

    heading(doc, "4.3 测试内容", 2)
    add_table_title(doc, "表 4-1 主要测试项")
    add_data_table(
        doc,
        ["测试项", "测试内容", "预期结果"],
        [
            ["登录认证", "管理员和医生用户登录，校验 Token 返回与权限菜单差异", "登录成功，路由按角色过滤"],
            ["患者管理", "新增重复手机号/身份证患者", "系统提示“手机号或身份证已存在”"],
            ["患者删除", "删除存在病历或账单的患者", "系统拒绝删除并给出业务提示"],
            ["排班管理", "同一医生同日同时间段重复排班", "系统拦截冲突并返回错误信息"],
            ["病历创建", "创建病历并录入费用", "病历保存成功，同时自动生成未结算账单"],
            ["检查检验", "医生尝试访问非本人病历的检验记录", "系统提示无权限"],
            ["账单结算", "对未结算账单执行支付", "账单状态变为已结算并记录 pay_time"],
            ["统计分析", "查看首页汇总和图表接口", "返回患者数、医生数、收入统计等数据"],
        ],
        [2.5, 6.2, 6.0],
    )

    heading(doc, "4.4 测试结果", 2)
    para(
        doc,
        "经综合测试，系统核心模块均能够按照设计要求完成业务处理。登录鉴权、角色权限、患者管理、医生排班、病历录入、检验登记、账单生成与结算、图表统计等功能运行正常，数据库唯一性约束与逻辑删除策略生效，关键操作均可在 operation_log 表中追踪。"
    )
    para(
        doc,
        "项目目前已具备课程设计答辩与展示的完整度，但仍可在以下方面继续优化：一是增加自动化单元测试与接口测试；二是补充文件对象存储、打印模板和更多统计图表；三是进一步完善前端交互细节和异常提示，从而提升系统的工程化水平。"
    )

    for section in doc.sections:
        add_page_number_footer(section)

    doc.save(DOCX_PATH)


if __name__ == "__main__":
    build_report()
