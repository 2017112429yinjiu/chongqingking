"""Compare registered optical/physical rays and the layer below the Nanqu divider."""
import argparse
from collections import Counter
import json
from pathlib import Path

TILE = "COL_Outer500_Surface_07_03"
BANK = "R22_Bank_Outer"
ROADS = {"COL_EastSeam_Nanqu", "COL_Road_1189963547_0_asphalt"}


def read(path):
    return json.loads(path.read_bytes())


def owner(hit, collision=False):
    if not hit:
        return ""
    return hit["owner"].split("/")[-2 if collision else -1]


def view_comparison(old, new):
    output = {}
    for name, source in old["views"].items():
        result = new["views"][name]
        assert source["eye_enu"] == result["eye_enu"] and source["target_enu"] == result["target_enu"]
        sample = []
        for before, after in zip(source["rays"], result["rays"]):
            assert before["screen_px"] == after["screen_px"] and before["direction_enu"] == after["direction_enu"]
            def values(ray):
                optical, physical = ray["visible"][0], ray["physical"]
                return {"visible_owner":owner(optical), "solid_owner":owner(physical, True),
                        "visible_enu":optical["at_enu"],"physical_enu":physical.get("at_enu"),
                        "visible_m":optical["m"],"solid_m":physical.get("m")}
            sample.append({"pixel":before["screen_px"],"before":values(before),"after":values(after)})
        output[name]=sample
    old = [s["before"] for s in output["windows-nanqu-wall"][:5]]
    assert all(s["visible_owner"] == s["solid_owner"] == TILE for s in old[:4])
    assert old[4]["visible_owner"] == BANK and old[4]["solid_owner"] in ROADS
    return output


def inside_same_layer(before, after):
    old_counts, new_counts=Counter(),Counter()
    old_empty=[];new_empty=[];higher=[];transitions=[];new_bad=[]
    for old, new in zip(before, after):
        assert old[:2] == new[:2]
        a,b=old[2],new[2]
        old_counts[a[0] if a else "(no hit)"]+=1
        new_counts[b[0] if b else "(no hit)"]+=1
        if not a:old_empty.append(old[:2])
        if not b:new_empty.append(old[:2])
        if a and a[0]==TILE:
            transitions.append([*old[:2],a,b])
            if b and b[0] in ROADS:
                higher.append(a[1]-b[1])
        if b and b[0] in (TILE,BANK) and (not a or a[0]!=b[0]):
            new_bad.append([*new[:2],a,b])
    return {"count":len(after),"old_counts":dict(old_counts),"new_counts":dict(new_counts),
            "soil_changes":transitions,"new_soil_occlusions":new_bad,
            "same_no_hit_coordinates":old_empty==new_empty,"resolved_heights_m":sorted(higher)}


def evaluate(old_contacts, new_contacts, old_rays, new_rays):
    old, new = read(old_contacts), read(new_contacts)
    assert len(old["dense"]) == len(new["dense"]) == 4845
    assert set(old["mesh_identity"]) == set(new["mesh_identity"])
    views = view_comparison(read(old_rays),read(new_rays))
    dense = inside_same_layer(old["dense"],new["dense"])
    guards=[]
    for a,b in zip(old["guards"],new["guards"]):
        assert a[:2] == b[:2]
        if a[2] != b[2]:guards.append([a[:2],a[2],b[2]])
    rays = views["windows-nanqu-wall"][:5]
    lows = views["low-along-the-wall"]+views["low-back-to-the-core"]
    expected = ROADS | {"COL_EastSeam_SplitterWall","COL_R23_PathFoundations","COL_EastSeam_Kerb","EastSeam_LanePaint","Road_paint_1189963547_line_white"}
    checks={
        "four_correct_submitted_earth_hits_and_one_visual_bank_reproduced":True,
        "five_first_visible_and_solid_hits_on_road_or_wall":all(z['after']['visible_owner'] in expected and z['after']['solid_owner'] in expected for z in rays),
        "low_first_hits_clear_of_both_earth_layers":all(z['after']['visible_owner'] not in (TILE,BANK) and z['after']['solid_owner'] not in (TILE,BANK) for z in lows),
        "fifth_physical_hit_unchanged":rays[4]['before']['solid_owner']==rays[4]['after']['solid_owner'] and rays[4]['before']['physical_enu']==rays[4]['after']['physical_enu'],
        "all_previously_exposed_soil_resolved_to_road":bool(dense['soil_changes']) and all(bool(row[3]) and row[3][0] in ROADS for row in dense['soil_changes']),
        "no_new_void_or_soil":dense['same_no_hit_coordinates'] and not dense['new_soil_occlusions'],
        "all_offsite_guards_identical":not guards and len(old["guards"])==len(new["guards"]),
        "upper_layer_and_all_named_road_wall_meshes_identical":old["upper"]==new["upper"] and old["mesh_identity"]==new["mesh_identity"],
        "original_material_and_collision_role_retained":all(old["banks"][k]["shader"]==new["banks"][k]["shader"] and old["banks"][k]["solid_bodies"]==new["banks"][k]["solid_bodies"] for k in (BANK,TILE)),
    }
    return {"checks":checks,"eyes":views,"same_layer":dense,"guard_count":len(new["guards"]),
            "guard_differences":guards,"upper_columns":len(new["upper"]),"named_meshes":new["mesh_identity"],"materials_and_bodies":new["banks"]}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ("old_contacts","new_contacts","old_rays","new_rays","output"):
        parser.add_argument(key,type=Path)
    args=parser.parse_args()
    result=evaluate(args.old_contacts,args.new_contacts,args.old_rays,args.new_rays)
    args.output.write_text(json.dumps(result,ensure_ascii=False,indent=1)+"\n")
    print(result["checks"])
    for hit in result["eyes"]["windows-nanqu-wall"][:5]:
        print(hit["pixel"],hit["before"]["visible_owner"],hit["after"]["visible_owner"],hit["after"]["solid_owner"])
    raise SystemExit(0 if all(result["checks"].values()) else 2)
