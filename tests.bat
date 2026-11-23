@echo off
cd /d "%~dp0"
echo === Unit tests ===
py -X utf8 -m unittest discover -s tests -p "test_*.py" -v
if errorlevel 1 exit /b 1
echo.
echo === CLI examples and errors ===
py -X utf8 tests\scenarios.py
if errorlevel 1 exit /b 1
echo.
echo ALL TESTS PASSED
exit /b 0
