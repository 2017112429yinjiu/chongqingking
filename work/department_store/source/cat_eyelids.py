"""Build lash margins and sliding lids over the original Fripouille corneas."""
from math import cos, pi, sin, sqrt

import bpy
from mathutils import Vector, geometry
from mathutils.bvhtree import BVHTree

EYE_X, EYE_Y, EYE_Z = .03099, -.39808, .46910
EYE_RADIUS = .02121


def build_lids(rig, coat):
    # Project the adjacent brow/cheek UVs onto each folded lid. This preserves
    # the donor's particular markings on both sides of the nose.
    mesh = coat.data
    tree = BVHTree.FromPolygons([v.co for v in mesh.vertices],
                                [tuple(f.vertices) for f in mesh.polygons], all_triangles=True)
    original_uv = mesh.uv_layers.active.data

    def fur_uv(x, z):
        hit, _, index, _ = tree.ray_cast(Vector((x, -.55, z)), Vector((0, 1, 0)))
        tri = mesh.polygons[index]
        source = [mesh.vertices[i].co for i in tri.vertices]
        uv = [Vector((*original_uv[i].uv, 0)) for i in tri.loop_indices]
        return geometry.barycentric_transform(hit, *source, *uv)[:2]

    poses = [[], [], []]
    faces, uvs, margins = [], [], []
    columns = 32
    for side in (-1, 1):
        for upper in (True, False):
            start = len(uvs)
            # The first sliver carries the pigmented eyelid margin.
            folds = [0, .026, .16, .34, .55, .78, 1]
            for row, fold in enumerate(folds):
                for col in range(columns+1):
                    u = -.999 + 1.998*col/columns
                    x = side*(EYE_X + .02188*u)
                    arc = .02188*sqrt(1-u*u)
                    outer = (1.71 if upper else -1.73)
                    open_angle = (.48 if upper else -.54) + .20*u
                    seam = -.17 + .22*u + .08*u*u
                    for vertices, close in zip(poses, (0, .5, 1)):
                        edge = open_angle + close*(seam-open_angle)
                        if not upper: edge += .035*close
                        angle = edge + (outer-edge)*fold
                        # At full closure the upper margin laps the lower.
                        y = EYE_Y - arc*cos(angle) - (.00055 if upper else .00018)
                        vertices.append((x, y, EYE_Z+arc*sin(angle)))
                    sample_z = (.492 + .009*fold if upper else .447 - .009*fold) + .004*u
                    uvs.append(fur_uv(side*(EYE_X+.016*u), sample_z))
                    if row and col:
                        i = start+row*(columns+1)+col
                        face = [i-columns-2, i-columns-1, i, i-1]
                        if (side<0)==upper: face.reverse()
                        faces.append(face)
                        margins.append(row==1)
    # Follow the upper lid with the existing fur around the orbit. The socket
    # narrows as the skin folds, instead of leaving a round dark outline.
    coat.shape_key_add(name="Basis")
    fold_key = coat.shape_key_add(name="OrbitFold")
    for vertex in mesh.vertices:
        x,y,z = vertex.co
        u=(abs(x)-EYE_X)/EYE_RADIUS
        v=(z-EYE_Z)/EYE_RADIUS
        if abs(u)>1.5 or abs(v)>1.9 or y>-.386: continue
        side_weight = max(0,1-(u/1.5)**2)**2
        brow = max(0,1-((v-.52)/1.02)**2)**2 if v>=.02 else 0
        cheek = max(0,1-((v+.51)/.88)**2)**2 if v<.02 else 0
        point=fold_key.data[vertex.index].co
        point.z += side_weight*(-.009*brow+.0045*cheek)
        point.y -= side_weight*(.0030*brow+.0016*cheek)
    data = bpy.data.meshes.new("Eyelids")
    data.from_pydata(poses[0], [], faces)
    data.update()
    lids = bpy.data.objects.new("Eyelids", data)
    bpy.context.scene.collection.objects.link(lids)
    lids.parent = rig
    # Transfer just the fur colour. Reprojecting the orbit normal map onto a
    # moving fold also reprojects the socket crease and produces shiny stripes.
    fur = bpy.data.materials.new("Short fur on the eyelids")
    fur.use_nodes = True
    pigment = fur.node_tree.nodes.new("ShaderNodeTexImage")
    pigment.image = bpy.data.images["FripouilleCoat"]
    surface = fur.node_tree.nodes.get("Principled BSDF")
    fur.node_tree.links.new(pigment.outputs["Color"], surface.inputs["Base Color"])
    surface.inputs["Roughness"].default_value = .84
    data.materials.append(fur)
    margin = bpy.data.materials.new("Warm pigmented eyelid edge")
    margin.diffuse_color = (.048, .025, .018, 1)
    margin.roughness = .38
    data.materials.append(margin)
    uv = data.uv_layers.new(name="Brow and cheek")
    for face, rim in zip(data.polygons, margins):
        face.use_smooth = True
        face.material_index = int(rim)
        for loop in face.loop_indices:
            uv.data[loop].uv = uvs[data.loops[loop].vertex_index]
    lids.vertex_groups.new(name="Head").add(list(range(len(uvs))), 1, 'REPLACE')
    lids.modifiers.new("Follow the skull", "ARMATURE").object = rig
    lids.shape_key_add(name="Basis")
    for name, vertices in zip(("HalfBlink","Closed"),poses[1:]):
        target = lids.shape_key_add(name=name)
        for dest, xyz in zip(target.data, vertices): dest.co=xyz
    return lids
