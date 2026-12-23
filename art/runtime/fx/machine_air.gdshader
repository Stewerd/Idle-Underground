// Streams of moving air. All ribbons are one mesh: UV.x runs along a ribbon, UV.y across, UV2 holds two random numbers, COLOR.r the ribbon's place around the axis.
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform vec3 dir = vec3(1.0, 0.0, 0.0);
uniform vec3 tint : source_color = vec3(1.0);
uniform float reach = 1.8;
uniform float width = .3;      // radius of the opening
uniform float fan = .25;       // how far the streams spread apart along the way
uniform float clock = 0.0;
uniform float gain = 0.0;
varying float shown;

vec3 path(float s, vec2 r, float around) {
	vec3 side = normalize(cross(dir, abs(dir.y) > .8 ? vec3(1.0, 0.0, 0.0) : vec3(0.0, 1.0, 0.0))); vec3 up = cross(side, dir);
	float a = around * 6.2832 + s * (r.x - .5) * 2.2;
	vec3 out_ = side * cos(a) + up * sin(a);
	float wave = sin(s * (5.0 + 3.0 * r.y) - clock * 2.6 + r.x * 40.0) * .07 * s;
	return dir * s * reach * (.7 + .5 * r.y) + out_ * (width * (.35 + .65 * r.x) + fan * s * reach + wave);
}

void vertex() {
	float s = UV.x;
	vec3 at = (MODEL_MATRIX * vec4(path(s, UV2, COLOR.r), 1.0)).xyz; vec3 ahead = (MODEL_MATRIX * vec4(path(s + .02, UV2, COLOR.r), 1.0)).xyz;
	vec3 view = INV_VIEW_MATRIX[2].xyz; vec3 across = cross(normalize(ahead - at), view); across /= max(length(across), .2);
	at += across * (UV.y - .5) * mix(.04, .12, s);
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(at, 1.0);
	shown = COLOR.r;
}

void fragment() {
	// A gust runs along each ribbon: a crisp head and a long soft tail, then a pause of its own length.
	float speed = .55 + .5 * UV2.y; float turn = clock * speed + UV2.x * 9.0; float beat = floor(turn);
	float head = fract(turn) * 1.55; float behind = head - UV.x;
	float gust = smoothstep(0.0, .06, behind) * (1.0 - smoothstep(.1, .62, behind));
	float ends = smoothstep(0.0, .08, UV.x) * (1.0 - smoothstep(.62, 1.0, UV.x));
	float line = 1.0 - abs(UV.y - .5) * 2.0; line = line * line * (3.0 - 2.0 * line);
	float strength = .45 + .55 * fract(sin(beat * 12.9 + shown * 78.2) * 437.5);
	ALBEDO = tint; ALPHA = gust * ends * line * strength * gain;
}
