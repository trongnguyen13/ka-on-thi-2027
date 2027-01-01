@echo off
setlocal
cd /d "%~dp0.."
if "%~1"=="" goto usage
set "TAG=%~1"
echo(%TAG%|findstr /r /x "v[0-9][0-9]*\.[0-9][0-9]*\.[0-9][0-9]*" >nul || goto usage
set "CSC=%SystemRoot%\Microsoft.NET\Framework64\v4.0.30319\csc.exe"
if not exist "%CSC%" set "CSC=%SystemRoot%\Microsoft.NET\Framework\v4.0.30319\csc.exe"
if not exist output mkdir output
>output\version.txt echo %TAG%
git show HEAD:installer/Cai-KA.command >output\Cai-KA.command
if errorlevel 1 exit /b 1
rem Only pre-3.4 launchers use the legacy seven-skill archive.
git archive --format=zip --output=output/KA-2027.zip HEAD -- .agents/skills/ka-anh .agents/skills/ka-assistant .agents/skills/ka-cand .agents/skills/ka-dia .agents/skills/ka-planner .agents/skills/ka-su .agents/skills/ka-van ChatGPT BAT-DAU.md Doi-chieu-nguon.csv Hoc-va-tu-kiem.html KA.py Kiem-tra.html Mo-KA.cmd Ngan-hang.md README.md Theo-doi-trang.csv
if errorlevel 1 exit /b 1
git archive --format=zip --output=output/KA-2027-Codex.zip HEAD -- .agents/skills/ka-anh .agents/skills/ka-assistant .agents/skills/ka-cand .agents/skills/ka-dia .agents/skills/ka-planner .agents/skills/ka-su .agents/skills/ka-van .agents/skills/ka-toan ChatGPT BAT-DAU.md Doi-chieu-nguon.csv Hoc-va-tu-kiem.html KA.py Kiem-tra.html Mo-KA.cmd Ngan-hang.md README.md Theo-doi-trang.csv
if errorlevel 1 exit /b 1
git archive --format=zip --output=output/KA-2027-Offline.zip HEAD -- .agents/skills/ka-anh .agents/skills/ka-assistant .agents/skills/ka-cand .agents/skills/ka-dia .agents/skills/ka-planner .agents/skills/ka-su .agents/skills/ka-van ChatGPT BAT-DAU.md Doi-chieu-nguon.csv Hoc-va-tu-kiem.html KA.py Kiem-tra.html Mo-KA.cmd Ngan-hang.md README.md Theo-doi-trang.csv .agents/skills/ka-toan De-goc.html De-Toan De-Van De-Anh De-Su De-Dia
if errorlevel 1 exit /b 1

git -c core.autocrlf=false archive --format=zip --prefix=ka-toan/ --output=output/ka-toan.zip HEAD:.agents/skills/ka-toan
if errorlevel 1 exit /b 1
git archive --format=zip --prefix=ka-assistant/ --output=output/ka-assistant.zip HEAD -- SKILL.md ChatGPT
if errorlevel 1 exit /b 1
"%CSC%" /nologo /optimize+ /target:winexe /codepage:65001 /out:output\Cai-KA.exe /resource:output\version.txt,version /resource:output\KA-2027-Codex.zip,bank /r:System.dll /r:System.Core.dll /r:System.Drawing.dll /r:System.Windows.Forms.dll /r:System.IO.Compression.dll /r:System.Web.Extensions.dll /r:Microsoft.CSharp.dll installer\KA.cs
if errorlevel 1 exit /b 1
echo Built output\Cai-KA.exe output\Cai-KA.command and output\KA-2027-Codex.zip for %TAG%
exit /b 0
:usage
echo Usage: installer\build.cmd v1.0.0
exit /b 1
