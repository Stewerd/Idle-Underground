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
		float n = texture(noise, vec2(m.x * .55, m.y * .12 - clock * .5)).r; float torn = (n - .5) * .26;
		float top = smoothstep(hi, hi - .02, y + torn); float low = smoothstep(lo - .015, lo + .015, y + torn);
		float to_hi = abs(y + torn - hi); float to_lo = abs(y + torn - lo); float on_hi = step(.001, hi) * step(hi, 1.02); float on_lo = step(.001, lo);
		float rim = max(exp(-to_hi * 34.0) * on_hi, exp(-to_lo * 34.0) * on_lo); float near = max(exp(-to_hi * 5.0) * on_hi, exp(-to_lo * 5.0) * on_lo);
		// A swelling body of light, not a panel: rounded like an egg, licking at the edge, white hot inside, coloured outside.
		vec2 q = abs(vec2(m.x / (size.x * .5), (m.y - size.y * .46) / (size.y * .54))); float r = pow(pow(q.x, 2.8) + pow(q.y, 2.8), 1.0 / 2.8);
		float lick = texture(noise, vec2(m.x * .5, m.y * .35 - clock * .9)).r; r += (lick - .5) * .30;
		float body = smoothstep(1.0, .70, r); float heart = smoothstep(.95, .15, r);
		float rise = smoothstep(.58, .85, texture(noise, vec2(m.x * 1.1 + .3, m.y * .22 - clock * .9)).r);          // light streaming upward
		vec3 c = mix(tint, pale, heart) * (.85 + .75 * heart) + tint * rise * .9 + pale * (rim * 1.4 + near * .3);
		ALBEDO = c * power; ALPHA = clamp(top * low * mix(.7, 1.0, cover) + rim * .6 * top * low, 0.0, 1.0) * body;
	} else {
		float lit = smoothstep(hi, hi - .01, UV.x); float age = clamp((hi - UV.x) * 1.4, 0.0, 1.0); float line = pow(1.0 - abs(UV.y - .5) * 2.0, 1.5);
		ALBEDO = mix(pale, tint, age) * power * 1.6; ALPHA = lit * line * (1.0 - .75 * age) * cover;
	}
}
