"""从真实答题卡样图生成论文图像处理效果图。"""
from __future__ import annotations

from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont


ROOT = Path("/Users/ik/Desktop/01_开发项目/sx")
SOURCE = ROOT / "docs/img/random_choice_filled/random_choice_filled_01.png"
OUT_DIR = ROOT / "docs/thesis/figures"


def font(size: int) -> ImageFont.FreeTypeFont:
    for path in (
        "/System/Library/Fonts/Supplemental/Arial Unicode.ttf",
        "/Library/Fonts/Arial Unicode.ttf",
        "/System/Library/Fonts/STHeiti Medium.ttc",
    ):
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()


FONT_TITLE = font(30)
FONT_SMALL = font(22)


def load_source() -> Image.Image:
    return Image.open(SOURCE).convert("RGB")


def gray_image(img: Image.Image) -> Image.Image:
    arr = np.asarray(img.convert("RGB"), dtype=np.float32)
    gray = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
    return Image.fromarray(np.clip(gray, 0, 255).astype(np.uint8), "L")


def otsu_threshold(gray: Image.Image) -> int:
    arr = np.asarray(gray, dtype=np.uint8)
    hist = np.bincount(arr.ravel(), minlength=256).astype(np.float64)
    total = arr.size
    sum_total = np.dot(np.arange(256), hist)
    sum_b = 0.0
    weight_b = 0.0
    max_var = -1.0
    threshold = 127
    for t in range(256):
        weight_b += hist[t]
        if weight_b == 0:
            continue
        weight_f = total - weight_b
        if weight_f == 0:
            break
        sum_b += t * hist[t]
        mean_b = sum_b / weight_b
        mean_f = (sum_total - sum_b) / weight_f
        between = weight_b * weight_f * (mean_b - mean_f) ** 2
        if between > max_var:
            max_var = between
            threshold = t
    return threshold


def binary(gray: Image.Image, threshold: int | None = None) -> Image.Image:
    threshold = otsu_threshold(gray) if threshold is None else threshold
    arr = np.asarray(gray, dtype=np.uint8)
    out = np.where(arr > threshold, 255, 0).astype(np.uint8)
    return Image.fromarray(out, "L")


def adaptive_binary(gray: Image.Image, radius: int = 23, c: int = 8) -> Image.Image:
    local = gray.filter(ImageFilter.BoxBlur(radius))
    arr = np.asarray(gray, dtype=np.int16)
    mean = np.asarray(local, dtype=np.int16)
    out = np.where(arr > mean - c, 255, 0).astype(np.uint8)
    return Image.fromarray(out, "L")


def add_salt_pepper(img: Image.Image, amount: float = 0.025) -> Image.Image:
    rng = np.random.default_rng(20260421)
    arr = np.asarray(img.convert("RGB")).copy()
    noise = rng.random(arr.shape[:2])
    arr[noise < amount / 2] = 0
    arr[(noise >= amount / 2) & (noise < amount)] = 255
    return Image.fromarray(arr, "RGB")


def sobel_edges(gray: Image.Image) -> Image.Image:
    arr = np.asarray(gray, dtype=np.float32)
    padded = np.pad(arr, 1, mode="edge")
    gx = (
        -padded[:-2, :-2]
        - 2 * padded[1:-1, :-2]
        - padded[2:, :-2]
        + padded[:-2, 2:]
        + 2 * padded[1:-1, 2:]
        + padded[2:, 2:]
    )
    gy = (
        -padded[:-2, :-2]
        - 2 * padded[:-2, 1:-1]
        - padded[:-2, 2:]
        + padded[2:, :-2]
        + 2 * padded[2:, 1:-1]
        + padded[2:, 2:]
    )
    mag = np.hypot(gx, gy)
    high = np.percentile(mag, 88)
    low = high * 0.42
    strong = mag >= high
    weak = mag >= low
    connected = strong.copy()
    for _ in range(2):
        near = np.zeros_like(connected)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dx == 0 and dy == 0:
                    continue
                near |= np.roll(np.roll(connected, dy, axis=0), dx, axis=1)
        connected |= weak & near
    out = np.where(connected, 0, 255).astype(np.uint8)
    return Image.fromarray(out, "L")


def mask_from_binary(bin_img: Image.Image) -> np.ndarray:
    return np.asarray(bin_img, dtype=np.uint8) == 0


def morph(mask: np.ndarray, op: str, iterations: int = 1) -> np.ndarray:
    current = mask.copy()
    for _ in range(iterations):
        padded = np.pad(current, 1, mode="constant", constant_values=False)
        views = [
            padded[dy : dy + current.shape[0], dx : dx + current.shape[1]]
            for dy in range(3)
            for dx in range(3)
        ]
        stack = np.stack(views, axis=0)
        current = stack.any(axis=0) if op == "dilate" else stack.all(axis=0)
    return current


def mask_to_image(mask: np.ndarray) -> Image.Image:
    return Image.fromarray(np.where(mask, 0, 255).astype(np.uint8), "L")


def opening(mask: np.ndarray) -> np.ndarray:
    return morph(morph(mask, "erode", 1), "dilate", 1)


def closing(mask: np.ndarray) -> np.ndarray:
    return morph(morph(mask, "dilate", 1), "erode", 1)


def compensate_lighting(img: Image.Image) -> Image.Image:
    gray = gray_image(img)
    arr = np.asarray(gray, dtype=np.float32)
    background = np.asarray(gray.filter(ImageFilter.GaussianBlur(42)), dtype=np.float32)
    norm = arr / np.maximum(background, 1) * 210
    return Image.fromarray(np.clip(norm, 0, 255).astype(np.uint8), "L")


def shadow_variant(img: Image.Image) -> Image.Image:
    arr = np.asarray(img.convert("RGB"), dtype=np.float32)
    h, w = arr.shape[:2]
    x = np.linspace(0.55, 1.15, w, dtype=np.float32)
    y = np.linspace(0.78, 1.08, h, dtype=np.float32)[:, None]
    shade = np.clip(x * y, 0.45, 1.18)
    arr *= shade[:, :, None]
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")


def crop_choice_area(img: Image.Image) -> Image.Image:
    return img.crop((78, 650, 1110, 1005))


def crop_core_page(img: Image.Image) -> Image.Image:
    return img.crop((50, 50, 1160, 1620))


def panel_image(img: Image.Image, size: tuple[int, int]) -> Image.Image:
    panel = Image.new("RGB", size, "white")
    src = img.convert("RGB")
    src.thumbnail((size[0] - 24, size[1] - 70), Image.Resampling.LANCZOS)
    x = (size[0] - src.width) // 2
    y = (size[1] - src.height) // 2
    panel.paste(src, (x, y))
    return panel


def draw_centered(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], text: str, fnt: ImageFont.FreeTypeFont) -> None:
    bbox = draw.textbbox((0, 0), text, font=fnt)
    x = box[0] + (box[2] - box[0] - (bbox[2] - bbox[0])) // 2
    y = box[1] + (box[3] - box[1] - (bbox[3] - bbox[1])) // 2
    draw.text((x, y), text, fill=(40, 40, 40), font=fnt)


def make_grid(items: list[tuple[str, Image.Image]], out: Path, cols: int = 2, title: str | None = None) -> None:
    cell = (520, 620)
    label_h = 56
    rows = (len(items) + cols - 1) // cols
    title_h = 64 if title else 0
    canvas = Image.new("RGB", (cols * cell[0], rows * cell[1] + title_h), (250, 250, 250))
    draw = ImageDraw.Draw(canvas)
    if title:
        draw.rectangle((0, 0, canvas.width, title_h), fill=(245, 245, 245))
        draw_centered(draw, (0, 0, canvas.width, title_h), title, FONT_TITLE)
    for idx, (label, img) in enumerate(items):
        r, c = divmod(idx, cols)
        x, y = c * cell[0], title_h + r * cell[1]
        draw.rectangle((x + 10, y + 10, x + cell[0] - 10, y + cell[1] - 10), fill="white", outline=(210, 210, 210), width=2)
        panel = panel_image(img, (cell[0] - 20, cell[1] - label_h - 20))
        canvas.paste(panel, (x + 10, y + 10))
        draw_centered(draw, (x + 10, y + cell[1] - label_h - 8, x + cell[0] - 10, y + cell[1] - 8), label, FONT_SMALL)
    canvas.save(out)


def contour_overlay(img: Image.Image) -> Image.Image:
    base = img.convert("RGB")
    gray = gray_image(img)
    bin_img = binary(gray)
    mask = mask_from_binary(bin_img)
    boundary = mask ^ morph(mask, "erode", 1)
    arr = np.asarray(base).copy()
    arr[boundary] = [220, 30, 30]
    return Image.fromarray(arr, "RGB")


def component_boxes(mask: np.ndarray, min_area: int = 50, max_area: int = 1200) -> list[tuple[int, int, int, int, int]]:
    h, w = mask.shape
    seen = np.zeros_like(mask, dtype=bool)
    boxes: list[tuple[int, int, int, int, int]] = []
    for y in range(h):
        xs = np.where(mask[y] & ~seen[y])[0]
        for x in xs:
            if seen[y, x] or not mask[y, x]:
                continue
            q: deque[tuple[int, int]] = deque([(x, y)])
            seen[y, x] = True
            min_x = max_x = x
            min_y = max_y = y
            area = 0
            while q:
                cx, cy = q.popleft()
                area += 1
                min_x, max_x = min(min_x, cx), max(max_x, cx)
                min_y, max_y = min(min_y, cy), max(max_y, cy)
                for nx in (cx - 1, cx, cx + 1):
                    for ny in (cy - 1, cy, cy + 1):
                        if nx < 0 or ny < 0 or nx >= w or ny >= h or seen[ny, nx] or not mask[ny, nx]:
                            continue
                        seen[ny, nx] = True
                        q.append((nx, ny))
            bw, bh = max_x - min_x + 1, max_y - min_y + 1
            if min_area <= area <= max_area and 9 <= bw <= 40 and 7 <= bh <= 34:
                boxes.append((min_x, min_y, max_x, max_y, area))
    return boxes


def option_recognition_overlay(img: Image.Image) -> Image.Image:
    crop = crop_choice_area(img)
    gray = gray_image(crop)
    arr = np.asarray(gray)
    mask = arr < 80
    boxes = component_boxes(mask)
    overlay = crop.convert("RGB")
    draw = ImageDraw.Draw(overlay)
    for i, (x1, y1, x2, y2, _) in enumerate(boxes[:45], start=1):
        pad = 5
        draw.rectangle((x1 - pad, y1 - pad, x2 + pad, y2 + pad), outline=(0, 145, 70), width=3)
        if i <= 12:
            draw.text((x1 - pad, max(0, y1 - 26)), "填涂", fill=(0, 120, 60), font=font(18))
    return overlay


def generate() -> list[Path]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    src = load_source()
    page = crop_core_page(src)
    choice = crop_choice_area(src)
    gray = gray_image(page)
    choice_gray = gray_image(choice)
    noisy = add_salt_pepper(page)
    noisy_gray = gray_image(noisy)
    shadow = shadow_variant(page)
    shadow_gray = gray_image(shadow)
    otsu = binary(gray)
    mask = mask_from_binary(otsu)

    outputs: list[Path] = []

    specs = [
        (
            "fig_2_2.png",
            "图 2-2 不同去噪方法效果对比",
            [
                ("含椒盐噪声", noisy),
                ("均值滤波", noisy.filter(ImageFilter.BoxBlur(1.6))),
                ("中值滤波", noisy.filter(ImageFilter.MedianFilter(3))),
                ("高斯滤波", noisy.filter(ImageFilter.GaussianBlur(1.4))),
            ],
            2,
        ),
        (
            "fig_2_4.png",
            "图 2-4 不同二值化方法效果对比",
            [
                ("灰度图", gray),
                ("固定阈值", binary(gray, 145)),
                ("Otsu 阈值", binary(gray)),
                ("自适应阈值", adaptive_binary(gray)),
            ],
            2,
        ),
        (
            "fig_4_4.png",
            "图 4-4 倾斜矫正效果示意",
            [
                ("校正前：模拟倾斜 8°", page.rotate(8, expand=True, fillcolor="white")),
                ("校正后：角度补偿", page.rotate(8, expand=True, fillcolor="white").rotate(-8, expand=True, fillcolor="white")),
            ],
            2,
        ),
        (
            "fig_4_6.png",
            "图 4-6 不同光照条件下处理效果对比",
            [
                ("正常光照", binary(gray)),
                ("偏暗光照", adaptive_binary(gray_image(ImageEnhance.Brightness(page).enhance(0.62)))),
                ("过曝光照", adaptive_binary(gray_image(ImageEnhance.Brightness(page).enhance(1.35)))),
                ("阴影光照", adaptive_binary(shadow_gray)),
            ],
            2,
        ),
        (
            "fig_5_1.png",
            "图 5-1 灰度化处理效果对比",
            [("原始彩色图", page), ("灰度化结果", gray)],
            2,
        ),
        (
            "fig_5_2.png",
            "图 5-2 不同高斯核去噪效果对比",
            [
                ("原图", page),
                ("高斯核 3×3", page.filter(ImageFilter.GaussianBlur(0.8))),
                ("高斯核 5×5", page.filter(ImageFilter.GaussianBlur(1.4))),
                ("高斯核 9×9", page.filter(ImageFilter.GaussianBlur(2.6))),
            ],
            2,
        ),
        (
            "fig_5_3.png",
            "图 5-3 Canny 边缘检测效果",
            [("灰度输入", gray), ("边缘检测结果", sobel_edges(gray))],
            2,
        ),
        (
            "fig_5_4.png",
            "图 5-4 形态学操作效果对比",
            [
                ("二值化结果", otsu),
                ("膨胀", mask_to_image(morph(mask, "dilate", 1))),
                ("开运算", mask_to_image(opening(mask))),
                ("闭运算", mask_to_image(closing(mask))),
            ],
            2,
        ),
        (
            "fig_5_5.png",
            "图 5-5 轮廓检测效果",
            [("二值化输入", otsu), ("轮廓叠加", contour_overlay(page))],
            2,
        ),
        (
            "fig_5_6.png",
            "图 5-6 倾斜矫正效果对比",
            [
                ("校正前", page.rotate(-10, expand=True, fillcolor="white")),
                ("校正后", page.rotate(-10, expand=True, fillcolor="white").rotate(10, expand=True, fillcolor="white")),
            ],
            2,
        ),
        (
            "fig_5_7.png",
            "图 5-7 Otsu 二值化处理效果",
            [("灰度输入", gray), (f"Otsu 二值化 T={otsu_threshold(gray)}", otsu)],
            2,
        ),
        (
            "fig_5_8.png",
            "图 5-8 不同光照条件下二值化效果对比",
            [
                ("正常光照二值化", binary(gray)),
                ("偏暗光照二值化", binary(gray_image(ImageEnhance.Brightness(page).enhance(0.62)))),
                ("阴影光照二值化", binary(shadow_gray)),
                ("自适应阈值补偿", adaptive_binary(shadow_gray)),
            ],
            2,
        ),
        (
            "fig_5_9.png",
            "图 5-9 光照补偿处理效果对比",
            [
                ("阴影输入", shadow),
                ("灰度图", shadow_gray),
                ("背景估计补偿", compensate_lighting(shadow)),
                ("补偿后二值化", binary(compensate_lighting(shadow))),
            ],
            2,
        ),
        (
            "fig_5_10.png",
            "图 5-10 选项识别过程示意",
            [
                ("选项区域裁剪", choice),
                ("灰度化", choice_gray),
                ("二值化", binary(choice_gray)),
                ("填涂区域识别", option_recognition_overlay(src)),
            ],
            2,
        ),
    ]

    for filename, title, items, cols in specs:
        out = OUT_DIR / filename
        make_grid(items, out, cols=cols, title=title)
        outputs.append(out)

    return outputs


if __name__ == "__main__":
    for path in generate():
        print(path)
