@echo off
setlocal
cd /d "%~dp0"
chcp 65001 >nul
set "result=%TEMP%\config-homework-%RANDOM%-%RANDOM%.txt"
set "err=%result%.err"
echo === Batch examples ===
call :check server "LOAD = 0.75"
if errorlevel 1 goto fail
call :check education "SEMESTER = 3.0"
if errorlevel 1 goto fail
call :check finance "LIMIT = -500.25"
if errorlevel 1 goto fail
echo.
echo === Invalid number ===
echo Command: run.bat ^< tests\invalid.cfg
type tests\invalid.cfg
call run.bat < tests\invalid.cfg > "%result%" 2> "%err%"
if not errorlevel 1 goto fail
if errorlevel 2 goto fail
type "%err%"
for %%F in ("%result%") do if not "%%~zF"=="0" goto fail
echo PASS
echo.
echo === Unit tests ===
echo Command: py -X utf8 -m unittest discover -s tests -v
py -X utf8 -m unittest discover -s tests -p "test_*.py" -v
if errorlevel 1 goto fail
echo.
echo === CLI examples and errors ===
echo Command: py -X utf8 tests\scenarios.py
py -X utf8 tests\scenarios.py
if errorlevel 1 goto fail
call :cleanup
echo.
echo ALL TESTS PASSED
exit /b 0

:check
echo.
echo Command: run.bat ^< examples\%~1.cfg
type examples\%~1.cfg
call run.bat < examples\%~1.cfg > "%result%"
if errorlevel 1 exit /b 1
type "%result%"
findstr /l /x /c:"%~2" "%result%" >nul
if errorlevel 1 exit /b 1
echo PASS
exit /b 0

:fail
call :cleanup
echo FAIL
exit /b 1

:cleanup
if exist "%result%" del /q "%result%"
if exist "%err%" del /q "%err%"
exit /b 0
