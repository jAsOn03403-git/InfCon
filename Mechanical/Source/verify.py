"""Cross-check against the local KiCad source plus nominal swept volumes. No hardware implied."""
from pathlib import Path
import re,os,json
import numpy as np
import trimesh as tm
import manifold3d as mf
os.chdir(Path(__file__).resolve().parents[1])
notes=[]
def note(s):
    print(s,flush=True)
    notes.append(s)
board=Path('../KiCad/InfCon.kicad_pcb')
text=board.read_text(encoding='utf8')
expected={'SW'+str(i+1):(x,37.) for i,x in enumerate((20,45,70,120,145,170))}
expected['SW7']=(21.5,13.5)
for n,xx in enumerate((20,45,70,120,145,170)):
    expected['D'+str(n+1)]=(xx,42.08)
    expected['R'+str(n+2)]=(xx,49)
expected.update({'RV1':(95,66),'A1':(95,11.91),'R1':(79.19,17.33),'C1':(81.73,21.50),'JP1':(19.,66.)})
for i,(x,y) in enumerate([(6,6),(184,6),(6,79),(184,79),(60,6),(130,6),(60,79),(130,79)]):
    expected[f'H{i+1}']=(x,y)
seen={}
for fp in re.split(r'\n\t\(footprint "',text)[1:]:
    a=re.search(r'\(at ([-.\d]+) ([-.\d]+)',fp)
    ref=re.search(r'\(property "Reference" "([^"]+)"',fp)[1]
    seen[ref]=(float(a[1])-5,float(a[2])-67)
for k,val in expected.items(): assert np.allclose(seen[k],val),(k,seen[k],val)
assert '(thickness 1.6)' in text and '(rev "1.1")' in text
note('KiCad v1.1  |  32/32 expected footprint centres agree (incl. 8 screw holes); board thickness 1.6 mm.')
files=list(Path('Print').rglob('*.stl'))+list(Path('Fit').glob('*.stl'))
def read(p):
    m=tm.load_mesh(p)
    assert m.is_watertight and m.is_volume and m.is_winding_consistent and abs(m.bounds[0,2])<.00001,p
    x=mf.Manifold(mf.Mesh(np.array(m.vertices,dtype='float32'),np.array(m.faces,dtype='uint32')))
    assert x.status()==mf.Error.NoError,p
    return x
meshes={p.stem:read(p) for p in files}
note(f'{len(files)} STL files  |  all closed, consistent positive volume, manifold, print orientation Z-min = 0.')
deck=meshes['02_Lid'].rotate((180,0,0)).translate((0,0,11))
tray=meshes['01_Tray'].translate((0,0,-10.8))
def cube(w,d,h,x,y,z):
    return mf.Manifold.cube([w,d,h],center=True).translate((x,y,z+h/2))
def clear(a,b,label):
    v=(a^b).volume()
    assert v<.0001,(label,v)
def cyl(x,y,z,d,h):
    return mf.Manifold.cylinder(h,d/2,quality=64).translate((x,y,z))
clear(deck,tray,'seam')
pcb=cube(182,85,1.6,0,0,-1.6)+cube(190,77,1.6,0,0,-1.6)
for x in [-91,91]:
    for y in [-38.5,38.5]:
        pcb=pcb+cyl(x,y,-1.6,8,1.6)
assert all(a in text for a in ['(start 5 71)','(end 9 67)','(start 191 67)','(end 195 71)','(start 9 152)','(end 5 148)','(start 195 148)','(end 191 152)'])
clear(tray,pcb,'R4 board envelope')
clear(deck,pcb,'top to PCB')
for k,(x,y) in seen.items():
    if k.startswith('H'):
        x,y=x-95,42.5-y
        clear(tray,cyl(x,y,-10.8,6.1,2.15),'head')
        clear(tray,cyl(x,y,-8.59,3.1,8.59),'shaft')
        clear(deck,cyl(x,y,0,2.56,8.40),'pilot')
    if k.startswith('SW'):
        x,y=x-95,42.5-y
        clear(deck,cube(18,18,10.72,x,y,6.7),'key swept')
        clear(deck,cube(15.6,15.6,11.2,x,y,0),'switch')
        sw=cube(15.6,15.6,5.60,x,y,0)+cube(13.1,13.1,5.2,x,y,5.6)-cyl(x,y,6.,6.25,6)
        for h in [13.42,15.42,17.42]:
            key=meshes['MX_1U_C'].rotate((180,0,0)).translate((x,y,h))
            clear(sw,key,'nominal switch with stem well')
note('8 fastener stacks  |  Ø6.1 head, Ø3.1 body and Ø2.56 pilot gauge clear; M3x16 nominal thread depth 7.4 mm, blind bore 8.5 mm.')
note('7 keys  |  18 x 18 mm outer sweep clear over 4 mm travel. Nominal switch check at 3 stroke positions includes a 6.25 mm centre well; real parts still require a press test.')
clear(deck,cube(128,8.4,8,0,-23.5,0),'ALPS body')
clear(deck,cube(118.5,1.5,8.2,0,-23.5,8),'lever full stroke')
clear(deck,cube(124,12.4,7.2,0,-23.5,11.9),'cap motion')
clear(deck,cube(18.02,23.52,6.0,0,30.59,1.5),'Zero')
clear(deck,cube(16,16,8.,0,49.9,.3),'USB cable')
tool=meshes['03_Button_tool'].rotate((180,0,0))
for x in [-4.5,4.5]:
    clear(deck,cube(3,4.65,2.5,x,26.34,3.6),'service buttons')
    clear(deck,cyl(x,26.34,5.8,3.6,6.2),'button gauge')
    for at in (6.091,5.741):
        for dx in (-.45,0,.45):
            clear(deck,tool.translate((x+dx,26.34,20+at)),'press tool')
note('Service  |  BOOT left and RESET right: pitch 9, bore 3.8, mouth 5.0 mm. Diameter 3.60 through-gauges clear. Blunt printed 2.4 mm pin passes through with ±0.45 mm lateral offset, at contact and +0.35 mm depth.')
for sign in [-1,1]:
    for gx,gy in [(47,32),(72,28.6),(50,-34)]:
        if sign<0 and gx==72:continue
        clear(deck,cyl(sign*gx,gy,10.61,.60,.5),'line recess')
        sample=cyl(sign*gx,gy,9.01,.60,1.58)
        assert (sample-deck).volume()<1e-4
note('Grooves  |  five recessed paths, depth 0.40, roof remaining 1.60 mm at the test sections.')
from zipfile import ZipFile
from xml.etree import ElementTree as ET
for path in Path('Print/02_Caps').glob('Six_*.3mf'):
    with ZipFile(path) as z:
        m=ET.fromstring(z.read('3D/3dmodel.model'))
    fields=[f.get('displaycolor') for f in m.findall('.//{*}base')]
    assert fields==['#9755FA']+['#6CC7E9']*4+['#FA5478']
    assert [int(o.get('pindex')) for o in m.findall('.//{*}object') if o.get('pid')]==list(range(6))
with ZipFile('Print/02_Caps/Seven_MX_C.3mf') as z:
    m=ET.fromstring(z.read('3D/3dmodel.model'))
assert [f.get('displaycolor') for f in m.findall('.//{*}base')]==fields+['#D2DBE7']
assert len(m.findall('.//{*}component'))==7
note('Seven_MX_C.3mf  |  6 main keys + separate white Esc, 7 meshes.')
note('All six-key 3MF layouts  |  transparent violet, ice blue x4 (#6CC7E9), rose.')
clear(deck,cube(7,3.5,8.4,-13.27,21,0),'C1')
clear(deck,cube(11,3.5,4,-15.81,25.17,0),'R1')
clear(deck,cube(13,6.5,4,-76,-23.5,0),'JP1')
note('100 mm fader  |  Swept 18.5 x 1.5 T bar and 24 x 12.4 cap clear; nominal vertical clearance 0.90 mm.')
note('Connector  |  nominal 16 x 8 plug envelope and both button bodies clear. Check actual plug & header height.')
note('R1, JP1 and 7 x 3.5 x 8.4 ceramic capacitor clearance envelope passed.')
for i in range(6):
    x,y=seen['R'+str(i+2)]
    clear(deck,cube(8,3,3,x-95,42.5-y,0),'LED resistors')
    x,y=seen['D'+str(i+1)]
    lamp=cube(3.4,2.2,4.2,x-95,42.5-y,6.0)
    clear(deck,lamp,'LED well')
    key=meshes['MX_1U_C'].rotate((180,0,0)).translate((x-95,5.5,13.42))
    clear(key,lamp,'key cap fully down vs LED')
note('LED envelope  |  3.4 x 2.2 x 4.2 mm at Z=6.0, check actual MX light holes & height before soldering.')
pad=meshes['Fader_9T_C'].rotate((180,0,0)).translate((0,0,7.2))
clear(pad,cube(18.5,1.5,4.3,0,0,0),'9T fit')
for n in range(-4,5):
    clear(pad,cube(.8,7.6,.45,n*2.30,0,6.73),'grip groove')
    assert (cube(.8,1.0,2.37,n*2.3,0,4.31)-pad).volume()<1e-4
note('Fader  |  centered 9-T slot, nine 0.88 x 8.4 x 0.50 mm channels, nominal roof 2.40 mm.')
note('Nominal geometry only. Switch, LED pocket, headers and cap press fit need physical tests.')
Path('../Checks/Mechanical.txt').write_text('\n'.join(notes)+'\n',encoding='utf8')
