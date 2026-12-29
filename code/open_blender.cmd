@echo off
setlocal
cd /d "%~dp0"
set "DOC="
set "BIN="
for %%F in ("%~dp0*.blend") do if not defined DOC set "DOC=%%~fF"
for /d %%D in ("%~dp0..\..\tools\blender-*-windows-x64" "%~dp0..\tools\blender-*-windows-x64" "%~dp0tools\blender-*-windows-x64" "%~dp0source\tools\blender-*-windows-x64" "%ProgramFiles%\Blender Foundation\Blender *") do if exist "%%~fD\blender.exe" if not defined BIN set "BIN=%%~fD\blender.exe"
if not defined BIN for /f "delims=" %%F in ('where blender.exe 2^>nul') do if not defined BIN set "BIN=%%~fF"
if not exist "%DOC%" goto :failed
if not defined BIN goto :failed
if /i "%~1"=="--check" (
echo Blender is available.
echo %BIN%
echo %DOC%
exit /b 0
)
start "" "%BIN%" "%DOC%"
exit /b 0
:failed
echo Open the included .blend in Blender 4.5 LTS or later.
echo https://www.blender.org/download/lts/4-5/
if /i not "%~1"=="--check" pause
exit /b 1
