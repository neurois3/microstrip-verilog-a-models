@echo off
setlocal

cd /d "%~dp0"

set "INPUT_DIR=verilog-a"
set "OUTPUT_DIR=osdi"

if not exist "%OUTPUT_DIR%" mkdir "%OUTPUT_DIR%"

rem Compile Verilog-A models
for %%f in ("%INPUT_DIR%\*.va") do (
    echo Compiling %%~nxf...
    openvaf "%%f" -o "%OUTPUT_DIR%\%%~nf.osdi"
    if errorlevel 1 exit /b 1
)

rem Remove files other than OSDI files
for %%f in ("%OUTPUT_DIR%\*") do (
    if /i not "%%~xf"==".osdi" del "%%f"
)

echo.
echo All models compiled successfully.

endlocal
