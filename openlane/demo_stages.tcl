# Medium-length OpenLane demo for the viva.
#
# The complete flow is 41 steps and about seven and a half minutes, which is
# longer than the whole presentation slot. This runs the real flow in
# interactive mode through the four stages an examiner will recognise --
# synthesis, floorplan, placement, clock tree -- and stops before routing,
# which is where most of the remaining time goes.
#
# -ignore_mismatches is required: the installed PDK was built with Magic
# 291ba962... while this image expects 8b3bb1ae..., and prep aborts without
# the flag. It is a flag of prep, not of flow.tcl.

package require openlane

prep -design calculator_8bit -tag viva_demo -overwrite -ignore_mismatches

proc banner {n title} {
    puts "\n=============================================================="
    puts " STAGE $n  --  $title"
    puts "==============================================================\n"
}

banner 1 "SYNTHESIS - Verilog mapped to SKY130 standard cells"
run_synthesis

banner 2 "FLOORPLAN - die and core area, I/O placement, power grid"
run_floorplan

banner 3 "PLACEMENT - every standard cell given a legal location"
run_placement

banner 4 "CLOCK TREE SYNTHESIS - balanced clock to all 86 flip-flops"
run_cts

puts "\n=============================================================="
puts " Demo stages complete."
puts " Remaining in the full flow: routing, parasitic extraction,"
puts " signed-off STA, DRC, LVS and GDSII stream-out."
puts "=============================================================="
