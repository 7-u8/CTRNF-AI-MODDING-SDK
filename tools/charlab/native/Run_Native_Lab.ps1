param(
    [string]$Python = (Join-Path $env:USERPROFILE 'AppData\Local\Programs\Python\Python312\python.exe'),
    [string]$Blender = (Join-Path $env:USERPROFILE 'Downloads\MODELS\blender.exe'),
    [string]$SkinMaker = (Join-Path $env:USERPROFILE 'Downloads\CTR_NF_Skin_Maker-1.23.4\CTR_NF_Skin_Maker'),
    [switch]$Extract,
    [switch]$Video
)

$ErrorActionPreference = 'Stop'
$game = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$project = Join-Path $game 'Heimerdinger'
$data = Join-Path $PSScriptRoot 'data'
$review = Join-Path $PSScriptRoot 'review'
$v2 = Join-Path $project 'Heimerdinger_V2_USA_121.zip'
$v3 = Join-Path $PSScriptRoot 'Heimerdinger_V3_Motion_Candidate.zip'

function Invoke-Python([string]$Script, [string[]]$Arguments) {
    & $Python -B (Join-Path $PSScriptRoot $Script) @Arguments
    if ($LASTEXITCODE) { throw "$Script exited with code $LASTEXITCODE" }
}

if ($Extract -or !(Test-Path -LiteralPath (Join-Path $data 'provenance.json'))) {
    $extractArgs = @('--game', $game, '--skinmaker', $SkinMaker, '--package', $v2, '--out', $data)
    Invoke-Python 'extract_reference.py' $extractArgs
    if (Test-Path -LiteralPath $v3) {
        Invoke-Python 'extract_reference.py' ($extractArgs + @('--candidate', $v3))
    }
}

Invoke-Python 'kart_dimensions.py' @($data)
New-Item -ItemType Directory -Path $review -Force | Out-Null
$tags = @('babycrash', 'babycoco', 'polar', 'pura', 'v2')
if (Test-Path -LiteralPath (Join-Path $data 'v3.npz')) {
    Invoke-Python 'secondary_motion.py' @($data, $review)
    $tags += 'v3'
}
Invoke-Python 'measure_reference.py' (@($data, (Join-Path $review 'measurements.json')) + $tags)

$build = Join-Path $PSScriptRoot 'build_reference.py'
& $Blender -b --factory-startup --python-exit-code 4 -P $build -- --data $data --out $review --resolution 384 --render
if ($LASTEXITCODE) { throw "Blender scene generation exited with code $LASTEXITCODE" }

if ($tags -contains 'v3') {
    $reviewArgs = @($review)
    if ($Video) {
        $scene = Join-Path $review 'CTRNF_Heimerdinger_Native_Reference.blend'
        $motion = Join-Path $review 'motion_frames'
        & $Blender -b --factory-startup $scene --python-exit-code 4 -P (Join-Path $PSScriptRoot 'render_motion.py') -- $motion
        if ($LASTEXITCODE) { throw "Blender motion preview exited with code $LASTEXITCODE" }
        $reviewArgs += '--video'
    }
    Invoke-Python 'compose_review.py' $reviewArgs
}
