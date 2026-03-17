from pathlib import Path
from PIL import Image, ImageOps

# ===== 設定 =====
INPUT_DIR = Path(r"./input_images")      # 元画像フォルダ
OUTPUT_DIR = Path(r"./output_images")    # 書き出し先フォルダ

TARGET_WIDTH = 2160
TARGET_HEIGHT = 3840
BACKGROUND_COLOR = (0, 0, 0)  # 黒


def process_image(input_path: Path, output_path: Path) -> None:
    with Image.open(input_path) as img:
        # EXIFの回転情報を反映
        img = ImageOps.exif_transpose(img)

        # 透過PNG対応
        if img.mode in ("RGBA", "LA"):
            bg = Image.new("RGBA", img.size, BACKGROUND_COLOR + (255,))
            bg.alpha_composite(img)
            img = bg.convert("RGB")
        else:
            img = img.convert("RGB")

        # 元画像サイズ
        src_w, src_h = img.size

        # 比率を保ったまま、枠内に収まる最大倍率を計算
        scale = min(TARGET_WIDTH / src_w, TARGET_HEIGHT / src_h)

        new_w = int(src_w * scale)
        new_h = int(src_h * scale)

        # 高品質でリサイズ
        resized = img.resize((new_w, new_h), Image.Resampling.LANCZOS)

        # 黒背景キャンバス作成
        canvas = Image.new("RGB", (TARGET_WIDTH, TARGET_HEIGHT), BACKGROUND_COLOR)

        # 中央配置
        x = (TARGET_WIDTH - new_w) // 2
        y = (TARGET_HEIGHT - new_h) // 2
        canvas.paste(resized, (x, y))

        output_path.parent.mkdir(parents=True, exist_ok=True)

        # 保存
        if output_path.suffix.lower() in [".jpg", ".jpeg"]:
            canvas.save(output_path, quality=95, optimize=True)
        else:
            canvas.save(output_path)


def main() -> None:
    if not INPUT_DIR.exists():
        print(f"入力フォルダが見つかりません: {INPUT_DIR}")
        return

    supported_exts = {".jpg", ".jpeg", ".png"}
    files = [p for p in INPUT_DIR.iterdir() if p.is_file() and p.suffix.lower() in supported_exts]

    if not files:
        print("処理対象の画像がありません。")
        return

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    for file_path in files:
        output_path = OUTPUT_DIR / file_path.name
        try:
            process_image(file_path, output_path)
            print(f"完了: {file_path.name}")
        except Exception as e:
            print(f"失敗: {file_path.name} / {e}")

    print("すべての処理が終わりました。")


if __name__ == "__main__":
    main()
