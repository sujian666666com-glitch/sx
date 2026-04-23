# 答题卡识别系统 - 工作流程图

## 1. 系统架构与部署流程

```mermaid
flowchart TB
    subgraph 用户浏览器
        A[访问 localhost:5173]
    end

    subgraph 前端 - Vite :5173
        B[Vue 3 单页应用]
        C[Vite Dev Server]
        D[代理 /recognize → :8000]
        B --> C --> D
    end

    subgraph 后端 - FastAPI :8000
        E[uvicorn 启动]
        F["POST /recognize 路由"]
        G[OpenCV 图像处理]
        E --> F --> G
    end

    A -->|HTTP请求| B
    D -->|转发API请求| F
    G -->|JSON结果| D
    B -->|渲染页面| A
```

## 2. 单张答题卡识别流程（核心算法）

```mermaid
flowchart TD
    A[上传答题卡图片 jpg/png] --> B[读取文件字节流]

    B --> C{解码为OpenCV图像}
    C -->|失败| ERR1[返回 400: 无法解码图片]
    C -->|成功| D[预处理]

    D --> D1[灰度化 cvtColor]
    D1 --> D2[高斯滤波 GaussianBlur 5x5]
    D2 --> D3[Canny边缘检测 阈值75-200]

    D3 --> E[查找外轮廓]
    E --> E1[按面积降序排序取前5个]
    E1 --> E2{多边形逼近找到4顶点?}
    E2 -->|否| ERR2[返回 422: 未定位到答题卡轮廓]
    E2 -->|是| F[四点排序 左上-右上-右下-左下]

    F --> G[透视变换]
    G --> G1[输出标准尺寸 700x900]

    G1 --> H[Otsu二值化 + 反转]
    H --> H1[涂黑区域 → 白色255]

    H1 --> I[逐题识别 1~20题]
    I --> J[按config.py坐标截取每题ABCD气泡ROI 34x34]
    J --> K[计算每个ROI白色像素占比]

    K --> L{最大占比 >= 25%?}
    L -->|是| M[选择占比最高的选项 A/B/C/D]
    L -->|否| N[标记为未作答 X]

    M --> O[返回识别结果]
    N --> O
    O --> RESULT["{'1':'A', '2':'B', ..., '20':'X'}"]
```

## 3. 答题卡模板坐标布局

```mermaid
flowchart LR
    subgraph 标准画布 700x900
        direction TB
        subgraph 左列 题1-10
            L1["题1  y=130"]
            L2["题2  y=195"]
            L3["题3  y=260"]
            L4["..."]
            L5["题10 y=715"]
        end
        subgraph 右列 题11-20
            R1["题11 y=130"]
            R2["题12 y=195"]
            R3["题13 y=260"]
            R4["..."]
            R5["题20 y=715"]
        end
    end

    subgraph 每题气泡位置
        direction LR
        A_opt["A"] --- B_opt["B"] --- C_opt["C"] --- D_opt["D"]
    end

    左列 题1-10 --> 每题气泡位置
    右列 题11-20 --> 每题气泡位置
```

## 4. 前端单张识别交互流程

```mermaid
sequenceDiagram
    participant U as 用户
    participant V as Vue前端
    participant API as api.js
    participant P as Vite代理
    participant B as FastAPI后端

    U->>V: 填写标准答案 + 每题分值
    V->>V: 保存到 localStorage

    U->>V: 选择答题卡图片
    V->>V: 生成本地预览 URL.createObjectURL

    U->>V: 点击"开始识别"
    V->>API: recognizeCard(file)
    API->>P: POST /recognize (FormData)
    P->>B: 转发到 localhost:8000
    B->>B: OpenCV处理图像
    B-->>P: JSON {results: {1:A, 2:B, ...}}
    P-->>API: 响应
    API-->>V: 返回识别结果

    V->>V: computeScore() 逐题比对
    V->>V: 计算答对题数、总分、满分
    V-->>U: 显示识别结果表格
    Note over V,U: 题号|识别|标准|判定|得分
```

## 5. 批量扫描与阅卷流程

```mermaid
flowchart TD
    A[用户选择班级文件夹] --> B[过滤出所有图片文件]
    B --> C[按文件名排序]

    C --> D[循环处理每张图片]
    D --> E[文件名去扩展名 = 学生姓名]
    E --> F[调用 POST /recognize]

    F --> G{识别成功?}
    G -->|成功| H[获得识别结果 1~20题]
    G -->|失败| I[记录错误信息]

    H --> J[computeScore 逐题比对]

    subgraph 逐题判定逻辑
        J --> J1{该题有标准答案?}
        J1 -->|否| J2[跳过不计分]
        J1 -->|是| J3{识别 == 标准?}
        J3 -->|是| J4["对 +每题分值"]
        J3 -->|否| J5["错 +0分"]
        J3 -->|"识别为X"| J5
    end

    J4 --> K[汇总: 总分 / 答对数 / 逐题详情]
    J5 --> K
    I --> L[标记为失败记录]
    K --> M[加入批量结果列表]
    L --> M

    M --> N{还有下一张?}
    N -->|是| D
    N -->|否| O[全部完成]

    O --> P[按总分降序排列]
    P --> Q[显示成绩排名表]
    Q --> R["名次 | 姓名 | 总分 | 答对 | 状态"]
    R --> S[点击姓名 → 弹窗查看逐题详情]
```

## 6. 数据流总览

```mermaid
flowchart LR
    subgraph 浏览器
        direction TB
        UI[Vue 3 界面]
        LS[localStorage]
        UI <-->|"持久化标准答案\n和每题分值"| LS
    end

    subgraph 前端逻辑
        direction TB
        SCORE["score.js\nparseAnswerKey()\ncomputeScore()"]
        FILE["fileutil.js\nstudentNameFromFile()\nisImageFile()"]
        API["api.js\nrecognizeCard()"]
    end

    subgraph 后端处理
        direction TB
        MAIN["main.py\nPOST /recognize"]
        UTILS["utils.py\nrecognize()"]
        CFG["config.py\n模板坐标参数"]
        MAIN --> UTILS
        UTILS --> CFG
    end

    UI -->|"上传图片"| API
    API -->|"FormData"| MAIN
    MAIN -->|"JSON results"| API
    API -->|"识别结果"| SCORE
    SCORE -->|"得分数据"| UI
    UI -->|"文件列表"| FILE
    FILE -->|"学生姓名"| UI
```
