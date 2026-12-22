# RTMI fan patches — «Возвращение на таинственный остров» 1 и 2 (Steam)

Фанатский патчер для Steam-версий *Return to Mysterious Island* и *Return to Mysterious Island 2*.
В комплекте только собственные скрипты и правки. Файлов игры здесь нет: патчер берёт их из вашей
купленной копии, оригиналы сохраняет рядом (`*.orig`) и умеет всё вернуть.

**Скачать:** раздел [Releases](../../releases) → `RTMI-fan-patches.zip`. Python не нужен.

## Как поставить
1. Закройте игру. Распакуйте архив в любую папку.
2. Запустите «Поставить патчи.cmd», вставьте папку игры (Steam → Управление → Просмотреть локальные файлы).
3. Впишите модули через запятую. Вернуть как было — `undo`.

| Модуль | Часть | Что делает |
|---|---|---|
| `fix1` | 1 | исправления: еда у костров, нож с рукояткой |
| `skip1` | 1 | пропуск реплик и комиксов (Esc), подсветка кликабельного |
| `cab1` | 1 | тайный кабинет в Гранитном дворце с картой острова на столе |
| `stages1` | 1 | сейв на каждый этап |
| `fix2` | 2 | исправления тупиков |
| `skip2` | 2 | пропуск реплик и комиксов (пробел), подсветка кликабельного |
| `cheats2` | 2 | «Полная энергия» в меню Esc |
| `stages2` | 2 | сейв на каждый этап |
| `compat` | обе | Windows 10/11: полный экран без растягивания, сглаживание, 60 к/с |
| `wide` | обе | проба широкого экрана 16:9 (ставить вместе с `compat`) |

Модули можно ставить по одному: новый запуск добавляет их к уже поставленным. `-skip1` убирает один модуль.
Подробности — в `README.txt`.

## English
Unofficial fan patcher for the Steam releases of *Return to Mysterious Island* 1 & 2: bug fixes, dialogue/comic
skipping, hotspot highlight, per-stage autosaves, Windows 10/11 full-screen setup. It ships only its own scripts
and patches your own copy of the game; originals are kept as `*.orig` and `undo` restores everything.
Texts of the mods are in Russian.

## Сборка
Исходники — Python 3 (`numpy`, `pillow` для модуля `cab1`). Для кабинета рядом нужен
[Real-ESRGAN ncnn Vulkan](https://github.com/xinntao/Real-ESRGAN) в папке `realesrgan` (BSD-3, есть в архиве релиза);
без него картинка увеличивается обычным способом.

Игры и все их материалы принадлежат правообладателям. Проект с ними не связан.
