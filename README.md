# Agnes Image Tool

调用 Agnes Image 2.0 Flash 模型生成和编辑图片的 Flask 服务。

## 运行

```bash
cd d:\agnes-img-tool
pip install -r requirements.txt
python app.py
```

服务启动在 `http://127.0.0.1:5001`。

## API 接口

### POST /api/generate

调用 Agnes 图片生成 API。

**请求体：**

```json
{
  "mode": "txt2img",
  "prompt": "A clean product photo of a glass cube on white background",
  "size": "1024x768",
  "output": "url"
}
```

**参数说明：**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `mode` | string | 是 | `txt2img` / `img2img` / `multi-image` |
| `prompt` | string | 是 | 图片描述或编辑指令 |
| `size` | string | 否 | `1024x768`(默认) / `1024x1024` / `768x1024` |
| `images` | string[] | 条件 | 图片路径或 URL（img2img / multi-image 必填） |
| `output` | string | 否 | `url`(默认) / `b64` |

**img2img 示例：**

```json
{
  "mode": "img2img",
  "prompt": "改成赛博朋克风格",
  "size": "1024x768",
  "images": ["D:/images/input.png"],
  "output": "url"
}
```

**multi-image 示例：**

```json
{
  "mode": "multi-image",
  "prompt": "将两个人物合成到同一场景中",
  "size": "1024x768",
  "images": ["D:/img1.png", "D:/img2.png"],
  "output": "url"
}
```

**响应：**

```json
{
  "code": 0,
  "data": {
    "url": "https://...",
    "b64_json": null,
    "revised_prompt": null
  },
  "revised_prompt": null
}
```

## 文件说明

```
agnes-img-tool/
├── app.py              # Flask 入口
├── config.py           # 配置（API key、端点）
├── .env                # 环境变量（API key）
├── requirements.txt    # Python 依赖
├── routes/
│   └── img_routes.py   # 图片生成路由
└── static/
    └── img/            # 静态资源目录
```
