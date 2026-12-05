# Cleaner die shots: show only the routing layers (local interconnect,
# met1..met5 and their vias) and hide the fabrication layers (nwell, diff,
# poly, implants). Those lower layers carry no useful information at die
# scale and are what makes the all-layer view look like noise.
gds = "/openlane/designs/calculator_8bit/runs/run1/results/final/gds/calculator_top.gds"
lyp = "/pdks/sky130A/libs.tech/klayout/tech/sky130A.lyp"
dir = "/openlane/designs/calculator_8bit"

lv = RBA::LayoutView.new
lv.load_layout(gds, 0)
lv.load_layer_props(lyp)
lv.max_hier
lv.set_config("text-visible", "false")

# sky130 GDS numbers: li1 67, met1 68, met2 69, met3 70, met4 71, met5 72
# datatype 20 = drawn metal, 44 = via/contact
KEEP = {67=>[20,44], 68=>[20,44], 69=>[20,44], 70=>[20,44], 71=>[20,44], 72=>[20,44]}

shown = 0; hidden = 0
lv.each_layer do |lp|
  l = lp.source_layer
  d = lp.source_datatype
  vis = (KEEP.key?(l) and KEEP[l].include?(d))
  lp.visible = vis
  vis ? shown += 1 : hidden += 1
end
puts "layers shown=#{shown} hidden=#{hidden}"

ly = lv.cellview(0).layout
bx = ly.top_cell.dbbox
cx = (bx.left + bx.right) / 2.0
cy = (bx.bottom + bx.top) / 2.0

lv.zoom_fit
lv.save_image("#{dir}/die_metal.png", 6000, 6000)
puts "SAVED die_metal.png"

w = 20.0
lv.zoom_box(RBA::DBox.new(cx - w, cy - w, cx + w, cy + w))
lv.save_image("#{dir}/die_metal_zoom.png", 3000, 3000)
puts "SAVED die_metal_zoom.png"
