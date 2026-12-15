. "$PSScriptRoot\node-env.ps1"
Push-Location "$StudyRoot\vendor\pi"
try {
    & $NodeExe $NpmCli ci --ignore-scripts --no-audit --no-fund 2>&1 | Tee-Object "$StudyRoot\evidence\npm-ci.log"
    $code = $LASTEXITCODE
    "exit=$code" | Add-Content "$StudyRoot\evidence\npm-ci.log"
} finally { Pop-Location }
exit $code
