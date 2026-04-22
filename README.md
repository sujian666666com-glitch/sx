# 答题卡识别系统

基于 OpenCV 的固定版式答题卡光学标记识别（OMR）：上传答题卡照片，自动透视校正并输出第 1～20 题的选项（A/B/C/D），未作答记为 `X`。前端可录入标准答案与每题分值，在识别完成后自动计算总分与逐题判定。

## 技术栈

| 部分 | 说明 |
|------|------|
| 后端 | Python 3、FastAPI、OpenCV、NumPy |
| 前端 | Vue 3、Vite、axios、xlsx、jspdf、html2canvas |

## 功能概要

- 后端对图片做边缘检测与轮廓查找，定位四边形答题卡区域并做透视变换。
- 在标准尺寸画布上按 `backend/config.py` 中的模板坐标截取每题 A～D 气泡区域，通过二值化后黑色像素占比判断填涂。
- **阅卷**：前端填写从左到右题 1～题 20 的标准答案（仅 A–D 参与计分），设置「每题分值」后，识别结果与标准答案逐题比对，展示答对题数、总分与满分（仅针对已配置标准答案的题目）。
- **批量扫描**：选择本地文件夹，对其中的图片逐张调用识别接口；文件名去掉 `.jpg` / `.png` 等扩展名后作为**学生姓名**，按总分排名；点击姓名可查看该生的逐题详情（弹窗）。
- **结果导出**：支持将当前单张识别结果或当前批量识别结果导出为 Excel、CSV、PDF；可自定义导出成绩列表、答题详情、错题记录、统计报表，批量模式可一次性导出当前全部结果。
- 界面为**横屏优先**的宽版布局（左侧设置与上传、右侧结果/排名）。
- 开发环境下前端通过 Vite 将 `/recognize` 代理到 `http://localhost:8000`。

## 环境要求

- Python 3.10+（建议使用虚拟环境）
- Node.js 18+（用于前端构建与开发服务器）

## 一键启动（推荐）

项目根目录提供脚本：先在本机完成**首次依赖安装**（见下节），之后每次可一键拉起后端 + 前端。

| 系统 | 用法 |
|------|------|
| **Linux / macOS** | 在项目根目录执行：`chmod +x start.sh`（仅需一次），然后 `./start.sh` |
| **Windows** | 双击 `start.bat`，或在项目根目录于 CMD / PowerShell 中执行 `start.bat` |

行为说明：

- **Linux / macOS**：后端在后台运行，前端在当前终端运行；**按 Ctrl+C** 结束前端时，脚本会尝试结束后端进程。
- **Windows**：后端在**标题为 `OMR-Backend` 的新窗口**中运行；前端在当前窗口运行。停止时请先关前端窗口，再关后端窗口。
- 若 `frontend/node_modules` 不存在，脚本会自动执行 `npm install`。
- 优先使用 `backend/venv` 中的 Python；若无 venv，则使用系统的 `python3` / `python`（需已安装依赖）。

启动成功后：浏览器访问 **http://localhost:5173** ，接口文档 **http://127.0.0.1:8000/docs** 。

## 首次安装依赖

在第一次运行一键脚本前，请先创建后端虚拟环境并安装 Python 依赖（前端依赖可由脚本自动 `npm install`）：

```bash
cd backend
python -m venv venv
# Linux / macOS:
source venv/bin/activate
# Windows CMD:
#   venv\Scripts\activate.bat
pip install -r requirements.txt
```

## 快速开始（手动分步）

### 1. 后端

```bash
cd backend
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

默认监听 `http://0.0.0.0:8000`，接口文档：`http://127.0.0.1:8000/docs`。

### 2. 前端

```bash
cd frontend
npm install
npm run dev
```

开发服务器默认 `http://127.0.0.1:5173`，需与后端同时运行以便代理识别接口。

### 3. 生产构建（前端）

```bash
cd frontend
npm run build
npm run preview
```

生产部署时需将 API 指向实际后端地址（例如配置反向代理或修改 `api.js` 中的请求基址）。

## 结果导出说明

- 导出入口位于前端左侧「结果导出」面板，单张模式在识别成功后出现，批量模式在当前批次识别完成后出现。
- 支持三种格式：`Excel (.xlsx)`、`CSV (.csv)`、`PDF (.pdf)`。
- 支持四类内容：`成绩列表`、`答题详情`、`错题记录`、`统计报表`。
- `CSV` 导出带 UTF-8 BOM，用于减少 Excel 打开中文时的乱码问题。
- 详细实现说明见 [project/docs/result-export-note.md](/Users/ik/Desktop/01_开发项目/sx/project/docs/result-export-note.md)。

## API

| 方法 | 路径 | 说明 |
|------|------|------|
| `POST` | `/recognize` | `multipart/form-data`，字段名 `file`，上传答题卡图片 |

成功响应示例：`{ "results": { "1": "A", "2": "B", ..., "20": "X" } }`  
错误时返回 JSON，`error` 字段说明原因（如空文件、无法解码、未定位到答题卡轮廓等）。

计分与标准答案仅在前端完成，后端接口不变。

## 测试数据（两个班级 × 各 40 人）

在 `test_images` 下使用与 `generate_card.py` 相同的绘图逻辑生成随机答题卡：

```bash
cd test_images
# 建议使用 backend 虚拟环境中的 Python（已安装 opencv-python）
../backend/venv/bin/python generate_class_folders.py
```

生成目录：`test_images/class_batches/一班/`、`test_images/class_batches/二班/`，各含 `学生01.jpg` … `学生40.jpg`。在网页「批量扫描」中选择其中一个文件夹即可测试排名与详情。

## 目录结构

```
project/
├── start.sh          # Linux / macOS 一键启动
├── start.bat         # Windows 一键启动
├── backend/          # FastAPI 服务
│   ├── main.py       # 入口与路由
│   ├── utils.py      # 透视变换与识别逻辑
│   ├── config.py     # 版式与阈值（可随模板调整）
│   └── requirements.txt
├── frontend/         # Vue 单页应用
│   └── src/
│       ├── App.vue
│       ├── api.js
│       ├── score.js   # 标准答案解析与得分计算
│       ├── fileutil.js # 文件名与学生姓名
│       └── main.js
└── test_images/
    ├── generate_card.py           # 单张 demo 图
    ├── generate_class_folders.py    # 两班级批量测试图
    └── class_batches/             # 运行 generate_class_folders.py 后生成
```

## 自定义答题卡模板

版式参数（透视后尺寸、气泡位置、行距、填涂判定阈值等）集中在 `backend/config.py`。若实际答题卡版式不同，需同步修改该文件中的坐标与阈值，并重新拍摄/扫描测试。

## 许可与说明

识别效果受光照、拍摄角度、打印质量及是否与内置模板一致等因素影响。
