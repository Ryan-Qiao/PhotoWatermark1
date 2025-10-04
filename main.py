import os
from PIL import Image, ImageDraw, ImageFont, ExifTags

def get_exif_date(image_path):
    """获取图片EXIF拍摄日期，返回 YYYY-MM-DD 格式"""
    try:
        image = Image.open(image_path)
        exif_data = image._getexif()
        if not exif_data:
            return None
        for tag, value in exif_data.items():
            decoded = ExifTags.TAGS.get(tag, tag)
            if decoded == "DateTimeOriginal":
                return value.split()[0].replace(":", "-")
        return None
    except Exception as e:
        print(f"读取EXIF失败: {image_path}, {e}")
        return None

def add_watermark(image_path, text, font_size=100, color="black", position="top-left"):
    image = Image.open(image_path)
    draw = ImageDraw.Draw(image)

    # 尝试加载可调字体
    try:
        # macOS 示例字体路径，你也可以换成 Windows 或 Linux 的路径
        font_path = "/System/Library/Fonts/Supplemental/Arial.ttf"
        font = ImageFont.truetype(font_path, font_size)
    except Exception as e:
        print(f"加载字体失败，使用默认字体: {e}")
        font = ImageFont.load_default()

    # 计算文字尺寸
    try:
        bbox = draw.textbbox((0, 0), text, font=font)
        w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
    except AttributeError:
        w, h = font.getsize(text)

    img_w, img_h = image.size

    positions = {
        "top-left": (10, 10),
        "top-right": (img_w - w - 10, 10),
        "bottom-left": (10, img_h - h - 10),
        "bottom-right": (img_w - w - 10, img_h - h - 10),
        "center": ((img_w - w) // 2, (img_h - h) // 2)
    }
    xy = positions.get(position, (10, 10))

    draw.text(xy, text, fill=color, font=font)

    save_dir = os.path.join(os.path.dirname(image_path), "_watermark")
    os.makedirs(save_dir, exist_ok=True)

    save_path = os.path.join(save_dir, os.path.basename(image_path))
    image.save(save_path)
    print(f"保存水印图片: {save_path}")

def main():
    image_path = input("请输入图片路径: ").strip()
    if not os.path.isfile(image_path):
        print("路径不存在或不是文件！")
        return

    font_size = int(input("请输入字体大小（默认100）: ").strip() or 100)
    color = input("请输入字体颜色（默认black）: ").strip() or "black"
    position = input("请输入水印位置（top-left, top-right, bottom-left, bottom-right, center，默认top-left）: ").strip() or "top-left"

    date_text = get_exif_date(image_path) or "未知日期"
    add_watermark(image_path, date_text, font_size, color, position)

if __name__ == "__main__":
    main()