$ErrorActionPreference = 'Stop'
function Run-Git {
    & git @args
    if ($LASTEXITCODE -ne 0) { throw "Git failed: $args" }
}
try {
    Get-Command git -ErrorAction Stop | Out-Null
    $payload = Join-Path $PSScriptRoot 'payload'
    $manifest = Join-Path $PSScriptRoot 'sha256.txt'
    $entries = @(Get-Content -LiteralPath $manifest | ForEach-Object {
        $parts = $_ -split '  ', 2
        if ($parts.Count -ne 2) { throw 'Invalid checksum manifest' }
        [pscustomobject]@{ Hash = $parts[0]; Path = $parts[1] }
    })
    foreach ($entry in $entries) {
        $source = Join-Path $payload $entry.Path
        if ((Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash -ne $entry.Hash) { throw "Invalid source: $($entry.Path)" }
    }
    $repo = Join-Path ([System.IO.Path]::GetTempPath()) ('Campanario-Mobile-fix-' + [guid]::NewGuid().ToString('N'))
    Run-Git clone --branch main --single-branch https://github.com/nnevos/Campanario-Mobile.git $repo
    Push-Location $repo
    try {
        foreach ($entry in $entries) {
            $target = Join-Path $repo $entry.Path
            New-Item -ItemType Directory -Force -Path (Split-Path -Parent $target) | Out-Null
            Copy-Item -LiteralPath (Join-Path $payload $entry.Path) -Destination $target -Force
            if ((Get-FileHash -LiteralPath $target -Algorithm SHA256).Hash -ne $entry.Hash) { throw "Invalid copy: $($entry.Path)" }
            Run-Git -c core.autocrlf=false add -- $entry.Path
            $staged = (Run-Git rev-parse ":$($entry.Path)" | Select-Object -Last 1).Trim()
            $sourceBlob = (Run-Git hash-object --no-filters (Join-Path $payload $entry.Path) | Select-Object -Last 1).Trim()
            if ($staged -ne $sourceBlob) { throw "Git staged content differs: $($entry.Path)" }
        }
        $nav = Join-Path $repo 'apps/mobile/android/app/src/main/java/org/campanario/mobile/NativeNavigationActivity.java'
        Write-Host "Navigation Java lines: $(@(Get-Content -LiteralPath $nav).Count)"
        Run-Git diff --cached --stat
        & git diff --cached --quiet
        $diffCode = $LASTEXITCODE
        if ($diffCode -eq 1) { Run-Git commit -m 'Repair Android build and restore complete Java sources' }
        elseif ($diffCode -ne 0) { throw 'Git diff failed' }
        Run-Git push origin HEAD:main
        Run-Git fetch origin main
        $local = (Run-Git rev-parse HEAD | Select-Object -Last 1).Trim()
        $remote = (Run-Git rev-parse FETCH_HEAD | Select-Object -Last 1).Trim()
        if ($local -ne $remote) { throw 'Remote HEAD differs; check GitHub before building' }
        foreach ($entry in $entries) {
            $published = (Run-Git rev-parse "${remote}:$($entry.Path)" | Select-Object -Last 1).Trim()
            $sourceBlob = (Run-Git hash-object --no-filters (Join-Path $payload $entry.Path) | Select-Object -Last 1).Trim()
            if ($published -ne $sourceBlob) { throw "Remote content differs: $($entry.Path)" }
        }
        Write-Host "PUBLICACAO VERIFICADA: $remote" -ForegroundColor Green
        Write-Host 'Run a NEW workflow on main at https://github.com/nnevos/Campanario-Mobile/actions'
    } finally { Pop-Location }
} catch {
    Write-Host "ERRO: $_" -ForegroundColor Red
    exit 1
}
