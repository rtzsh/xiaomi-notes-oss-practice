param(
    [string]$ProjectRoot = "C:\Users\Lenovo\Documents\deepseek-harness\default-workspace\oss-practice\xiaomi-notes"
)

$ErrorActionPreference = "Continue"
$out = Join-Path $ProjectRoot "build\test"
New-Item -ItemType Directory -Force -Path $out | Out-Null

$junit = Join-Path $env:USERPROFILE ".m2\repository\junit\junit\4.13.2\junit-4.13.2.jar"
if (-not (Test-Path $junit)) {
    $junit = (Get-ChildItem "$env:USERPROFILE\.gradle\caches" -Recurse -Filter "junit-4.13.2.jar" |
        Where-Object { $_.Name -notmatch "sources" } | Select-Object -First 1).FullName
}
$hamcrest = (Get-ChildItem "$env:USERPROFILE\.gradle\caches\modules-2\files-2.1\org.hamcrest\hamcrest-core\1.3" `
    -Recurse -Filter "hamcrest-core-1.3.jar" | Select-Object -First 1).FullName
if (-not (Test-Path $junit) -or -not (Test-Path $hamcrest)) {
    throw "JUnit/Hamcrest jars not found"
}

$mainSources = @(
    "src\main\java\net\micode\notes\tool\PhoneNumberMatcher.java",
    "src\main\java\net\micode\notes\tool\MarkdownExporter.java",
    "src\main\java\net\micode\notes\ai\AiResult.java",
    "src\main\java\net\micode\notes\ai\LocalSummarizer.java"
)
$testSources = Get-ChildItem (Join-Path $ProjectRoot "src\test\java") -Recurse -Filter *.java |
    ForEach-Object { $_.FullName }

$files = @()
foreach ($relative in $mainSources) {
    $files += (Join-Path $ProjectRoot $relative)
}
$files += $testSources

$cp = "$junit;$hamcrest"
& javac -encoding UTF-8 -nowarn -cp $cp -d $out $files 2>&1 | Tee-Object -FilePath (Join-Path $out "compile.log")
if ($LASTEXITCODE -ne 0) {
    throw "test compilation failed"
}

$classes = @(
    "net.micode.notes.tool.PhoneNumberMatcherTest",
    "net.micode.notes.ai.LocalSummarizerTest",
    "net.micode.notes.tool.MarkdownExporterTest"
)
& java -cp "$out;$cp" org.junit.runner.JUnitCore $classes 2>&1 |
    Tee-Object -FilePath (Join-Path $out "test-report.txt")
$exit = $LASTEXITCODE
Write-Host "JUnit exit code: $exit"
exit $exit
