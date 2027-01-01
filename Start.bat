@echo off
setlocal
title Places - Photo Library
pushd "%~dp0" || goto failed
if not exist "app.py" goto missing
py -3 -c "import sys, tkinter, venv; print(sys.version); sys.exit(sys.version_info < (3,10))"
if errorlevel 1 goto prerequisite
set "VIRTUAL_ENV=%LOCALAPPDATA%\PlacesPhotoEnv"
if exist "%VIRTUAL_ENV%\Scripts\activate.bat" goto activate
echo Preparing Places...
py -3 -m venv "%VIRTUAL_ENV%"
if errorlevel 1 goto failed
:activate
call "%VIRTUAL_ENV%\Scripts\activate.bat"
if errorlevel 1 goto failed
py -c "import os,sys; sys.exit(not os.path.samefile(sys.prefix,os.environ['VIRTUAL_ENV']))"
if errorlevel 1 goto failed
py -c "import PIL,pillow_heif,tkinter" 2>nul
if not errorlevel 1 goto run
echo Installing photo support...
py -m pip install --only-binary=:all: "Pillow>=11.2" "pillow-heif>=1.0"
if errorlevel 1 goto failed
:run
py app.py
if errorlevel 1 goto failed
popd
exit /b 0
:missing
echo Extract the complete ZIP and run Start.bat beside app.py.
goto stop
:prerequisite
echo Places needs py -3 with Python 3.10 or newer, Tcl/Tk and venv.
goto stop
:failed
echo Places could not start. Check the error above and your internet connection.
:stop
pause
exit /b 1
