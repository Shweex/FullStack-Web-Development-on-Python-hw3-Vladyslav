@echo off
chcp 65001 >nul
cd /d "%~dp0"

set "PYEXE="
where py >nul 2>&1
if not errorlevel 1 (
  py -3 -c "import sys; print(sys.executable)" >nul 2>&1
  if not errorlevel 1 set "PYEXE=py -3"
)
if not defined PYEXE (
  where python >nul 2>&1
  if not errorlevel 1 (
    python -c "import sys; assert sys.version_info >= (3, 10)" >nul 2>&1
    if not errorlevel 1 set "PYEXE=python"
  )
)

if not defined PYEXE (
  echo Не знайдено робочий Python 3.
  echo.
  echo 1^) Встановіть Python: https://www.python.org/downloads/
  echo    У інсталяторі увімкніть "Add python.exe to PATH".
  echo 2^) Або вимкніть заглушки: Параметри - Додатки - Додатково -
  echo    Псевдоніми виконання програм - вимкніть python.exe / python3.exe.
  pause
  exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
  echo Створення віртуального середовища .venv ...
  %PYEXE% -m venv .venv
  if errorlevel 1 (
    echo Не вдалося створити .venv
    pause
    exit /b 1
  )
)

call ".venv\Scripts\activate.bat"
echo Встановлення залежностей ...
python -m pip install --upgrade pip -q
python -m pip install -r requirements.txt
if errorlevel 1 (
  echo Помилка pip install.
  pause
  exit /b 1
)

echo.
echo Відкрийте в браузері: http://127.0.0.1:3000
echo Зупинка сервера: Ctrl+C
echo.
python main.py
if errorlevel 1 pause
