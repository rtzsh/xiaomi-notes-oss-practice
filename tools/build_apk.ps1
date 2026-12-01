param(
    [string]$ProjectRoot = "C:\Users\Lenovo\Documents\deepseek-harness\default-workspace\oss-practice\xiaomi-notes",
    [string]$Sdk = "D:\SDK",
    [string]$OutDir = "build\outputs\apk",
    [string]$Variant = "debug"
)

# Native tools write diagnostics to stderr; keep that from aborting the script
# and rely on $LASTEXITCODE checks instead.
$ErrorActionPreference = "Continue"
$bt = Join-Path $Sdk "build-tools\36.0.0"
$platformJar = Join-Path $Sdk "platforms\android-36\android.jar"
# The app still uses the removed Apache HttpClient API. On API 28+ the platform
# exposes it through the optional org.apache.http.legacy library, so compile
# against it and declare <uses-library> instead of bundling it.
$legacyHttp = Join-Path $Sdk "platforms\android-36\optional\org.apache.http.legacy.jar"
$compileCp = "$platformJar;$legacyHttp"
$src = Join-Path $ProjectRoot "src\main"
$work = Join-Path $ProjectRoot "build\manual"
$gen = Join-Path $work "gen"
$classes = Join-Path $work "classes"
$out = Join-Path $ProjectRoot $OutDir

Write-Host "==> clean"
if (Test-Path $work) { Remove-Item $work -Recurse -Force }
New-Item -ItemType Directory -Force -Path $gen, $classes, $out | Out-Null

Write-Host "==> aapt2 compile"
$resZip = Join-Path $work "res.zip"
& (Join-Path $bt "aapt2.exe") compile --dir (Join-Path $src "res") -o $resZip
if ($LASTEXITCODE -ne 0) { throw "aapt2 compile failed" }

Write-Host "==> prepare manifest"
# aapt2 requires a package attribute; AGP injects it from the namespace. Keep the
# repository manifest AGP-compatible and inject it into a build copy.
$manifestSrc = Join-Path $src "AndroidManifest.xml"
$manifestBuild = Join-Path $work "AndroidManifest.xml"
$manifestText = [System.IO.File]::ReadAllText($manifestSrc)
$manifestText = $manifestText -replace '<manifest xmlns:android="http://schemas.android.com/apk/res/android">',
    '<manifest xmlns:android="http://schemas.android.com/apk/res/android" package="net.micode.notes">'
[System.IO.File]::WriteAllText($manifestBuild, $manifestText, (New-Object System.Text.UTF8Encoding($false)))

Write-Host "==> aapt2 link"
$baseApk = Join-Path $work "base.apk"
& (Join-Path $bt "aapt2.exe") link -o $baseApk -I $platformJar `
    --manifest $manifestBuild `
    --min-sdk-version 23 --target-sdk-version 28 --version-code 1 --version-name 1.0 `
    --java $gen -R $resZip --auto-add-overlay
if ($LASTEXITCODE -ne 0) { throw "aapt2 link failed" }

Write-Host "==> javac"
$sources = New-Object System.Collections.Generic.List[string]
Get-ChildItem (Join-Path $src "java") -Recurse -Filter *.java | ForEach-Object { $sources.Add($_.FullName) }
Get-ChildItem $gen -Recurse -Filter *.java | ForEach-Object { $sources.Add($_.FullName) }
$srcList = Join-Path $work "sources.txt"
[System.IO.File]::WriteAllLines($srcList, $sources, (New-Object System.Text.UTF8Encoding($false)))
& javac -encoding UTF-8 --release 8 -nowarn -cp $compileCp -d $classes "@$srcList" 2>&1 | Tee-Object -FilePath (Join-Path $work "javac.log")
if ($LASTEXITCODE -ne 0) { throw "javac failed, see build\manual\javac.log" }

Write-Host "==> d8"
$classJar = Join-Path $work "classes.jar"
& jar --create --file $classJar -C $classes .
$dexDir = Join-Path $work "dex"
New-Item -ItemType Directory -Force -Path $dexDir | Out-Null
& (Join-Path $bt "d8.bat") --min-api 23 --lib $platformJar --lib $legacyHttp --output $dexDir $classJar 2>&1 | Tee-Object -FilePath (Join-Path $work "d8.log")
if ($LASTEXITCODE -ne 0) { throw "d8 failed" }

Write-Host "==> package"
$unsigned = Join-Path $work "unsigned.apk"
Copy-Item $baseApk $unsigned -Force
Add-Type -AssemblyName System.IO.Compression
Add-Type -AssemblyName System.IO.Compression.FileSystem
$zip = [System.IO.Compression.ZipFile]::Open($unsigned, [System.IO.Compression.ZipArchiveMode]::Update)
$entry = $zip.CreateEntry("classes.dex", [System.IO.Compression.CompressionLevel]::Optimal)
$es = $entry.Open()
$fs = [System.IO.File]::OpenRead((Join-Path $dexDir "classes.dex"))
$fs.CopyTo($es)
$fs.Close(); $es.Close(); $zip.Dispose()

Write-Host "==> zipalign"
$aligned = Join-Path $work "aligned.apk"
& (Join-Path $bt "zipalign.exe") -f 4 $unsigned $aligned
if ($LASTEXITCODE -ne 0) { throw "zipalign failed" }

Write-Host "==> sign"
$ks = Join-Path $env:USERPROFILE ".android\debug.keystore"
$final = Join-Path $out "xiaomi-notes-$Variant.apk"
& (Join-Path $bt "apksigner.bat") sign --ks $ks --ks-pass pass:android --key-pass pass:android `
    --ks-key-alias androiddebugkey --out $final $aligned
if ($LASTEXITCODE -ne 0) { throw "apksigner failed" }

Write-Host "==> done: $final"
Get-Item $final | Select-Object FullName, Length
