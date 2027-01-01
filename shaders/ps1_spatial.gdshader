shader_type spatial;
render_mode specular_disabled, cull_back;
// PS1-style surface: nearest-filtered texture and vertex snapping (wobble).
// Lighting is per-pixel on purpose: PS1 vertex lighting needs subdivided meshes, and our
// big flat boxes would stay dark. TODO: affine texture warping.

uniform sampler2D albedo_tex : source_color, filter_nearest, repeat_enable;
uniform vec4 tint : source_color = vec4(1.0);
uniform float snap_resolution = 160.0; // lower = stronger wobble
uniform float emission_strength = 0.0; // > 0 for lamps / windows
uniform bool cutout = false; // drop the empty pixels of a leaf or wire mesh texture
uniform float blink_seconds = 0.0; // > 0: the emission goes on and off with this period

varying vec3 view_pos; // where the point really is, before snapping

void vertex() {
	vec4 view = MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
	view_pos = view.xyz;
	vec4 clip = PROJECTION_MATRIX * view;
	if (clip.w > 0.001) {
		vec3 ndc = clip.xyz / clip.w;
		ndc.xy = floor(ndc.xy * snap_resolution + 0.5) / snap_resolution;
		clip.xyz = ndc * clip.w;
	}
	POSITION = clip;
}

const int TAPS = 4;
const float TAP_SPREAD = 1.6; // in screen pixels; wider = calmer but softer

// Average of the texels under a pixel: thin painted lines do not blink when the camera moves.
vec4 area_sample(vec2 uv, vec2 dx, vec2 dy) {
	vec4 sum = vec4(0.0);
	for (int i = 0; i < TAPS; i++) {
		for (int j = 0; j < TAPS; j++) {
			vec2 at = ((vec2(float(i), float(j)) + 0.5) / float(TAPS) - 0.5) * TAP_SPREAD;
			sum += textureLod(albedo_tex, uv + dx * at.x + dy * at.y, 0.0);
		}
	}
	return sum / float(TAPS * TAPS);
}

// Snapping moves a surface on screen but not in depth, so a picture and the wall 1 cm behind it took turns in front.
// Depth is taken from the real plane of the triangle, at this pixel.
float true_depth(vec2 screen_uv, mat4 projection) {
	vec3 normal = cross(dFdx(view_pos), dFdy(view_pos));
	vec3 ray = vec3((screen_uv * 2.0 - 1.0) / vec2(projection[0][0], projection[1][1]), -1.0);
	float facing = dot(normal, ray);
	float z = view_pos.z;
	if (abs(facing) > 0.001 * length(normal) * length(ray)) { // edge-on: no usable plane
		z = -dot(normal, view_pos) / facing;
	}
	z = clamp(z, view_pos.z * 1.02, view_pos.z * 0.98);
	vec4 clip = projection * vec4(0.0, 0.0, z, 1.0);
	return clip.z / clip.w * 0.5 + 0.5;
}

void fragment() {
	vec2 dx = dFdx(UV);
	vec2 dy = dFdy(UV);
	vec2 size = vec2(textureSize(albedo_tex, 0));
	bool close_up = max(length(dx * size), length(dy * size)) < 0.35; // texels wider than 3 pixels: keep them sharp
	vec4 tex = close_up ? texture(albedo_tex, UV) : area_sample(UV, dx, dy);
	if (cutout && tex.a < 0.5) {
		discard;
	}
	ALBEDO = tex.rgb * tint.rgb * COLOR.rgb; // COLOR: baked contact shading, white when a mesh has none
	EMISSION = tex.rgb * tint.rgb * emission_strength;
	if (blink_seconds > 0.0) {
		EMISSION *= step(0.45, fract(TIME / blink_seconds));
	}
	DEPTH = true_depth(SCREEN_UV, PROJECTION_MATRIX);
}
