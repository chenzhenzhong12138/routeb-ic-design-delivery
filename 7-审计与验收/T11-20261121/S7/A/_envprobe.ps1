$ErrorActionPreference='Continue'
$ws='D:/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付'
Write-Output "== WSL definitive =="
$p = 'D:/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T11-20261121/S7/A/_wslprobe.txt'
cmd /c ("wsl.exe -l -q > " + [char]34 + $p + [char]34 + " 2>&1")
if (Test-Path $p) { Get-Content $p -Raw } else { Write-Output "NO_OUTPUT_FILE" }
Write-Output "== TEMP writable =="
$t = Join-Path $env:TEMP ('s7probe_' + [guid]::NewGuid().ToString('N') + '.txt')
try { Set-Content -Path $t -Value 'ok' -Encoding ascii; Write-Output ('TEMP_OK ' + $t) } catch { Write-Output ('TEMP_FAIL ' + $_.Exception.Message) }
Write-Output "== WS writable =="
try { Set-Content -Path 'D:/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T11-20261121/S7/A/_wsprobe.txt' -Value 'ok' -Encoding ascii; Write-Output 'WS_OK' } catch { Write-Output ('WS_FAIL ' + $_.Exception.Message) }
Write-Output "== Vsim magic =="
$b=[System.IO.File]::ReadAllBytes('D:/RouteB-work/T11-20261121-S4/preflight/Vsim')[0..19]
Write-Output (($b | ForEach-Object { $_.ToString('x2') }) -join ' ')
Write-Output "== source SHAs =="
$files = @('D:/RouteB-work/T11-20261121-S4/src/combo_nano.c','D:/RouteB-work/T11-20261121-S4/src/V5_nano.c','D:/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T10-20261121/A/candidate.c','D:/RouteB-work/T11-20261121-S4/preflight/Vsim')
foreach ($f in $files) { $h=(Get-FileHash -Algorithm SHA256 -Path $f); $len=(Get-Item $f).Length; Write-Output ($len.ToString() + " " + $h.Hash.ToLower() + " " + $f) }
Write-Output "== S4 build dirs =="
Get-ChildItem 'D:/RouteB-work/T11-20261121-S4/build' -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Name
Write-Output "== patches =="
Get-FileHash -Algorithm SHA256 -Path 'D:/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T10-20261121/A/parent-to-candidate.patch','D:/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付/7-审计与验收/T11-20261121/S3/A/r1/p3-v3.patch' | ForEach-Object { $_.Hash.ToLower() + '  ' + $_.Path }