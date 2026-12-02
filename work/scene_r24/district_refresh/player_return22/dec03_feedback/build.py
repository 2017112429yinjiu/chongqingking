"""Build the December street repairs in the same ENU metres as the running district."""
from pathlib import Path
import json
import math
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parents[3] / "project/chongqing_godot_v05/assets"
sys.path[:0] = [str(HERE), str(HERE.parent / "school_court")]
from mesh import Batch, MATERIALS

class Repair:
    def __init__(self):
        support = json.loads((HERE / "support.json").read_bytes())
        self.data = support
        self.ground = BVHTree.FromPolygons(support["vertices_enu"], support["faces"], all_triangles=True)
        self.batches = {}
        self.retire = []
        self.replaced = []
        self.borrowed = {}
        self.sections = {}
        self.links = {}
        self.tree_levels = {}
        self.site = json.loads((ASSETS / "district_500/dec03-school-site.json").read_bytes())
        self.plan = json.loads((ASSETS / "district_500/matijie-r066.json").read_bytes())
        aliases = {"flags":"grey flags", "cap":"light cut stone", "stone":"damp ashlar", "brick":"dark courtyard brick",
                   "plaster":"street plaster", "red":"old red brick", "steel":"painted iron",
                   "glass":"shaded glass", "soil":"planted ledge", "metal":"rail oxblood","tile":"stairwell tile"}
        for key, label in aliases.items():
            name = "R066 " + label
            material = bpy.data.materials.new(name)
            material.use_nodes = True
            tree = material.node_tree
            bsdf = tree.nodes.get("Principled BSDF")
            tint = self.plan["surface_tints"][name]
            material.diffuse_color = (*tint, 1)
            for kind, ref in zip(("color","normal","roughness"), [self.plan["surface_textures"][name], *self.plan["pbr_maps"][name][:2]]):
                block = tree.nodes.new("ShaderNodeTexImage")
                image = bpy.data.images.load(str(ASSETS / ref.removeprefix("res://assets/")), check_existing=True)
                block.image = image
                if kind == "color":
                    mix = tree.nodes.new("ShaderNodeMixRGB")
                    mix.blend_type="MULTIPLY"; mix.inputs[0].default_value=1; mix.inputs[2].default_value=(*tint,1)
                    tree.links.new(block.outputs[0],mix.inputs[1]); tree.links.new(mix.outputs[0], bsdf.inputs["Base Color"])
                elif kind == "normal":
                    image.colorspace_settings.name="Non-Color"
                    nm=tree.nodes.new("ShaderNodeNormalMap");nm.inputs["Strength"].default_value=.63
                    tree.links.new(block.outputs[0],nm.inputs["Color"]);tree.links.new(nm.outputs[0],bsdf.inputs["Normal"])
                else:
                    image.colorspace_settings.name="Non-Color";tree.links.new(block.outputs[0],bsdf.inputs["Roughness"])
            MATERIALS[key] = material
    def part(self,name):
        if name not in self.batches:self.batches[name]=Batch(name,None)
        return self.batches[name]
    def h(self,p):
        for dx,dy in ((0.,0.),(.00025,0.),(-.00025,0.),(0.,.00025),(0.,-.00025)):
            hit=self.ground.ray_cast((p[0]+dx,p[1]+dy,145),(0,0,-1),220)[0]
            if hit is not None:break
        if hit is None:raise ValueError(f"Missing surveyed terrain at {p}")
        return float(hit.z)
    @staticmethod
    def prism(mesh, ring, bottom, top, mat):
        """Connect matching corners; clockwise input is normalized before generating the sides."""
        ring=[tuple(p) for p in ring]
        if sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(ring,ring[1:]+ring[:1]))<0:
            ring.reverse(); bottom=list(reversed(bottom));top=list(reversed(top))
        lower=[(*p,float(z)) for p,z in zip(ring,bottom)]
        upper=[(*p,float(z)) for p,z in zip(ring,top)]
        mesh.face(lower[::-1],mat);mesh.face(upper,mat)
        for i in range(len(ring)):
            j=(i+1)%len(ring);mesh.face([lower[i],lower[j],upper[j],upper[i]],mat)
    def finish(self,out,name):
        parts=[builder.build() for builder in self.batches.values() if builder.faces]
        all_meshes=parts+self.replaced
        src=HERE/(name+".blend")
        for image in bpy.data.images:
            if image.filepath:
                abs_path=bpy.path.abspath(image.filepath)
                image.filepath=bpy.path.relpath(abs_path,start=str(src.parent))
        bpy.context.preferences.filepaths.save_version=0
        bpy.context.scene.unit_settings.system='METRIC'
        bpy.ops.wm.save_as_mainfile(filepath=str(out/(name+".blend")),compress=True,relative_remap=False)
        # Runtime applies the existing licensed maps by material name; no second texture library in the GLB.
        bpy.ops.export_scene.gltf(filepath=str(out/(name+".glb")),export_format="GLB",export_image_format="NONE",export_texcoords=True,
                                  export_yup=True,export_tangents=False,export_cameras=False,export_lights=False,export_animations=False)
        used={m.name for ob in parts for m in ob.data.materials}
        plan={key:{k:v for k,v in self.plan[key].items() if k in used} for key in ("surface_textures","surface_tints","pbr_maps")}
        plan.update({"new_meshes":[p.name for p in parts],"retired_objects":self.retire,"replacement_meshes":[p.name for p in self.replaced],
                     "borrowed_materials":self.borrowed,"sections":self.sections,"verge_trees":self.tree_levels,"player_points":self.links,
                     "ground_control":"2467cc84 assembled metre-scale triangles or named original surface tile; see support.json"})
        (out/(name+".json")).write_text(json.dumps(plan,indent=1,ensure_ascii=False)+"\n")
        print("CQ_BUILT",name,[(o.name,len(o.data.polygons)) for o in all_meshes])

if __name__=="__main__":
    group,dest=sys.argv[sys.argv.index("--")+1:]
    out=Path(dest).resolve();out.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    repair=Repair()
    if group=="campus":
        from campus import build
    else:
        from streets import build
    build(repair)
    repair.finish(out,"dec03-"+group)
