param([switch]$Cycle, [ValidateRange(15,120)][int]$Seconds=90,
      [ValidateRange(1024,65535)][int]$Port=8765)
$ErrorActionPreference="Stop"
Push-Location (Split-Path -Parent $PSScriptRoot)
try {
    $linux=@("-d","Ubuntu","--exec")
    $uid=& wsl.exe @linux id -u
    if ($LASTEXITCODE -ne 0) {throw "Ubuntu WSL unavailable"}
    if ($uid.Trim() -eq "0") {$linux+=@("/usr/sbin/runuser","-u","nobody","--")}
    $options=@("--seconds",$Seconds,"--port",$Port)
    if ($Cycle) {$options+="--cycle"}
    & wsl.exe @linux python3 -B -m gp1_demo.defense @options
    if ($LASTEXITCODE -ne 0) {throw "Session failed. Check Linux build and port."}
} finally {Pop-Location}
