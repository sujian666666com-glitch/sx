# 答题卡识别系统：新 Mac 使用说明

本文档用于把 `/Users/ik/Desktop/01_开发项目/sx/project` 打包发给别人后，对方在一台新的 macOS 电脑上直接跑起来。

## 适用范围

- 适用于当前项目目录：`project/`
- 适用于 macOS 新机器首次安装
- 适用于本地开发/本地演示场景

## 不包含

- 不包含服务器部署
- 不包含打包成安装包 `.app`
- 不包含远程数据库或云端依赖配置

## 项目实际组成

- 后端：Python + FastAPI，默认端口 `8000`
- 前端：Vue 3 + Vite，默认端口 `5173`
- 当前项目无额外 `.env` 配置要求
- 前端会把 `/recognize`、`/templates` 代理到本机后端 `http://localhost:8000`

## 一、发给对方的内容

建议直接发送整个 `project` 目录压缩包，不要只发其中某几个子目录。

建议压缩包内至少包含：

- `backend/`
- `frontend/`
- `test_images/`
- `start.sh`
- `README.md`
- `docs/`

## 二、新 Mac 需要准备什么

对方的 Mac 需要先具备下面两个运行时：

- Python 3.10 及以上
- Node.js 18 及以上

推荐先安装 Homebrew，再执行：

```bash
brew install python@3.11 node
```

安装完成后建议验证：

```bash
python3 --version
node -v
npm -v
```

如果机器还没装 Xcode Command Line Tools，先执行：

```bash
xcode-select --install
```

## 三、对方拿到压缩包后的操作步骤

### 1. 解压并进入项目目录

假设对方把压缩包解压到了桌面：

```bash
cd ~/Desktop/project
```

先看目录是否完整：

```bash
ls
```

正常应能看到：

- `backend`
- `frontend`
- `test_images`
- `start.sh`

### 2. 给启动脚本执行权限

第一次在 Mac 上使用，建议执行一次：

```bash
chmod +x start.sh
```

### 3. 创建 Python 虚拟环境并安装后端依赖

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
cd ..
```

说明：

- 项目启动脚本会优先使用 `backend/venv/bin/python`
- 所以后端依赖最好按上面的方式装进 `backend/venv`

### 4. 启动项目

回到项目根目录后执行：

```bash
./start.sh
```

脚本行为如下：

- 若 `frontend/node_modules` 不存在，会自动执行 `npm install`
- 会先启动后端 `8000`
- 再启动前端 `5173`
- 前端在当前终端前台运行，按 `Ctrl + C` 时会连同后端一起结束

## 四、启动成功后怎么验证

浏览器访问：

- 前端页面：`http://localhost:5173`
- 后端接口文档：`http://127.0.0.1:8000/docs`

也可以在终端里快速检查：

```bash
curl -I http://127.0.0.1:5173/
curl http://127.0.0.1:8000/templates
```

如果都能返回内容，说明前后端基本正常。

## 五、推荐给对方的最短使用流程

如果对方只想快速试用，不想关心原理，可以直接按下面执行：

```bash
cd ~/Desktop/project
chmod +x start.sh
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cd ..
./start.sh
```

然后打开浏览器访问：

```text
http://localhost:5173
```

## 六、常见问题

### 1. `./start.sh: Permission denied`

执行：

```bash
chmod +x start.sh
./start.sh
```

### 2. 提示找不到 `python3`

说明新 Mac 还没装 Python，执行：

```bash
brew install python@3.11
```

安装后重新执行：

```bash
python3 --version
```

### 3. 提示找不到 `npm`

说明还没装 Node.js，执行：

```bash
brew install node
```

### 4. 前端起来了，但识别接口报错

优先检查后端依赖是否完整安装：

```bash
cd backend
source venv/bin/activate
pip install -r requirements.txt
```

然后单独启动后端确认：

```bash
cd backend
source venv/bin/activate
python main.py
```

浏览器打开：

```text
http://127.0.0.1:8000/docs
```

### 5. 端口被占用

如果本机已有程序占用了 `5173` 或 `8000`，先查占用：

```bash
lsof -nP -iTCP:5173 -sTCP:LISTEN
lsof -nP -iTCP:8000 -sTCP:LISTEN
```

先关闭占用进程，再重新执行 `./start.sh`。

### 6. 首次安装依赖很慢

这是正常现象，因为需要安装：

- Python 包：`fastapi`、`opencv-python`、`numpy` 等
- Node 包：`vue`、`vite`、`axios` 等

首次需要联网，后续会快很多。

## 七、如果你要一并发给对方一段说明文字

可以直接把下面这段发给对方：

```text
这是一个本地运行的答题卡识别项目。你在 Mac 上先安装 Python 3 和 Node.js，然后进入 project 目录，先执行：

cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cd ..
chmod +x start.sh
./start.sh

启动后浏览器打开 http://localhost:5173 即可使用。
如果要看后端是否正常，打开 http://127.0.0.1:8000/docs
```

## 八、补充建议

- 最稳妥的交付方式是直接发送整个 `project` 压缩包
- 不建议把你本机已有的 `backend/venv` 一起发过去，最好让对方在自己的 Mac 上重新创建
- 如果对方只是演示使用，优先让他跑 `./start.sh`
- 如果后续要长期交付别人使用，建议再补一个“免命令行”的启动方案，例如单独做成安装包或桌面启动器
