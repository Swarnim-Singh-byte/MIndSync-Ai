$ErrorActionPreference = 'Stop'

$repoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$venvPython = Join-Path $repoRoot '.venv\Scripts\python.exe'
$frontendDir = Join-Path $repoRoot 'frontend'

if (-not (Test-Path $venvPython)) {
  throw "Python not found at $venvPython. Create the virtual environment first."
}

if (-not (Test-Path (Join-Path $frontendDir 'package.json'))) {
  throw "Frontend package.json not found in $frontendDir."
}

Write-Host 'Starting Flask backend on http://127.0.0.1:7860 ...'
$backend = Start-Process -FilePath $venvPython -ArgumentList 'app.py' -WorkingDirectory $repoRoot -PassThru

Write-Host 'Starting Vite frontend on http://127.0.0.1:5173 ...'
$frontend = Start-Process -FilePath 'npm.cmd' -ArgumentList @('run', 'dev', '--', '--host', '127.0.0.1', '--port', '5173') -WorkingDirectory $frontendDir -PassThru

Write-Host "Backend PID: $($backend.Id)"
Write-Host "Frontend PID: $($frontend.Id)"
Write-Host 'Press Ctrl+C to stop both processes.'

try {
  Wait-Process -Id $backend.Id, $frontend.Id
}
finally {
  foreach ($process in @($backend, $frontend)) {
    if ($process -and -not $process.HasExited) {
      Stop-Process -Id $process.Id -Force
    }
  }
}
