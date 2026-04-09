"""FastAPI 后端主入口"""

import io
import cv2
import numpy as np
from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from utils import recognize

app = FastAPI(title="答题卡识别系统")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post("/recognize")
async def recognize_card(file: UploadFile = File(...)):
    contents = await file.read()
    if not contents:
        return JSONResponse(status_code=400, content={"error": "空文件"})

    # 将上传字节流解码为 OpenCV 图像
    np_arr = np.frombuffer(contents, np.uint8)
    image = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
    if image is None:
        return JSONResponse(status_code=400, content={"error": "无法解码图片"})

    result = recognize(image)
    if result["error"]:
        return JSONResponse(status_code=422, content={"error": result["error"]})

    return {"results": result["results"]}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
