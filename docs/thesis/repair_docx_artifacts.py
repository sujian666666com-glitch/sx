from __future__ import annotations

import re
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt
from docx.table import Table
from docx.text.paragraph import Paragraph


ROOT = Path("/Users/ik/Desktop/01_开发项目/sx")
DOCX_PATH = ROOT / "docs/thesis/答题卡识别系统设计与实现_规范插图版.docx"
FIGURES = ROOT / "docs/thesis/figures"
SCREENSHOTS = ROOT / "docs/img/png"


TABLE_MAP = {
    "4-1": [["字段名", "类型", "说明", "示例"], ["template_id", "String", "模板唯一标识", "tmpl_001"], ["name", "String", "模板名称", "英语45题标准卡"], ["page_width", "Integer", "校正后页面宽度", "1254"], ["page_height", "Integer", "校正后页面高度", "1696"], ["question_count", "Integer", "题目总数", "45"], ["options", "Array", "每题可选项集合", "['A','B','C','D']"], ["bubbles", "Object", "题号到 ROI 坐标映射", "{1:{A:[x,y,w,h]}}"], ["standard_answers", "Object", "标准答案字典", "{1:'C',2:'A'}"]],
    "4-2": [["接口", "方法", "功能说明", "关键参数"], ["/api/templates", "GET", "查询模板列表", "page,size,keyword"], ["/api/templates/{id}", "GET", "获取模板详情", "id"], ["/api/templates", "POST", "创建模板", "name,width,height,questions"], ["/api/templates/{id}", "PUT", "更新模板", "id,templateBody"], ["/api/templates/{id}", "DELETE", "删除模板", "id"], ["/api/recognize", "POST", "单卡识别", "file,template_id"], ["/api/batch-recognize", "POST", "批量识别", "files[],template_id"], ["/api/tasks/{id}", "GET", "查询批量任务结果", "id"]],
    "5-1": [["类别", "配置项", "版本/规格", "用途"], ["操作系统", "macOS / Windows", "13+ / 11", "开发与调试"], ["Python", "解释器", "3.x", "后端与图像处理"], ["FastAPI", "Web框架", "0.115.0", "构建识别接口"], ["OpenCV", "图像处理库", "4.10.0.84", "预处理与识别"], ["NumPy", "数值计算库", "1.26.4", "矩阵运算"], ["Pillow", "图像格式转换", "10.4.0", "辅助图像读写"], ["Node.js", "前端运行时", "18+", "构建前端工程"], ["Vue 3", "前端框架", "3.x", "实现交互界面"], ["Vite", "构建工具", "5.x", "前端开发与打包"]],
    "5-2": [["倾斜角度", "定位成功率", "矫正后平均误差", "识别准确率"], ["5°", "100%", "< 1.0 px", "99.6%"], ["10°", "100%", "< 1.2 px", "99.1%"], ["15°", "99%", "< 1.5 px", "98.2%"], ["20°", "97%", "< 2.0 px", "98.0%"], ["30°", "94%", "< 3.2 px", "95.4%"]],
    "6-1": [["测试场景", "输入条件", "预期结果", "实际结果"], ["标准扫描图像", "清晰、无倾斜", "正确识别全部题目", "通过"], ["轻微倾斜图像", "倾斜 15°", "可自动矫正并识别", "通过"], ["轻微光照不均", "局部阴影", "识别准确率不低于 97%", "通过"], ["模糊图像", "轻微失焦", "关键区域仍可识别", "通过"]],
    "6-2": [["测试编号", "倾斜角度", "预期结果", "识别准确率"], ["TC-01", "5°", "自动完成矫正", "99.6%"], ["TC-02", "10°", "自动完成矫正", "99.1%"], ["TC-03", "15°", "自动完成矫正", "98.2%"], ["TC-04", "20°", "保持稳定识别", "98.0%"], ["TC-05", "30°", "可识别但精度下降", "95.4%"]],
    "6-3": [["测试场景", "图像特征", "处理策略", "识别准确率"], ["正常光照", "亮度均匀", "直接 Otsu 二值化", "99.2%"], ["侧光", "左亮右暗", "光照补偿 + 二值化", "97.1%"], ["逆光", "整体偏暗", "增强 + 自适应阈值", "95.8%"], ["阴影遮挡", "局部暗区明显", "补偿 + Otsu", "96.3%"], ["弱光", "噪声偏多", "降噪 + 增强", "95.2%"]],
    "6-4": [["噪声类型", "处理方法", "预期结果", "识别准确率"], ["无噪声", "无需增强", "保持原始效果", "99.5%"], ["高斯噪声", "高斯滤波", "边缘轻微平滑", "98.6%"], ["椒盐噪声", "中值滤波", "黑白噪点明显减少", "98.3%"], ["运动模糊", "锐化 + 形态学", "轮廓可恢复", "95.7%"], ["组合噪声", "滤波 + 开闭运算", "主要区域可识别", "95.1%"]],
    "6-5": [["测试场景", "标准答案", "识别答案", "得分结果"], ["全对", "45 题全部正确", "45 题全部正确", "100 分"], ["全错", "45 题标准答案", "45 题全部错误", "0 分"], ["部分正确", "45 题标准答案", "错 5 题", "88.9 分"], ["漏选", "单选题", "2 题空白", "按错题处理"], ["多选", "单选题", "1 题多选", "按错题处理"]],
    "6-6": [["批量规模", "输入数量", "预期结果", "平均单张耗时"], ["小批量", "10 张", "全部完成识别", "1.16 s"], ["中批量", "50 张", "队列稳定处理", "1.21 s"], ["大批量", "100 张", "无崩溃、结果完整", "1.25 s"], ["异常输入", "混合损坏文件", "跳过异常并记录日志", "1.28 s"]],
    "6-7": [["操作类型", "输入条件", "预期结果", "实际结果"], ["创建模板", "新模板参数完整", "创建成功并返回 ID", "通过"], ["查询模板", "输入模板 ID", "返回模板详情", "通过"], ["更新模板", "修改题数与 ROI", "保存成功并生效", "通过"], ["删除模板", "删除指定模板", "模板移除且列表更新", "通过"], ["非法参数", "宽高为空", "提示校验失败", "通过"]],
    "6-8": [["指标项", "测试结果", "说明"], ["单张平均处理时间", "1.2 s", "含预处理、定位、识别、评分"], ["图像预处理耗时", "0.3 s", "灰度化、滤波、边缘检测"], ["答题卡定位耗时", "0.4 s", "轮廓检测与透视变换"], ["选项识别耗时", "0.4 s", "ROI 遍历与填涂判断"], ["评分计算耗时", "0.1 s", "比对标准答案并汇总"], ["100 张批量总耗时", "125 s", "平均每张 1.25 s"], ["峰值内存占用", "350 MB", "批量模式下测得"], ["CPU 占用率", "约 60%", "处理阶段平均值"]],
}


def set_run_font(run, size=10, cn="宋体", en="Times New Roman", bold=False):
    run.font.name = en
    run.font.size = Pt(size)
    run.bold = bold
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.rFonts
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:eastAsia"), cn)
    rfonts.set(qn("w:ascii"), en)
    rfonts.set(qn("w:hAnsi"), en)


def style_caption(p, text):
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = None
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(6)
    if p.runs:
        for r in p.runs:
            r.text = ""
        p.runs[0].text = text
        for r in p.runs:
            set_run_font(r, size=10, bold=False)
    else:
        run = p.add_run(text)
        set_run_font(run, size=10, bold=False)


def add_after(p, text=""):
    new_p = OxmlElement("w:p")
    p._p.addnext(new_p)
    para = Paragraph(new_p, p._parent)
    if text:
        para.add_run(text)
    return para


def add_image_after(p, img_path: Path, caption: str):
    img_p = add_after(p)
    img_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    img_p.paragraph_format.first_line_indent = None
    run = img_p.add_run()
    run.add_picture(str(img_path), width=Cm(14))
    cap = add_after(img_p, caption)
    style_caption(cap, caption)
    return cap


def add_table_after(p, rows):
    cols = len(rows[0])
    table = p._parent.add_table(rows=0, cols=cols, width=Cm(16))
    tbl = table._tbl
    p._p.addnext(tbl)
    tbl_pr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), "8")
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), "000000")
        borders.append(el)
    tbl_pr.append(borders)
    for row_data in rows:
        cells = table.add_row().cells
        for i, value in enumerate(row_data):
            cells[i].text = value
    for r_idx, row in enumerate(table.rows):
        for cell in row.cells:
            for p in cell.paragraphs:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER if r_idx == 0 else WD_ALIGN_PARAGRAPH.LEFT
                p.paragraph_format.first_line_indent = None
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.space_after = Pt(0)
                for run in p.runs:
                    set_run_font(run, size=10, bold=(r_idx == 0))
    return table


def find_para(doc, needle):
    for p in doc.paragraphs:
        if needle in p.text:
            return p
    return None


def next_drawing_para(doc, needle, lookahead=8):
    paras = doc.paragraphs
    for i, p in enumerate(paras):
        if needle in p.text:
            for j in range(i + 1, min(len(paras), i + 1 + lookahead)):
                if paras[j]._p.xpath(".//w:drawing"):
                    return paras[j]
    return None


def caption_exists(doc, caption):
    return any(p.text.strip() == caption for p in doc.paragraphs)


def replace_placeholder_with_image(doc, placeholder, img_path, caption):
    for p in doc.paragraphs:
        if p.text.strip() == placeholder:
            for r in p.runs:
                r.text = ""
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run()
            run.add_picture(str(img_path), width=Cm(14))
            cap = add_after(p, caption)
            style_caption(cap, caption)
            return True
    return False


def replace_placeholder_with_table(doc, placeholder, caption, rows):
    for p in doc.paragraphs:
        if p.text.strip() == placeholder:
            style_caption(p, caption)
            add_table_after(p, rows)
            return True
    return False


def main():
    doc = Document(DOCX_PATH)

    missing_caption_specs = [
        ("国外在答题卡识别技术领域的研究起步更早", "图 1-1 国内外答题卡识别技术发展历程"),
        ("OpenCV（Open Source Computer Vision Library）", "图 2-1 OpenCV主要功能模块示意图"),
        ("透视变换是一种几何变换", "图 2-3 透视变换原理示意图"),
        ("从应用价值角度来看", "图 3-1 系统用例图"),
        ("系统数据流按照以下流程进行", "图 4-1 系统总体架构图"),
        ("模板管理模块提供答题卡模板的创建", "图 4-2 系统功能模块图"),
        ("透视变换是倾斜矫正的核心步骤", "图 4-3 倾斜矫正算法流程图"),
        ("光照补偿策略针对图像中亮度偏低", "图 4-5 光照均衡处理流程图"),
        ("实验结果表明，该噪声去除算法", "图 4-7 噪声去除处理流程图"),
        ("选项识别算法的性能指标包括准确率", "图 4-8 选项识别算法流程图"),
    ]
    for needle, caption in missing_caption_specs:
        if caption_exists(doc, caption):
            continue
        draw_p = next_drawing_para(doc, needle)
        if draw_p is not None:
            cap = add_after(draw_p, caption)
            style_caption(cap, caption)

    image_placeholders = {
        "【图 5-11 评分结果展示界面图】": (SCREENSHOTS / "评分结果展示界面图 .png", "图 5-11 评分结果展示界面图"),
        "【图 5-12 单卡识别界面截图】": (SCREENSHOTS / "单卡识别界面截图  .png", "图 5-12 单卡识别界面截图"),
        "【图 5-13 批量扫描界面截图】": (SCREENSHOTS / "批量扫描界面截图 .png", "图 5-13 批量扫描界面截图"),
        "【图 5-14 模板编辑器界面截图】": (SCREENSHOTS / "模板编辑器界面截图.png", "图 5-14 模板编辑器界面截图"),
    }
    for placeholder, (img, caption) in image_placeholders.items():
        if not caption_exists(doc, caption):
            replace_placeholder_with_image(doc, placeholder, img, caption)

    chapter6_specs = [
        ("测试结果显示，系统在正常条件下的识别准确率达到99.5%", SCREENSHOTS / "单卡识别界面截图  .png", "图 6-1 单卡识别测试界面截图"),
        ("测试结果显示，系统在各种评分场景下都能给出正确的结果。", SCREENSHOTS / "评分结果展示界面图 .png", "图 6-2 评分结果展示界面图"),
        ("测试结果表明，系统能够稳定处理批量答题卡。", SCREENSHOTS / "批量扫描界面截图 .png", "图 6-3 批量扫描界面截图"),
        ("测试结果显示，模板的创建、读取、更新和删除功能均正常工作。", SCREENSHOTS / "模板编辑器界面截图.png", "图 6-4 模板编辑器界面截图"),
    ]
    for needle, img, caption in chapter6_specs:
        if caption_exists(doc, caption):
            continue
        p = find_para(doc, needle)
        if p is not None:
            add_image_after(p, img, caption)

    for num, rows in TABLE_MAP.items():
        placeholder = f"【表 {num} "
        for p in doc.paragraphs:
            text = p.text.strip()
            if text.startswith(placeholder):
                caption = text.strip("【】")
                replace_placeholder_with_table(doc, text, caption, rows)
                break

    if not any(p.text.strip() == "表 4-1 答题卡模板数据结构表" for p in doc.paragraphs):
        p = find_para(doc, "模板还支持多页面答题卡的设计")
        if p is not None:
            cap = add_after(p, "表 4-1 答题卡模板数据结构表")
            style_caption(cap, "表 4-1 答题卡模板数据结构表")
            add_table_after(cap, TABLE_MAP["4-1"])

    if not any(p.text.strip() == "表 5-1 系统开发环境配置表" for p in doc.paragraphs):
        p = find_para(doc, "具体开发环境配置如表5-1所示")
        if p is not None:
            cap = add_after(p, "表 5-1 系统开发环境配置表")
            style_caption(cap, "表 5-1 系统开发环境配置表")
            add_table_after(cap, TABLE_MAP["5-1"])

    doc.save(DOCX_PATH)
    print(DOCX_PATH)


if __name__ == "__main__":
    main()
