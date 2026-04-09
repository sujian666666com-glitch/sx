"""公共函数：透视变换、图像处理、识别"""

import cv2
import numpy as np
from config import (
    WARPED_WIDTH, WARPED_HEIGHT,
    QUESTION_REGIONS, THRESHOLD, OPTIONS,
)


def order_points(pts: np.ndarray) -> np.ndarray:
    """将四个顶点排序为 [左上, 右上, 右下, 左下]"""
    rect = np.zeros((4, 2), dtype="float32")
    s = pts.sum(axis=1)
    rect[0] = pts[np.argmin(s)]  # 左上
    rect[2] = pts[np.argmax(s)]  # 右下
    d = np.diff(pts, axis=1)
    rect[1] = pts[np.argmin(d)]  # 右上
    rect[3] = pts[np.argmax(d)]  # 左下
    return rect


def four_point_transform(image: np.ndarray, pts: np.ndarray) -> np.ndarray:
    """四点透视变换，输出固定尺寸 WARPED_WIDTH x WARPED_HEIGHT"""
    rect = order_points(pts)
    dst = np.array([
        [0, 0],
        [WARPED_WIDTH - 1, 0],
        [WARPED_WIDTH - 1, WARPED_HEIGHT - 1],
        [0, WARPED_HEIGHT - 1],
    ], dtype="float32")
    M = cv2.getPerspectiveTransform(rect, dst)
    warped = cv2.warpPerspective(image, M, (WARPED_WIDTH, WARPED_HEIGHT))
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


def recognize(image: np.ndarray) -> dict:
    """
    完整识别流程：
    1. 预处理 → 2. 定位答题卡 → 3. 透视校正 → 4. 二值化 → 5. 逐题识别
    返回 {"results": {...}, "error": None} 或 {"results": None, "error": "..."}
    """
    gray, edged = preprocess(image)

    paper = find_paper_contour(edged)
    if paper is None:
        return {"results": None, "error": "未定位到答题卡轮廓"}

    warped = four_point_transform(gray, paper)

    # Otsu 二值化（反转：涂黑区域为白色 255）
    thresh = cv2.threshold(warped, 0, 255, cv2.THRESH_BINARY_INV | cv2.THRESH_OTSU)[1]

    results: dict[str, str] = {}
    for qid, boxes in QUESTION_REGIONS.items():
        scores = []
        for (x, y, w, h) in boxes:
            roi = thresh[y:y + h, x:x + w]
            white_pixels = np.sum(roi > 0)
            ratio = white_pixels / (w * h)
            scores.append(ratio)

        max_idx = int(np.argmax(scores))
        if scores[max_idx] < THRESHOLD:
            results[str(qid)] = "X"
        else:
            results[str(qid)] = OPTIONS[max_idx]

    return {"results": results, "error": None}
