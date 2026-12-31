shader_type spatial;
render_mode specular_disabled, cull_back;
// PS1-style surface: nearest-filtered texture and vertex snapping (wobble).
// Lighting is per-pixel on purpose: PS1 vertex lighting needs subdivided meshes, and our
// big flat boxes would stay dark. TODO: affine texture warping.

uniform sampler2D albedo_tex : source_color, filter_nearest, repeat_enable;
uniform vec4 tint : source_color = vec4(1.0);
uniform float snap_resolution = 160.0; // lower = stronger wobble
uniform float emission_strength = 0.0; // > 0 for lamps / windows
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

void fragment() {
	vec4 tex = texture(albedo_tex, UV);
	ALBEDO = tex.rgb * tint.rgb * COLOR.rgb; // COLOR: baked contact shading, white when a mesh has none
	EMISSION = tex.rgb * tint.rgb * emission_strength;
	if (blink_seconds > 0.0) {
		EMISSION *= step(0.45, fract(TIME / blink_seconds));
	}
}
