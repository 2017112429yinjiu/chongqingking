"""Make the independently editable infill and closed edge on the public side of the gate."""
from pathlib import Path
import json
import sys

import bpy
from mathutils import Vector

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent / "podium09"))
from street_layer import StreetLayer, UVSurface


class Frontage(StreetLayer):
    def use_existing_donor_images(self):
        super().use_existing_donor_images()
        assets=HERE.parents[3] / "project/chongqing_godot_v05/assets"
        for path,image in self.images.items():
            data=(assets/path).read_bytes()
            if data.startswith(b"version https://git-lfs"):
                raise ValueError(f"Missing texture object: {path}")
            image.pack(data=data,data_len=len(data))


def build(surface, output):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    plan=json.loads(surface.read_bytes())
    layer=Frontage("guoco-low-street",(174,-95.5,19.2),(166.5,-103.5,15.9))
    flags=layer.pbr("jointed grey street flags",(.92,.94,.93),
                    "district_500/jiefang_textures/factory-flags-diff.png",
                    "district_500/jiefang_textures/factory-flags-nor.png",
                    "district_500/jiefang_textures/factory-flags-rough.png",
                    tint=(.92,.94,.93),normal_strength=.63,ambient=.11)
    rim=layer.mapped("sawn grey edging","stone_floor",(.64,.69,.68),strength=.56)
    body=layer.mapped("exposed bedding stone","concrete_wall_006",(.65,.66,.63),strength=.52)
    soil=layer.mapped("permeable tree bed","leaf_scattered_gravel",(.62,.56,.43),strength=.68)
    paving=layer.mesh("COL_GuocoLow_PublicReturnFlags",UVSurface)
    axis=Vector((.91734079,-.39810285));perp=Vector((-axis.y,axis.x))
    origin=Vector((158.360538,-94.836514))
    for slot,material in (("flags",flags),("edge",rim),("soil",soil),("side",body)):
        for raw in plan["faces"][slot]:
            coords=[Vector(a) for a in raw]
            if slot=="side":
                tangent=(coords[1].xy-coords[0].xy).normalized()
                uv=[((p.xy-origin).dot(tangent),p.z) for p in coords]
            elif slot=="soil":
                uv=[((p.x-170.)/.88,(p.y+103.)/.88) for p in coords]
            else:
                uv=[((p.xy-origin).dot(axis)/2.42,(p.xy-origin).dot(perp)/1.60) for p in coords]
            paving.face(coords,material,uv)
    route=plan["route"]
    layer.points["guoco-low"]=[[*route[0],11.283],[*route[1],12.90]]
    layer.points["guoco-low-return"]=[[*route[-1],14.018],[*route[-2],15.70]]
    layer.deliver(output,{"walk_route_en":route,"public_width_m":plan["width_m"],
        "new_ground_m2":plan["area_m2"],"protected_ground_m2":plan["existing_slab_area_kept_m2"],
        "retained_tree":plan["retained_tree"],"surface_sections":plan["surface_sections"],"retained_meshes":plan["source_meshes"]})


if __name__=="__main__":
    args=sys.argv[sys.argv.index("--")+1:]
    build(Path(args[0]),Path(args[1]))
