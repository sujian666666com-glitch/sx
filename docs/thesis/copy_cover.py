"""从范文复制封面+声明页，填入学生信息，再与论文正文合并（修复表格顺序）"""
from docx import Document
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from copy import deepcopy

ref_path = '/Users/ik/Desktop/01_开发项目/sx/docs/初稿-垃圾分类系统设计与实现(1)(1).docx'
thesis_path = '/Users/ik/Desktop/01_开发项目/sx/docs/thesis/答题卡识别系统设计与实现_扩写版.docx'
output_path = '/Users/ik/Desktop/01_开发项目/sx/docs/thesis/答题卡识别系统设计与实现_最终版.docx'

# ========== 1. 从范文复制封面+声明页 ==========
ref_doc = Document(ref_path)
cover_xml = [deepcopy(ref_doc.paragraphs[i]._element) for i in range(45)]

# 替换标题
for elem in cover_xml:
    for t in elem.findall('.//' + qn('w:t')):
        if t.text and '垃圾分类系统设计与实现' in t.text:
            t.text = t.text.replace('垃圾分类系统设计与实现', '答题卡识别系统设计与实现')

# 替换学生信息
replacements = {'许华程': '帅旭', '202210176041': '202210176067'}
for elem in cover_xml:
    for t in elem.findall('.//' + qn('w:t')):
        if t.text:
            for old, new in replacements.items():
                if old in t.text:
                    t.text = t.text.replace(old, new)

# ========== 2. 读取论文正文 ==========
thesis_doc = Document(thesis_path)

# 找到摘要位置
abstract_start = None
for i, p in enumerate(thesis_doc.paragraphs):
    if '摘  要' in p.text or '摘要' in p.text:
        abstract_start = i
        break
print(f'摘要从段落 [{abstract_start}] 开始')

# 获取论文 body 中所有子元素（段落+表格混合）的正确顺序
# python-docx 的 paragraphs 和 tables 是分别存储的，但底层 XML 是混合的
# 需要遍历 body 的子元素来保持顺序

thesis_body = thesis_doc.element.body
# 找到摘要段落对应的 XML 元素
abstract_elem = thesis_doc.paragraphs[abstract_start]._element

# 收集从摘要开始的所有 body 子元素（段落和表格混合）
found_abstract = False
thesis_content_xml = []
for child in thesis_body:
    if child is abstract_elem:
        found_abstract = True
    if found_abstract:
        # 跳过 sectPr
        if child.tag.endswith('}sectPr') or child.tag == qn('w:sectPr'):
            continue
        thesis_content_xml.append(deepcopy(child))

print(f'从摘要开始收集了 {len(thesis_content_xml)} 个元素')

# ========== 3. 构建最终文档 ==========
final_doc = Document(ref_path)
body = final_doc.element.body

# 清除所有内容（保留 sectPr）
for child in list(body):
    if child.tag.endswith('}sectPr') or child.tag == qn('w:sectPr'):
        continue
    body.remove(child)

# 添加封面+声明页
for elem in cover_xml:
    body.append(elem)

# 添加分页符
page_break = OxmlElement('w:p')
run_elem = OxmlElement('w:r')
br = OxmlElement('w:br')
br.set(qn('w:type'), 'page')
run_elem.append(br)
page_break.append(run_elem)
body.append(page_break)

# 添加论文正文（保持段落和表格的原始顺序）
for elem in thesis_content_xml:
    body.append(elem)

final_doc.save(output_path)
print(f'最终论文已保存到: {output_path}')

# 验证
verify_doc = Document(output_path)
print(f'总段落数: {len(verify_doc.paragraphs)}, 总表格数: {len(verify_doc.tables)}')
