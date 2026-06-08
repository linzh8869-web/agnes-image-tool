"""
Agnes Image CLI — 一次性命令行图片生成工具

用法:
    python app.py -p "新海诚画风的校园风景"
    python app.py -p "改成赛博朋克风格" -m img2img -i input.png
    python app.py -p "合成两张图" -m multi-image -i img1.png img2.png
    python app.py -p "风景画" -s 768x1024 -d ./my_output
"""
import argparse
import sys
from dotenv import load_dotenv
from agnes_client import generate_image

load_dotenv()

VALID_MODES = ("txt2img", "img2img", "multi-image")
VALID_SIZES = ("1024x768", "1024x1024", "768x1024")


def parse_args():
    parser = argparse.ArgumentParser(
        description="Agnes Image — AI 图片生成命令行工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""示例:
  文生图:   python app.py -p "新海诚画风的校园风景"
  图生图:   python app.py -p "改成赛博朋克风格" -m img2img -i photo.jpg
  多图合成: python app.py -p "合成两张图" -m multi-image -i a.png b.png
  指定尺寸: python app.py -p "风景画" -s 768x1024
  指定目录: python app.py -p "风景画" -d ./my_output
""",
    )
    parser.add_argument("-p", "--prompt", required=True, help="图片描述或编辑指令")
    parser.add_argument(
        "-m", "--mode", default="txt2img", choices=VALID_MODES,
        help="生成模式（默认: txt2img）",
    )
    parser.add_argument(
        "-s", "--size", default="1024x768", choices=VALID_SIZES,
        help="图片尺寸（默认: 1024x768）",
    )
    parser.add_argument(
        "-i", "--images", nargs="+", metavar="PATH",
        help="参考图片路径或 URL（img2img 需要 1 张，multi-image 需要 2+ 张）",
    )
    parser.add_argument(
        "-d", "--save-dir", default="output", metavar="DIR",
        help="图片保存目录（默认: output）",
    )
    return parser.parse_args()


def validate(args):
    """校验参数组合是否合法。"""
    if args.mode in ("img2img", "multi-image") and not args.images:
        print(f"错误: 模式 '{args.mode}' 需要通过 -i/--images 提供参考图片")
        sys.exit(1)
    if args.mode == "multi-image" and args.images and len(args.images) < 2:
        print("错误: multi-image 模式至少需要 2 张参考图片")
        sys.exit(1)


def main():
    args = parse_args()
    validate(args)

    print(f"模式: {args.mode}  尺寸: {args.size}")
    print(f"Prompt: {args.prompt}")
    if args.images:
        print(f"参考图: {', '.join(args.images)}")
    print(f"保存到: {args.save_dir}")
    print()

    result = generate_image(
        prompt=args.prompt,
        mode=args.mode,
        size=args.size,
        images=args.images,
        save_dir=args.save_dir,
    )

    if result["code"] != 0:
        print(f"生成失败: {result['msg']}")
        if "detail" in result:
            print(f"详情: {result['detail']}")
        sys.exit(1)

    revised = result.get("revised_prompt")
    if revised:
        print(f"优化后的 prompt: {revised}")

    path = result.get("data", {}).get("path")
    if path:
        print(f"图片已保存: {path}")
    else:
        print("图片已生成（未自动保存）")


if __name__ == "__main__":
    main()
