<#
  PATAPON 1+2 REPLAY — беларускі пераклад: усталёўшчык / Belarusian translation installer.
  powershell -NoProfile -ExecutionPolicy Bypass -File patch.ps1 -Action Install|Remove|Check [-GamePath "<тэчка гульні>"] [-Quiet]

  Файлы гульні не мяняюцца, толькі дадаюцца новыя (тэчка files\ гэтага архіву).
  Сьпіс дададзенага — BepInEx\plugins\PataponBelarusian\installed.txt; Remove выдаляе толькі яго.
#>
param(
    [ValidateSet('Install','Remove','Check')][string]$Action = 'Install',
    [string]$GamePath = '',
    [switch]$Quiet
)
$ErrorActionPreference = 'Stop'
$AppId = '2383200'
$GameDirName = 'PATAPON12_REPLAY'
$Exe = 'PATAPON12_REPLAY.exe'
$Files = Join-Path $PSScriptRoot 'files'
$Own = 'BepInEx\plugins\PataponBelarusian'
$Utf8 = New-Object System.Text.UTF8Encoding($false)

function Say([string]$be, [string]$en) { if (-not $Quiet) { Write-Host $be; if ($en) { Write-Host ('  ' + $en) -ForegroundColor DarkGray } } }
function IsGame([string]$p) { return $p -and (Test-Path -LiteralPath (Join-Path $p $Exe)) -and (Test-Path -LiteralPath (Join-Path $p 'PATAPON12_REPLAY_Data')) }

function FindGame {
    # 1) архіў распакаваны ў тэчку гульні
    $d = $PSScriptRoot
    while ($d) { if (IsGame $d) { return $d }; $p = Split-Path -Parent $d; if (-not $p -or $p -eq $d) { break }; $d = $p }
    # 2) бібліятэкі Steam
    $libs = @()
    foreach ($key in 'HKCU:\Software\Valve\Steam','HKLM:\SOFTWARE\WOW6432Node\Valve\Steam','HKLM:\SOFTWARE\Valve\Steam') {
        try { $v = Get-ItemProperty -Path $key -ErrorAction Stop; foreach ($n in 'SteamPath','InstallPath') { if ($v.$n) { $libs += ($v.$n -replace '/','\') } } } catch {}
    }
    foreach ($s in @($libs)) {
        $vdf = Join-Path $s 'steamapps\libraryfolders.vdf'
        if (Test-Path -LiteralPath $vdf) {
            foreach ($m in [regex]::Matches((Get-Content -LiteralPath $vdf -Raw -Encoding UTF8), '"path"\s+"([^"]+)"')) { $libs += ($m.Groups[1].Value -replace '\\\\','\') }
        }
    }
    foreach ($l in ($libs | Select-Object -Unique)) {
        $acf = Join-Path $l "steamapps\appmanifest_$AppId.acf"
        $dir = $GameDirName
        if (Test-Path -LiteralPath $acf) { $m = [regex]::Match((Get-Content -LiteralPath $acf -Raw -Encoding UTF8), '"installdir"\s+"([^"]+)"'); if ($m.Success) { $dir = $m.Groups[1].Value } }
        $c = Join-Path $l "steamapps\common\$dir"
        if (IsGame $c) { return $c }
    }
    # 3) тыповыя месцы на ўсіх дысках
    foreach ($drv in (Get-PSDrive -PSProvider FileSystem | ForEach-Object { $_.Root })) {
        foreach ($sub in 'SteamLibrary\steamapps\common','Steam\steamapps\common','Program Files (x86)\Steam\steamapps\common','Games\Steam\steamapps\common') {
            $c = Join-Path $drv (Join-Path $sub $GameDirName); if (IsGame $c) { return $c }
        }
    }
    return $null
}
function AskFolder {
    if ($Quiet) { return $null }
    try {
        Add-Type -AssemblyName System.Windows.Forms
        $dlg = New-Object System.Windows.Forms.FolderBrowserDialog
        $dlg.Description = 'Пакажыце тэчку гульні PATAPON 1+2 REPLAY (дзе ляжыць «PATAPON12_REPLAY.exe»)'
        if ($dlg.ShowDialog() -eq 'OK') { return $dlg.SelectedPath }
    } catch {}
    return $null
}

if ($GamePath) { $GamePath = $GamePath.Trim('"') } else { $GamePath = FindGame }
if (-not (IsGame $GamePath) -and $Action -ne 'Check') { Say 'Ня знайшлося гульні аўтаматычна.' 'Game folder not found automatically.'; $GamePath = AskFolder }
if (-not (IsGame $GamePath)) { Say 'Тэчка гульні ня знойдзеная. Нічога ня зьменена.' 'Game folder not found. Nothing was changed.'; exit 2 }
$Game = [IO.Path]::GetFullPath($GamePath).TrimEnd('\')
$Manifest = Join-Path $Game "$Own\installed.txt"
Say "Гульня: $Game"

function ReadManifest { if (Test-Path -LiteralPath $Manifest) { return @([IO.File]::ReadAllLines($Manifest, $Utf8) | Where-Object { $_ }) } return @() }
function GameRunning { return [bool](Get-Process -Name 'PATAPON12_REPLAY' -ErrorAction SilentlyContinue | Where-Object { $_.Path -and $_.Path -ieq (Join-Path $Game $Exe) }) }
function RemoveIfEmpty([string]$rel) {
    $d = Join-Path $Game $rel
    if ((Test-Path -LiteralPath $d) -and -not (Get-ChildItem -LiteralPath $d -Force)) { Remove-Item -LiteralPath $d -Force }
}

try {
    switch ($Action) {
    'Check' {
        $list = ReadManifest
        $lost = @($list | Where-Object { -not (Test-Path -LiteralPath (Join-Path $Game $_)) })
        if ($list.Count -and -not $lost.Count) { Say 'Пераклад УСТАЛЯВАНЫ.' 'Translation is INSTALLED.'; exit 0 }
        Say 'Пераклад не ўсталяваны або пашкоджаны: запусьціце Install.bat.' 'Translation is not installed or is damaged: run Install.bat.'; exit 1
    }
    'Remove' {
        if (GameRunning) { Say 'Спачатку закрыйце гульню.' 'Close the game first.'; exit 3 }
        $list = ReadManifest
        if (-not $list.Count) { Say 'Перакладу ў гэтай тэчцы няма.' 'The translation is not installed here.'; exit 1 }
        $ownRx = '^' + [regex]::Escape($Own + '\')
        # чужыя плагіны? тады загрузчык BepInEx застаецца
        $others = @()
        foreach ($d in 'BepInEx\plugins','BepInEx\patchers') {
            $p = Join-Path $Game $d
            if (Test-Path -LiteralPath $p) { $others += @(Get-ChildItem -LiteralPath $p -Recurse -File -Force | ForEach-Object { $_.FullName.Substring($Game.Length + 1) } | Where-Object { $_ -notmatch $ownRx }) }
        }
        $loaderOurs = @($list | Where-Object { $_ -notmatch $ownRx }).Count -gt 0
        $dropLoader = $loaderOurs -and -not $others.Count
        foreach ($f in $list) {
            if ($f -match $ownRx -or $dropLoader) { $p = Join-Path $Game $f; if (Test-Path -LiteralPath $p) { Remove-Item -LiteralPath $p -Force } }
        }
        foreach ($f in 'BepInEx\config\by.mashninski.patapon.cfg', "$Own\installed.txt") {
            $p = Join-Path $Game $f; if (Test-Path -LiteralPath $p) { Remove-Item -LiteralPath $p -Force }
        }
        foreach ($d in "$Own\data\images","$Own\data\fonts","$Own\data",$Own) { RemoveIfEmpty $d }
        if ($dropLoader) {
            # тое, што BepInEx стварае сам
            foreach ($f in 'BepInEx\LogOutput.log','BepInEx\ErrorLog.log','BepInEx\config\BepInEx.cfg') {
                $p = Join-Path $Game $f; if (Test-Path -LiteralPath $p) { Remove-Item -LiteralPath $p -Force }
            }
            foreach ($f in 'BepInEx\interop','BepInEx\unity-libs','BepInEx\cache') {
                $p = Join-Path $Game $f; if (Test-Path -LiteralPath $p) { Remove-Item -LiteralPath $p -Recurse -Force }
            }
            # падтэчкі, што засталіся пустыя пасьля файлаў са сьпісу
            foreach ($d in ($list | ForEach-Object { Split-Path -Parent $_ } | Where-Object { $_ } | Sort-Object -Unique | Sort-Object Length -Descending)) { RemoveIfEmpty $d }
            foreach ($d in 'BepInEx\plugins','BepInEx\patchers','BepInEx\config','BepInEx\cache','BepInEx\core','BepInEx') { RemoveIfEmpty $d }
        }
        Say 'Пераклад выдалены, гульня зноў такая, як была. Захаваньні не чапаліся.' 'Translation removed. Your saves were not touched.'
        if ($loaderOurs -and $others.Count) { Say 'BepInEx пакінуты: ім карыстаюцца іншыя мадыфікацыі.' 'BepInEx was kept because other mods use it.' }
        exit 0
    }
    default {
        if (GameRunning) { Say 'Спачатку закрыйце гульню.' 'Close the game first.'; exit 3 }
        if (-not (Test-Path -LiteralPath (Join-Path $Files "$Own\PataponBelarusian.dll"))) { Say 'Архіў распакаваны ня цалкам: няма тэчкі files.' 'The archive was not fully extracted: the "files" folder is missing.'; exit 4 }
        $list = New-Object System.Collections.Generic.List[string]
        foreach ($f in (ReadManifest)) { $list.Add($f) }
        # чужы BepInEx не перапісваем
        $foreign = (Test-Path -LiteralPath (Join-Path $Game 'BepInEx\core\BepInEx.Unity.IL2CPP.dll')) -and -not ($list -contains 'BepInEx\core\BepInEx.Unity.IL2CPP.dll')
        $todo = foreach ($f in (Get-ChildItem -LiteralPath $Files -Recurse -File -Force)) {
            $rel = $f.FullName.Substring($Files.Length + 1)
            $mine = $rel.StartsWith($Own + '\')
            if ($foreign -and -not $mine) { continue }
            if (-not $mine -and -not ($list -contains $rel) -and (Test-Path -LiteralPath (Join-Path $Game $rel))) {
                Say "У тэчцы ўжо ёсьць чужы файл $rel. Нічога ня зьменена." "A file from another mod is in the way: $rel. Nothing was changed."; exit 5
            }
            [pscustomobject]@{ Src = $f.FullName; Rel = $rel }
        }
        foreach ($t in $todo) { if (-not $list.Contains($t.Rel)) { $list.Add($t.Rel) } }
        New-Item -ItemType Directory -Force -Path (Join-Path $Game $Own) | Out-Null
        [IO.File]::WriteAllLines($Manifest, $list, $Utf8)   # спачатку сьпіс: пры збоі Remove усё прыбярэ
        foreach ($t in $todo) {
            $dst = Join-Path $Game $t.Rel
            New-Item -ItemType Directory -Force -Path (Split-Path -Parent $dst) | Out-Null
            Copy-Item -LiteralPath $t.Src -Destination $dst -Force
        }
        Say ''
        Say 'Гатова! Запускайце гульню праз Steam, як звычайна.' 'Done! Start the game from Steam as usual.'
        Say 'Першы запуск доўжыцца на хвіліну-дзьве даўжэй і патрабуе інтэрнэту: рыхтуецца загрузчык.' 'The first start takes a minute or two longer and needs internet: the mod loader is being prepared.'
        Say 'Мова гульні мусіць быць «English»: пераклад займае месца ангельскай.' 'Keep the game language set to English: the translation replaces it.'
        exit 0
    }
    }
} catch {
    Say ("Памылка: " + $_.Exception.Message) 'Error. If access was denied, right-click the .bat file and choose "Run as administrator".'
    exit 9
}
