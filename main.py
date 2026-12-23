"""Cat Christmas Bakery — make.fun picture entry.

The picture (bakery.png, an original image-model illustration of a cat
secretly running a Christmas bakery) ships in this repo; this program
copies it to the gate output path.
"""

import struct
from pathlib import Path

HERE = Path(__file__).resolve().parent
PICTURE = HERE / "bakery.png"
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1024 * 1024  # 1 MiB gate limit
MAX_SIDE = 1024  # gate limit per side


def validate_png(data: bytes) -> tuple[int, int]:
    """Check the PNG signature, IHDR dimensions, and gate size limits."""
    if not data.startswith(PNG_SIGNATURE):
        raise SystemExit("bakery.png is not a PNG (bad signature)")
    if len(data) > MAX_BYTES:
        raise SystemExit(f"bakery.png is {len(data)} bytes, over the 1 MiB limit")
    if data[12:16] != b"IHDR":
        raise SystemExit("bakery.png has no IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    if width > MAX_SIDE or height > MAX_SIDE:
        raise SystemExit(f"bakery.png is {width}x{height}, over {MAX_SIDE}x{MAX_SIDE}")
    if not data.rstrip().endswith(b"IEND\xaeB`\x82"):
        raise SystemExit("bakery.png is truncated (no IEND chunk)")
    return width, height


def main() -> None:
    data = PICTURE.read_bytes()
    width, height = validate_png(data)
    print(f"bakery.png: {width}x{height}, {len(data)} bytes, gate limits OK")
    targets = (
        Path("/output/entry.png"),
        HERE / "entry.png",
        HERE.parent / "preview.png",
    )
    for target in targets:
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            tmp = target.with_suffix(".png.tmp")
            tmp.write_bytes(data)
            tmp.replace(target)  # atomic rename, never a half-written entry
            if target.read_bytes() != data:
                raise OSError(f"read-back mismatch on {target}")
            print(f"wrote {target} ({len(data)} bytes, verified)")
            return
        except OSError:
            continue
    raise SystemExit("could not write entry.png to any output path")


if __name__ == "__main__":
    main()
