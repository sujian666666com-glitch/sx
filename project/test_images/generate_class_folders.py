"""
使用与 generate_card.py 相同的绘图逻辑，生成两个班级目录，每班 40 人。
每人一张答题卡，答案随机（按班级+序号固定种子，便于复现）。

输出目录：test_images/class_batches/一班/、test_images/class_batches/二班/
文件名：学生01.jpg … 学生40.jpg（姓名为去掉扩展名后的文件名）
"""

import os
import random

import cv2

from generate_card import draw_card, embed_in_photo, OPTIONS

CLASSES = ("一班", "二班")
STUDENTS_PER_CLASS = 40


def answers_for_student(class_name: str, index: int) -> dict[int, str]:
    """题号 1～20，每人一份稳定随机答案。"""
    seed = hash(f"{class_name}-{index}") % (2**32)
    rng = random.Random(seed)
    return {q: rng.choice(OPTIONS) for q in range(1, 21)}


def main():
    base = os.path.join(os.path.dirname(__file__), "class_batches")
    os.makedirs(base, exist_ok=True)

    for cls in CLASSES:
        class_dir = os.path.join(base, cls)
        os.makedirs(class_dir, exist_ok=True)
        for i in range(1, STUDENTS_PER_CLASS + 1):
            ans = answers_for_student(cls, i)
            card = draw_card(ans)
            photo = embed_in_photo(card)
            filename = f"学生{i:02d}.jpg"
            out_path = os.path.join(class_dir, filename)
            cv2.imwrite(out_path, photo, [cv2.IMWRITE_JPEG_QUALITY, 92])
        print(f"已生成 {STUDENTS_PER_CLASS} 张：{class_dir}")

    print(f"\n完成。根目录：{base}")
    print("批量测试：在网页「批量扫描」中选择 class_batches 下的「一班」或「二班」文件夹。")


if __name__ == "__main__":
    main()
