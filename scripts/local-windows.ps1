param([string[]]$Targets = @('check'))
$ErrorActionPreference = 'Stop'
$repoRoot = Split-Path $PSScriptRoot -Parent
$python = Join-Path $repoRoot '.venv\Scripts\python.exe'
$bash = Join-Path $env:ProgramFiles 'Git\bin\bash.exe'
$make = (Get-Command make -ErrorAction Stop).Source
if (-not (Test-Path -LiteralPath $python)) { throw 'Create the project .venv first' }
& $make ('SHELL=' + $bash.Replace('\','/')) ('PYTHON=' + $python.Replace('\','/')) @Targets
if ($LASTEXITCODE -ne 0) { throw "GNU Make failed with exit code $LASTEXITCODE" }
