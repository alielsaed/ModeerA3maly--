@echo off
chcp 65001 > nul
echo =========================================================
echo   بناء نسخة Windows المستقلة - مدير أعمالي (Release)
echo =========================================================
echo.
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
echo.
echo جاري تحويل المشروع إلى تطبيق Windows مستقل عبر PyInstaller...
python -m PyInstaller --noconfirm --clean ModeerA3maly.spec
echo.
echo =========================================================
echo   اكتمل البناء بنجاح!
echo   المسار: dist\ModeerA3maly\ModeerA3maly.exe
echo =========================================================
pause
