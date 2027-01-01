@echo off
setlocal
cd /d "%~dp0.."
set "CSC=%SystemRoot%\Microsoft.NET\Framework64\v4.0.30319\csc.exe"
if not exist "%CSC%" set "CSC=%SystemRoot%\Microsoft.NET\Framework\v4.0.30319\csc.exe"
"%CSC%" /nologo /codepage:65001 /out:output\Check-KA.exe /main:KA.Tests /resource:output\version.txt,version /resource:output\KA-2027-Codex.zip,bank /r:System.dll /r:System.Core.dll /r:System.Drawing.dll /r:System.Windows.Forms.dll /r:System.IO.Compression.dll /r:System.Web.Extensions.dll /r:Microsoft.CSharp.dll installer\KA.cs installer\Tests.cs
if errorlevel 1 exit /b 1
output\Check-KA.exe %*
exit /b %errorlevel%
