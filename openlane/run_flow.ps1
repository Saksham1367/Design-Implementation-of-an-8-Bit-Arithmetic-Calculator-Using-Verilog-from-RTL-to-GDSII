# The complete OpenLane RTL-to-GDSII flow  --  about 7 minutes 32 seconds.
#
# This is the real thing: all 41 steps, synthesis through floorplanning,
# placement, CTS, routing, parasitic extraction, STA, DRC, LVS and GDSII
# stream-out. It writes to the tag `viva_full`, so the run1 and run2
# directories that the report quotes are left untouched.
#
# -ignore_mismatches is required: the installed PDK was built with Magic
# 291ba962... while this image expects 8b3bb1ae..., and the flow aborts
# without it.

# Paths come from the environment so this runs on any machine.
# Override either before running if your layout differs:
#   $env:OPENLANE_ROOT = "D:\tools\OpenLane"
#   $env:PDK_ROOT      = "D:\pdks\sky130"
$OL  = if ($env:OPENLANE_ROOT) { $env:OPENLANE_ROOT }
       else { Join-Path $HOME "Desktop\OpenLane" }
$PDK = if ($env:PDK_ROOT) { $env:PDK_ROOT }
       else { Join-Path $HOME ".volare\volare\sky130\versions\0fe599b2afb6708d281543108caf8310912f54af" }
if (-not (Test-Path $OL))  { throw "OpenLane not found at $OL  (set `$env:OPENLANE_ROOT)" }
if (-not (Test-Path $PDK)) { throw "SKY130 PDK not found at $PDK  (set `$env:PDK_ROOT)" }
$IMG  = "ghcr.io/the-openroad-project/openlane:ff5509f65b17bfa4068d5336495ab1718987ff69"
$INNER = "cd /openlane && ./flow.tcl -design calculator_8bit -tag viva_full -overwrite -ignore_mismatches"

Write-Host ""
Write-Host "OpenLane v1.0.2  -  SKY130A  -  COMPLETE RTL-to-GDSII flow" -ForegroundColor Cyan
Write-Host "41 steps, roughly 7 minutes 30 seconds. Let it run and talk over it." -ForegroundColor Yellow
Write-Host ""
Write-Host "docker run --rm ``"                                     -ForegroundColor DarkGray
Write-Host "  -v `"$OL`:/openlane`" ``"                             -ForegroundColor DarkGray
Write-Host "  -v `"$PDK`:/pdks`" ``"                                -ForegroundColor DarkGray
Write-Host "  -e PDK=sky130A -e PDK_ROOT=/pdks ``"                  -ForegroundColor DarkGray
Write-Host "  $IMG ``"                                              -ForegroundColor DarkGray
Write-Host "  /bin/sh -c `"$INNER`""                                -ForegroundColor DarkGray
Write-Host ""

$t0 = Get-Date
docker run --rm -v "${OL}:/openlane" -v "${PDK}:/pdks" `
    -e PDK=sky130A -e PDK_ROOT=/pdks $IMG /bin/sh -c $INNER

$mins = ((Get-Date) - $t0).TotalSeconds
Write-Host ""
Write-Host ("Finished in {0:N0} min {1:N0} s." -f [math]::Floor($mins / 60), ($mins % 60)) `
    -ForegroundColor Green
Write-Host "Run directory: designs\calculator_8bit\runs\viva_full" -ForegroundColor Green
Write-Host "Sign-off:      runs\viva_full\reports\signoff\" -ForegroundColor Green
Write-Host ""
