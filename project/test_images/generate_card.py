"""
生成测试答题卡图片，用于验证识别流程。
输出：test_images/demo.jpg（模拟手机拍照的答题卡）

draw_card(answers) 可传入题号 1～20 的答案字典；不传则使用默认 ANSWERS。
"""

import cv2
import numpy as np
import os

# ---- 与 backend/config.py 保持一致 ----
WARPED_W = 700
WARPED_H = 900
BUBBLE_R = 14
COL1_X = [100, 155, 210, 265]
COL2_X = [440, 495, 550, 605]
START_Y = 130
ROW_GAP = 65
OPTIONS = ['A', 'B', 'C', 'D']

# 预设答案（用于填涂）
ANSWERS = {
    1: 'A', 2: 'C', 3: 'B', 4: 'D', 5: 'A',
    6: 'B', 7: 'C', 8: 'D', 9: 'A', 10: 'B',
    11: 'C', 12: 'D', 13: 'A', 14: 'B', 15: 'C',
    16: 'D', 17: 'A', 18: 'B', 19: 'C', 20: 'D',
}


def draw_card(answers=None):
    """
    绘制一张 700x900 的标准答题卡。
    answers: dict[int, str]，题号 -> 'A'|'B'|'C'|'D'；为 None 时使用 ANSWERS。
    """
    if answers is None:
        answers = ANSWERS
    card = np.ones((WARPED_H, WARPED_W, 3), dtype=np.uint8) * 255

    # 外边框（用于轮廓检测）
    cv2.rectangle(card, (2, 2), (WARPED_W - 3, WARPED_H - 3), (0, 0, 0), 3)

    # 标题
    cv2.putText(card, "Answer Sheet", (220, 55),
                cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 0, 0), 2)
    cv2.line(card, (20, 80), (WARPED_W - 20, 80), (0, 0, 0), 2)

    # 列标题
    cv2.putText(card, "1-10", (140, 110), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (100, 100, 100), 1)
    cv2.putText(card, "11-20", (480, 110), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (100, 100, 100), 1)

    # 绘制气泡
    for q in range(1, 21):
        if q <= 10:
            xs = COL1_X
            r = q - 1
            label_x = 30
        else:
            xs = COL2_X
            r = q - 11
            label_x = 380

        cy = START_Y + r * ROW_GAP

        # 题号
        cv2.putText(card, str(q), (label_x, cy + 5),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1)

        chosen = answers.get(q)
        for i, cx in enumerate(xs):
            opt = OPTIONS[i]
            cv2.putText(card, opt, (cx - 5, cy - 20),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.35, (120, 120, 120), 1)

            if chosen == opt:
                cv2.circle(card, (cx, cy), BUBBLE_R, (0, 0, 0), -1)
            else:
                cv2.circle(card, (cx, cy), BUBBLE_R, (0, 0, 0), 1)

    return card


def embed_in_photo(card):
    """将答题卡嵌入更大的背景，模拟拍照场景"""
    bg_h, bg_w = 1100, 900
    bg = np.ones((bg_h, bg_w, 3), dtype=np.uint8) * 220

    y_off = (bg_h - WARPED_H) // 2
    x_off = (bg_w - WARPED_W) // 2
    bg[y_off:y_off + WARPED_H, x_off:x_off + WARPED_W] = card

    return bg


def main():
    out_dir = os.path.join(os.path.dirname(__file__))
    os.makedirs(out_dir, exist_ok=True)

    card = draw_card()
    photo = embed_in_photo(card)

    out_path = os.path.join(out_dir, "demo.jpg")
    cv2.imwrite(out_path, photo, [cv2.IMWRITE_JPEG_QUALITY, 92])
    print(f"测试图片已保存到 {out_path}")

    card_path = os.path.join(out_dir, "card_clean.jpg")
    cv2.imwrite(card_path, card, [cv2.IMWRITE_JPEG_QUALITY, 95])
    print(f"干净答题卡已保存到 {card_path}")

    print("\n预期答案：")
    for q in sorted(ANSWERS.keys()):
        print(f"  {q}: {ANSWERS[q]}")


if __name__ == "__main__":
    main()
