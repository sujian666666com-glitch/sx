# 答题卡识别最小 Demo 方案

## 总体流程图

```mermaid
flowchart TD
    A[用户上传答题卡图片] --> B[前端 Vue 3 选择图片]
    B --> C[HTTP POST /recognize]
    C --> D[后端 FastAPI 接收图片]
    D --> E[图像读取]
    E --> F[灰度化 + 高斯滤波]
    F --> G[Canny 边缘提取]
    G --> H[查找最大四边形轮廓]
    H --> I{找到四边形?}
    I -->|是| J[四点透视变换 拉正答题卡]
    I -->|否| K[返回错误: 未定位到答题卡]
    J --> L[Otsu 二值化]
    L --> M[按固定模板切分题目区域]
    M --> N[逐题统计黑色像素占比]
    N --> O{最大占比 >= 阈值?}
    O -->|是| P[输出对应选项 A/B/C/D]
    O -->|否| Q[标记为未作答 X]
    P --> R[汇总所有题目结果]
    Q --> R
    R --> S[返回 JSON 结果]
    S --> T[前端展示识别结果]

    style A fill:#e1f5fe
    style T fill:#e8f5e9
    style K fill:#ffebee
    style Q fill:#fff3e0
```

---

## 1. 目标

只实现一个**最小可运行 Demo**：

- **输入**：一张固定模板的选择题答题卡照片
- **输出**：每道题识别出的选项结果，例如 `1:A 2:C 3:B`
- **范围**：只识别涂黑选择题
- **不做**：手写姓名/学号识别、GUI、数据库、Android、训练模型

---

## 2. 最小技术栈

### 后端

| 技术 | 用途 |
|------|------|
| Python 3 | 开发语言 |
| FastAPI | Web 框架 |
| OpenCV | 图像处理 |
| NumPy | 数值计算 |
| Uvicorn | ASGI 服务器 |

### 前端

| 技术 | 用途 |
|------|------|
| Vue 3 | 前端框架 |
| Vite | 构建工具 |
| Axios | HTTP 请求 |

### 可选

- Element Plus（只用于快速搭界面，不是必须）

> 前后端分离：前端负责上传图片和展示结果，后端负责图像处理与识别。

---

## 3. 核心处理流程

采用**固定模板 + 传统图像处理 + 像素占比判定**。

```mermaid
flowchart LR
    A[读取答题卡图片] --> B[灰度化 + 去噪]
    B --> C[定位答题卡外轮廓]
    C --> D[四点透视变换拉正]
    D --> E[按固定模板切分选项区域]
    E --> F[统计黑色像素占比]
    F --> G[阈值判定输出答案]
```

1. 读取答题卡图片
2. 灰度化 + 去噪
3. 定位答题卡外轮廓
4. 四点透视变换，拉正答题卡
5. 按固定模板切出每道题的 A/B/C/D 区域
6. 统计每个选项区域的黑色像素占比
7. 取占比最大且超过阈值的选项作为答案
8. 输出识别结果

---

## 4. 最小功能模块

### 4.1 图像读取模块

| 项目 | 说明 |
|------|------|
| **输入** | 本地图片路径，如 `test.jpg` |
| **输出** | 原始图像 `image` |
| **实现** | `cv2.imread()` |

### 4.2 预处理模块

**功能**：灰度化 → 高斯滤波 → 边缘提取

```python
gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
blur = cv2.GaussianBlur(gray, (5, 5), 0)
edged = cv2.Canny(blur, 75, 200)
```

### 4.3 答题卡定位与透视校正模块

**功能**：找到答题卡最大四边形轮廓 → 拉正成俯视图

**实现思路**：

1. 查找所有轮廓
2. 按面积排序
3. 找近似四边形轮廓
4. 对四个顶点排序
5. 做透视变换

**关键函数**：

| 函数 | 用途 |
|------|------|
| `cv2.findContours` | 查找轮廓 |
| `cv2.arcLength` | 计算轮廓周长 |
| `cv2.approxPolyDP` | 近似多边形 |
| `cv2.getPerspectiveTransform` | 计算透视变换矩阵 |
| `cv2.warpPerspective` | 执行透视变换 |

### 4.4 题目区域切分模块

**功能**：对拉正后的答题卡，按固定坐标切出每道题的选项区域。

**前提**：必须使用固定版式答题卡。

#### 方式 A：写死坐标（适合最快出 Demo）

一共 20 题，每题 4 个选项 A/B/C/D，每个选项框的位置事先量好。

```python
question_regions = {
    1: [(x1, y1, w, h), (x2, y2, w, h), (x3, y3, w, h), (x4, y4, w, h)],
    2: [...],
    # ...
}
```

#### 方式 B：根据起点和间距自动生成网格（更规整，后续扩展更方便）

定义起始坐标 `(start_x, start_y)`、题目纵向间距 `row_gap`、选项横向间距 `col_gap`、选项框尺寸 `w, h`，自动计算所有区域。

### 4.5 选项识别模块

**功能**：判断 A/B/C/D 中哪个被填涂。

**最小判定方法**：对每个选项区域进行二值化，统计黑色像素数，计算占比，取占比最大的选项。

```python
roi = thresh[y:y+h, x:x+w]
black_pixels = np.sum(roi == 0)
ratio = black_pixels / (w * h)
```

**判定规则**：

| 条件 | 判定结果 |
|------|----------|
| 最大占比对应的选项 | 当前答案 |
| 最大占比 < 阈值（如 0.2） | 未作答 |
| 前两名差距很小 | 多选/异常 |

### 4.6 结果输出模块

**最小输出形式**（终端打印）：

```python
{1: 'A', 2: 'C', 3: 'D'}
```

**可选输出**：

- 保存为 `result.json`
- 保存为 `result.txt`
- 在原图上画框标注识别结果

---

## 5. 推荐目录结构

```
omr_demo/
├── backend/
│   ├── main.py
│   ├── config.py
│   ├── utils.py
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── App.vue
│   │   ├── api.js
│   │   └── main.js
│   ├── index.html
│   └── package.json
├── test_images/
└── output/
```

---

## 6. 各文件职责

### 后端

| 文件 | 职责 |
|------|------|
| `backend/main.py` | 主服务入口：提供上传接口、接收答题卡图片、调用识别流程、返回 JSON 结果 |
| `backend/config.py` | 保存固定模板参数：题目数、每题选项数、每个选项区域坐标、阈值 |
| `backend/utils.py` | 公共函数：顶点排序、透视变换、图像二值化、单题识别 |
| `backend/requirements.txt` | 后端依赖：fastapi、uvicorn、opencv-python、numpy、python-multipart |

### 前端

| 文件 | 职责 |
|------|------|
| `frontend/src/App.vue` | 页面主界面：选择图片、上传图片、展示识别结果 |
| `frontend/src/api.js` | 封装请求函数：调用后端识别接口 |
| `frontend/src/main.js` | 前端入口文件 |

---

## 7. 最小实现伪代码

```python
import cv2
import numpy as np
from config import QUESTION_REGIONS, THRESHOLD

image = cv2.imread('test_images/demo.jpg')
gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
blur = cv2.GaussianBlur(gray, (5, 5), 0)
edged = cv2.Canny(blur, 75, 200)

# 1. 找答题卡外轮廓
contours, _ = cv2.findContours(edged, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
contours = sorted(contours, key=cv2.contourArea, reverse=True)

paper = None
for c in contours:
    peri = cv2.arcLength(c, True)
    approx = cv2.approxPolyDP(c, 0.02 * peri, True)
    if len(approx) == 4:
        paper = approx
        break

# 2. 透视校正
warped = four_point_transform(gray, paper.reshape(4, 2))

# 3. 二值化
thresh = cv2.threshold(warped, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)[1]

# 4. 逐题识别
results = {}
options = ['A', 'B', 'C', 'D']

for qid, boxes in QUESTION_REGIONS.items():
    scores = []
    for (x, y, w, h) in boxes:
        roi = thresh[y:y+h, x:x+w]
        black = np.sum(roi > 0)
        ratio = black / (w * h)
        scores.append(ratio)

    max_idx = int(np.argmax(scores))
    if scores[max_idx] < THRESHOLD:
        results[qid] = 'X'
    else:
        results[qid] = options[max_idx]

print(results)
```

---

## 8. 前后端数据流

```mermaid
sequenceDiagram
    participant U as 用户
    participant F as 前端 Vue 3
    participant B as 后端 FastAPI

    U->>F: 选择答题卡图片
    F->>B: HTTP POST /recognize（上传图片）
    B->>B: OpenCV 图像处理与识别
    B-->>F: 返回 JSON 结果
    F-->>U: 展示识别出的答案
```

1. 前端选择答题卡图片
2. 前端通过 HTTP 上传到后端 `/recognize`
3. 后端使用 OpenCV 进行识别
4. 后端返回 JSON 结果
5. 前端展示识别出的答案

---

## 9. 最小可行版本的关键约束

| 约束 | 说明 |
|------|------|
| **固定模板** | 只能识别一种答题卡版式 |
| **固定题量** | 例如只支持 20 题、每题 4 选项 |
| **图像质量不能太差** | 允许轻微倾斜，但不要一开始就追求强鲁棒性 |
| **先只做单张识别** | 不要一开始做批量处理 |

---

## 10. 最小验收标准

只要满足以下 4 条，即算 Demo 成功：

1. 能读取一张答题卡图片
2. 能完成透视校正
3. 能识别每题 A/B/C/D
4. 能输出结构化结果

---

## 11. 开发顺序

```mermaid
flowchart LR
    A["第一步<br/>验证核心识别能力"] --> B["第二步<br/>加外轮廓检测和透视校正"]
    B --> C["第三步<br/>补异常处理和阈值调优"]
```

### 第一步

先不做自动定位，直接拿一张已经裁好的标准答题区域图，验证：

- 切格子
- 算像素占比
- 能不能识别 A/B/C/D

### 第二步

加上外轮廓检测和透视校正。

### 第三步

再补异常处理：空白、多涂、阈值调优。

> 这是最省时间的路线。

---

## 12. 最终建议

如果目标是**尽快做出能演示的东西**，证明"答题卡识别系统"核心链路可跑通，最合理的方案就是：

> **前端 Vue 3 + 后端 FastAPI + OpenCV + 固定模板 + 像素占比判定**

**不要先引入**：

- Agent 复杂编排
- GUI
- 手写识别
- 深度学习
- 多模板适配

这些都会显著拉长开发时间，但对"最小核心功能 Demo"没有必要。
