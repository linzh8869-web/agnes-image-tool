# 设计文档：移除 HTTP 端口，改为 CLI 交互模式

日期: 2026-06-07

## 目标

将 Flask HTTP 服务改为 CLI 模式：不启动 HTTP 端口，用户直接运行 `python app.py`，在终端交互中引导填写 API Key、输入 prompt、选择尺寸，调用 Agnes API 生成图片后引导用户选择保存路径并保存。

## 架构变更

```
agnes_client.py   # 新增 — 封装 Agnes API 调用逻辑（核心函数）
app.py            # 修改 — 移除 Flask，改为 CLI 交互入口
config.py         # 保持不变
requirements.txt  # 修改 — 移除 flask，保留 requests/pillow/python-dotenv
```

### 删除
- `routes/img_routes.py`（逻辑整合进 `agnes_client.py`）
- Flask 相关代码（CSRF 保护、blueprint、页面路由等）

### 新增
- `agnes_client.py` — 提供 `generate_image()` 函数

## agnes_client.py 设计

提供 `generate_image(prompt, size="1024x768", output="url", save_dir=None)` 函数：

- 从 config 读取 `AGNES_API_KEY`、`AGNES_API_URL`、`AGNES_MODEL` 等常量
- 支持 `txt2img` / `img2img` / `multi-image` 三种模式
- 本地文件自动转换为 Data URI
- 如果 `save_dir` 参数存在，自动下载图片数据、转为 JPEG（quality=95）保存到该目录
- 返回 dict：`{path, filename, revised_prompt, code}`

### 从 img_routes.py 中提取的逻辑
- `_load_local_file()` → 保留为 `file_to_data_uri()`
- API 请求构建逻辑（extra_body.response_format 嵌套）
- API 调用 + 响应处理
- 图片下载 + 格式自动判断 + 保存

## app.py CLI 交互流程

```
python app.py
  → 检查 .env 中 AGNES_API_KEY
     → 为空时提示用户输入并保存到 .env
  → 输入 prompt（必填）
  → 选择尺寸：1024x768（横屏，默认）/ 1024x1024（方形）/ 768x1024（竖屏）
  → 调用 agnes_client.generate_image()
  → 提示用户输入保存路径
     → 记住该路径（后续生成自动复用）
  → 保存文件，显示结果和 revised_prompt
```

- 保存路径在单次运行时记住，同一次运行后续生成不再重复询问
- 图片统一转为 JPEG 格式保存（quality=95）

## requirements.txt 变更

删除：`flask>=3.0`
保留：`requests>=2.31`、`python-dotenv>=1.0`、`Pillow>=10.0`
