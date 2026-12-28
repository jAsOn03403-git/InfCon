"""PULSE 06 / v1.1 • print geometry, mm. Datum = centre, component face of PCB.
Run with Python 3.12 and cadquery 2.6.1. Y+ points to the USB connector.
"""
import cadquery as cq
from pathlib import Path
import math, os, sys, json, tempfile
import trimesh as tm
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
for d in ['Print/04_Case','Print/02_Caps','CAD']:
    Path(d).mkdir(exist_ok=True, parents=True)
P = 'Print/04_Case/'
K = 'Print/02_Caps/'
WIDTH, DEPTH, PCB_H = 190.,85.,1.60
MX = [-75,-50,-25,25,50,75]
KY,SY = 5.50,-23.50
ESC = (-73.5,29.0)
KEYS = [(x,KY) for x in MX]+[ESC]
HOLES = [(x,y) for x in (-89,-35,35,89) for y in (-36.5,36.5)]
TOP, CEIL, BASE, FLOOR = 11.,9.,-10.8,-8.2
RIM, LIP = -.50,-.35
PILOT, BORE, HEAD, SEAT = 2.65,3.60,7.,-8.60
TYPES={'C':(1.34,1.42,4.34,1.78)}
# top of 9-T lever is 8+8.2 mm above PCB
KNOB_BASE, KNOB_TOP = 11.9,19.1
STEM_Z = 15.2

def wp(z=0,x=0,y=0):
    return cq.Workplane('XY',origin=(x,y,z))
def rnd(w,d,z,t,r=0,x=0,y=0):
    a=wp(z,x,y).rect(w,d).extrude(t-z)
    return a.edges('|Z').fillet(r) if r else a
def rod(d,z,t,x=0,y=0):
    return wp(z,x,y).circle(d/2).extrude(t-z)
def poly(points,z,t):
    return wp(z).polyline(points).close().extrude(t-z)
def ringwire(w,h,r,z):
    s=rnd(w,h,z,z+.1,r)
    return s.faces('<Z').val().outerWire()
def loft(sections):
    return cq.Workplane(obj=cq.Solid.makeLoft([ringwire(*a) for a in sections],True))
def many(parts):
    return cq.Compound.makeCompound([p.val() if isinstance(p,cq.Workplane) else p for p in parts])
def sh(s):
    return s.val() if isinstance(s,cq.Workplane) else s
def face_down(o,z):
    return sh(o).rotate((0,0,0),(1,0,0),180).translate((0,0,z))
def save_step(o,path):
    q=sh(o)
    assert q.isValid(), path
    with tempfile.TemporaryDirectory() as tmp:
        f=Path(tmp)/'part.step'
        q.exportStep(str(f))
        Path(path+'.step').write_bytes(f.read_bytes())
def save(o,path,multi=False,detail=False):
    q=sh(o)
    assert q.isValid() and (multi or len(q.Solids())==1), (path,len(q.Solids()))
    with tempfile.TemporaryDirectory() as tmp:
        f=Path(tmp)/'part.stl'
        q.exportStl(str(f),tolerance=.008 if detail else .025,angularTolerance=.085 if detail else .14,relative=False)
        m=tm.load_mesh(f)
        assert m.is_volume and m.is_watertight and m.is_winding_consistent, (path,m)
        assert abs(m.bounds[0][2])<1e-4,(path,m.bounds)
        Path(path+'.stl').write_bytes(f.read_bytes())
    print(path, '  ',len(q.Solids()),'solid(s), mm3', round(m.volume,1),flush=True)
def shell_outline(z,t):
    return rnd(198.,93.,z,t,8.0)
def tray():
    ext=shell_outline(BASE,RIM).faces('<Z').edges().chamfer(.85).faces('>Z').edges().chamfer(.23)
    tray=ext.cut(rnd(191.1,86.1,FLOOR,1,4.5))
    tray=tray.union(many([rod(8,FLOOR-.2,-PCB_H,x,y) for x,y in HOLES]))
    tray=tray.cut(many([rod(BORE,BASE-1,1,x,y) for x,y in HOLES]))
    tray=tray.cut(many([rod(HEAD,BASE-1,SEAT,x,y) for x,y in HOLES]))
    return tray
def boss(x=0,y=0):
    return rod(7.6,0,CEIL+.15,x,y).cut(rod(PILOT,-1,8.5,x,y)).faces('<Z').edges().chamfer(.34)
# USB to the rear. Zero centre at (0,30.59). Button contact centres from module STEP.
BUTTON_Y=26.34
BUTTONS=((-4.50,'BOOT'),(4.50,'RESET'))
ACCESS_D, GUIDE_Z, ENTRY=3.8,8.0,.60
LINE_DEPTH=.40
def trim_lines():
    # A pair of hairlines per bank and a short return on each side of the slider.
    # The top grooves span two 0.2-mm layers. Their floors are 1.60 mm thick.
    from shapely.geometry import LineString
    guides=[
        (1.00,[(10,26.34),(17,26.34),(22.66,32),(81,32),(91,22),(91,11)]),
        (.82,[(62,28.6),(79.6,28.6),(87.6,20.6)]),
        (.94,[(90,-7),(90,-13),(69,-34),(31,-34)])]
    bits=[]
    for side in (-1,1):
        for idx,(width,pts) in enumerate(guides):
            if side<0 and idx==0:
                pts=[(10,26.34),(17,26.34),(22.66,32),(54,32),(58,28)]
            if side<0 and idx==1:
                continue
            profile=LineString([(side*x,y) for x,y in pts]).buffer(width/2,quad_segs=5,cap_style=1,join_style=1)
            bits.append(poly(list(profile.exterior.coords)[:-1],TOP-LINE_DEPTH,TOP+.20))
    return many(bits)
def button_access(cover):
    for x,_ in BUTTONS:
        cover=cover.union(rod(7.0,GUIDE_Z,CEIL+.1,x,BUTTON_Y))
        cover=cover.cut(rod(ACCESS_D,GUIDE_Z-.2,TOP+.2,x,BUTTON_Y))
        taper=cq.Solid.makeCone(ACCESS_D/2,ACCESS_D/2+ENTRY+.10,ENTRY+.10,
                                cq.Vector(x,BUTTON_Y,TOP-ENTRY),cq.Vector(0,0,1))
        cover=cover.cut(taper)
    return cover
def pusher():
    # Hand-held tool, separate from installed assembly, blunt tip printed pointing up.
    h=rod(8.,0,14).faces('<Z').edges().chamfer(.4).faces('>Z').edges().chamfer(.8)
    pin=rod(2.4,13.85,20.0).faces('>Z').edges().chamfer(.20)
    return h.union(pin)
def lid():
    ext=shell_outline(LIP,TOP).faces('>Z').edges().chamfer(.88).faces('<Z').edges().chamfer(.23)
    cover=ext.cut(rnd(191.1,86.1,-2,CEIL,4.5))
    # Rear opening, through the rear wall. 19 x 9.35 at the seam.
    cover=cover.cut(rnd(19,12,-2,CEIL,0,0,46))
    cover=button_access(cover).cut(trim_lines())
    cover=cover.union(many([boss(x,y) for x,y in HOLES]))
    # Collars around the switches, terminate above PCB traces
    cover=cover.union(many([rnd(23.1,23.1,4.1,CEIL+.1,3.60,x,y) for x,y in KEYS]))
    # front rail braces roof, clears the fader and the jumpers
    cover=cover.union(rnd(172,1.8,3.65,9.1,.80,0,-10.7))
    for x,y in KEYS:
        opening=loft([(20.4,20.4,2.25,3),(20.4,20.4,2.25,TOP-.52),(21.84,21.84,2.97,TOP+.2)])
        cover=cover.cut(opening.translate((x,y,0)))
    slot=loft([(123.,4.8,1.2,CEIL-.4),(123.,4.8,1.2,TOP-.42),(124.24,6.04,1.82,TOP+.2)])
    return cover.cut(slot.translate((0,SY,0)))
# build caps in actual position, stem top touches inner face at zero
def cross(ax,ay,length,z1,z2):
    a,b,c=ax/2,ay/2,length/2
    pts=[(a,c),(-a,c),(-a,b),(-c,b),(-c,-b),(-a,-b),(-a,-c),(a,-c),(a,-b),(c,-b),(c,b),(a,b)]
    return poly(pts,z1,z2)
def socket(spec):
    a,b,L,_=TYPES[spec]
    disp=rod(5.52,-3.85,.70).cut(cross(a,b,L,-4,0))
    return disp.faces('<Z').edges().chamfer(.17)
def key(spec):
    cap=rnd(18,18,-5.1,1.62,2.3).faces('>Z').edges().chamfer(.62)
    void=rnd(16.2,16.2,-5.4,0,1.4)
    return cap.cut(void).translate((0,0,.60)).union(socket(spec))
def knob(spec):
    thick=TYPES[spec][-1]
    h=rnd(24,12.4,0,7.2,3.15).faces('>Z').edges().chamfer(.80)
    # Nine transverse, round-ended grooves. Flat print islands remain coplanar.
    h=h.cut(many([rnd(.88,8.4,6.70,7.30,.42,i*2.30,0) for i in range(-4,5)]))
    h=h.cut(rnd(18.88,thick,-.1,4.3))
    return h.faces('<Z').edges().chamfer(.24)
def parts():
    save(pusher(),P+'03_Button_tool')
    save_step(pusher(),'CAD/Button_tool')
    for k in TYPES:
        a=key(k)
        b=knob(k)
        save(face_down(a,2.22),K+f'MX_1U_{k}',detail=True)
        save(face_down(b,7.2),K+f'Fader_9T_{k}',detail=True)
        save_step(a,'CAD/MX_1U_'+k)
        save_step(b,'CAD/Fader_9T_'+k)
def case_basic():
    low=tray()
    save(sh(low).translate((0,0,-BASE)),P+'01_Tray')
    save_step(low,'CAD/Tray')
    cover=lid()
    save(face_down(cover,TOP),P+'02_Lid')
    save_step(cover,'CAD/Lid')
    return low,cover
def assembly(low,top):
    # editable, separate components; the PCB is a drill datum, not a manufacturing model
    ass=cq.Assembly(name='PULSE_06')
    def add(o,name,col):
        ass.add(sh(o),name=name,color=cq.Color(*col))
    board=rnd(WIDTH,DEPTH,-PCB_H,0,4)
    board=board.cut(many([rod(3.3,-2,.1,x,y) for x,y in HOLES]))
    add(board,'v11_PCB_envelope',(.08,.32,.21))
    # Values in linear RGB for STEP export
    navy=(.01444,.03071,.05448)
    add(low,'Shell_base',navy)
    add(top,'Shell_deck',navy)
    # Translucent keycaps. STEP viewers may ignore alpha; use translucent PLA.
    def tint(rgb):
        channels=[int(rgb[i:i+2],16)/255 for i in (0,2,4)]
        return tuple(((v+.055)/1.055)**2.4 if v>.04045 else v/12.92 for v in channels)+(.61,)
    for i,(x,y) in enumerate(KEYS):
        c=tint('D2DBE7') if i==6 else tint('9755FA' if not i else ('FA5478' if i==5 else '6CC7E9'))
        add(key('C').translate((x,y,STEM_Z)),'MX_'+str(i+1),c)
        add(rnd(15.6,15.6,0,5.6,.6,x,y).union(rnd(13.1,13.1,5.5,10.8,.6,x,y)).cut(rod(6.25,6,11,x,y)),'Switch_space_'+str(i+1),(.22,.26,.35))
    for i,x in enumerate(MX):
        add(rnd(6.0,2.4,.05,2.5,.6,x,-6.5),'R_'+str(i+2),(.48,.66,.82))
    add(knob('C').translate((0,SY,KNOB_BASE)),'Fader_9T',(.5089,.2051,.9131))
    add(rnd(128,8.4,0,8,0,0,SY),'ALPS_space',(.36,.4,.46))
    add(rnd(18.50,1.50,12.2,16.2,0,0,SY).union(rnd(8,1.5,8,12.5,0,0,SY)),'Lever_space',(.46,.5,.55))
    add(rnd(18.02,23.52,2.5,3.591,0,0,30.59),'Zero_board_space',(.04,.25,.63))
    add(rnd(9.58,7.53,3.591,6.841,0,0,39.79),'USB_C_space',(.60,.60,.62))
    for x,label in BUTTONS:
        contact=rnd(3,4.65,3.591,5.40,.2,x,BUTTON_Y).union(rod(1.426,5.39,6.091,x,BUTTON_Y))
        add(contact,label,(.77,.77,.77))
    with tempfile.TemporaryDirectory() as d:
        p=Path(d)/'assy.step'
        ass.export(str(p))
        Path('CAD/Pulse06_assembly.step').write_bytes(p.read_bytes())
if __name__=='__main__':
    parts()
    low,cover=case_basic()
    assembly(low,cover)

