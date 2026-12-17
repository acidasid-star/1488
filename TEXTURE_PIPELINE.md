# Конвейер текстур CWE

Как текстура проходит путь от нейрогенерации до игры.

## Этапы

```
GigaChat (промт) → JPEG 2048×2048 → обработка Python → PNG 64×64 → мод
                                        ↑
                          вырезка фона, кроп,
                          яркость/насыщенность
```

1. **Генерация** — по таблице промтов из README (хвост промта обязательный).
2. **Обработка** — скрипт Python (Pillow):
   - сэмплит цвет фона по углам, flood-fill с границ вырезает фон;
   - обрезает по контенту (bbox), добавляет поля, делает квадрат;
   - уменьшает до 64×64 (LANCZOS — сохраняет «рисованный» вид);
   - поднимает яркость ×1.35 и насыщенность ×1.25 — нейрогенерации обычно
     темнее ванильных значков.
3. **Установка** — PNG кладётся по пути из texPath дефа.
4. **Архив** — исходник JPEG в `_CWE_sources/NN_name.jpeg` (NN — порядковый номер).

## Требования к итоговым PNG

| Тип | Размер | Прочее |
|-----|--------|--------|
| Оружие, предметы | 64×64 | прозрачный фон, силуэт по центру |
| Здания (Graphic_Multi) | 128×128 | 4 файла: `_north`, `_east`, `_south`, `_west` |
| Снаряды | 64×64 | горизонтальная ориентация, летит вправо |

## Скрипты

В папке проекта скриптов нет (они жили во временной папке), но Recipes простые.
Шаблон обработки нового предмета:

```python
from PIL import Image, ImageFilter, ImageEnhance
from collections import deque
import os

SRC = r"путь\к\исходнику.jpeg"
DST = r"D:\Steam\steamapps\common\RimWorld\Mods\CWE_XXX\Textures\...\Имя.png"

img = Image.open(SRC).convert("RGB")
w, h = img.size
px = img.load()
corners = [px[2,2], px[w-3,2], px[2,h-3], px[w-3,h-3]]
bg = tuple(sum(c[i] for c in corners)//4 for i in range(3))

def dist(a, b):
    return sum((x-y)**2 for x, y in zip(a, b)) ** 0.5

TOL = 30.0
visited = bytearray(w*h)
q = deque()
for x in range(w): q.append((x,0)); q.append((x,h-1))
for y in range(h): q.append((0,y)); q.append((w-1,y))

while q:
    x, y = q.popleft()
    if x<0 or y<0 or x>=w or y>=h: continue
    i = y*w + x
    if visited[i] or dist(px[x,y], bg) > TOL: continue
    visited[i] = 1
    q.extend(((x+1,y),(x-1,y),(x,y+1),(x,y-1)))

rgba = img.convert("RGBA"); pa = rgba.load()
for y in range(h):
    for x in range(w):
        if visited[y*w+x]: pa[x,y] = (0,0,0,0)

a = rgba.split()[3].filter(ImageFilter.GaussianBlur(0.6))
rgba.putalpha(a)
obj = rgba.crop(rgba.getbbox())
side = max(obj.size) + 8
sq = Image.new("RGBA", (side, side), (0,0,0,0))
sq.paste(obj, ((side-obj.width)//2, (side-obj.height)//2))
final = sq.resize((64,64), Image.LANCZOS)

rgb = final.convert("RGB")
rgb = ImageEnhance.Brightness(rgb).enhance(1.35)
rgb = ImageEnhance.Color(rgb).enhance(1.25)
out = Image.merge("RGBA", (*rgb.split(), final.split()[3]))
os.makedirs(os.path.dirname(DST), exist_ok=True)
out.save(DST)
```

Меняйте только SRC, DST и (при необходимости) TOL — порог отсечения фона.
Если фон «съедает» светлые части предмета — уменьшите TOL до 20.

## Здания (Graphic_Multi)

Для верстака и будущих зданий нужен вид сверху (`_north`, `_south` — почти
одинаковые) и вид сбоку (`_east`, `_west` — зеркальные). Промт для генерации
запрашивает вид сбоку; вид сверху рисуется отдельно по образцу ванильных
верстаков (см. `Textures/Things/Building/Production/` в Core).
