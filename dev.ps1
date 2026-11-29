<#
.SYNOPSIS
  Gera e sobe o site do portfólio para desenvolvimento local numa janela minimizada.

.DESCRIPTION
  Gera o site (build.py) e serve dist/ em http://localhost:8080 (abre o navegador).
  Para encerrar: feche a janela minimizada (ou use -Stop).

.EXAMPLE
  .\dev.ps1
  .\dev.ps1 -SitePort 8080
  .\dev.ps1 -Stop
#>
param(
    [int]$SitePort = 8080,
    [switch]$NoBrowser,
    [switch]$Stop
)

$ErrorActionPreference = "Stop"
$root = $PSScriptRoot
$py = Join-Path $root ".venv\Scripts\python.exe"

if ($Stop) {
    $ours = Get-CimInstance Win32_Process | Where-Object {
        $_.ProcessId -ne $PID -and $_.CommandLine -and
        ($_.CommandLine.StartsWith("`"$py`" ") -or $_.CommandLine.StartsWith("$py ")) -and
        ($_.CommandLine -match "-m http\.server $SitePort\b")
    }
    if (-not $ours) { "nada para encerrar (site na porta $SitePort não encontrado)"; return }
    foreach ($p in $ours) {
        Stop-Process -Id $p.ProcessId -Force -ErrorAction SilentlyContinue
        "encerrado: pid $($p.ProcessId)  $($p.CommandLine.Replace($py, 'python'))"
    }
    return
}

if (-not (Test-Path $py)) {
    throw "Não achei $py. Crie o venv: python -m venv .venv; .venv\Scripts\python -m pip install -r requirements-build.txt"
}

& $py (Join-Path $root "build.py")
if ($LASTEXITCODE -ne 0) { throw "O site não foi gerado: corrija o conteúdo indicado acima." }
Start-Process -FilePath $py -WorkingDirectory $root -WindowStyle Minimized `
    -ArgumentList "-m", "http.server", $SitePort, "--directory", (Join-Path $root "dist")

"Site: http://localhost:$SitePort/"
if (-not $NoBrowser) { Start-Process "http://localhost:$SitePort/" }
