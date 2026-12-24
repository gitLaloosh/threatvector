@echo off
rem Threat Vector: set up a hand test for one branch (tools/handtest/README.md). Run it from your clone, in Command Prompt:
rem   tools\handtest\handtest.cmd 090-shared-maps-page          switch to the branch; deploy the test Worker if the branch changed server\; start the page
rem   tools\handtest\handtest.cmd 090-shared-maps-page deploy   the same, and always deploy the test Worker
rem   tools\handtest\handtest.cmd main                          back to main afterwards
rem   tools\handtest\handtest.cmd main start                    back to main and start the page, to try what is merged; never deploys
rem Command Prompt reads a batch file while it runs, and git switch can rewrite this tracked file under it, so the first thing it does is
rem copy itself to %TEMP% and run that copy, passing its own folder along. Started without "call", the copy takes over and this file is
rem not read again. Keep this file's CRLF line endings (.gitattributes: *.cmd text eol=crlf).
if "%~1"=="--from-repo" goto :run
copy /y "%~f0" "%TEMP%\threatvector-handtest.cmd" >nul
if errorlevel 1 (
  echo Couldn't copy this script to %TEMP%; stopped.
  exit /b 1
)
"%TEMP%\threatvector-handtest.cmd" --from-repo "%~dp0" %*
rem reached only if the copy couldn't be started
exit /b 1

:run
setlocal EnableExtensions
rem %2 is tools\handtest\ in the clone; the repo root is two folders up
cd /d "%~2..\.."
if errorlevel 1 goto :noroot
if not exist "index.html" goto :noroot
if "%~3"=="" goto :usage
set "BR=%~3"

echo.
echo == Checking for uncommitted changes
git diff --quiet
if errorlevel 1 goto :dirty
git diff --cached --quiet
if errorlevel 1 goto :dirty

echo == Fetching, then switching to %BR%
git fetch origin
if errorlevel 1 goto :fail
git switch "%BR%"
if errorlevel 1 goto :fail
git pull --ff-only
if errorlevel 1 goto :fail
for /f %%c in ('git rev-parse --short HEAD') do set "SHA=%%c"

set "DEPLOY=no"
if /i not "%BR%"=="main" goto :branch
if /i "%~4"=="start" goto :page
echo.
echo == Back on main at %SHA%. You can close the page's server window.
echo    To try the page as it is on main:  tools\handtest\handtest.cmd main start
goto :eof

:branch
if /i "%~4"=="deploy" set "DEPLOY=yes"
git diff --quiet origin/main...HEAD -- server
if errorlevel 1 set "DEPLOY=yes"

if "%DEPLOY%"=="yes" (
  if not exist "server\node_modules\wrangler" (
    echo.
    echo Wrangler isn't installed in server\ yet. Once, in Command Prompt:
    echo   cd server
    echo   npm init -y
    echo   npm install --save-dev wrangler
    echo   npx wrangler login
    goto :fail
  )
  echo == Deploying the test Worker
  pushd server
  call npx wrangler deploy --env test
  if errorlevel 1 (
    popd
    goto :fail
  )
  popd
) else (
  echo == server\ unchanged on this branch: the test Worker stays as it is
)

:page
set "PY="
where python >nul 2>nul && set "PY=python"
if not defined PY where py >nul 2>nul && set "PY=py"
if not defined PY (
  echo Python wasn't found: start the page's server yourself with  python -m http.server 8000
  goto :fail
)
netstat -ano | findstr /r /c:":8000 .*LISTENING" >nul
if errorlevel 1 (
  echo == Starting the page's server on http://localhost:8000 in its own window
  start "Threat Vector page - localhost:8000 - close this window to stop it" cmd /k %PY% -m http.server 8000
  timeout /t 2 /nobreak >nul
) else (
  echo == The page's server is already running on port 8000; it now serves %BR%'s files
)

start "" "http://localhost:8000/"

echo.
echo == Ready: %BR% at %SHA%, test Worker deployed: %DEPLOY%
echo    The page:                http://localhost:8000/
echo    Server hand test page:   http://localhost:8000/tools/handtest/handtest.html  (open it in the tab you logged in with)
echo    Afterwards:              tools\handtest\handtest.cmd main
goto :eof

:usage
echo Usage: tools\handtest\handtest.cmd ^<branch^> [deploy]
echo    or: tools\handtest\handtest.cmd main [start]
exit /b 1

:noroot
echo index.html isn't two folders up from this script: run it from tools\handtest\ in your clone.
exit /b 1

:dirty
echo.
echo You have uncommitted changes; commit or stash them first:
git status --short
exit /b 1

:fail
echo.
echo Stopped: see the message above.
exit /b 1
