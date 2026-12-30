@echo off
chcp 65001 >nul
set "G="
set "M="
echo 1-я часть: fix1,skip1,cab1,stages1,compat
echo 2-я часть: fix2,skip2,cheats2,stages2,menu2,monkeys2,compat
echo Вернуть как было: undo
set /p "G=Папка игры: "
set /p "M=Модули через запятую (или undo): "
rem папку часто вставляют или перетаскивают уже в кавычках — убираем их, иначе путь ломается
if defined G set "G=%G:"=%"
if defined M set "M=%M:"=%"
if not defined G echo Папка игры не указана.& pause & exit /b 1
if not defined M echo Модули не указаны.& pause & exit /b 1
"%~dp0rtmi_patcher.exe" "%G%" "%M%"
pause
