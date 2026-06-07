"""
Agnes Image CLI — 命令行交互生成图片
"""
import os
from dotenv import load_dotenv
from agnes_client import generate_image

load_dotenv()


def ensure_api_key():
    """检查 API Key，为空时引导用户填写。"""
    key = os.environ.get("AGNES_API_KEY", "").strip()
    if not key:
        print("未检测到 Agnes API Key。")
        key = input("请输入你的 API Key（AGNES_API_KEY）: ").strip()
        if not key:
            print("API Key 不能为空，退出。")
            return False
        # 写入 .env
        env_path = os.path.join(os.path.dirname(__file__), ".env")
        with open(env_path, "a") as f:
            f.write(f'\nAGNES_API_KEY={key}')
        print("已保存到 .env")
    return True


SIZES = [
    ("1", "1024x768", "横屏（默认）"),
    ("2", "1024x1024", "方形"),
    ("3", "768x1024", "竖屏"),
]


def pick_size() -> str:
    """引导用户选择尺寸，返回尺寸字符串。"""
    print("\n选择图片尺寸:")
    for code, size, desc in SIZES:
        default = "（默认）" if code == "1" else ""
        print(f"  {code}. {size} {desc}")
    while True:
        choice = input("输入编号（默认 1）: ").strip()
        if not choice:
            return SIZES[0][1]
        if choice in ("1", "2", "3"):
            return dict(SIZES)[choice]
        print("无效输入，请重试")


def run():
    """主交互循环。"""
    if not ensure_api_key():
        return

    save_dir = None

    while True:
        print("\n========== Agnes Image ==========")
        prompt = input("\n输入 prompt（输入 'q' 退出）: ").strip()
        if prompt.lower() == "q":
            print("再见！")
            break
        if not prompt:
            print("prompt 不能为空，请重试")
            continue

        size = pick_size()

        print(f"\n正在生成图片...")
        result = generate_image(prompt=prompt, size=size, save_dir=save_dir)

        if result["code"] != 0:
            print(f"\n生成失败: {result['msg']}")
            if "detail" in result:
                print(f"详情: {result['detail']}")
            continue

        revised = result.get("revised_prompt")
        if revised:
            print(f"\n优化后的 prompt: {revised}")

        path = result.get("data", {}).get("path")
        if path:
            print(f"\n图片已保存: {path}")
        else:
            print("\n图片已生成（未自动保存）")

        # 如果还没设置保存路径，引导用户输入
        if not save_dir:
            save_dir = input("请输入图片保存路径（留空使用当前目录）: ").strip()
            if not save_dir:
                save_dir = "."
            os.makedirs(save_dir, exist_ok=True)
            print(f"保存路径已设置为: {save_dir}")
        else:
            print(f"（图片已自动保存到: {save_dir}）")


if __name__ == "__main__":
    run()
