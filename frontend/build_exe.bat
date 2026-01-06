@echo off
echo ========================================
echo Generare executabil Management Transport
echo ========================================
echo.

echo [1/3] Instalare dependinte...
C:\workspace\.venv\Scripts\python.exe -m pip install pyinstaller streamlit python-docx

echo.
echo [2/3] Creare executabil cu PyInstaller...
C:\workspace\.venv\Scripts\python.exe -m PyInstaller build_exe.spec --clean

echo.
echo [3/3] Finalizare...
echo.
echo ========================================
echo Executabilul a fost creat cu succes!
echo Locatie: dist\Management_Transport.exe
echo ========================================
pause
