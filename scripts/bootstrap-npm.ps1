. "$PSScriptRoot\node-env.ps1"
$BootstrapCli = if ($env:L6_BOOTSTRAP_NPM_CLI) { $env:L6_BOOTSTRAP_NPM_CLI } elseif (Test-Path -LiteralPath $NpmCli) { $NpmCli } else { Join-Path (Split-Path (Get-Command npm.cmd -ErrorAction Stop).Source -Parent) 'node_modules\npm\bin\npm-cli.js' }
if (!(Test-Path -LiteralPath $BootstrapCli)) { throw '找不到用于安装局部 npm 的入口，请用 L6_BOOTSTRAP_NPM_CLI 指定 npm-cli.js。' }
& $NodeExe $BootstrapCli install --prefix "$StudyRoot\.runtime\npm" npm@10.9.4 --ignore-scripts --no-audit --no-fund 2>&1 | Tee-Object "$StudyRoot\evidence\bootstrap-npm.log"
$code = $LASTEXITCODE
"exit=$code" | Add-Content "$StudyRoot\evidence\bootstrap-npm.log"
exit $code
