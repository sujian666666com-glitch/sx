"""公共函数：透视变换、图像处理、识别"""

import cv2
import numpy as np


def order_points(pts: np.ndarray) -> np.ndarray:
    """将四个顶点排序为 [左上, 右上, 右下, 左下]"""
    rect = np.zeros((4, 2), dtype="float32")
    s = pts.sum(axis=1)
    rect[0] = pts[np.argmin(s)]
    rect[2] = pts[np.argmax(s)]
    d = np.diff(pts, axis=1)
    rect[1] = pts[np.argmin(d)]
    rect[3] = pts[np.argmax(d)]
    return rect


def four_point_transform(image: np.ndarray, pts: np.ndarray,
                         width: int, height: int) -> np.ndarray:
    """四点透视变换，输出指定尺寸"""
    rect = order_points(pts)
    dst = np.array([
        [0, 0],
        [width - 1, 0],
        [width - 1, height - 1],
        [0, height - 1],
    ], dtype="float32")
    M = cv2.getPerspectiveTransform(rect, dst)
    warped = cv2.warpPerspective(image, M, (width, height))
    return warped


def find_paper_contour(edged: np.ndarray) -> np.ndarray | None:
    """在边缘图中寻找最大四边形轮廓，返回 4 个顶点或 None"""
    contours, _ = cv2.findContours(edged, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    contours = sorted(contours, key=cv2.contourArea, reverse=True)[:5]
    for c in contours:
        peri = cv2.arcLength(c, True)
        approx = cv2.approxPolyDP(c, 0.02 * peri, True)
        if len(approx) == 4:
            return approx.reshape(4, 2)
    return None


def preprocess(image: np.ndarray):
    """预处理：灰度 → 高斯滤波 → Canny 边缘"""
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (5, 5), 0)
    edged = cv2.Canny(blur, 75, 200)
    return gray, edged


def recognize(image: np.ndarray, template: dict | None = None) -> dict:
    """
    完整识别流程：
    1. 预处理 → 2. 定位答题卡 → 3. 透视校正 → 4. 二值化 → 5. 逐题识别
    template 为 None 时回退到 config.py 中的默认模板参数
    """
    if template is None:
        from config import (WARPED_WIDTH, WARPED_HEIGHT, QUESTION_REGIONS,
                            THRESHOLD, OPTIONS)
        w, h = WARPED_WIDTH, WARPED_HEIGHT
        regions = QUESTION_REGIONS
        threshold = THRESHOLD
        options = OPTIONS
    else:
        w = template["warpedWidth"]
        h = template["warpedHeight"]
        regions = {int(k): v for k, v in template["regions"].items()}
        threshold = template["threshold"]
        options = template["options"]

    gray, edged = preprocess(image)

    if template is not None and template.get("paperPoints"):
        paper = np.array(template["paperPoints"], dtype="float32")
    else:
        paper = find_paper_contour(edged)
        if paper is None:
            return {"results": None, "error": "未定位到答题卡轮廓"}

    warped = four_point_transform(gray, paper, w, h)

    thresh = cv2.threshold(warped, 0, 255, cv2.THRESH_BINARY_INV | cv2.THRESH_OTSU)[1]

    results: dict[str, str] = {}
    for qid, boxes in regions.items():
        scores = []
        for (x, y, bw, bh) in boxes:
            roi = thresh[y:y + bh, x:x + bw]
            white_pixels = np.sum(roi > 0)
            ratio = white_pixels / (bw * bh)
            scores.append(ratio)

        max_idx = int(np.argmax(scores))
        if scores[max_idx] < threshold:
            results[str(qid)] = "X"
        else:
            results[str(qid)] = options[max_idx]

    return {"results": results, "error": None}
