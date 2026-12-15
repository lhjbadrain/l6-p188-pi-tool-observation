. "$PSScriptRoot\node-env.ps1"
Push-Location $StudyRoot
try {
    Set-Content -LiteralPath "$StudyRoot\evidence\typecheck.log" -Value '' -NoNewline
    & $NodeExe "$StudyRoot\vendor\pi\node_modules\typescript\bin\tsc" --noEmit -p tests/tsconfig.json 2>&1 | Tee-Object "$StudyRoot\evidence\typecheck.log" -Append
    $typeCode = $LASTEXITCODE
    "exit=$typeCode" | Add-Content "$StudyRoot\evidence\typecheck.log"
    Set-Content -LiteralPath "$StudyRoot\evidence\lint.log" -Value '' -NoNewline
    & $NodeExe "$StudyRoot\vendor\pi\node_modules\@biomejs\biome\bin\biome" check --error-on-warnings tests 2>&1 | Tee-Object "$StudyRoot\evidence\lint.log" -Append
    $lintCode = $LASTEXITCODE
    "exit=$lintCode" | Add-Content "$StudyRoot\evidence\lint.log"
} finally { Pop-Location }
if ($typeCode -ne 0 -or $lintCode -ne 0) { exit 1 }
