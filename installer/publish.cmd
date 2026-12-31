@echo off
setlocal
cd /d "%~dp0.."
if "%~1"=="" goto usage
set "TAG=%~1"
echo(%TAG%|findstr /r /x "v[0-9][0-9]*\.[0-9][0-9]*\.[0-9][0-9]*" >nul || goto usage
set "REPO=trongnguyen13/ka-on-thi-2027"
git diff --quiet || goto dirty
git diff --cached --quiet || goto dirty
for /f %%i in ('git rev-parse HEAD') do set "LOCAL_SHA=%%i"
for /f %%i in ('gh api repos/%REPO%/commits/main --jq .sha') do set "REMOTE_SHA=%%i"
if not defined LOCAL_SHA exit /b 1
if not "%LOCAL_SHA%"=="%REMOTE_SHA%" goto dirty
git ls-files --others --exclude-standard >nul || exit /b 1
for /f "delims=" %%i in ('git ls-files --others --exclude-standard') do goto dirty
call installer\build.cmd %TAG% || exit /b 1
call installer\test.cmd || exit /b 1
set "PRIOR="
for /f "delims=" %%i in ('gh release list -R %REPO% --exclude-drafts --exclude-pre-releases --limit 100 --json tagName --jq ".[].tagName"') do (
  set "PRIOR=%%i"
  powershell.exe -NoProfile -NonInteractive -Command "if ([version]$env:TAG.Substring(1) -le [version]$env:PRIOR.Substring(1)) { exit 1 }"
  if errorlevel 1 goto usage
)
powershell.exe -NoProfile -NonInteractive -Command "$ErrorActionPreference='Stop'; Get-FileHash -Algorithm SHA256 -LiteralPath 'output/Cai-KA.exe','output/KA-2027.zip','output/ka-assistant.zip' | ForEach-Object { $_.Hash.ToLowerInvariant() + '  ' + (Split-Path -Leaf $_.Path) } | Set-Content -LiteralPath 'output/SHA256SUMS.txt' -Encoding ASCII"
if errorlevel 1 exit /b 1
gh release create %TAG% output/Cai-KA.exe output/KA-2027.zip output/ka-assistant.zip output/SHA256SUMS.txt --repo %REPO% --target %LOCAL_SHA% --latest --title "KA 2027 - %TAG%" --notes-file installer/RELEASE.md
if errorlevel 1 exit /b 1
echo Published %TAG%. To test the public update, run installer\test.cmd live
exit /b 0
:dirty
echo Commit and push all intended changes to main before publishing. Check git status.
exit /b 1
:usage
echo Choose a new, higher stable version. Example: installer\publish.cmd v1.0.1
exit /b 1
