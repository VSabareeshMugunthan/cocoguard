"""A photo must lose its location and camera details before it is sent."""
import ast
import io
from pathlib import Path

from PIL import Image, ImageOps

MAIN = Path(__file__).resolve().parents[1] / "coco_guard_mobile" / "main.py"


def test_android_removes_location():
    source = next(n for n in ast.parse(MAIN.read_text(encoding="utf-8")).body
                  if isinstance(n, ast.FunctionDef) and n.name == "prepare_photo")
    space = {"io": io, "Image": Image, "ImageOps": ImageOps}
    exec(compile(ast.Module([source], []), "main.py", "exec"), space)
    exif = Image.Exif()
    exif[271] = "phone maker"
    exif[0x8825] = {1: "N", 2: (12.0, 54.0, 0.0), 3: "E", 4: (78.0, 42.0, 0.0)}
    photo = io.BytesIO()
    Image.new("RGB", (1500, 900), "green").save(photo, "JPEG", exif=exif)
    assert Image.open(photo).getexif().get_ifd(0x8825)
    sent = Image.open(io.BytesIO(space["prepare_photo"](photo.getvalue())))
    assert not dict(sent.getexif()) and not sent.getexif().get_ifd(0x8825)
