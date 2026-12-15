@echo off
setlocal
set "L6_DIR=%~dp0"
cd /d "%L6_DIR%"
set "L6_PWSH=C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1130-87-0_26.1130.87.0_x64__3k8sg7r9htsxt\dependencies\native\powershell\pwsh.exe"
if exist "%L6_PWSH%" (
  "%L6_PWSH%" -NoProfile -File "%L6_DIR%scripts\experiment.ps1" -Mode personal-variant
) else (
  powershell.exe -NoProfile -File "%L6_DIR%scripts\experiment.ps1" -Mode personal-variant
)
set "L6_EXIT=%ERRORLEVEL%"
echo.
echo Personal variant finished. Review the Tests summary above.
echo.
pause
endlocal & exit /b %L6_EXIT%
