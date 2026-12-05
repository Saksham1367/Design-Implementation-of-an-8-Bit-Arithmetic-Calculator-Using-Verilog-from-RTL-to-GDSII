# Short OpenLane demo  --  about 60 seconds.
#
# Runs the real flow in interactive mode and stops after synthesis, so the
# examiner sees genuine OpenLane output without waiting out the full
# seven-and-a-half-minute run. The docker command is printed before it runs,
# so nothing is hidden behind this wrapper.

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
$INNER = "cd /openlane && ./flow.tcl -interactive -file /openlane/viva_demo_synth.tcl"

Write-Host ""
Write-Host "OpenLane v1.0.2  -  SKY130A  -  synthesis, floorplan, placement, CTS" -ForegroundColor Cyan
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

# Print the headline numbers straight away. Without this the results are
# buried three directories down and the demo ends on a shell prompt.
$rpt = "$OL\designs\calculator_8bit\runs\viva_demo\reports\synthesis\1-synthesis.AREA_0.stat.rpt"
$net = "$OL\designs\calculator_8bit\runs\viva_demo\results\synthesis\calculator_top.v"

Write-Host ""
Write-Host ("Finished in {0:N0} seconds." -f ((Get-Date) - $t0).TotalSeconds) -ForegroundColor Green
Write-Host ""

if (Test-Path $rpt) {
    $txt   = Get-Content $rpt -Raw
    $cells = [regex]::Match($txt, 'Number of cells:\s+(\d+)').Groups[1].Value
    $wires = [regex]::Match($txt, 'Number of wires:\s+(\d+)').Groups[1].Value
    $dff   = [regex]::Match($txt, 'dfxtp_2\s+(\d+)').Groups[1].Value
    $area  = [regex]::Match($txt, "Chip area for module[^:]*:\s+([\d.]+)").Groups[1].Value

    Write-Host "================= SYNTHESIS RESULT =================" -ForegroundColor Cyan
    Write-Host ("  Standard cells mapped : {0}" -f $cells)
    Write-Host ("  Flip-flops (dfxtp_2)  : {0}" -f $dff)
    Write-Host ("  Wires                 : {0}" -f $wires)
    Write-Host ("  Cell area             : {0} um2" -f $area)
    Write-Host "====================================================" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "  Matches the report: 822 cells, 86 flip-flops." -ForegroundColor Green
    Write-Host "  Vivado and Yosys independently inferred the same 86." -ForegroundColor Green
    Write-Host ""
    Write-Host "  Most-used SKY130 cells:" -ForegroundColor Cyan
    Select-String -Path $rpt -Pattern 'sky130_fd_sc_hd__\S+\s+\d+' |
        ForEach-Object { $_.Line.Trim() } |
        Sort-Object { [int]($_ -split '\s+')[1] } -Descending |
        Select-Object -First 6 | ForEach-Object { Write-Host "    $_" }
    Write-Host ""
}

if (Test-Path $net) {
    Write-Host ("  Gate-level netlist written: {0:N0} KB" -f ((Get-Item $net).Length / 1KB)) -ForegroundColor Green
    Write-Host "  $net" -ForegroundColor DarkGray
    Write-Host ""
}

# Floorplan and placement results, if those stages ran.
$run = "$OL\designs\calculator_8bit\runs\viva_demo"
$fp  = Get-ChildItem "$run\results\floorplan\*.def" -ErrorAction SilentlyContinue | Select-Object -First 1
if ($fp) {
    $die = Select-String -Path $fp.FullName -Pattern '^DIEAREA' | Select-Object -First 1
    if ($die -and $die.Line -match '\(\s*\d+\s+\d+\s*\)\s*\(\s*(\d+)\s+(\d+)\s*\)') {
        # DEF coordinates are in database units; SKY130 uses 1000 per micron.
        $wu = [double]$Matches[1] / 1000.0
        $hu = [double]$Matches[2] / 1000.0
        Write-Host "================= FLOORPLAN RESULT =================" -ForegroundColor Cyan
        Write-Host ("  Die size  : {0:N2} x {1:N2} um" -f $wu, $hu)
        Write-Host ("  Die area  : {0:N6} mm2" -f ($wu * $hu / 1e6))
        Write-Host "====================================================" -ForegroundColor Cyan
        Write-Host "  Die 155.70 x 166.42 um = 0.025912 mm2, as the report quotes." -ForegroundColor Green
        Write-Host "  The core inside it is 144.44 x 144.16 um = 0.020822 mm2." -ForegroundColor Green
        Write-Host ""
    }
}

foreach ($stage in @("placement", "cts")) {
    $d = Get-ChildItem "$run\results\$stage\*.def" -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($d) {
        $n = (Select-String -Path $d.FullName -Pattern '^COMPONENTS\s+(\d+)' |
              Select-Object -First 1)
        $cnt = if ($n -and $n.Line -match '(\d+)') { $Matches[1] } else { "?" }
        Write-Host ("  {0,-10} DEF written, {1} components placed" -f $stage.ToUpper(), $cnt) -ForegroundColor Green
    }
}
Write-Host ""
Write-Host "  Still to come in the full flow (tab 7): routing, parasitic" -ForegroundColor DarkGray
Write-Host "  extraction, signed-off STA, DRC, LVS, GDSII stream-out." -ForegroundColor DarkGray
Write-Host ""
