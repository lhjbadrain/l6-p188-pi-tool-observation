param([ValidateSet('pair','observer-red','observer-green','regression','personal-variant')][string]$Mode = 'pair')
. "$PSScriptRoot\node-env.ps1"
$pattern = switch ($Mode) { 'pair' { 'pair:' }; 'regression' { 'pair:|observer requirement:|regression:|adjacent:|observer:' }; 'personal-variant' { 'variant:' }; default { 'observer requirement:' } }
$PreviousObserver = $env:L6_OBSERVER
$env:L6_OBSERVER = if ($Mode -eq 'observer-red') { 'before' } else { 'after' }
Push-Location $StudyRoot
try {
    & $NodeExe "$StudyRoot\vendor\pi\node_modules\vitest\dist\cli.js" run --config tests/vitest.config.ts --configLoader native -t $pattern 2>&1 | Tee-Object "$StudyRoot\evidence\$Mode.log"
    $code = $LASTEXITCODE
    "exit=$code" | Add-Content "$StudyRoot\evidence\$Mode.log"
} finally { Pop-Location; $env:L6_OBSERVER = $PreviousObserver }
exit $code
