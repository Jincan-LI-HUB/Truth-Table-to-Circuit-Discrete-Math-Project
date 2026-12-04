$ErrorActionPreference = 'Stop'
$root = (Get-Item -LiteralPath (Join-Path $PSScriptRoot '..')).FullName
$work = Join-Path $root 'audit/wo02r-build'
[void][IO.Directory]::CreateDirectory($work)
$env:TEMP = $work
$env:TMP = $work
$env:TEXMFVAR = Join-Path $work 'texmf-var'
$env:TEXMFCONFIG = Join-Path $work 'texmf-config'
$env:TEXMFHOME = Join-Path $work 'texmf-home'
$env:PYTHONIOENCODING = 'utf-8'
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:LC_ALL = 'C'
$env:SOURCE_DATE_EPOCH = '1796342400'
$env:FORCE_SOURCE_DATE = '1'
foreach ($name in 'wo02_statistics.py','wo02r_evidence.py','assemble_wo02r.py') {
    python -B (Join-Path $PSScriptRoot $name)
    if ($LASTEXITCODE) { throw "Failed: $name" }
}
Push-Location -LiteralPath (Join-Path $root 'report')
try {
    latexmk -pdf -interaction=nonstopmode -halt-on-error '-outdir=../audit/wo02r-build' '-pdflatex=pdflatex -no-shell-escape %O %S' main.tex *> (Join-Path $work 'console.txt')
    if ($LASTEXITCODE) {
        Get-Content -LiteralPath (Join-Path $work 'console.txt') -Tail 35
        throw 'ACM compilation failed'
    }
    Copy-Item -LiteralPath (Join-Path $work 'main.pdf') -Destination 'main.pdf'
    pdftotext -layout -enc UTF-8 main.pdf (Join-Path $work 'main.txt')
    if ($LASTEXITCODE) { throw 'PDF text extraction failed' }
    pdftoppm -r 120 -png main.pdf (Join-Path $work 'page')
    if ($LASTEXITCODE) { throw 'PDF page rendering failed' }
    pdfinfo main.pdf
} finally {
    Pop-Location
}
