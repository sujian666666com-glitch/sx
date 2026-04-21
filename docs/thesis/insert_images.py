"""将 PNG 图片插入到论文 Word 文档中对应的占位符位置"""
import re
from docx import Document
from docx.shared import Inches, Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

doc_path = '/Users/ik/Desktop/01_开发项目/sx/docs/thesis/答题卡识别系统设计与实现_最终版.docx'
figures_dir = '/Users/ik/Desktop/01_开发项目/sx/docs/thesis/figures'
output_path = '/Users/ik/Desktop/01_开发项目/sx/docs/thesis/答题卡识别系统设计与实现_最终版.docx'

doc = Document(doc_path)

# 图片映射: 占位符关键词 → 文件名
image_map = {
    '1-1': 'fig_1_1.png',
    '2-1': 'fig_2_1.png',
    '2-2': 'fig_2_2.png',
    '2-3': 'fig_2_3.png',
    '2-4': 'fig_2_4.png',
    '3-1': 'fig_3_1.png',
    '4-1': 'fig_4_1.png',
    '4-2': 'fig_4_2.png',
    '4-3': 'fig_4_3.png',
    '4-4': 'fig_4_4.png',
    '4-5': 'fig_4_5.png',
    '4-6': 'fig_4_6.png',
    '4-7': 'fig_4_7.png',
    '4-8': 'fig_4_8.png',
    '5-1': 'fig_5_1.png',
    '5-2': 'fig_5_2.png',
    '5-3': 'fig_5_3.png',
    '5-4': 'fig_5_4.png',
    '5-5': 'fig_5_5.png',
    '5-6': 'fig_5_6.png',
    '5-7': 'fig_5_7.png',
    '5-8': 'fig_5_8.png',
    '5-9': 'fig_5_9.png',
    '5-10': 'fig_5_10.png',
}

inserted = 0
for para in doc.paragraphs:
    text = para.text.strip()
    # 匹配 【图 X-Y ...】 格式
    match = re.search(r'【图\s+(\d+-\d+)', text)
    if match:
        fig_num = match.group(1)
        if fig_num in image_map:
            img_path = f'{figures_dir}/{image_map[fig_num]}'
            # 提取图标题（去掉【】）
            caption = text.strip('【】')

            # 清空原段落
            for run in para.runs:
                run.text = ''

            # 设置段落居中
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER

            # 在段落中插入图片（宽度14cm，适合A4页面）
            if para.runs:
                para.runs[0].text = ''
            run = para.add_run()
            run.add_picture(img_path, width=Cm(14))

            inserted += 1
            print(f'✓ 插入 图 {fig_num}: {image_map[fig_num]}')

print(f'\n共插入 {inserted} 张图片')
doc.save(output_path)
print(f'已保存: {output_path}')
