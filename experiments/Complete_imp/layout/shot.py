# klayout batch: picture of a GDS. klayout -z -r shot.py -rd inp=a.gds -rd out=a.png -rd w=1400 -rd h=1400 [-rd box=x1,y1,x2,y2]
import pya
lv=pya.LayoutView(); lv.load_layout(inp,True); lv.max_hier(); lv.set_config("background-color","#ffffff"); lv.set_config("grid-visible","false"); lv.set_config("text-visible","false")
C={(64,20):(0xe8e8e0,'I1'),(65,20):(0x2f9e63,'I0'),(66,20):(0xc0392b,'I0'),(67,20):(0x9a86c8,'I5'),(68,20):(0x257de0,'I5'),(69,20):(0xe39a2d,'I5'),(70,20):(0x6b4fa0,'I6'),(71,20):(0x2aa5a5,'I9'),(89,44):(0xd9c46a,'I5'),(201,20):(0xd0006f,'I0'),(65,44):(0x145a32,'I0')}
it=lv.begin_layers()
while not it.at_end():
    p=it.current(); k=(p.source_layer,p.source_datatype)
    if k in C: c,d=C[k]; q=p.dup(); q.fill_color=c; q.frame_color=c; q.dither_pattern=int(d[1:]); q.visible=True; lv.set_layer_properties(it,q)
    else: q=p.dup(); q.visible=False; lv.set_layer_properties(it,q)
    it.next()
if 'box' in globals() and box: a=[float(x) for x in box.split(',')]; lv.zoom_box(pya.DBox(*a))
else: lv.zoom_fit()
lv.save_image(out,int(w),int(h))
