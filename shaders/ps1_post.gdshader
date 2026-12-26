shader_type canvas_item;
// Full-screen post effect: colour quantisation, Bayer dither, film grain, vignette.
// Put on a ColorRect that covers the screen (mouse_filter = ignore).

uniform sampler2D screen_tex : hint_screen_texture, filter_nearest;
uniform float color_levels = 32.0;
uniform float dither_strength = 0.04;
uniform float grain_strength = 0.04;
uniform float vignette_strength = 0.45;

const float BAYER[16] = float[16](
	0.0, 8.0, 2.0, 10.0,
	12.0, 4.0, 14.0, 6.0,
	3.0, 11.0, 1.0, 9.0,
	15.0, 7.0, 13.0, 5.0
);

float hash21(vec2 p) {
	p = fract(p * vec2(123.34, 456.21));
	p += dot(p, p + 45.32);
	return fract(p.x * p.y);
}

void fragment() {
	vec3 c = texture(screen_tex, SCREEN_UV).rgb;
	int bx = int(FRAGCOORD.x) % 4;
	int by = int(FRAGCOORD.y) % 4;
	float b = BAYER[by * 4 + bx] / 16.0 - 0.5;
	c += b * dither_strength;
	c = floor(c * color_levels + 0.5) / color_levels;
	c += (hash21(SCREEN_UV * 1000.0 + vec2(TIME)) - 0.5) * grain_strength;
	float v = smoothstep(0.85, 0.25, distance(SCREEN_UV, vec2(0.5)));
	c *= mix(1.0, v, vignette_strength);
	COLOR = vec4(c, 1.0);
}