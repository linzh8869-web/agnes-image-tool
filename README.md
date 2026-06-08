# Agnes Image CLI

基于 Agnes Image 2.0 Flash 模型的 AI 图片生成命令行工具，支持文生图、图生图和多图合成。

## 快速开始

```bash
pip install -r requirements.txt
```

首次运行前需设置 API Key（会自动保存到 `.env` 文件）：

```bash
export AGNES_API_KEY=sk-xxxxx   # Linux / macOS
set AGNES_API_KEY=sk-xxxxx      # Windows CMD
$env:AGNES_API_KEY="sk-xxxxx"   # PowerShell
```

或直接创建 `.env` 文件：

```
AGNES_API_KEY=sk-xxxxx
```

## 使用方法

```bash
# 文生图
python app.py -p "新海诚画风的校园风景"

# 图生图
python app.py -p "改成赛博朋克风格" -m img2img -i photo.jpg

# 多图合成
python app.py -p "将两张图合成到同一场景" -m multi-image -i a.png b.png

# 指定尺寸和保存目录
python app.py -p "风景画" -s 768x1024 -d ./my_output
```

### 参数说明

| 参数 | 缩写 | 必填 | 说明 |
|------|------|------|------|
| `--prompt` | `-p` | 是 | 图片描述或编辑指令 |
| `--mode` | `-m` | 否 | `txt2img`(默认) / `img2img` / `multi-image` |
| `--size` | `-s` | 否 | `1024x768`(默认) / `1024x1024` / `768x1024` |
| `--images` | `-i` | 条件 | 参考图片路径（img2img 需 1 张，multi-image 需 2+ 张） |
| `--save-dir` | `-d` | 否 | 保存目录（默认: `output`） |

## 编程调用

`agnes_client.py` 可作为独立库使用：

```python
from agnes_client import generate_image

# 文生图
result = generate_image(prompt="新海诚画风的校园风景", save_dir="./output")

# 图生图
result = generate_image(
    prompt="改成赛博朋克风格",
    mode="img2img",
    images=["D:/images/input.png"],
    save_dir="./output",
)

# 多图合成
result = generate_image(
    prompt="将两张图片合成为一张",
    mode="multi-image",
    images=["D:/img1.png", "D:/img2.png"],
    save_dir="./output",
)
```

**返回值：**

```python
{
    "code": 0,              # 0=成功, 1=客户端错误, 2=服务端错误
    "data": {"path": "...", ...},
    "revised_prompt": "..."  # API 优化后的 prompt（如有）
}
```

## 文件结构

```
app.py              # CLI 入口 — argparse 命令行参数解析
config.py           # 配置 — API Key、模型参数、支持的图片尺寸
agnes_client.py     # 核心 API 调用 — file_to_data_uri(), generate_image()
requirements.txt    # 依赖：requests、python-dotenv、Pillow
.env                # 环境变量（AGNES_API_KEY）
output/             # 默认图片保存目录
```

## 注意事项

- API Key 从 `.env` 文件读取
- 图片统一保存为 JPEG 格式（quality=95）
- `response_format` 必须放在 `extra_body` 中，不能放在请求体顶层
