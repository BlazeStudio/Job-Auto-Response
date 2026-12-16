"""Рисует иконку приложения: packaging/icon.ico (Windows), icon.icns (macOS), icon.png (Linux и окно),
а также логотип и значки сайта в site/public.

Стопка карточек вакансий, на верхней — галочка: «на эту откликнулись». Свой рисунок из простых фигур, без букв
и шрифтов: на всех системах выходит одинаково. Цвет — синий из палитры программы и сайта.
Рисуем крупно (2048 px) и уменьшаем под каждый размер с качественным сглаживанием — иконка чёткая
и на 16 px в панели задач, и на 256 px в проводнике. Нужен Pillow; вызывается из build.py.
"""

from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

HERE = Path(__file__).resolve().parent
SITE = HERE.parent / "site" / "public"
BIG = 2048
START, END = (64, 146, 255), (27, 76, 214)  # синий градиент: от левого верхнего угла к правому нижнему
MARK = (31, 99, 230)  # галочка


def _card(size: int, box: tuple[int, int, int, int], radius: int) -> Image.Image:
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle(box, radius=radius, fill=255)
    return mask


def draw(size: int = BIG, compact: bool = False, square: bool = False) -> Image.Image:
    """compact — для 16–32 px (трей, панель задач, заголовок окна): почти без полей, рисунок крупнее и линии
    толще, иначе на 16 px галочка пропадает. square — фон до краёв (iOS сама скругляет углы)."""
    def p(value: float) -> int:  # координаты рисунка — в сетке 1024
        return round(value * size / 1024)

    ramp = Image.linear_gradient("L").resize((size, size))  # чёрный сверху → белый снизу
    diagonal = Image.blend(ramp, ramp.transpose(Image.Transpose.ROTATE_90), 0.35)
    img = Image.composite(Image.new("RGB", (size, size), END), Image.new("RGB", (size, size), START), diagonal)
    img = img.convert("RGBA")

    if compact:
        low, high, side, radius, gap = 168, 856, 520, 136, 44
        tick, width = ((292, 602), (388, 698), (566, 498)), 96
    else:
        low, high, side, radius, gap = 244, 780, 412, 112, 30
        tick, width = ((342, 580), (420, 658), (560, 500)), 66
    front = [p(low), p(high - side), p(low + side), p(high)]  # верхняя карточка — слева внизу
    back = _card(size, (p(high - side), p(low), p(high), p(low + side)), p(radius))
    halo = _card(size, (front[0] - p(gap), front[1] - p(gap), front[2] + p(gap), front[3] + p(gap)), p(radius + gap))
    back = ImageChops.subtract(back, halo).point(lambda v: round(v * 0.55))  # полупрозрачная, с зазором у верхней
    white = Image.new("RGBA", (size, size), "white")
    img.paste(white, (0, 0), back)
    img.paste(white, (0, 0), _card(size, front, p(radius)))

    canvas = ImageDraw.Draw(img)
    points = [(p(x), p(y)) for x, y in tick]
    canvas.line(points, fill=MARK, width=p(width), joint="curve")
    for x, y in points:  # скруглённые концы и сгиб
        r = p(width / 2)
        canvas.ellipse([x - r, y - r, x + r, y + r], fill=MARK)
    if not square:
        pad, corner = (p(8), p(210)) if compact else (p(24), p(228))
        img.putalpha(_card(size, (pad, pad, size - pad, size - pad), corner))
    return img


def fit(image: Image.Image, size: int) -> Image.Image:
    return image.resize((size, size), Image.Resampling.LANCZOS)


def main() -> None:
    big, small = draw(), draw(compact=True)
    sizes = (16, 20, 24, 32, 40, 48, 64, 128, 256)
    # маленькие размеры — из «компактного» рисунка, большие — из обычного; уменьшение с LANCZOS
    frames = [fit(small if s <= 32 else big, s) for s in sizes]
    frames[-1].save(HERE / "icon.ico", sizes=[(s, s) for s in sizes], append_images=frames[:-1])
    fit(big, 512).save(HERE / "icon.png")
    try:
        fit(big, 1024).save(HERE / "icon.icns")
    except Exception as e:  # старый Pillow без записи ICNS — нужен только для сборки на macOS
        print(f"  ! icon.icns не записан: {e}")
    print(f"иконка: {HERE / 'icon.ico'}, icon.png, icon.icns")
    if SITE.is_dir():
        fit(small, 96).save(SITE / "logo.png")
        fit(small, 32).save(SITE / "favicon-32.png")
        fit(draw(square=True), 180).convert("RGB").save(SITE / "apple-touch-icon.png")
        print(f"сайт: {SITE / 'logo.png'}, favicon-32.png, apple-touch-icon.png")


if __name__ == "__main__":
    main()
