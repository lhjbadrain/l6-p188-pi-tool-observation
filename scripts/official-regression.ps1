. "$PSScriptRoot\node-env.ps1"
Push-Location "$StudyRoot\vendor\pi\packages\agent"
try {
    & $NodeExe "$StudyRoot\vendor\pi\node_modules\vitest\dist\cli.js" --run test/agent-loop.test.ts 2>&1 | Tee-Object "$StudyRoot\evidence\official-loop-regression.log"
    $code = $LASTEXITCODE
    "exit=$code" | Add-Content "$StudyRoot\evidence\official-loop-regression.log"
} finally { Pop-Location }
exit $code
