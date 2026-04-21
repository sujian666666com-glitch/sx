"""模板存储：基于 JSON 文件的 CRUD 操作"""

import json
import re
from datetime import datetime, timezone
from pathlib import Path

TEMPLATES_DIR = Path(__file__).parent / "templates"


def _slugify(name: str) -> str:
    s = re.sub(r"[^\w]", "_", name)
    s = re.sub(r"_+", "_", s).strip("_")
    return s.lower() or "template"


def _ensure_dir():
    TEMPLATES_DIR.mkdir(parents=True, exist_ok=True)


def list_templates() -> list[dict]:
    """返回所有模板的摘要信息列表"""
    _ensure_dir()
    result = []
    for f in sorted(TEMPLATES_DIR.glob("*.json")):
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
            result.append({
                "name": data.get("name", ""),
                "id": f.stem,
                "questionCount": data.get("questionCount", 0),
                "options": data.get("options", []),
                "createdAt": data.get("createdAt", ""),
            })
        except (json.JSONDecodeError, KeyError):
            continue
    return result


def get_template(template_id: str) -> dict | None:
    """根据 id 加载完整模板，未找到返回 None"""
    _ensure_dir()
    path = TEMPLATES_DIR / f"{template_id}.json"
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def save_template(data: dict) -> dict:
    """校验并保存模板，自动生成 id 和 createdAt"""
    name = data.get("name", "").strip()
    if not name:
        raise ValueError("模板名称不能为空")
    if "regions" not in data or not data["regions"]:
        raise ValueError("模板区域不能为空")

    _ensure_dir()
    tid = data.get("id") or _slugify(name)
    data["id"] = tid
    if "createdAt" not in data:
        data["createdAt"] = datetime.now(timezone.utc).isoformat()

    path = TEMPLATES_DIR / f"{tid}.json"
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return data


def delete_template(template_id: str) -> bool:
    """删除模板文件，返回是否成功"""
    path = TEMPLATES_DIR / f"{template_id}.json"
    if path.exists():
        path.unlink()
        return True
    return False


def ensure_default_template() -> None:
    """首次运行时从 config.py 硬编码值生成默认模板"""
    _ensure_dir()
    default_path = TEMPLATES_DIR / "default_20q.json"
    if default_path.exists():
        return
    from config import get_default_template_dict
    template = get_default_template_dict()
    template["createdAt"] = datetime.now(timezone.utc).isoformat()
    default_path.write_text(
        json.dumps(template, ensure_ascii=False, indent=2), encoding="utf-8"
    )
