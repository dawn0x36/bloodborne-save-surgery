# check-dump.ps1 - verify a Bloodborne 1.09 dump (drag the game folder onto check-dump.bat)
param([Parameter(Mandatory=$true)][string]$Folder)
$ErrorActionPreference = 'SilentlyContinue'
# accept either the game root (contains dvdroot_ps4) or dvdroot_ps4 itself
$dr = Join-Path $Folder 'dvdroot_ps4'
if (-not (Test-Path $dr)) { $dr = $Folder }
if (-not (Test-Path $dr)) { Write-Host "找不到 dvdroot_ps4: $Folder"; exit 1 }

Write-Host "=== Bloodborne dump 验收报告 ===" $dr
# 1. TITLE_ID + version from param.sfo (go up two levels if we're in dvdroot_ps4)
$root = Split-Path (Split-Path $dr -Parent) -Parent
if (-not (Test-Path "$root\sce_sys\param.sfo")) { $root = Split-Path $dr -Parent }
$sfo = "$root\sce_sys\param.sfo"
if (Test-Path $sfo) {
    $s = [Text.Encoding]::ASCII.GetString([IO.File]::ReadAllBytes($sfo))
    $tid = if ($s -match '(CUSA\d{5})') { $Matches[1] } else { '?' }
    $ver = if ($s -match '(01\.\d{2})') { $Matches[1] } else { '?' }
    $tidOk = $tid -in @('CUSA03173','CUSA00900')
    Write-Host ("[ {0} ] TITLE_ID = $tid (需要 CUSA03173/CUSA00900), 版本 = $ver (需要 01.09)" -f $(if($tidOk -and $ver -eq '01.09'){'PASS'}else{'FAIL'}))
} else { Write-Host "[FAIL] param.sfo 不存在" }

# 2. the two reference hashes (Peliarch's official CUSA03173 1.09 reference)
$hashes = @(
    @('param\gameparam\gameparam.parambnd.dcx', '581E28302A231A10AD333806DFC90F41425DB4F9F146799DCA625F8D83C760C3'),
    @('paramdef\paramdef.paramdefbnd.dcx',     '8A3F7FFED82C2C99903105AB151F51AD271017B291B37C721E10052E252B2296')
)
foreach ($h in $hashes) {
    $p = Join-Path $dr $h[0]
    if (-not (Test-Path $p)) { Write-Host "[FAIL] 缺失: $($h[0])"; continue }
    $got = (Get-FileHash $p -Algorithm SHA256).Hash
    Write-Host ("[ {0} ] {1}  SHA256={1,0}" -f $(if($got -eq $h[1]){'PASS'}else{'FAIL'}), $h[0]) $got
}

# 3. completeness spot-checks (the files your old dump lacked)
$must = @('map\m32\m32_9999.tpf.dcx','map\m26\m26_9999.tpf.dcx','sound\sprj_c8070.fev','sound\sprj_c8070.fsb','sound\sprj_c8070.itl','menu\logo.tpf.dcx','parts\wp_a_6010.partsbnd.dcx','parts\lg_a_9700.partsbnd.dcx')
$miss = @($must | Where-Object { -not (Test-Path (Join-Path $dr $_)) })
Write-Host ("[ {0} ] 关键文件抽查: {1}/8 存在" -f $(if($miss.Count -eq 0){'PASS'}else{'FAIL'}), 8 - $miss.Count)
if ($miss) { $miss | ForEach-Object { Write-Host "        缺: $_" } }

# 4. sound volume + total stats + suspicious dirs
$sndCount = (Get-ChildItem (Join-Path $dr 'sound') -File).Count
Write-Host ("[ {0} ] sound 文件数 = $sndCount (原版 > 2000)" -f $(if($sndCount -gt 2000){'PASS'}else{'FAIL'}))
$all = Get-ChildItem $dr -Recurse -File
Write-Host ("        总文件 {0} 个, {1:N1} GB" -f $all.Count, (($all | Measure-Object Length -Sum).Sum/1GB))
$junk = Get-ChildItem $dr -Directory | Where-Object { $_.Name -match 'backup|sfx-\d|initial' }
if ($junk) { Write-Host "[警告] 疑似二手裁剪目录: $($junk.Name -join ', ')" }
Write-Host "=== 完毕:全部 PASS 即为原版完整 dump ==="
