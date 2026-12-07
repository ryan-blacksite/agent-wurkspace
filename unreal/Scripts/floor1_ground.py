"""Floor 1 ground: replace the default grid / grey desert outside the building with a real site (AWK-12).

Ryan's Floor 1 shots showed the engine's checker grid around the building and bare grey dunes beyond it.
This gives the landscape one material, generated from world position like the Floor 1 materials (no texture
files), in three zones measured from the building's outline in layout/floor1.json:

- a paved plaza: 60 x 60 cm light concrete pavers with joints, per-slab tone and light weathering;
- a granite kerb, then lawn: mown grass with clumps, colour variation and darker damp patches;
- the hills further out: meadow, drier and more varied, with exposed soil on steep ground.

Any other actor still using the engine's WorldGridMaterial outside the building is listed in the log.
Safe to run again. Run after floor1_look.py:
    py "Scripts/floor1_ground.py"
It saves the material and the landscape itself.
"""
import importlib.util
import json
import os

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("floor1_look", os.path.join(HERE, "floor1_look.py"))
look = importlib.util.module_from_spec(spec)
spec.loader.exec_module(look)   # helpers only: floor1_look runs main() only as a script

MAT = "/Game/Materials/M_Ground"
PLAZA = 900.0   # cm of paving around the building
KERB = 30.0     # cm granite kerb between paving and lawn
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def building_rect():
    """The building's footprint in UE cm (X = layout y * 100, Y = layout x * 100)."""
    project = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
    layout = json.load(open(os.path.join(project, "..", "layout", "floor1.json")))
    b = layout["bounds"]
    return b["y0"] * 100.0, b["x0"] * 100.0, b["y1"] * 100.0, b["x1"] * 100.0


GROUND = look.LIB + """
float2 p = P.xy;
// distance (cm) from the building's footprint; 0 inside it
float2 d2 = max(max(BMIN - p, p - BMAX), 0.0);
float d = length(d2);
float big = k.fbm(p * 0.0007);
float mid = k.fbm(p * 0.006);

// paving: 60 cm square slabs, staggered rows, joints, per-slab tone, weathering
float s = 60.0;
float row = floor(p.y / s);
float2 q = float2(p.x / s + (fmod(abs(row), 2.0) * 0.5), p.y / s);
float2 cell = floor(q); float2 f = frac(q);
float sid = k.h(cell);
float joint = (min(min(f.x, 1.0 - f.x), min(f.y, 1.0 - f.y)) < 0.012) ? 1.0 : 0.0;
float3 pave = float3(0.42, 0.405, 0.38) * (0.86 + sid * 0.18) * (0.9 + mid * 0.2);
pave = lerp(pave, pave * 0.82, smoothstep(0.55, 0.8, k.fbm(p * 0.02 + sid * 9.0)));   // stains
pave = lerp(pave, float3(0.11, 0.105, 0.10), joint);
float rPave = 0.62 + mid * 0.15 + joint * 0.25;

// kerb
float3 kerb = float3(0.30, 0.30, 0.31) * (0.9 + k.n(p * 0.08) * 0.2);

// lawn: mown grass with clumps and damp patches
float blade = k.n(p * 0.9) * 0.5 + k.n(p * 2.3 + 3.0) * 0.3 + k.n(p * 0.25) * 0.2;
float3 lawn = lerp(float3(0.045, 0.075, 0.022), float3(0.11, 0.16, 0.045), blade);
lawn = lerp(lawn, lawn * float3(0.75, 0.85, 0.7), smoothstep(0.55, 0.75, big));
lawn *= 0.85 + mid * 0.3;

// meadow on the hills: drier and patchier, soil where it is thin
float3 dry = lerp(float3(0.16, 0.15, 0.07), float3(0.24, 0.21, 0.11), blade);
float3 meadow = lerp(lawn, dry, smoothstep(0.35, 0.7, big + mid * 0.3));
meadow = lerp(meadow, float3(0.17, 0.13, 0.09), smoothstep(0.72, 0.9, k.fbm(p * 0.002 + 5.0)));

float tPlaza = step(d, PLAZA);
float tKerb = step(PLAZA, d) * step(d, PLAZA + KERB);
float tMeadow = smoothstep(4000.0, 9000.0, d);
float3 grass = lerp(lawn, meadow, tMeadow);
float3 c = lerp(grass, kerb, tKerb);
c = lerp(c, pave, tPlaza);
R = lerp(lerp(0.9, 0.55, tKerb), rPave, tPlaza);
return c;
"""


def material(rect):
    x0, y0, x1, y1 = rect
    code = (GROUND.replace("BMIN", "float2(%.1f, %.1f)" % (x0, y0))
                  .replace("BMAX", "float2(%.1f, %.1f)" % (x1, y1))
                  .replace("PLAZA", "%.1f" % PLAZA).replace("KERB", "%.1f" % KERB))
    mat = look.opaque(MAT, code, specular=0.35)
    look.mel.recompile_material(mat)
    unreal.EditorAssetLibrary.save_loaded_asset(mat, False)
    return mat


def apply(mat):
    n = 0
    for a in eas.get_all_level_actors():
        if isinstance(a, unreal.LandscapeProxy):
            a.modify()
            a.set_editor_property("landscape_material", mat)
            n += 1
    return n


def grid_leftovers(rect):
    x0, y0, x1, y1 = rect
    out = []
    for a in eas.get_all_level_actors():
        loc = a.get_actor_location()
        if x0 <= loc.x <= x1 and y0 <= loc.y <= y1:
            continue
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            for m in c.get_materials():
                if m and "WorldGridMaterial" in m.get_path_name():
                    out.append(a.get_actor_label())
    return sorted(set(out))


def main():
    rect = building_rect()
    mat = material(rect)
    n = apply(mat)
    left = grid_leftovers(rect)
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    unreal.log(f"floor1_ground: building {[round(v) for v in rect]}, {n} landscape actors set to {MAT}, "
               f"grid-material actors outside: {left or 'none'}, saved")


if __name__ == "__main__":
    main()
