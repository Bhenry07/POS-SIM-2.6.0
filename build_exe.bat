@echo off
echo Installing packaging requirements...
pip install pyinstaller

echo Creating executable...
python packaging/create_exe.py

echo Done!
pause