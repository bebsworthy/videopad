"""Generate VideoPad.pretty: MX hot-swap (Kailh CPG151101S11) key footprints.
Origin = switch centre. Switch pins: P1 (2.54,-5.08), P2 (-3.81,-2.54) (Cherry MX, KiCad convention).
Socket SMD pads on B.Cu; switch pin holes are NPTH 3.0 mm (socket bosses) - standard Kailh hot-swap footprint.
LED window of the switch is at (0,+5.08): the SK6812MINI-E is a separate part placed there.
"""
import os, uuid
OUT = os.path.join(os.path.dirname(__file__), '..', 'VideoPad.pretty')
os.makedirs(OUT, exist_ok=True)
U = 19.05

def u(): return str(uuid.uuid4())
def line(x1,y1,x2,y2,layer,w=0.1):
    return f'\t(fp_line (start {x1:.3f} {y1:.3f}) (end {x2:.3f} {y2:.3f}) (stroke (width {w}) (type solid)) (layer "{layer}") (uuid "{u()}"))\n'
def rect(x1,y1,x2,y2,layer,w=0.05):
    return f'\t(fp_rect (start {x1:.3f} {y1:.3f}) (end {x2:.3f} {y2:.3f}) (stroke (width {w}) (type solid)) (fill no) (layer "{layer}") (uuid "{u()}"))\n'
def npth(x,y,d):
    return f'\t(pad "" np_thru_hole circle (at {x:.3f} {y:.3f}) (size {d} {d}) (drill {d}) (layers "*.Cu" "*.Mask") (uuid "{u()}"))\n'
def smd(n,x,y,w,h):
    return f'\t(pad "{n}" smd roundrect (at {x:.3f} {y:.3f}) (size {w} {h}) (layers "B.Cu" "B.Mask" "B.Paste") (roundrect_rratio 0.1) (uuid "{u()}"))\n'

def fp(width_u, stab):
    name = f'VP_MX_Hotswap_{width_u:.2f}u' + ('_Stab' if stab else '')
    w = width_u*U/2
    s = f'(footprint "{name}"\n\t(version 20240108)\n\t(generator "videopad_gen")\n\t(layer "F.Cu")\n'
    s += f'\t(descr "Cherry MX compatible, Kailh hot-swap socket CPG151101S11, {width_u}u keycap{", Cherry PCB stabilizer" if stab else ""}")\n'
    s += '\t(tags "MX hotswap keyboard")\n'
    s += f'\t(property "Reference" "REF**" (at 0 -8.2 0) (layer "F.SilkS") (uuid "{u()}") (effects (font (size 1 1) (thickness 0.15))))\n'
    s += f'\t(property "Value" "{name}" (at 0 8.2 0) (layer "F.Fab") (uuid "{u()}") (effects (font (size 1 1) (thickness 0.15))))\n'
    s += '\t(attr smd)\n'
    # switch body 14x14 courtyard (front), keycap outline on Dwgs.User
    s += rect(-7,-7,7,7,'F.CrtYd')
    s += rect(-7,-7,7,7,'F.Fab',0.1)
    s += rect(-w,-U/2,w,U/2,'Dwgs.User',0.1)
    # plate cutout reference
    s += rect(-7,-7,7,7,'Cmts.User',0.1)
    # socket outline on back (approx 14.5 x 5.9 body + pads)
    s += rect(-9.0,-7.4,7.8,-0.6,'B.CrtYd')
    s += rect(-9.0,-7.4,7.8,-0.6,'B.Fab',0.1)
    # holes
    s += npth(0,0,4.0)          # centre post
    s += npth(-5.08,0,1.75)     # PCB-mount pegs
    s += npth(5.08,0,1.75)
    s += npth(2.54,-5.08,3.0)   # switch pin 1 (socket contact)
    s += npth(-3.81,-2.54,3.0)  # switch pin 2
    s += smd('1',5.842,-5.08,2.55,2.5)
    s += smd('2',-7.085,-2.54,2.55,2.5)
    if stab:
        for x in (-11.938, 11.938):
            s += npth(x,-6.985,3.05)
            s += npth(x,8.255,4.0)
        s += rect(-15.5,-8.6,15.5,10.4,'F.CrtYd')
    s += '\t(model "${KIPRJMOD}/3d/kailh_socket.step" (hide yes) (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))\n'
    s += ')\n'
    open(os.path.join(OUT, name + '.kicad_mod'), 'w').write(s)
    return name

for wu, st in [(1.0,False),(1.25,False),(1.5,False),(2.75,True)]:
    print(fp(wu, st))
