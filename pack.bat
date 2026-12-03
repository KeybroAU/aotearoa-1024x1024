@echo off
rem Packs @Aotearoa1024 and a server folder into dist\. Run after exporting the world
rem from Terrain Builder. Extra options go to tools\pack_mod.py.
cd /d "%~dp0\tools"
python pack_mod.py %*
if errorlevel 1 (
    echo.
    echo Packing failed; see the message above.
    pause
    exit /b 1
)
pause
