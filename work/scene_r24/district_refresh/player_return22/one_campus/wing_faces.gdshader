shader_type spatial;
render_mode unshaded, fog_disabled, cull_back;
uniform vec2 near_en;
uniform vec2 long_en;
uniform vec2 inward_en;
uniform float length_m;
uniform float gallery_depth;
uniform float roof_height;
varying vec3 world_point;
varying vec3 world_normal;
void vertex() {
    world_point = (MODEL_MATRIX * vec4(VERTEX, 1.)).xyz;
    world_normal = MODEL_NORMAL_MATRIX * NORMAL;
}
void fragment() {
    vec2 en = vec2(world_point.x, -world_point.z) - near_en;
    float along = dot(en, long_en);
    float depth = dot(en, inward_en);
    // Count an exterior gable only on an outward-facing end triangle. Inside
    // returns, edge-on copings and gallery jambs are separately visible surfaces.
    float end_normal = dot(normalize(world_normal).xz * vec2(1.,-1.),long_en);
    bool outward_end = (along < .50 && end_normal < -.62) ||
                        (along > length_m-.50 && end_normal > .62);
    if (world_point.y > roof_height && world_normal.y > .62) {
        ALBEDO = vec3(1., 0., 1.);
    } else if (outward_end) {
        ALBEDO = vec3(1., 0., 0.);
    } else if (depth < gallery_depth) {
        ALBEDO = vec3(0., 1., 0.);
    } else {
        ALBEDO = vec3(1., 1., 0.);
    }
}
