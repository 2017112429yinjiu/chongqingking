"""Metre-scale Blender mesh builder. Each batch preserves its UVs and material slots."""
import math
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector

MATERIALS = {}


def load_finishes(directory):
    for f in sorted(Path(directory).glob("*.jpg")):
        if f.stem.endswith("-N"):
            continue
        material = bpy.data.materials.new(f.stem)
        material.use_nodes = True
        tree = material.node_tree
        bsdf = tree.nodes.get("Principled BSDF")
        image = tree.nodes.new("ShaderNodeTexImage")
        image.image = bpy.data.images.load(str(f), check_existing=True)
        tree.links.new(image.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = .31 if f.stem=="Glass" else .66
        if f.stem in ("Iron","Rail","Rim"):
            bsdf.inputs["Metallic"].default_value=.38
        normal = f.with_name(f.stem+"-N.jpg")
        if normal.exists():
            n = tree.nodes.new("ShaderNodeTexImage")
            n.image = bpy.data.images.load(str(normal),check_existing=True)
            n.image.colorspace_settings.name="Non-Color"
            nm = tree.nodes.new("ShaderNodeNormalMap")
            nm.inputs["Strength"].default_value=.29
            tree.links.new(n.outputs["Color"],nm.inputs["Color"])
            tree.links.new(nm.outputs["Normal"],bsdf.inputs["Normal"])
        MATERIALS[f.stem] = material


class Batch:
    def __init__(self, name, parent):
        self.name, self.parent = name, parent
        self.verts, self.faces, self.uvs, self.slots = [], [], [], []

    def face(self, points, mat, uv=None):
        points=[Vector(p) for p in points]
        start=len(self.verts)
        self.verts.extend(points)
        self.faces.append(tuple(range(start,start+len(points))))
        self.slots.append(mat)
        if uv is None:
            normal=(points[1]-points[0]).cross(points[2]-points[0])
            axis=max(range(3),key=lambda i: abs(normal[i]))
            i,j=[(1,2),(0,2),(0,1)][axis]
            uv=[(p[i]/1.8,p[j]/1.8) for p in points]
        self.uvs.extend(uv)

    def box(self, x0,x1,y0,y1,z0,z1,mat):
        a,b,c,d=(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0)
        e,f,g,h=(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)
        for points in ((a,d,c,b),(e,f,g,h),(a,b,f,e),(b,c,g,f),(c,d,h,g),(d,a,e,h)):
            self.face(points,mat)

    def tube(self, a,b,r,mat,n=10,r2=None):
        a,b=Vector(a),Vector(b)
        axis=(b-a).normalized()
        side=axis.cross(Vector((0,0,1)) if abs(axis.z)<.9 else Vector((1,0,0))).normalized()
        up=axis.cross(side)
        ring=[side*math.cos(math.tau*i/n)+up*math.sin(math.tau*i/n) for i in range(n)]
        s=[a+r*v for v in ring]
        t=[b+(r if r2 is None else r2)*v for v in ring]
        self.face(s[::-1],mat)
        self.face(t,mat)
        for i in range(n):
            j=(i+1)%n
            self.face([s[i],s[j],t[j],t[i]],mat)

    def sign(self,x,y,z,w,h,mat):
        self.box(x-w/2-.045,x+w/2+.045,y,y+.08,z-h/2-.045,z+h/2+.045,"Iron")
        self.face([(x-w/2,y-.002,z-h/2),(x+w/2,y-.002,z-h/2),
                   (x+w/2,y-.002,z+h/2),(x-w/2,y-.002,z+h/2)],mat,[(0,0),(1,0),(1,1),(0,1)])

    def build(self):
        mesh=bpy.data.meshes.new(self.name)
        mesh.from_pydata(self.verts,[],self.faces)
        indices={name:i for i,name in enumerate(dict.fromkeys(self.slots))}
        for name in indices:
            mesh.materials.append(MATERIALS[name])
        for face,mat in zip(mesh.polygons,self.slots):
            face.material_index=indices[mat]
        mesh.uv_layers.new(name="Metres").data.foreach_set("uv",[v for uv in self.uvs for v in uv])
        faces=bmesh.new()
        faces.from_mesh(mesh)
        bmesh.ops.triangulate(faces,faces=list(faces.faces))
        faces.to_mesh(mesh)
        faces.free()
        mesh.update()
        obj=bpy.data.objects.new(self.name,mesh)
        bpy.context.collection.objects.link(obj)
        obj.parent=self.parent
        return obj
