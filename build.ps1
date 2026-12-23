$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
New-Item -ItemType Directory -Force build | Out-Null
kmc build source/ald_hangul26.kmn -o build/ald_hangul26.kmx
if ($LASTEXITCODE -ne 0) { throw 'Keyboard compilation failed' }
foreach ($ext in @('kmx','js','kvk')) { if (!(Test-Path "build/ald_hangul26.$ext")) { throw "Missing $ext" } }
kmc build source/ald_hangul26.kps -o build/ald_hangul26.kmp
if ($LASTEXITCODE -ne 0 -or !(Test-Path 'build/ald_hangul26.kmp')) { throw 'Package compilation failed' }
Write-Host 'Built: build/ald_hangul26.kmp'
