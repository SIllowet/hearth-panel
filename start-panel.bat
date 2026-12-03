@echo off
setlocal enabledelayedexpansion
REM ---------------------------------------------------------------------------
REM  Hearth launcher.
REM
REM  Most "Python was not found" problems are not a missing Python at all - it
REM  is installed, but the "Add Python to PATH" box was never ticked, so the
REM  plain `python` command does nothing. This looks in every normal place
REM  first. Only if Python genuinely is not on this PC does it install it -
REM  for this Windows user only, so there is no admin prompt.
REM
REM  Java, Pillow and the desktop shortcut are then fetched by Hearth itself
REM  the first time it opens. Nothing else to do by hand.
REM
REM  pythonw is preferred over python so no black console window is left behind.
REM ---------------------------------------------------------------------------
cd /d "%~dp0"

call :findpy
if defined PY goto :run

REM ------------------------------------------------- not here: install it
REM  winget is built into Windows 10 and 11 and is tried first. If it is
REM  missing, the official installer is fetched from python.org and run
REM  silently, with "Add to PATH" ticked.
echo.
echo   Hearth needs Python, and it is not on this PC yet.
echo   Installing it for you now - a minute or two, and only this once.
echo.

where winget >nul 2>&1
if not errorlevel 1 (
  winget install -e --id Python.Python.3.12 --scope user --silent --accept-package-agreements --accept-source-agreements
  call :findpy
  if defined PY goto :run
)

set "PYSETUP=%TEMP%\hearth-python-setup.exe"
powershell -NoProfile -ExecutionPolicy Bypass -Command "[Net.ServicePointManager]::SecurityProtocol='Tls12'; Invoke-WebRequest -UseBasicParsing -Uri 'https://www.python.org/ftp/python/3.12.8/python-3.12.8-amd64.exe' -OutFile $env:PYSETUP"
if exist "%PYSETUP%" (
  "%PYSETUP%" /quiet InstallAllUsers=0 PrependPath=1 Include_launcher=1 Include_test=0
  del "%PYSETUP%" >nul 2>&1
)
call :findpy
if defined PY goto :run

REM ------------------------------------------------------- still no luck
echo.
echo   Hearth could not install Python by itself.
echo.
echo   1. Go to  https://www.python.org/downloads/
echo   2. Download the big yellow "Download Python" button.
echo   3. Run it, and TICK the box that says "Add python.exe to PATH".
echo   4. Double-click this file again.
echo.
echo   It is a normal, safe install and takes about two minutes.
echo.
start "" "https://www.python.org/downloads/"
pause
exit /b 1

:run
start "" %PY% "%~dp0app.py"
exit /b 0

REM ---------------------------------------------------------------------------
REM  Sets PY to the best Python here, or leaves it empty. Looks in the folders
REM  directly as well as on PATH, because a Python installed a moment ago is
REM  not on this window's PATH yet.
REM ---------------------------------------------------------------------------
:findpy
set "PY="

REM 1. the py launcher - installed with Python by default, works without PATH
where pyw >nul 2>&1 && (set "PY=pyw -3" & exit /b 0)
where py  >nul 2>&1 && (set "PY=py -3"  & exit /b 0)
if exist "%LocalAppData%\Programs\Python\Launcher\pyw.exe" (
  set "PY="%LocalAppData%\Programs\Python\Launcher\pyw.exe" -3" & exit /b 0
)

REM 2. on PATH
where pythonw >nul 2>&1 && (set "PY=pythonw" & exit /b 0)
where python  >nul 2>&1 && (
  REM the Microsoft Store stub answers to "python" but is not Python
  python -c "import sys" >nul 2>&1 && (set "PY=python" & exit /b 0)
)

REM 3. the usual install folders, newest first
for %%R in (
  "%LocalAppData%\Programs\Python"
  "%ProgramFiles%\Python"
  "%ProgramFiles(x86)%\Python"
  "C:\"
) do (
  if exist "%%~R" (
    for /f "delims=" %%D in ('dir /b /ad /o-n "%%~R\Python3*" 2^>nul') do (
      if exist "%%~R\%%D\pythonw.exe" (set "PY="%%~R\%%D\pythonw.exe"" & exit /b 0)
      if exist "%%~R\%%D\python.exe"  (set "PY="%%~R\%%D\python.exe""  & exit /b 0)
    )
  )
)

REM 4. wherever the Microsoft Store put it - only if it is the real thing
if exist "%LocalAppData%\Microsoft\WindowsApps\python.exe" (
  "%LocalAppData%\Microsoft\WindowsApps\python.exe" -c "import sys" >nul 2>&1 && (
    set "PY="%LocalAppData%\Microsoft\WindowsApps\python.exe"" & exit /b 0
  )
)
exit /b 0
