"""Draw docs/demo.gif: the one command of the README and what it prints, as it prints today.

    python tools/demo_gif.py            # rebuild docs/demo.gif and docs/demo.txt
    python tools/demo_gif.py --check    # fail if docs/demo.txt is not what the command prints now

The text is the real output of the command, kept in docs/demo.txt so a test can tell when the picture is stale.
Needs Pillow and a monospaced font. It is a tool for the page, never imported by the package.
"""
from __future__ import annotations

import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
COMMAND = "python -m overruled run --checker adapters.typed_reader"
TEXT, GIF = ROOT / "docs" / "demo.txt", ROOT / "docs" / "demo.gif"
FONTS = ("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", "/Library/Fonts/Menlo.ttc", "C:/Windows/Fonts/consola.ttf")
PINE, INK, LIME, DIM, WARN = "#173F44", "#F4F7F2", "#E6F36B", "#8FB3B0", "#FFB8C4"


def output() -> str:
    from overruled.__main__ import main

    held = io.StringIO()
    with contextlib.redirect_stdout(held):
        main(["run", "--checker", "adapters.typed_reader"])
    return held.getvalue().rstrip("\n")


def draw(lines: list[str]) -> None:
    from PIL import Image, ImageDraw, ImageFont

    font = ImageFont.truetype(next(f for f in FONTS if Path(f).exists()), 17)
    step, left, top = 24, 30, 26
    width = left * 2 + int(max(font.getlength(ln) for ln in [f"$ {COMMAND}", *lines]))
    height = top * 2 + step * (len(lines) + 2)

    def frame(typed: str, shown: int) -> Image.Image:
        image = Image.new("RGB", (width, height), PINE)
        pen = ImageDraw.Draw(image)
        pen.text((left, top), "$ ", font=font, fill=LIME)
        pen.text((left + font.getlength("$ "), top), typed, font=font, fill=INK)
        for i, line in enumerate(lines[:shown]):
            y = top + step * (i + 2)
            verdict = line[:12].strip()
            if verdict in ("ok", "false alarm", "missed", "error"):
                pen.text((left, y), line[:12], font=font, fill=LIME if verdict == "ok" else WARN)
                pen.text((left + font.getlength(line[:12]), y), line[12:], font=font, fill=INK)
            else:
                pen.text((left, y), line, font=font, fill=INK if line[:1].isupper() else DIM)
        return image

    frames, times = [], []
    for n in range(0, len(COMMAND) + 1, 6):
        frames.append(frame(COMMAND[:n], 0))
        times.append(70)
    frames.append(frame(COMMAND, 0))
    times.append(500)
    for shown in range(2, len(lines) + 1, 3):
        frames.append(frame(COMMAND, shown))
        times.append(160)
    frames.append(frame(COMMAND, len(lines)))
    times.append(6000)
    frames = [f.quantize(colors=16, dither=Image.Dither.NONE) for f in frames]
    frames[0].save(GIF, save_all=True, append_images=frames[1:], duration=times, loop=0, optimize=False)


def main() -> int:
    text = output()
    if "--check" in sys.argv:
        if not TEXT.exists() or TEXT.read_text(encoding="utf-8").rstrip("\n") != text:
            print("docs/demo.gif shows an old output. Run python tools/demo_gif.py")
            return 1
        return 0
    TEXT.write_text(text + "\n", encoding="utf-8")
    draw(text.split("\n"))
    print(GIF, GIF.stat().st_size // 1024, "KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
