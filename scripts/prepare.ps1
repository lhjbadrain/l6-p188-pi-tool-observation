$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\node-env.ps1"
$RepoPath = Join-Path $StudyRoot 'vendor\pi'
$ExpectedCommit = 'faac585884ae2c013a6b1400f3e9e77f10b34bac'
if (!(Test-Path -LiteralPath $RepoPath)) {
    New-Item -ItemType Directory -Force (Split-Path $RepoPath -Parent) | Out-Null
    & git -c http.proxy= -c https.proxy= clone --no-checkout --filter=blob:none 'https://github.com/earendil-works/pi.git' $RepoPath
    if ($LASTEXITCODE -ne 0) { throw '下载原仓库失败，尚未安装依赖。' }
    & git -C $RepoPath -c http.proxy= -c https.proxy= checkout --detach $ExpectedCommit
    if ($LASTEXITCODE -ne 0) { throw '检出固定提交失败。' }
}
$ActualCommit = & git -C $RepoPath rev-parse HEAD
if ($LASTEXITCODE -ne 0 -or $ActualCommit -ne $ExpectedCommit) { throw '现有源码提交不匹配；请另用空目录准备，不覆盖已有改动。' }
$LockHash = (Get-FileHash -LiteralPath "$RepoPath\package-lock.json" -Algorithm SHA256).Hash
if ($LockHash -ne 'C4D229AB0A1A17106C4D570F18E8406762CF0C706C21C4D07D91167D16EF535A') { throw '锁文件不匹配。' }
$PowerShellExe = (Get-Process -Id $PID).Path
if (!(Test-Path $NpmCli)) {
    & $PowerShellExe -NoProfile -File "$PSScriptRoot\bootstrap-npm.ps1"
    if ($LASTEXITCODE -ne 0) { throw '局部 npm 准备失败。' }
}
& $PowerShellExe -NoProfile -File "$PSScriptRoot\install.ps1"
exit $LASTEXITCODE
