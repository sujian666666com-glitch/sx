"""FastAPI 后端主入口"""

import io
import cv2
import numpy as np
from fastapi import FastAPI, File, Form, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from utils import recognize
from template_store import list_templates, get_template, save_template, delete_template, ensure_default_template

app = FastAPI(title="答题卡识别系统")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    ensure_default_template()


# ---------- 模板 API ----------

@app.get("/templates")
async def api_list_templates():
    return list_templates()


@app.get("/templates/{template_id}")
async def api_get_template(template_id: str):
    t = get_template(template_id)
    if t is None:
        return JSONResponse(status_code=404, content={"error": "模板不存在"})
    return t


@app.post("/templates")
async def api_create_template(template: dict):
    try:
        saved = save_template(template)
        return saved
    except ValueError as e:
        return JSONResponse(status_code=400, content={"error": str(e)})


@app.delete("/templates/{template_id}")
async def api_delete_template(template_id: str):
    if template_id == "default_20q":
        return JSONResponse(status_code=403, content={"error": "默认模板不可删除"})
    ok = delete_template(template_id)
    if not ok:
        return JSONResponse(status_code=404, content={"error": "模板不存在"})
    return {"ok": True}


# ---------- 识别 API ----------

@app.post("/recognize")
async def recognize_card(
    file: UploadFile = File(...),
    template_id: str = Form(None),
):
    contents = await file.read()
    if not contents:
        return JSONResponse(status_code=400, content={"error": "空文件"})

    np_arr = np.frombuffer(contents, np.uint8)
    image = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
    if image is None:
        return JSONResponse(status_code=400, content={"error": "无法解码图片"})

    tmpl = None
    if template_id:
        tmpl = get_template(template_id)
        if tmpl is None:
            return JSONResponse(status_code=400, content={"error": "模板不存在"})

    result = recognize(image, tmpl)
    if result["error"]:
        return JSONResponse(status_code=422, content={"error": result["error"]})

    return {"results": result["results"]}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
