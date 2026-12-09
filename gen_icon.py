#!/usr/bin/env python3
# UltraEdge Android icon generator.
# Uses the EXACT Mac app icon (mac_icon.png) so the Android launcher icon
# matches the macOS "UltraEdge AI.app" icon pixel-for-pixel.
import os, sys

SIZES = {
    "mipmap-mdpi": 48,
    "mipmap-hdpi": 72,
    "mipmap-xhdpi": 96,
    "mipmap-xxhdpi": 144,
    "mipmap-xxxhdpi": 192,
}

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mac_icon.png")

def main():
    try:
        from PIL import Image
    except ImportError:
        os.system(f"{sys.executable} -m pip install --quiet pillow")
        from PIL import Image

    if not os.path.exists(SRC):
        raise SystemExit(f"[gen_icon] source icon not found: {SRC}")

    base = Image.open(SRC).convert("RGBA")
    for folder, size in SIZES.items():
        out_dir = os.path.join("app", "res", folder)
        os.makedirs(out_dir, exist_ok=True)
        img = base.resize((size, size), Image.LANCZOS)
        out_path = os.path.join(out_dir, "ic_launcher.png")
        img.save(out_path, "PNG", optimize=True)
        print(f"[gen_icon] wrote {out_path} ({size}x{size})")
    print("[gen_icon] done - icons match Mac AppIcon")

if __name__ == "__main__":
    main()
