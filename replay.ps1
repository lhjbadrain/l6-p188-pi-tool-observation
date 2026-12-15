param([ValidateSet('prepare','normal','fault','fixed','personal','all')][string]$Case = 'all')
$ErrorActionPreference = 'Stop'
$StudyRoot = $PSScriptRoot
$PowerShellExe = (Get-Process -Id $PID).Path
if ($Case -eq 'prepare') {
    & $PowerShellExe -NoProfile -File "$StudyRoot\scripts\prepare.ps1"
    exit $LASTEXITCODE
}
$Steps = @(
    @{Cases=@('normal','all'); Script='baseline.ps1'; Mode=$null; Expected=0},
    @{Cases=@('normal','all'); Script='experiment.ps1'; Mode='pair'; Expected=0},
    @{Cases=@('fault','all'); Script='experiment.ps1'; Mode='observer-red'; Expected=1},
    @{Cases=@('fixed','all'); Script='experiment.ps1'; Mode='regression'; Expected=0},
    @{Cases=@('personal','all'); Script='experiment.ps1'; Mode='personal-variant'; Expected=0},
    @{Cases=@('fixed','all'); Script='official-regression.ps1'; Mode=$null; Expected=0},
    @{Cases=@('fixed','all'); Script='check.ps1'; Mode=$null; Expected=0}
)
$Results = foreach ($step in $Steps) {
    if ($step.Cases -notcontains $Case) { continue }
    $arguments = @('-NoProfile','-File',"$StudyRoot\scripts\$($step.Script)")
    if ($step.Mode) { $arguments += @('-Mode',$step.Mode) }
    & $PowerShellExe @arguments 2>&1 | Out-Host
    $code = $LASTEXITCODE
    [ordered]@{script=$step.Script;mode=$step.Mode;expectedExit=$step.Expected;actualExit=$code;matched=($code -eq $step.Expected)}
}
$Results | ConvertTo-Json -Depth 4 | Set-Content -Encoding utf8 "$StudyRoot\evidence\replay-$Case.json"
if ($Results | Where-Object { !$_.matched }) { exit 1 }
Write-Output '重放完成；各步骤退出码符合预期（旧观测器故意失败的退出1也已核对）。'
exit 0
