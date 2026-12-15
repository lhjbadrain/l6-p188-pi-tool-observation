. "$PSScriptRoot\node-env.ps1"
Push-Location "$StudyRoot\vendor\pi"
try {
    @("node=$(& $NodeExe --version)", "npm=$(& $NodeExe $NpmCli --version)", "child-node=$(& node --version)", "commit=$(git rev-parse HEAD)") | Set-Content "$StudyRoot\evidence\baseline-environment.txt"
    & $NodeExe $NpmCli test --workspace '@earendil-works/pi-agent-core' -- test/agent-loop.test.ts -t 'should prepare tool arguments for validation' 2>&1 | Tee-Object "$StudyRoot\evidence\official-baseline.log"
    $code = $LASTEXITCODE
    "exit=$code" | Add-Content "$StudyRoot\evidence\official-baseline.log"
} finally { Pop-Location }
exit $code
