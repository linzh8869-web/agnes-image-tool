# CLAUDE.md

本文件为 Claude Code (claude.ai/code) 提供此代码库的开发指导。

## 快速开始

```bash
pip install -r requirements.txt
python app.py -p "新海诚画风的校园风景"
```

一次性命令行工具，运行完自动退出，不占用终端。

## 项目概述

一个 CLI 工具，封装 Agnes Image 2.0 Flash API 用于生成和编辑 AI 图片。支持文生图、图生图和多图合成三种模式。

## 目录结构

```
app.py              # CLI 入口 — argparse 命令行参数，一次性运行
config.py           # 配置 — API Key、模型参数、支持的图片尺寸
agnes_client.py     # 核心 API 调用 — file_to_data_uri(), generate_image()
requirements.txt    # 依赖：requests、python-dotenv、Pillow
.env                # 环境变量（AGNES_API_KEY）
```

## 关键细节

- Agnes API Key 从 `.env` 文件读取
- `response_format` 必须嵌套在 `extra_body` 中，不能放在请求体顶层
- 图片统一转为 JPEG 保存（quality=95）
- 支持尺寸：`1024x768`（横屏，默认）、`1024x1024`（方形）、`768x1024`（竖屏）
- `save_dir` 默认为 `output/`，可通过 `-d` 参数指定

## CLI 用法

```bash
# 文生图
python app.py -p "新海诚画风的校园风景"

# 图生图
python app.py -p "改成赛博朋克风格" -m img2img -i photo.jpg

# 多图合成
python app.py -p "合成两张图" -m multi-image -i a.png b.png

# 指定尺寸和保存目录
python app.py -p "风景画" -s 768x1024 -d ./my_output
```

参数：`-p` prompt（必填）、`-m` 模式、`-s` 尺寸、`-i` 参考图片、`-d` 保存目录

## Agent 调用图片生成

Agent 可以直接调用 `agnes_client.generate_image()` 函数，无需运行 HTTP 服务：

```python
from agnes_client import generate_image

result = generate_image(
    prompt="新海诚画风的校园风景",
    size="1024x768",
    save_dir="D:/photos",
)
# result = {"code": 0, "data": {"path": "D:/photos/...", ...}, "revised_prompt": "..."}
```

支持的参数：
- `mode`: `"txt2img"` | `"img2img"` | `"multi-image"`
- `prompt`: 必填，图片描述或编辑指令
- `size`: `"1024x768"` | `"1024x1024"` | `"768x1024"`
- `images`: 图片路径或 URL 列表（img2img / multi-image 使用）
- `save_dir`: 保存目录。指定后自动下载图片并转 JPEG 保存
- `output_format`: `"url"` | `"b64_json"`

保存路径默认使用 `output/` 目录。

## 模型信息

使用 `agnes-image-2.0-flash` 模型，端点 `https://apihub.agnes-ai.com/v1/images/generations`。
