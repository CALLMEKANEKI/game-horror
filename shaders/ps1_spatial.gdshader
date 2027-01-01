shader_type spatial;
render_mode specular_disabled, cull_back;
// PS1-style surface: nearest-filtered texture and vertex snapping (wobble).
// Lighting is per-pixel on purpose: PS1 vertex lighting needs subdivided meshes, and our
// big flat boxes would stay dark. TODO: affine texture warping.

uniform sampler2D albedo_tex : source_color, filter_nearest, repeat_enable;
uniform vec4 tint : source_color = vec4(1.0);
uniform float snap_resolution = 160.0; // lower = stronger wobble
uniform float emission_strength = 0.0; // > 0 for lamps / windows
uniform bool fine_lines = false; // average the texels under a pixel: thin painted lines do not break up far away
uniform bool cutout = false; // drop the empty pixels of a leaf or wire mesh texture
uniform float blink_seconds = 0.0; // > 0: the emission goes on and off with this period

void vertex() {
	vec4 clip = PROJECTION_MATRIX * (MODELVIEW_MATRIX * vec4(VERTEX, 1.0));
	if (clip.w > 0.001) {
		vec3 ndc = clip.xyz / clip.w;
		ndc.xy = floor(ndc.xy * snap_resolution + 0.5) / snap_resolution;
		clip.xyz = ndc * clip.w;
	}
	POSITION = clip;
}

const int TAPS = 6;

vec4 area_sample(vec2 uv, vec2 dx, vec2 dy) {
	vec4 sum = vec4(0.0);
	for (int i = 0; i < TAPS; i++) {
		for (int j = 0; j < TAPS; j++) {
			vec2 at = (vec2(float(i), float(j)) + 0.5) / float(TAPS) - 0.5;
			sum += textureLod(albedo_tex, uv + dx * at.x + dy * at.y, 0.0);
		}
	}
	return sum / float(TAPS * TAPS);
}

void fragment() {
	vec4 tex = fine_lines ? area_sample(UV, dFdx(UV), dFdy(UV)) : texture(albedo_tex, UV);
	if (cutout && tex.a < 0.5) {
		discard;
	}
	ALBEDO = tex.rgb * tint.rgb * COLOR.rgb; // COLOR: baked contact shading, white when a mesh has none
	EMISSION = tex.rgb * tint.rgb * emission_strength;
	if (blink_seconds > 0.0) {
		EMISSION *= step(0.45, fract(TIME / blink_seconds));
	}
}
