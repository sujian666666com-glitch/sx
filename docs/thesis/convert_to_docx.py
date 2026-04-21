"""将论文 Markdown 转换为格式化的 Word 文档"""
import re
from docx import Document
from docx.shared import Pt, Cm, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml.ns import qn

# 页面设置: 左边2.2cm，右边2.2cm，上下2.54cm
doc = Document()
for section in doc.sections:
    section.top_margin = Cm(2.54)
    section.bottom_margin = Cm(2.54)
    section.left_margin = Cm(2.2)
    section.right_margin = Cm(2.2)

def set_font(run, name_cn='宋体', name_en='Times New Roman', size=12, bold=False):
    run.font.size = Pt(size)
    run.bold = bold
    run.font.name = name_en
    r = run._element
    r.rPr.rFonts.set(qn('w:eastAsia'), name_cn)

def add_paragraph_with_font(text, name_cn='宋体', name_en='Times New Roman', size=12, bold=False, alignment=WD_ALIGN_PARAGRAPH.JUSTIFY, space_before=0, space_after=0, line_spacing=1.5, first_line_indent=None):
    p = doc.add_paragraph()
    p.alignment = alignment
    pf = p.paragraph_format
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.line_spacing = line_spacing
    if first_line_indent:
        pf.first_line_indent = Cm(first_line_indent)
    run = p.add_run(text)
    set_font(run, name_cn, name_en, size, bold)
    return p

def add_body_text(text, first_indent=True):
    """正文段落：小四宋体，1.5倍行距，首行缩进2字符"""
    indent = 0.74 if first_indent else None  # 2字符约0.74cm
    return add_paragraph_with_font(text, size=12, line_spacing=1.5, first_line_indent=indent)

def add_chapter_title(text):
    """章标题：三号黑体，居中"""
    return add_paragraph_with_font(text, name_cn='黑体', size=16, bold=True,
                                   alignment=WD_ALIGN_PARAGRAPH.CENTER,
                                   space_before=24, space_after=12)

def add_section_title(text):
    """节标题：四号黑体"""
    return add_paragraph_with_font(text, name_cn='黑体', size=14, bold=True,
                                   space_before=12, space_after=6)

def add_subsection_title(text):
    """小节标题：小四黑体"""
    return add_paragraph_with_font(text, name_cn='黑体', size=12, bold=True,
                                   space_before=6, space_after=6)

# ========== 封面 ==========
for _ in range(3):
    doc.add_paragraph()

add_paragraph_with_font('本科毕业设计（论文）', name_cn='黑体', size=22, bold=True,
                        alignment=WD_ALIGN_PARAGRAPH.CENTER, space_after=24)

for _ in range(2):
    doc.add_paragraph()

add_paragraph_with_font('答题卡识别系统设计与实现', name_cn='黑体', size=22, bold=True,
                        alignment=WD_ALIGN_PARAGRAPH.CENTER, space_after=36)

for _ in range(3):
    doc.add_paragraph()

cover_items = [
    ('学    院', '电子信息工程学院/通信工程学院'),
    ('专业班级', '2022人工智能1班'),
    ('学生姓名', '帅旭'),
    ('学生学号', '202210176067'),
    ('指导教师', '何思远讲师'),
    ('提交日期', '2026年4月25日'),
]
for label, value in cover_items:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run1 = p.add_run(f'{label}    ')
    set_font(run1, size=14)
    run2 = p.add_run(value)
    set_font(run2, size=14)

doc.add_page_break()

# ========== 原创性声明 ==========
add_paragraph_with_font('原创性声明', name_cn='黑体', size=16, bold=True,
                        alignment=WD_ALIGN_PARAGRAPH.CENTER, space_after=12)
add_body_text('本人郑重声明：所呈交的毕业设计（论文），是本人在导师的指导下，独立进行研究工作所取得的成果。除文中已经注明引用的内容外，本论文不包含任何其他个人或集体已经发表或撰写过的作品成果。对本文的研究做出重要贡献的个人和集体，均已在文中以明确方式标明。本人完全意识到本声明的法律结果由本人承担。')
for _ in range(2):
    doc.add_paragraph()
p = doc.add_paragraph()
run = p.add_run('学生签名：              日期：    年   月   日')
set_font(run, size=12)

for _ in range(3):
    doc.add_paragraph()

# ========== 版权使用授权书 ==========
add_paragraph_with_font('版权使用授权书', name_cn='黑体', size=16, bold=True,
                        alignment=WD_ALIGN_PARAGRAPH.CENTER, space_after=12)
add_body_text('本毕业设计（论文）作者完全了解学校有关保留、使用毕业设计（论文）的规定，即：学校有权保留并向国家有关部门或机构送交论文的复印件和电子版，允许论文被查阅和借阅。本人授权学校可以将本毕业设计（论文）的全部或部分内容编入有关数据库进行检索，可以采用影印、缩印或扫描等复制手段保存和汇编毕业设计（论文）。')
for _ in range(2):
    doc.add_paragraph()
p = doc.add_paragraph()
run = p.add_run('学生签名：              指导教师签名：')
set_font(run, size=12)
p = doc.add_paragraph()
run = p.add_run('日期：    年   月   日')
set_font(run, size=12)

doc.add_page_break()

# ========== 摘要 ==========
add_paragraph_with_font('摘  要', name_cn='黑体', size=16, bold=True,
                        alignment=WD_ALIGN_PARAGRAPH.CENTER, space_after=12)

abstract_cn = """随着教育信息化的快速发展和标准化考试的普及，大规模考试的阅卷效率问题日益突出。传统的人工阅卷方式不仅效率低下，而且容易受到主观因素影响，导致评分标准不统一和错误率较高。为解决这一问题，本文设计并实现了一套基于OpenCV图像处理技术的答题卡识别系统。"""
abstract_cn += """系统采用前后端分离的架构设计，后端使用Python语言和FastAPI框架实现高性能的图像处理服务，前端使用Vue 3框架构建用户友好的交互界面。在图像处理方面，系统重点针对答题卡图片的倾斜矫正、光照均衡、噪声去除三大核心问题展开深入研究，集成了包括灰度转换、高斯模糊去噪、Canny边缘检测、轮廓提取、透视变换校正、自适应阈值二值化、形态学操作等完整的图像预处理流程。核心识别功能基于像素比例法实现选项识别，能够准确检测填涂区域并自动评分。"""
abstract_cn += """系统实现了单张答题卡识别、批量文件处理、可视化模板编辑、识别结果展示等核心功能。实验结果表明，系统在标准条件下识别准确率达到99%以上，在20°以内倾斜和光照不均条件下仍保持95%以上的准确率，能够有效提升考试阅卷效率，降低人工成本。"""

add_body_text(abstract_cn)
doc.add_paragraph()
p = doc.add_paragraph()
run = p.add_run('关键词：')
set_font(run, name_cn='黑体', size=12, bold=True)
run = p.add_run('答题卡识别；OpenCV；图像处理；倾斜矫正；光照均衡；噪声去除；FastAPI')
set_font(run, size=12)

doc.add_page_break()

# ========== Abstract ==========
add_paragraph_with_font('Abstract', name_en='Times New Roman', size=16, bold=True,
                        alignment=WD_ALIGN_PARAGRAPH.CENTER, space_after=12)

abstract_en = """With the rapid development of educational informatization and the popularization of standardized examinations, the efficiency of large-scale examination grading has become increasingly prominent. Traditional manual grading methods are not only inefficient but also prone to subjective influences, leading to inconsistent grading standards and high error rates. To address these issues, this paper designs and implements an answer sheet recognition system based on OpenCV image processing technology. """
abstract_en += """The system adopts a front-end and back-end separation architecture design. The backend uses Python and FastAPI framework for high-performance image processing, while the frontend uses Vue 3 framework for user interaction. The system focuses on three core image preprocessing problems: tilt correction, illumination equalization, and noise removal. It integrates a complete pipeline including grayscale conversion, Gaussian blur denoising, Canny edge detection, contour extraction, perspective transformation correction, adaptive threshold binarization, and morphological operations. """
abstract_en += """Experimental results show that the system achieves recognition accuracy above 99% under standard conditions, and maintains above 95% under conditions of tilt within 20 degrees and uneven illumination, effectively improving examination grading efficiency and reducing labor costs."""

add_body_text(abstract_en)
doc.add_paragraph()
p = doc.add_paragraph()
run = p.add_run('Key words: ')
set_font(run, name_en='Times New Roman', size=12, bold=True)
run = p.add_run('Answer Sheet Recognition; OpenCV; Image Processing; Tilt Correction; Illumination Equalization; Noise Removal; FastAPI')
set_font(run, name_en='Times New Roman', size=12)

doc.add_page_break()

# ========== 读取 Markdown 正文内容 ==========
md_path = '/Users/ik/Desktop/01_开发项目/sx/docs/thesis/答题卡识别系统设计与实现_扩写版.md'
with open(md_path, 'r', encoding='utf-8') as f:
    content = f.read()

# 提取从"## 第一章"开始到"致  谢"结束的内容
lines = content.split('\n')
start_idx = 0
for i, line in enumerate(lines):
    if line.startswith('## 第一章'):
        start_idx = i
        break

body_lines = lines[start_idx:]

# 解析并写入正文
i = 0
in_code_block = False
in_table = False
table_rows = []
skip_toc = False

while i < len(body_lines):
    line = body_lines[i].rstrip()

    # 跳过空行
    if not line:
        if in_code_block:
            # 代码块中的空行保留
            pass
        else:
            i += 1
            continue

    # 代码块
    if line.startswith('```'):
        if in_code_block:
            in_code_block = False
        else:
            in_code_block = True
        i += 1
        continue

    if in_code_block:
        p = doc.add_paragraph()
        run = p.add_run(line)
        set_font(run, name_cn='Consolas', name_en='Consolas', size=10)
        i += 1
        continue

    # 水平线跳过
    if line.strip() == '---':
        i += 1
        continue

    # 章标题 ## 第X章
    if line.startswith('## 第') and '章' in line:
        title = line.lstrip('#').strip()
        add_chapter_title(title)
        i += 1
        continue

    # 结论/参考文献/致谢 作为章标题
    if line == '## 结  论' or line == '## 结论':
        add_chapter_title('结  论')
        i += 1
        continue
    if line == '## 参考文献':
        add_chapter_title('参考文献')
        i += 1
        continue
    if line == '## 致  谢' or line == '## 致谢':
        add_chapter_title('致  谢')
        i += 1
        continue

    # 节标题 ### 1.1
    if line.startswith('### '):
        title = line.lstrip('#').strip()
        # 检查是否是 x.x.x 格式的小节标题
        match = re.match(r'^(\d+\.\d+\.\d+)', title)
        if match:
            add_subsection_title(title)
        else:
            add_section_title(title)
        i += 1
        continue

    # 表格处理
    if line.startswith('|'):
        if not in_table:
            in_table = True
            table_rows = []
        # 跳过分隔行
        if '---' in line:
            i += 1
            continue
        cells = [c.strip() for c in line.split('|')[1:-1]]
        table_rows.append(cells)
        # 检查下一行是否还是表格
        if i + 1 < len(body_lines) and body_lines[i + 1].strip().startswith('|'):
            i += 1
            continue
        else:
            # 表格结束，写入
            in_table = False
            if table_rows:
                num_cols = len(table_rows[0])
                table = doc.add_table(rows=len(table_rows), cols=num_cols)
                table.style = 'Table Grid'
                for ri, row in enumerate(table_rows):
                    for ci, cell_text in enumerate(row):
                        if ci < num_cols:
                            cell = table.cell(ri, ci)
                            cell.text = ''
                            p = cell.paragraphs[0]
                            run = p.add_run(cell_text)
                            set_font(run, size=10)
                            if ri == 0:
                                run.bold = True
            i += 1
            continue

    # 表格标题（加粗行如 **表 4-1 ...** ）
    if line.startswith('**表 '):
        title = line.strip('*').strip()
        add_paragraph_with_font(title, name_cn='黑体', size=12, bold=True,
                               alignment=WD_ALIGN_PARAGRAPH.CENTER,
                               space_before=6, space_after=6)
        i += 1
        continue

    # 图标题
    if line.startswith('**图 '):
        title = line.strip('*').strip()
        add_paragraph_with_font(title, name_cn='黑体', size=12,
                               alignment=WD_ALIGN_PARAGRAPH.CENTER,
                               space_before=6, space_after=6)
        i += 1
        continue

    # 目录跳过
    if line.startswith('## 目录') or line == '## 目录':
        skip_toc = True
        i += 1
        continue
    if skip_toc:
        if line.startswith('## ') and not line.startswith('## 目录'):
            skip_toc = False
            # 重新处理这一行
            continue
        i += 1
        continue

    # 编号列表项 (1) (2) 等
    if re.match(r'^（\d+）', line) or re.match(r'^\(\d+\)', line):
        text = line.strip()
        add_body_text(text)
        i += 1
        continue

    # 普通段落文本
    text = line.strip()
    # 去除 markdown 加粗标记
    text = re.sub(r'\*\*(.+?)\*\*', r'\1', text)
    text = re.sub(r'`(.+?)`', r'\1', text)

    if text:
        add_body_text(text)

    i += 1

# 保存
output_path = '/Users/ik/Desktop/01_开发项目/sx/docs/thesis/答题卡识别系统设计与实现_扩写版.docx'
doc.save(output_path)
print(f'论文已保存到: {output_path}')
