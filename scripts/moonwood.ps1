param([switch]$AssembleOnly)
$ErrorActionPreference="Stop"
Set-Location (Split-Path $PSScriptRoot)
$env:BLENDER_USER_RESOURCES="$PWD\data\blender-user"
$blender=(Get-ChildItem data/tools/blender-4.5.*-windows-x64/blender.exe | Select-Object -First 1).FullName
if (!$AssembleOnly) {
    if (!$blender) {throw 'Portable Blender 4.5 LTS required'}
    & $blender -b -t 5 --factory-startup --python-exit-code 1 -P scripts/moonwood.py -- film save
    if ($LASTEXITCODE) {throw 'Acting shot render failed'}
    foreach ($actor in "Finn","Milo","Luna") {
        & $blender -b -t 5 --factory-startup --python-exit-code 1 -P scripts/moonwood.py -- sheet $actor
        if ($LASTEXITCODE) {throw "Sheet failed for $actor"}
    }
}
$dir="output/moonwood"
$public="apps/dashboard/public/moonwood"
New-Item -ItemType Directory -Force $public | Out-Null
foreach ($actor in "Finn","Milo","Luna") {
    ffmpeg -v error -y -start_number 0 -i "$dir/$actor-%d.png" -vf "tile=3x1" -frames:v 1 "$dir/$actor.png"
    if ($LASTEXITCODE) {throw "Missing $actor frames"}
    Copy-Item "$dir/$actor.png" $public
}
ffmpeg -hide_banner -loglevel error -y -framerate 24 -start_number 1 -i output/moonwood/final%04d.png -ss 24 -t 3 -i output/lantern-flight/score.wav -ss 24 -t 3 -i output/lantern-flight/effects.wav -filter_complex "[1:a][2:a]amix=inputs=2,volume=4,afade=t=out:st=2.65:d=0.35[a]" -map 0:v -map "[a]" -c:v h264_nvenc -preset p5 -cq 16 -b:v 0 -pix_fmt yuv420p -c:a aac -movflags +faststart output/moonwood/Finn.mp4
if ($LASTEXITCODE) {throw "Encoding failed"}
$clip=ffprobe -v error -show_streams -of json "$dir/Finn.mp4" | ConvertFrom-Json
$v=$clip.streams[0]
if ($v.width -ne 1920 -or $v.height -ne 1080 -or $v.nb_frames -ne 72 -or $clip.streams[1].codec_type -ne 'audio') {throw 'Unexpected format'}
Copy-Item "$dir/Finn.mp4" $public
Copy-Item "$dir/final0001.png" "$public/poster.png"

