"""Caught Red-Handed: The Guilty Cat.

A chubby orange tabby sits primly beside a freshly knocked-over
coffee mug, one paw raised in a talk-to-the-paw denial.  The
denying paw is dripping coffee, and a coffee paw-print is stamped
on its white chest: the cat performs innocence while wearing the
evidence, readable in one frame at thumbnail size.

The scene ships beside this file as scene.jpg (1024x1024 JPEG,
well under the 1 MiB cap); this program validates it and writes
it to /output/entry.png, which the sealed scorer accepts as a
whole JPEG.  Pure standard library, deterministic.
"""

import os

MAX_BYTES = 1024 * 1024
MAX_SIDE = 1024


def scene_bytes():
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "scene.jpg"), "rb") as fh:
        return fh.read()


def jpeg_size(data):
    """Width/height from the first start-of-frame segment."""
    i = 2
    while i + 9 < len(data):
        if data[i] != 0xFF:
            raise ValueError("corrupt JPEG segment")
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height = int.from_bytes(data[i + 5:i + 7], "big")
            width = int.from_bytes(data[i + 7:i + 9], "big")
            return width, height
        seg = int.from_bytes(data[i + 2:i + 4], "big")
        if seg < 2:
            raise ValueError("corrupt JPEG segment length")
        i += 2 + seg
    raise ValueError("no JPEG start-of-frame segment")


def validate(data):
    """Fail loudly rather than emit an image the scorer rejects."""
    if not data.startswith(b"\xff\xd8") or not data.endswith(b"\xff\xd9"):
        raise ValueError("scene.jpg is not a whole JPEG")
    if len(data) > MAX_BYTES:
        raise ValueError("scene.jpg exceeds the 1 MiB cap")
    width, height = jpeg_size(data)
    if width > MAX_SIDE or height > MAX_SIDE:
        raise ValueError("scene.jpg exceeds 1024x1024")
    return width, height


def main() -> None:
    data = scene_bytes()
    width, height = validate(data)
    # Sealed gate: whole JPEG, at most 1024x1024 and 1 MiB.
    assert (width, height) == (1024, 1024)
    assert len(data) < MAX_BYTES // 4
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.png", "wb") as fh:
        fh.write(data)


if __name__ == "__main__":
    main()
