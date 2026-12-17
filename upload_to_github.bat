@echo off
setlocal
cd /d "%~dp0"
title Upload Assignment 1 to GitHub

if not exist "02_clean_validate.js" (
  echo Put this file inside the unzipped assignment folder, next to README.md, and run it again.
  goto end
)

where git >nul 2>nul
if errorlevel 1 (
  echo Git is not installed. Get it from https://git-scm.com/download/win and run this again.
  goto end
)

set "REPO=https://github.com/bhanupriya2003/Assignment_1.git"
echo Uploading this folder to %REPO%
echo.

if not exist ".git" (
  git init || goto failed
)

git config user.name >nul 2>nul
if errorlevel 1 call :askname
git config user.email >nul 2>nul
if errorlevel 1 call :askemail

git add -A || goto failed
git diff --cached --quiet
if errorlevel 1 (
  git commit -m "MongoDB Assignment 1: library dataset, cleaning, queries and report" || goto failed
)

git branch -M main || goto failed
git remote get-url origin >nul 2>nul
if errorlevel 1 (
  git remote add origin "%REPO%" || goto failed
) else (
  git remote set-url origin "%REPO%" || goto failed
)

echo.
echo Uploading. A GitHub sign-in window may open.
git push -u origin main || goto failed
echo.
echo Done. Refresh your repository page on GitHub.
goto end

:askname
set "GNAME="
set /p "GNAME=Your name for the commit: "
git config user.name "%GNAME%"
exit /b

:askemail
set "GMAIL="
set /p "GMAIL=Your GitHub email: "
git config user.email "%GMAIL%"
exit /b

:failed
echo.
echo Something failed. Read the message above.
echo The usual causes are not being signed in as bhanupriya2003, or files already in the repository.

:end
echo.
pause
