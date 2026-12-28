"""Standard, un-sliced 3MF geometry; deliberately no machine instructions."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import trimesh as tm
from xml.etree import ElementTree as et
import os
os.chdir(Path(__file__).resolve().parents[1])
ct="""<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>"""
rels="""<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>"""
def write(dst,items):
    child=et.SubElement
    root=et.Element('model',{'unit':'millimeter','xml:lang':'en-US','xmlns':'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'})
    child(root,'metadata',name='Title').text='PULSE 06  /  '+Path(dst).stem
    res=child(root,'resources')
    mat=child(res,'basematerials',id='1')
    volume=0
    for n,(src,label,color,x,y) in enumerate(items):
        m=tm.load_mesh(src+'.stl')
        m.apply_translation([x,y,0])
        volume+=m.volume
        child(mat,'base',name=label,displaycolor='#'+color)
        obj=child(res,'object',id=str(n+2),type='model',name=label,pid='1',pindex=str(n))
        mesh=child(obj,'mesh')
        vs=child(mesh,'vertices')
        fs=child(mesh,'triangles')
        for a,b,c in m.vertices:
            child(vs,'vertex',x=f'{a:.6f}',y=f'{b:.6f}',z=f'{c:.6f}')
        for a,b,c in m.faces:
            child(fs,'triangle',v1=str(a),v2=str(b),v3=str(c))
    ident=str(2+len(items))
    cp=child(child(res,'object',id=ident,name=Path(dst).stem,type='model'),'components')
    for n in range(len(items)):
        child(cp,'component',objectid=str(n+2))
    child(child(root,'build'),'item',objectid=ident,transform='1 0 0 0 1 0 0 0 1 165 160 0')
    with ZipFile(dst+'.3mf','w',compression=ZIP_DEFLATED,compresslevel=8) as z:
        z.writestr('[Content_Types].xml',ct)
        z.writestr('_rels/.rels',rels)
        z.writestr('3D/3dmodel.model',et.tostring(root,encoding='utf-8',xml_declaration=True))
    a=tm.load_scene(dst+'.3mf')
    print(dst,len(a.geometry),a.extents,flush=True)
    assert len(a.geometry)==len(items) and abs(a.to_geometry().volume-volume)<.08
if __name__=='__main__':
    p='Print/02_Caps/'
    src=p+'MX_1U_C'
    colors=['9755FA'] + ['6CC7E9']*4 + ['FA5478']
    parts=[(src,key,colors[i],x,0) for i,(key,x) in enumerate(zip('SDFJKL',(-75,-50,-25,25,50,75)))]
    write(p+'Seven_MX_C',parts+[(src,'Esc','D2DBE7',-73.5,23.5)])
