"""将 Mermaid 文件通过 mermaid.ink API 转换为 PNG 图片"""
import base64
import json
import zlib
import urllib.request
import os
import sys

figures_dir = '/Users/ik/Desktop/01_开发项目/sx/docs/thesis/figures'

mmd_files = [
    'fig_1_1', 'fig_2_1', 'fig_2_3', 'fig_3_1',
    'fig_4_1', 'fig_4_2', 'fig_4_3', 'fig_4_5',
    'fig_4_7', 'fig_4_8',
]

for name in mmd_files:
    mmd_path = os.path.join(figures_dir, f'{name}.mmd')
    png_path = os.path.join(figures_dir, f'{name}.png')

    with open(mmd_path, 'r', encoding='utf-8') as f:
        code = f.read()

    # mermaid.ink 使用 base64 编码的 JSON payload
    payload = json.dumps({"code": code, "mermaid": {"theme": "default"}})
    encoded = base64.urlsafe_b64encode(payload.encode('utf-8')).decode('ascii')

    url = f'https://mermaid.ink/img/{encoded}'

    try:
        req = urllib.request.Request(url, headers={
            'User-Agent': 'Mozilla/5.0',
            'Accept': 'image/png',
        })
        resp = urllib.request.urlopen(req, timeout=30)
        data = resp.read()
        with open(png_path, 'wb') as f:
            f.write(data)
        print(f'✓ {name}.png ({len(data)} bytes)')
    except Exception as e:
        print(f'✗ {name}: {e}')

print('\n完成！')
