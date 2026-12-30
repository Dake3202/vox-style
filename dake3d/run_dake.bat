@echo off
setlocal enabledelayedexpansion
rem DAKE 3D STUDIO launcher. Usage: run_dake.bat [still^|video^|blend] [options]
cd /d "%~dp0"
set "BLENDER="
where blender >nul 2>nul && set "BLENDER=blender"
if not defined BLENDER (
  for /d %%D in ("%ProgramFiles%\Blender Foundation\Blender*") do if exist "%%D\blender.exe" set "BLENDER=%%D\blender.exe"
)
if not defined BLENDER (
  echo Blender was not found. Install it from https://www.blender.org/download/
  pause
  exit /b 1
)
echo Using: !BLENDER!
"!BLENDER!" --version
set "ARGS=%*"
if not defined ARGS set "ARGS=still"
"!BLENDER!" -b --factory-startup --python-exit-code 1 -P "%~dp0run.py" -- !ARGS!
if errorlevel 1 (
  echo Something went wrong. Read the messages above.
  pause
  exit /b 1
)
explorer "%~dp0output"
