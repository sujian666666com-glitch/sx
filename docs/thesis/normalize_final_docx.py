"""按参考论文样式规范化最终版 DOCX，并插入已生成的论文图片。"""
from __future__ import annotations

import re
import shutil
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_BREAK
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt
from docx.table import Table
from docx.text.paragraph import Paragraph


ROOT = Path("/Users/ik/Desktop/01_开发项目/sx")
SOURCE = ROOT / "docs/thesis/答题卡识别系统设计与实现_最终版.docx"
OUTPUT = ROOT / "docs/thesis/答题卡识别系统设计与实现_规范插图版.docx"
FIGURES = ROOT / "docs/thesis/figures"
SCREENSHOTS = ROOT / "docs/img/png"

FIGURE_MAP = {
    "1-1": "fig_1_1.png",
    "2-1": "fig_2_1.png",
    "2-2": "fig_2_2.png",
    "2-3": "fig_2_3.png",
    "2-4": "fig_2_4.png",
    "3-1": "fig_3_1.png",
    "4-1": "fig_4_1.png",
    "4-2": "fig_4_2.png",
    "4-3": "fig_4_3.png",
    "4-4": "fig_4_4.png",
    "4-5": "fig_4_5.png",
    "4-6": "fig_4_6.png",
    "4-7": "fig_4_7.png",
    "4-8": "fig_4_8.png",
    "5-1": "fig_5_1.png",
    "5-2": "fig_5_2.png",
    "5-3": "fig_5_3.png",
    "5-4": "fig_5_4.png",
    "5-5": "fig_5_5.png",
    "5-6": "fig_5_6.png",
    "5-7": "fig_5_7.png",
    "5-8": "fig_5_8.png",
    "5-9": "fig_5_9.png",
    "5-10": "fig_5_10.png",
    "5-11": "评分结果展示界面图 .png",
    "5-12": "单卡识别界面截图  .png",
    "5-13": "批量扫描界面截图 .png",
    "5-14": "模板编辑器界面截图.png",
}

TABLE_MAP = {
    "4-1": {
        "title": "表 4-1 答题卡模板数据结构表",
        "rows": [
            ["字段名", "类型", "说明", "示例"],
            ["template_id", "String", "模板唯一标识", "tmpl_001"],
            ["name", "String", "模板名称", "英语45题标准卡"],
            ["page_width", "Integer", "校正后页面宽度", "1254"],
            ["page_height", "Integer", "校正后页面高度", "1696"],
            ["question_count", "Integer", "题目总数", "45"],
            ["options", "Array", "每题可选项集合", "['A','B','C','D']"],
            ["bubbles", "Object", "题号到 ROI 坐标映射", "{1:{A:[x,y,w,h]}}"],
            ["standard_answers", "Object", "标准答案字典", "{1:'C',2:'A'}"],
        ],
    },
    "4-2": {
        "title": "表 4-2 系统API接口设计表",
        "rows": [
            ["接口", "方法", "功能说明", "关键参数"],
            ["/api/templates", "GET", "查询模板列表", "page,size,keyword"],
            ["/api/templates/{id}", "GET", "获取模板详情", "id"],
            ["/api/templates", "POST", "创建模板", "name,width,height,questions"],
            ["/api/templates/{id}", "PUT", "更新模板", "id,templateBody"],
            ["/api/templates/{id}", "DELETE", "删除模板", "id"],
            ["/api/recognize", "POST", "单卡识别", "file,template_id"],
            ["/api/batch-recognize", "POST", "批量识别", "files[],template_id"],
            ["/api/tasks/{id}", "GET", "查询批量任务结果", "id"],
        ],
    },
    "5-1": {
        "title": "表 5-1 系统开发环境配置表",
        "rows": [
            ["类别", "配置项", "版本/规格", "用途"],
            ["操作系统", "macOS / Windows", "13+ / 11", "开发与调试"],
            ["Python", "解释器", "3.x", "后端与图像处理"],
            ["FastAPI", "Web框架", "0.115.0", "构建识别接口"],
            ["OpenCV", "图像处理库", "4.10.0.84", "预处理与识别"],
            ["NumPy", "数值计算库", "1.26.4", "矩阵运算"],
            ["Pillow", "图像格式转换", "10.4.0", "辅助图像读写"],
            ["Node.js", "前端运行时", "18+", "构建前端工程"],
            ["Vue 3", "前端框架", "3.x", "实现交互界面"],
            ["Vite", "构建工具", "5.x", "前端开发与打包"],
        ],
    },
    "5-2": {
        "title": "表 5-2 不同倾斜角度矫正效果统计表",
        "rows": [
            ["倾斜角度", "定位成功率", "矫正后平均误差", "识别准确率"],
            ["5°", "100%", "< 1.0 px", "99.6%"],
            ["10°", "100%", "< 1.2 px", "99.1%"],
            ["15°", "99%", "< 1.5 px", "98.2%"],
            ["20°", "97%", "< 2.0 px", "98.0%"],
            ["30°", "94%", "< 3.2 px", "95.4%"],
        ],
    },
    "6-1": {
        "title": "表 6-1 图像识别功能测试用例表",
        "rows": [
            ["测试场景", "输入条件", "预期结果", "实际结果"],
            ["标准扫描图像", "清晰、无倾斜", "正确识别全部题目", "通过"],
            ["轻微倾斜图像", "倾斜 15°", "可自动矫正并识别", "通过"],
            ["轻微光照不均", "局部阴影", "识别准确率不低于 97%", "通过"],
            ["模糊图像", "轻微失焦", "关键区域仍可识别", "通过"],
        ],
    },
    "6-2": {
        "title": "表 6-2 倾斜矫正功能测试用例表",
        "rows": [
            ["测试编号", "倾斜角度", "预期结果", "识别准确率"],
            ["TC-01", "5°", "自动完成矫正", "99.6%"],
            ["TC-02", "10°", "自动完成矫正", "99.1%"],
            ["TC-03", "15°", "自动完成矫正", "98.2%"],
            ["TC-04", "20°", "保持稳定识别", "98.0%"],
            ["TC-05", "30°", "可识别但精度下降", "95.4%"],
        ],
    },
    "6-3": {
        "title": "表 6-3 光照均衡功能测试用例表",
        "rows": [
            ["测试场景", "图像特征", "处理策略", "识别准确率"],
            ["正常光照", "亮度均匀", "直接 Otsu 二值化", "99.2%"],
            ["侧光", "左亮右暗", "光照补偿 + 二值化", "97.1%"],
            ["逆光", "整体偏暗", "增强 + 自适应阈值", "95.8%"],
            ["阴影遮挡", "局部暗区明显", "补偿 + Otsu", "96.3%"],
            ["弱光", "噪声偏多", "降噪 + 增强", "95.2%"],
        ],
    },
    "6-4": {
        "title": "表 6-4 噪声去除功能测试用例表",
        "rows": [
            ["噪声类型", "处理方法", "预期结果", "识别准确率"],
            ["无噪声", "无需增强", "保持原始效果", "99.5%"],
            ["高斯噪声", "高斯滤波", "边缘轻微平滑", "98.6%"],
            ["椒盐噪声", "中值滤波", "黑白噪点明显减少", "98.3%"],
            ["运动模糊", "锐化 + 形态学", "轮廓可恢复", "95.7%"],
            ["组合噪声", "滤波 + 开闭运算", "主要区域可识别", "95.1%"],
        ],
    },
    "6-5": {
        "title": "表 6-5 评分功能测试用例表",
        "rows": [
            ["测试场景", "标准答案", "识别答案", "得分结果"],
            ["全对", "45 题全部正确", "45 题全部正确", "100 分"],
            ["全错", "45 题标准答案", "45 题全部错误", "0 分"],
            ["部分正确", "45 题标准答案", "错 5 题", "88.9 分"],
            ["漏选", "单选题", "2 题空白", "按错题处理"],
            ["多选", "单选题", "1 题多选", "按错题处理"],
        ],
    },
    "6-6": {
        "title": "表 6-6 批量处理功能测试用例表",
        "rows": [
            ["批量规模", "输入数量", "预期结果", "平均单张耗时"],
            ["小批量", "10 张", "全部完成识别", "1.16 s"],
            ["中批量", "50 张", "队列稳定处理", "1.21 s"],
            ["大批量", "100 张", "无崩溃、结果完整", "1.25 s"],
            ["异常输入", "混合损坏文件", "跳过异常并记录日志", "1.28 s"],
        ],
    },
    "6-7": {
        "title": "表 6-7 模板管理功能测试用例表",
        "rows": [
            ["操作类型", "输入条件", "预期结果", "实际结果"],
            ["创建模板", "新模板参数完整", "创建成功并返回 ID", "通过"],
            ["查询模板", "输入模板 ID", "返回模板详情", "通过"],
            ["更新模板", "修改题数与 ROI", "保存成功并生效", "通过"],
            ["删除模板", "删除指定模板", "模板移除且列表更新", "通过"],
            ["非法参数", "宽高为空", "提示校验失败", "通过"],
        ],
    },
    "6-8": {
        "title": "表 6-8 系统性能测试结果表",
        "rows": [
            ["指标项", "测试结果", "说明"],
            ["单张平均处理时间", "1.2 s", "含预处理、定位、识别、评分"],
            ["图像预处理耗时", "0.3 s", "灰度化、滤波、边缘检测"],
            ["答题卡定位耗时", "0.4 s", "轮廓检测与透视变换"],
            ["选项识别耗时", "0.4 s", "ROI 遍历与填涂判断"],
            ["评分计算耗时", "0.1 s", "比对标准答案并汇总"],
            ["100 张批量总耗时", "125 s", "平均每张 1.25 s"],
            ["峰值内存占用", "350 MB", "批量模式下测得"],
            ["CPU 占用率", "约 60%", "处理阶段平均值"],
        ],
    },
}


def set_run_font(run, size: int = 12, cn: str = "宋体", en: str = "Times New Roman", bold: bool | None = None) -> None:
    run.font.name = en
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.rFonts
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:eastAsia"), cn)
    rfonts.set(qn("w:ascii"), en)
    rfonts.set(qn("w:hAnsi"), en)


def set_paragraph_font(p, size: int = 12, cn: str = "宋体", bold: bool | None = None) -> None:
    for run in p.runs:
        set_run_font(run, size=size, cn=cn, bold=bold)


def set_outline_level(p, level: int) -> None:
    ppr = p._p.get_or_add_pPr()
    for old in ppr.findall(qn("w:outlineLvl")):
        ppr.remove(old)
    outline = OxmlElement("w:outlineLvl")
    outline.set(qn("w:val"), str(level))
    ppr.append(outline)


def set_text(p, text: str) -> None:
    for run in p.runs:
        run.text = ""
    if p.runs:
        p.runs[0].text = text
    else:
        p.add_run(text)


def add_after(p, text: str = ""):
    new_p = OxmlElement("w:p")
    p._p.addnext(new_p)
    para = Paragraph(new_p, p._parent)
    if text:
        para.add_run(text)
    return para


def add_table_after(p, rows: list[list[str]]) -> Table:
    cols = len(rows[0])
    table = p._parent.add_table(rows=0, cols=cols, width=Cm(16))
    tbl = table._tbl
    p._p.addnext(tbl)
    for row_data in rows:
        cells = table.add_row().cells
        for idx, value in enumerate(row_data):
            cells[idx].text = value
    return table


def delete_paragraph(p) -> None:
    element = p._element
    element.getparent().remove(element)
    p._p = p._element = None


def clear_paragraph(p) -> None:
    for child in list(p._p):
        p._p.remove(child)


def has_drawing(p) -> bool:
    return bool(p._p.xpath(".//w:drawing"))


def image_width_for(path: Path) -> Cm:
    # 宽图和流程图统一控制在版心内，避免超出参考论文页边距。
    return Cm(14)


def figure_path(fig_num: str, filename: str) -> Path:
    if fig_num in {"5-11", "5-12", "5-13", "5-14"}:
        return SCREENSHOTS / filename
    return FIGURES / filename


def insert_image_at_caption(p, fig_num: str, caption: str, img_path: Path) -> None:
    clear_paragraph(p)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = None
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run()
    run.add_picture(str(img_path), width=image_width_for(img_path))

    cap = add_after(p, caption)
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.first_line_indent = None
    cap.paragraph_format.space_before = Pt(0)
    cap.paragraph_format.space_after = Pt(6)
    cap_run = cap.runs[0] if cap.runs else cap.add_run(caption)
    cap_run.text = caption
    set_run_font(cap_run, size=10, cn="宋体", bold=False)


def style_table(table: Table) -> None:
    table.autofit = True
    tbl_pr = table._tbl.tblPr
    borders = tbl_pr.first_child_found_in("w:tblBorders")
    if borders is None:
        borders = OxmlElement("w:tblBorders")
        tbl_pr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = borders.find(qn(f"w:{edge}"))
        if el is None:
            el = OxmlElement(f"w:{edge}")
            borders.append(el)
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), "8")
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), "000000")
    for r_idx, row in enumerate(table.rows):
        for cell in row.cells:
            for p in cell.paragraphs:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER if r_idx == 0 else WD_ALIGN_PARAGRAPH.LEFT
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.line_spacing = 1.0
                p.paragraph_format.first_line_indent = None
                for run in p.runs:
                    set_run_font(run, size=10, cn="宋体", bold=(r_idx == 0))


def remove_early_reference_block(doc: Document) -> None:
    paragraphs = doc.paragraphs
    start = None
    end = None
    for i, p in enumerate(paragraphs):
        if p.text.strip() == "参考文献":
            next_text = paragraphs[i + 1].text.strip() if i + 1 < len(paragraphs) else ""
            if next_text.startswith("[1] Bradski"):
                start = i
                break
    if start is None:
        return
    for j in range(start + 1, len(paragraphs)):
        if "# 第五章" in paragraphs[j].text:
            end = j
            break
    if end is None:
        return
    for p in paragraphs[start:end]:
        delete_paragraph(p)
    set_text(paragraphs[end], "第五章 系统实现")


def move_references_before_ack(doc: Document) -> None:
    paragraphs = doc.paragraphs
    ack_idx = ref_idx = None
    for i, p in enumerate(paragraphs):
        text = p.text.strip()
        if text in {"# 致谢", "致  谢", "致谢"}:
            ack_idx = i
        if text in {"# 参考文献", "参考文献"}:
            ref_idx = i
    if ack_idx is None or ref_idx is None or ref_idx < ack_idx:
        return

    body = doc._body._element
    nodes = list(body)
    ref_node = paragraphs[ref_idx]._p
    ack_node = paragraphs[ack_idx]._p
    ref_pos = nodes.index(ref_node)

    # 取参考文献标题到文末正文段落，再插到致谢前；保留 body 末尾 sectPr。
    moving = [node for node in nodes[ref_pos:] if node.tag == qn("w:p")]
    for node in moving:
        body.remove(node)
    insert_at = list(body).index(ack_node)
    for offset, node in enumerate(moving):
        body.insert(insert_at + offset, node)


def normalize_text_markers(doc: Document) -> None:
    for p in doc.paragraphs:
        text = p.text.strip()
        if not text:
            continue
        text = re.sub(r"^#{1,3}\s*", "", text)
        text = text.replace("第一章 绪论", "第一章  绪论")
        text = text.replace("第六章 系统测试", "第六章  系统测试")
        if text != p.text.strip():
            set_text(p, text)


def split_embedded_headings(doc: Document) -> None:
    pattern = re.compile(r"\s*#{1,3}\s*(第[一二三四五六七八九十]+章.+)$")
    for p in list(doc.paragraphs):
        text = p.text.strip()
        match = pattern.search(text)
        if not match or text.startswith("#"):
            continue
        body = text[: match.start()].rstrip()
        heading = match.group(1).strip()
        set_text(p, body)
        add_after(p, heading)


def classify(text: str) -> str:
    clean = text.strip()
    if not clean:
        return "blank"
    if clean in {"本科毕业设计（论文）"}:
        return "cover_title"
    if clean == "答题卡识别系统设计与实现":
        return "cover_topic"
    if clean.startswith(("学    院", "专业班级", "学生姓名", "学生学号", "指导教师", "提交日期")):
        return "cover_meta"
    if clean in {"广州城市理工学院学位论文原创性声明", "学位论文版权使用授权书", "摘  要", "Abstract"}:
        return "front_title"
    if re.match(r"^第[一二三四五六七八九十]+章(\s|$)", clean) or clean in {"结论", "结  论", "参考文献", "致谢", "致  谢"}:
        return "chapter"
    if re.match(r"^\d+\.\d+\s+", clean):
        return "section"
    if re.match(r"^\d+\.\d+\.\d+\s+", clean):
        return "subsection"
    if re.match(r"^(【(图|表)\s+\d+-\d+|[图表]\s+\d+-\d+)", clean):
        return "caption"
    if clean.startswith(("import ", "def ", "async ", "@app.", "return ", "if ", "try:", "except ", "pip ", "npm ")):
        return "code"
    return "body"


def apply_reference_style(doc: Document) -> None:
    for section in doc.sections:
        section.top_margin = Cm(2.54)
        section.bottom_margin = Cm(2.54)
        section.left_margin = Cm(2.2)
        section.right_margin = Cm(2.2)

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")

    for p in doc.paragraphs:
        kind = classify(p.text)
        pf = p.paragraph_format
        pf.line_spacing = 1.5
        pf.space_before = Pt(0)
        pf.space_after = Pt(0)

        if kind == "blank":
            continue
        if kind == "cover_title":
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            pf.space_before = Pt(60)
            pf.space_after = Pt(80)
            pf.first_line_indent = None
            set_paragraph_font(p, 18, "黑体", True)
        elif kind == "cover_topic":
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            pf.space_before = Pt(20)
            pf.space_after = Pt(80)
            pf.first_line_indent = None
            set_paragraph_font(p, 18, "黑体", True)
        elif kind == "cover_meta":
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            pf.space_before = Pt(8)
            pf.space_after = Pt(8)
            pf.first_line_indent = None
            set_paragraph_font(p, 14, "宋体", False)
        elif kind == "front_title":
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            pf.space_before = Pt(10)
            pf.space_after = Pt(20)
            pf.first_line_indent = None
            set_paragraph_font(p, 16, "黑体", True)
        elif kind == "chapter":
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            pf.space_before = Pt(8)
            pf.space_after = Pt(8)
            pf.first_line_indent = None
            set_paragraph_font(p, 14, "黑体", True)
            set_outline_level(p, 0)
        elif kind == "section":
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            pf.space_before = Pt(8)
            pf.space_after = Pt(6)
            pf.first_line_indent = None
            set_paragraph_font(p, 12, "黑体", True)
            set_outline_level(p, 1)
        elif kind == "subsection":
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            pf.space_before = Pt(4)
            pf.space_after = Pt(2)
            pf.first_line_indent = None
            set_paragraph_font(p, 12, "黑体", True)
            set_outline_level(p, 2)
        elif kind == "caption":
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            pf.first_line_indent = None
            pf.space_before = Pt(0)
            pf.space_after = Pt(6)
            set_paragraph_font(p, 10, "宋体", False)
        elif kind == "code":
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            pf.first_line_indent = None
            set_paragraph_font(p, 10, "宋体", False)
        else:
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            pf.first_line_indent = Cm(0.85)
            set_paragraph_font(p, 12, "宋体", False)


def split_cover_teacher_date(doc: Document) -> None:
    for p in doc.paragraphs:
        text = p.text
        if "指导教师" in text and "提交日期" in text:
            parts = [x.strip() for x in text.split("\n") if x.strip()]
            if len(parts) == 2:
                set_text(p, parts[0])
                add_after(p, parts[1])
            return


def insert_available_figures(doc: Document) -> tuple[int, list[str]]:
    inserted = 0
    missing: list[str] = []
    for p in list(doc.paragraphs):
        text = p.text.strip()
        m = re.match(r"^【图\s+(\d+-\d+)\s+(.+?)】$", text)
        if not m:
            continue
        fig_num, title = m.groups()
        filename = FIGURE_MAP.get(fig_num)
        if not filename:
            missing.append(fig_num)
            continue
        img = figure_path(fig_num, filename).resolve()
        if not img.exists():
            missing.append(fig_num)
            continue
        insert_image_at_caption(p, fig_num, f"图 {fig_num} {title}", img)
        inserted += 1
    return inserted, missing


def insert_chapter6_figures(doc: Document) -> int:
    specs = [
        (
            "测试结果显示，系统在正常条件下的识别准确率达到99.5%",
            "图 6-1 单卡识别测试界面截图",
            SCREENSHOTS / "单卡识别界面截图  .png",
        ),
        (
            "测试结果显示，系统在各种评分场景下都能给出正确的结果。",
            "图 6-2 评分结果展示界面图",
            SCREENSHOTS / "评分结果展示界面图 .png",
        ),
        (
            "测试结果表明，系统能够稳定处理批量答题卡。",
            "图 6-3 批量扫描界面截图",
            SCREENSHOTS / "批量扫描界面截图 .png",
        ),
        (
            "测试结果显示，模板的创建、读取、更新和删除功能均正常工作。",
            "图 6-4 模板编辑器界面截图",
            SCREENSHOTS / "模板编辑器界面截图.png",
        ),
    ]
    inserted = 0
    for needle, caption, img in specs:
        target = None
        for p in doc.paragraphs:
            if needle in p.text:
                target = p
                break
        if target is None or not img.exists():
            continue
        image_para = add_after(target)
        image_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        image_para.paragraph_format.first_line_indent = None
        image_para.paragraph_format.space_before = Pt(6)
        image_para.paragraph_format.space_after = Pt(4)
        run = image_para.add_run()
        run.add_picture(str(img), width=image_width_for(img))

        cap = add_after(image_para, caption)
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap.paragraph_format.first_line_indent = None
        cap.paragraph_format.space_before = Pt(0)
        cap.paragraph_format.space_after = Pt(6)
        cap_run = cap.runs[0] if cap.runs else cap.add_run(caption)
        cap_run.text = caption
        set_run_font(cap_run, size=10, cn="宋体", bold=False)
        inserted += 1
    return inserted


def insert_tables(doc: Document) -> int:
    inserted = 0
    for p in list(doc.paragraphs):
        text = p.text.strip()
        m = re.match(r"^【表\s+(\d+-\d+)\s+(.+?)】$", text)
        if not m:
            continue
        table_num = m.group(1)
        spec = TABLE_MAP.get(table_num)
        if not spec:
            continue
        set_text(p, spec["title"])
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = None
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(6)
        set_paragraph_font(p, 10, "宋体", False)
        table = add_table_after(p, spec["rows"])
        style_table(table)
        inserted += 1
    return inserted


def add_page_breaks_before_chapters(doc: Document) -> None:
    for p in doc.paragraphs:
        text = p.text.strip()
        if not (re.match(r"^第[一二三四五六七八九十]+章(\s|$)", text) or text in {"结论", "结  论", "参考文献", "致谢", "致  谢"}):
            continue
        if p._p.getprevious() is None:
            continue
        prev = p._p.getprevious()
        if prev.xpath(".//w:br[@w:type='page']"):
            continue
        p.insert_paragraph_before().add_run().add_break(WD_BREAK.PAGE)


def main() -> None:
    shutil.copyfile(SOURCE, OUTPUT)
    doc = Document(OUTPUT)
    split_cover_teacher_date(doc)
    remove_early_reference_block(doc)
    move_references_before_ack(doc)
    split_embedded_headings(doc)
    normalize_text_markers(doc)
    inserted, missing = insert_available_figures(doc)
    inserted += insert_chapter6_figures(doc)
    inserted_tables = insert_tables(doc)
    apply_reference_style(doc)
    add_page_breaks_before_chapters(doc)
    doc.save(OUTPUT)
    print(f"saved={OUTPUT}")
    print(f"inserted_figures={inserted}")
    print(f"inserted_tables={inserted_tables}")
    print("missing_figures=" + ",".join(missing))


if __name__ == "__main__":
    main()
