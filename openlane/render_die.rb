# Render die shots of the hardened calculator from its GDSII.
#  1. die_full.png  -- whole die, high resolution, no text clutter
#  2. die_zoom.png  -- a small window, so individual standard cells are legible
gds = "/openlane/designs/calculator_8bit/runs/run1/results/final/gds/calculator_top.gds"
lyp = "/pdks/sky130A/libs.tech/klayout/tech/sky130A.lyp"
dir = "/openlane/designs/calculator_8bit"

lv = RBA::LayoutView.new
lv.load_layout(gds, 0)
lv.load_layer_props(lyp)
lv.max_hier

# Labels are unreadable at die scale and just add visual noise.
lv.set_config("text-visible", "false")

# Report the real extent so the zoom window below is inside the die.
ly = lv.cellview(0).layout
bx = ly.top_cell.dbbox
puts "DIE BBOX um: #{bx.left.round(2)},#{bx.bottom.round(2)} .. #{bx.right.round(2)},#{bx.top.round(2)}"

# ---- 1. full die, 6000 px ----------------------------------------
lv.zoom_fit
lv.save_image("#{dir}/die_full.png", 6000, 6000)
puts "SAVED die_full.png 6000x6000"

# ---- 2. zoomed detail, 40 um window from the middle of the core ---
cx = (bx.left + bx.right) / 2.0
cy = (bx.bottom + bx.top) / 2.0
w  = 20.0
lv.zoom_box(RBA::DBox.new(cx - w, cy - w, cx + w, cy + w))
lv.save_image("#{dir}/die_zoom.png", 3000, 3000)
puts "SAVED die_zoom.png 3000x3000 (40um window at #{cx.round(1)},#{cy.round(1)})"
