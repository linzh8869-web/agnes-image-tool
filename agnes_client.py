"""
Agnes Image API 客户端 — 提供纯函数调用接口
"""
from __future__ import annotations
import base64
import os
import io
import requests
from PIL import Image
from config import AGNES_API_KEY, AGNES_API_URL, AGNES_MODEL, SUPPORTED_SIZES, DEFAULT_SIZE


def file_to_data_uri(filepath: str) -> tuple[str, str | None]:
    """将本地图片文件转为 Data URI Base64。
    返回 (data_uri, error)，成功时 error 为 None。
    """
    abs_path = os.path.abspath(filepath)
    if not os.path.isfile(abs_path):
        return "", f"文件不存在: {abs_path}"
    try:
        with open(abs_path, "rb") as f:
            data = f.read()
        ext = os.path.splitext(abs_path)[1].lower()
        mime_map = {
            ".png": "image/png",
            ".jpg": "image/jpeg",
            ".jpeg": "image/jpeg",
            ".gif": "image/gif",
            ".webp": "image/webp",
        }
        mime = mime_map.get(ext, "image/png")
        b64 = base64.b64encode(data).decode()
        return f"data:{mime};base64,{b64}", None
    except Exception as e:
        return "", str(e)


def generate_image(
    prompt: str,
    mode: str = "txt2img",
    size: str = DEFAULT_SIZE,
    images: list[str] | None = None,
    save_dir: str | None = None,
    output_format: str = "url",
) -> dict:
    """
    调用 Agnes Image API 生成或编辑图片。

    Args:
        prompt: 图片描述或编辑指令
        mode: "txt2img" | "img2img" | "multi-image"
        size: "1024x768" | "1024x1024" | "768x1024"
        images: 图片路径或 URL 列表（img2img / multi-image 使用）
        save_dir: 保存目录。如果指定，图片会自动下载并转 JPEG 保存
        output_format: "url" | "b64_json"

    Returns:
        {
            "code": 0=成功, 1=客户端错误, 2=服务端错误,
            "data": {"path": "...", "filename": "...", "revised_prompt": "..."} | None,
            "msg": 错误信息（失败时）
        }
    """
    # 校验
    if not prompt or not prompt.strip():
        return {"code": 1, "msg": "prompt 不能为空"}
    if mode not in ("txt2img", "img2img", "multi-image"):
        return {"code": 1, "msg": f"不支持的模式: {mode}"}
    if size not in SUPPORTED_SIZES:
        return {"code": 1, "msg": f"不支持的尺寸: {size}，可选: {SUPPORTED_SIZES}"}

    # 构建请求体
    req = {
        "model": AGNES_MODEL,
        "prompt": prompt.strip(),
        "size": size,
        "extra_body": {"response_format": output_format},
    }

    # 处理图片输入
    if mode in ("img2img", "multi-image") and images:
        image_list = []
        for img in images:
            if os.path.isabs(img) or os.path.exists(img):
                data_uri, err = file_to_data_uri(img)
                if err:
                    return {"code": 1, "msg": f"读取图片失败: {err}"}
                image_list.append(data_uri)
            else:
                image_list.append(img)
        req["image"] = image_list

    # 调用 API
    headers = {
        "Authorization": f"Bearer {AGNES_API_KEY}",
        "Content-Type": "application/json",
    }

    try:
        resp = requests.post(AGNES_API_URL, headers=headers, json=req, timeout=120)
        result = resp.json()
    except requests.exceptions.Timeout:
        return {"code": 2, "msg": "请求超时，请稍后重试"}
    except Exception as e:
        return {"code": 2, "msg": f"调用 API 失败: {str(e)}"}

    if "data" not in result or not result["data"]:
        return {"code": 2, "msg": "生成失败", "detail": result.get("error", result)}

    img_data = result["data"][0]
    result_data = {k: v for k, v in img_data.items()}

    # 保存逻辑
    if save_dir:
        raw = _download_image(img_data, output_format)
        if raw:
            filepath = _save_image(raw, mode, save_dir)
            result_data["path"] = filepath

    return {"code": 0, "data": result_data, "revised_prompt": img_data.get("revised_prompt")}


def _download_image(img_data: dict, output_format: str) -> bytes | None:
    """从 API 响应中获取图片原始字节数据。"""
    # 优先用 URL 下载
    img_url = img_data.get("url")
    if img_url:
        try:
            img_resp = requests.get(img_url, timeout=30)
            raw = img_resp.content
            if raw:
                return raw
        except Exception:
            pass

    # 备选 base64
    b64 = img_data.get("b64_json")
    if b64:
        return base64.b64decode(b64)
    return None


def _save_image(raw: bytes, mode: str, save_dir: str) -> str:
    """将图片转为 JPEG 保存，返回保存路径。"""
    os.makedirs(save_dir, exist_ok=True)

    # 转为 JPEG
    img = Image.open(io.BytesIO(raw))
    if img.mode not in ("RGB", "L"):
        img = img.convert("RGB")

    # 生成文件名
    import os as _os
    import random as _random
    suffix = _os.urandom(6).hex()
    filename = f"{mode}_{suffix}.jpg"
    filepath = os.path.join(save_dir, filename)
    img.save(filepath, format="JPEG", quality=95)
    return filepath
