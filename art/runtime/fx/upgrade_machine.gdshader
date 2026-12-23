// Light curtain and outline of the machine upgrade. part 0: curtain between lo and hi (0 bottom, 1 top); part 1: ribbon round the outline, lit up to `hi` and fading.
shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform sampler2D noise : repeat_enable, filter_linear_mipmap;
uniform int part = 0;
uniform vec3 tint : source_color = vec3(1.0);
uniform vec3 pale : source_color = vec3(1.0);
uniform vec2 size = vec2(2.0, 2.2);
uniform float lo = 0.0;
uniform float hi = 0.0;
uniform float cover = 1.0;
uniform float power = 1.5;
uniform float clock = 0.0;

void fragment() {
	if (part == 0) {
		float y = 1.0 - UV.y; vec2 m = vec2(UV.x - .5, y) * size;
		float n = texture(noise, vec2(m.x * .55, m.y * .12 - clock * .5)).r; float torn = (n - .5) * .07;
		float top = smoothstep(hi, hi - .02, y + torn); float low = smoothstep(lo - .015, lo + .015, y + torn);
		float to_hi = abs(y + torn - hi); float to_lo = abs(y + torn - lo); float on_hi = step(.001, hi) * step(hi, 1.02); float on_lo = step(.001, lo);
		float rim = max(exp(-to_hi * 34.0) * on_hi, exp(-to_lo * 34.0) * on_lo); float near = max(exp(-to_hi * 5.0) * on_hi, exp(-to_lo * 5.0) * on_lo);
		// Soft rounded column: solid where the machine is, melting away at the sides and corners.
		vec2 q = abs(vec2(m.x, m.y - size.y * .5)) - size * .5 + .42; float edge = length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - .42;
		float body = smoothstep(0.0, -.16 - .12 * n, edge);
		vec2 g = abs(fract(m / .22 + .5) - .5); float grid = smoothstep(.09, .02, min(g.x, g.y)) * near;     // blueprint squares only beside the scanning edge
		float shafts = texture(noise, vec2(m.x * .9 + clock * .05, clock * .11)).r * .6 + texture(noise, vec2(m.x * 1.7 - clock * .06, .37 + clock * .07)).r * .4;
		float rise = smoothstep(.62, .8, texture(noise, vec2(m.x * 1.9 + .3, m.y * .16 - clock * .8)).r);          // glints streaming upward
		float heart = exp(-m.x * m.x * 2.2 / (size.x * size.x * .25));
		vec3 c = mix(tint * tint * .55, tint, clamp(shafts * 1.5 - .25, 0.0, 1.0)); c = mix(c, pale, clamp(heart * .3 * shafts * 1.6 + near * .35, 0.0, 1.0)) + pale * (grid * .3 + rim * 1.5 + rise * .22);
		ALBEDO = c * power; ALPHA = clamp(top * low * mix(.6, 1.0, cover) + rim * .9, 0.0, 1.0) * body;
	} else {
		float lit = smoothstep(hi, hi - .01, UV.x); float age = clamp((hi - UV.x) * 1.4, 0.0, 1.0); float line = pow(1.0 - abs(UV.y - .5) * 2.0, 1.5);
		ALBEDO = mix(pale, tint, age) * power * 1.6; ALPHA = lit * line * (1.0 - .75 * age) * cover;
	}
}
