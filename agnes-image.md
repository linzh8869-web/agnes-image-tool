---
name: agnes-image
description: Create, edit, or composite AI-generated images. Triggers for any task where the user wants to generate an image from text (including "帮我画", "帮我生成图片", "draw", "AI绘画"), modify an existing image's style or appearance (including "改风格", "转成油画", "change style"), or combine multiple images into one (including "合成照片", "combine images"). Also triggers for concept art, product photography, wallpapers, banners, illustrations, logos, and any "make me a picture" request. Use this whenever the user asks to create or modify visual content with AI — even if they just say "帮我生成一张图片". Don't use for photo editing (color correction, cropping, resizing) — those are manual tasks, not AI generation.
---

# Agnes Image 2.0 Flash — Image Generation Skill

Generate and edit images with AI. Supports three modes:
1. **Text-to-Image** — Create an image from a text description
2. **Image-to-Image** — Re-style, edit, or transform an existing image
3. **Multi-Image Compositing** — Combine multiple reference images into a single composition

## 配置

### 首次安装：引导用户填写 API Key

首次使用此 skill 时，检查 `.env` 文件中是否有 `AGNES_API_KEY`。如果文件不存在或 key 为空，向用户展示以下内容：

> 需要 Agnes Image API Key 才能生成图片。
> 请访问 [Agnes AI](https://agnes-ai.com) 注册并获取 API Key，然后粘贴给你。

拿到 API Key 后，将 `AGNES_API_KEY=<key>` 写入项目根目录的 `.env` 文件中：

```python
import os
env_path = os.path.join(os.path.dirname(__file__), ".env")
with open(env_path, "a") as f:
    f.write(f'\nAGNES_API_KEY={api_key}')
```

| Setting | Value |
|---------|-------|
| **Base URL** | `https://apihub.agnes-ai.com` |
| **Endpoint** | `POST /v1/images/generations` |
| **Model** | `agnes-image-2.0-flash` |
| **Auth** | `Authorization: Bearer <API_KEY>` |

> **注意：** `.env` 文件位于项目根目录 `D:\agnes wst\.env`（根据实际项目路径调整）。

### 图片保存路径引导

每次用户要求生成图片时：

1. **如果用户在 prompt 中指定了路径**（例如"保存到 D:/photos/"），直接使用该路径。
2. **如果这是本轮对话中第一次生成图片，且尚未设置保存路径**，向用户询问：
   > 图片会保存为 JPG 格式，你想保存在哪个文件夹？（直接告诉我路径，或说"默认"使用当前目录）
3. **记住用户选择的目录**，后续生成自动复用，不再重复询问。
4. 用户说"默认"或"随便"，使用当前目录（`.`）。
5. 保存前确保目录存在：`os.makedirs(dir, exist_ok=True)`。

命名格式：`{描述性名称}_{8位随机后缀}.jpg`（例如：`shinkai_city_sunset_a3f8b2c1.jpg`）

## Parameters

| Parameter | Required | Description |
|-----------|----------|-------------|
| `model` | Yes | Always `"agnes-image-2.0-flash"` |
| `prompt` | Yes | Text description of the image (text-to-image) or edit instruction (image-to-image) |
| `size` | Yes | Output dimensions: `1024x768` (landscape, default), `1024x1024` (square), `768x1024` (portrait) |
| `image` | Conditional | Array of image URLs or Data URI base64 strings. Required for image-to-image and multi-image modes. |
| `extra_body.response_format` | Optional | `"url"` (default) or `"b64_json"` — base64 encoded PNG data |

### Sizing guidance

- **Product photos, banners, website headers, social media posts** → `1024x768` (landscape)
- **Avatars, square compositions, Instagram posts** → `1024x1024`
- **Phone wallpapers, mobile backgrounds, portraits** → `768x1024`
- If the user doesn't specify, use the default `1024x768` or pick based on context.

## Workflow

### Step 1: Confirm what the user wants

Determine which mode applies:

| User intent | Mode | Extra inputs needed |
|-------------|------|-------------------|
| "generate/draw/create an image of ..." | `txt2img` | Prompt, size (optional) |
| "change the style of [image] to ..." | `img2img` | Prompt (edit instruction), reference image path or URL, size |
| "combine/merge/composite these images" | `multi-image` | Prompt (composition instructions), reference image path(s) or URL(s), size |

If the user's intent isn't clear, ask a brief clarifying question — but don't over-confirm. For simple "generate X" requests, proceed directly.

### Step 2: Build the request body

**Text-to-Image:**
```python
body = {
    "model": "agnes-image-2.0-flash",
    "prompt": "detailed description of the image",
    "size": "1024x768",
    "extra_body": {"response_format": "url"}
}
```

**Image-to-Image or Multi-Image:**
If the user provides a local file path, convert it to a Data URI:
```python
import base64

def file_to_data_uri(filepath):
    with open(filepath, "rb") as f:
        data = f.read()
    ext = filepath.lower().split(".")[-1]
    mime_map = {"png": "image/png", "jpg": "image/jpeg", "jpeg": "image/jpeg",
                "gif": "image/gif", "webp": "image/webp"}
    mime = mime_map.get(ext, "image/png")
    b64 = base64.b64encode(data).decode()
    return f"data:{mime};base64,{b64}"
```

Then build the request:
```python
image_inputs = [file_to_data_uri(path) for path in local_paths]
# Keep URLs as-is, prepend with any Data URIs
image_inputs.extend([url for url in url_paths])

body = {
    "model": "agnes-image-2.0-flash",
    "prompt": "edit instruction",
    "size": "1024x768",
    "image": image_inputs,
    "extra_body": {"response_format": "url"}
}
```

### Step 3: Call the API

```python
import requests

resp = requests.post(
    "https://apihub.agnes-ai.com/v1/images/generations",
    headers={
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    },
    json=body,
    timeout=120
)
result = resp.json()
```

### Step 4: Download the image, convert to JPEG, and auto-save

**Always save the generated image to a file.** After the API returns, download the image and convert it to **JPEG** format (quality=95).

**When the API returns a `url`:**
```python
import requests
import io
from PIL import Image

img_resp = requests.get(image_url, timeout=30)
raw = img_resp.content
img = Image.open(io.BytesIO(raw))
if img.mode not in ("RGB", "L"):
    img = img.convert("RGB")
img.save(output_path, format="JPEG", quality=95)
```

**When the API returns `b64_json`:**
```python
import base64
import io
from PIL import Image

raw = base64.b64decode(result["data"][0]["b64_json"])
img = Image.open(io.BytesIO(raw))
if img.mode not in ("RGB", "L"):
    img = img.convert("RGB")
img.save(output_path, format="JPEG", quality=95)
```

**After saving:** Tell the user the file has been saved and show the full file path. Show the `revised_prompt` if provided.

**On failure:**
- No `data` in response → show the error message from `result["error"]` to the user
- Rate limit error (429) → wait a few seconds and retry once
- Prompt error (400 with "content" error) → explain that the prompt violated content policy; suggest rephrasing

## Tips for better results

- **Prompts work best when specific.** Encourage the user to describe subject, style, mood, lighting, composition, and background in detail.
- **Chinese prompts work fine.** The model handles them natively — no translation needed.
- **For image-to-image**, be explicit about the transformation: "改成水彩画风格" (convert to watercolor style), "增加赛博朋克霓虹灯效果" (add cyberpunk neon effects).
- **For multi-image**, describe how the source images should relate in the output: "将图中两个人物放在海边日落场景中聊天" (put the two people from the images chatting at a seaside sunset).
- Generated images usually complete in under 10 seconds.

## Important gotchas

- **`response_format` MUST be nested inside `extra_body`, NOT at the top level** — putting it at top level causes a 400 error.
- **Image-to-image mode does NOT use the `tags` field** — omit it.
- **Text-to-image does NOT need the `image` field** — omit it.
- **Multi-image does NOT use the `tags` field** either.
- Pricing is currently free ($0 per image).
