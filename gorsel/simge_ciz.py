"""Sergi gorunumu icin basit, yuvarlak cerceveli simgeler cizer (gorsel/simgeler/*.png)."""
from pathlib import Path

from PIL import Image, ImageDraw

W = 256
OUT = Path(__file__).resolve().parent / "simgeler"


def zemin(cerceve):
    im = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([4, 4, W - 4, W - 4], fill=(255, 255, 255, 235), outline=cerceve, width=10)
    return im, d


def avm():
    im, d = zemin((150, 50, 160, 255))
    d.rectangle([70, 100, 186, 200], fill=(170, 70, 180, 255))           # canta govdesi
    d.arc([96, 56, 160, 132], 180, 360, fill=(110, 30, 120, 255), width=12)  # sap
    d.ellipse([118, 140, 138, 160], fill=(255, 255, 255, 255))
    return im


def okul():
    im, d = zemin((40, 110, 200, 255))
    d.polygon([(40, 110), (128, 70), (216, 110), (128, 150)], fill=(40, 90, 170, 255))  # kep
    d.rectangle([86, 125, 170, 175], fill=(40, 90, 170, 255))
    d.line([(200, 110), (200, 170)], fill=(240, 190, 40, 255), width=8)
    d.ellipse([190, 165, 210, 185], fill=(240, 190, 40, 255))
    return im


def cami():
    im, d = zemin((30, 140, 120, 255))
    d.rectangle([78, 140, 178, 200], fill=(60, 170, 150, 255))
    d.pieslice([78, 90, 178, 190], 180, 360, fill=(40, 150, 130, 255))   # kubbe
    d.rectangle([190, 70, 206, 200], fill=(40, 150, 130, 255))            # minare
    d.polygon([(186, 72), (198, 40), (210, 72)], fill=(30, 120, 100, 255))
    return im


def park():
    im, d = zemin((50, 150, 60, 255))
    d.rectangle([118, 140, 138, 205], fill=(120, 80, 40, 255))
    d.ellipse([62, 50, 194, 160], fill=(70, 170, 70, 255))
    d.ellipse([90, 40, 170, 110], fill=(90, 190, 80, 255))
    return im


def otel():
    im, d = zemin((30, 80, 160, 255))
    d.rectangle([60, 70, 92, 190], fill=(40, 90, 180, 255))
    d.rectangle([164, 70, 196, 190], fill=(40, 90, 180, 255))
    d.rectangle([92, 116, 164, 144], fill=(40, 90, 180, 255))  # H harfi
    return im


def hastane():
    im, d = zemin((200, 40, 40, 255))
    d.rectangle([108, 60, 148, 196], fill=(210, 40, 40, 255))
    d.rectangle([60, 108, 196, 148], fill=(210, 40, 40, 255))
    return im


def universite():
    im, d = zemin((120, 30, 40, 255))
    d.polygon([(48, 100), (128, 56), (208, 100)], fill=(140, 40, 50, 255))
    for x in (68, 104, 140, 176):
        d.rectangle([x, 106, x + 14, 180], fill=(140, 40, 50, 255))
    d.rectangle([52, 180, 204, 198], fill=(140, 40, 50, 255))
    return im


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for ad, f in [("avm", avm), ("okul", okul), ("cami", cami), ("park", park), ("otel", otel),
                  ("hastane", hastane), ("universite", universite)]:
        f().save(OUT / f"{ad}.png")
    print("simgeler:", sorted(p.name for p in OUT.glob("*.png")))
