$ErrorActionPreference = 'Stop'
$StudyRoot = Split-Path $PSScriptRoot -Parent
$BundledNode = 'C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1130-87-0_26.1130.87.0_x64__3k8sg7r9htsxt\dependencies\node\bin\node.exe'
$NodeExe = if ($env:L6_NODE_EXE) { $env:L6_NODE_EXE } elseif (Test-Path $BundledNode) { $BundledNode } else { (Get-Command node -ErrorAction Stop).Source }
if (!(Test-Path -LiteralPath $NodeExe)) { throw 'Node 路径无效，请用 L6_NODE_EXE 指定 Node 22.19+。' }
$NodeVersion = [version]((& $NodeExe --version).TrimStart('v'))
if ($NodeVersion -lt [version]'22.19.0') { throw '需要 Node 22.19+；请通过 L6_NODE_EXE 指定独立运行环境。' }
$NodeDir = Split-Path $NodeExe -Parent
$env:PATH = "$NodeDir;$StudyRoot\.runtime\npm\node_modules\npm\bin;$env:PATH"
$env:npm_config_cache = "$StudyRoot\.runtime\npm-cache"
$env:npm_config_update_notifier = 'false'
$NpmCli = "$StudyRoot\.runtime\npm\node_modules\npm\bin\npm-cli.js"
