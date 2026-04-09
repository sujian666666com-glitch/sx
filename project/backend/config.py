"""答题卡模板配置：固定版式参数"""

# 透视校正后的标准尺寸
WARPED_WIDTH = 700
WARPED_HEIGHT = 900

# 气泡参数
BUBBLE_RADIUS = 14
ROI_SIZE = 34

# 列 1（题 1-10）气泡中心 x 坐标：A B C D
COL1_X = [100, 155, 210, 265]
# 列 2（题 11-20）气泡中心 x 坐标：A B C D
COL2_X = [440, 495, 550, 605]

# 起始 y 坐标及行间距
START_Y = 130
ROW_GAP = 65

# 识别阈值：黑色像素占比低于此值视为未作答
THRESHOLD = 0.25

# 选项标签
OPTIONS = ['A', 'B', 'C', 'D']

# ---------- 自动生成题目区域坐标 ----------
QUESTION_REGIONS: dict[int, list[tuple[int, int, int, int]]] = {}

half = ROI_SIZE // 2
for q in range(1, 11):
    cy = START_Y + (q - 1) * ROW_GAP
    QUESTION_REGIONS[q] = [(x - half, cy - half, ROI_SIZE, ROI_SIZE) for x in COL1_X]

for q in range(11, 21):
    cy = START_Y + (q - 11) * ROW_GAP
    QUESTION_REGIONS[q] = [(x - half, cy - half, ROI_SIZE, ROI_SIZE) for x in COL2_X]
