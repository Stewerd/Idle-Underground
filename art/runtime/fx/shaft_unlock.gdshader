// Rock slabs of shaft_unlock: all slabs in one draw, each moved by its own place and spin. Painted light, so no room light has to reach them.
// COLOR.r stone value, COLOR.g joint mask, COLOR.b random per slab. UV2.x slab index. VERTEX is relative to the slab's own centre.
shader_type spatial;
render_mode unshaded, shadows_disabled, fog_disabled;
uniform sampler2D stone : source_color, repeat_enable, filter_linear_mipmap;
uniform sampler2D noise : repeat_enable, filter_linear_mipmap;
uniform vec4 rest[20];             // xyz closed position
uniform vec4 place[20];            // xyz position, w scale
uniform vec4 spin[20];             // quaternion
uniform vec3 rock = vec3(.2);      // linear
uniform vec3 glow = vec3(1.0);     // linear
uniform float heat = 0.0;          // brightness of the light behind the joints
uniform float reach = 0.0;         // metres from the blow point that the light has crept
uniform float flood = 0.0;         // light that hits the flying slabs from the room
uniform vec3 blow = vec3(0.0, 2.0, 1.4);
varying float away;
varying float back;
varying float key;
varying vec2 at;

vec3 turn(vec4 q, vec3 v) { return v + 2.0 * cross(q.xyz, cross(q.xyz, v) + q.w * v); }

void vertex() {
	int i = int(UV2.x + .5); vec3 local = VERTEX;
	away = distance(rest[i].xy + local.xy, blow.xy);
	at = rest[i].xy + local.xy;
	vec3 n = turn(spin[i], NORMAL); VERTEX = turn(spin[i], local) * place[i].w + place[i].xyz; NORMAL = n;
	key = max(dot(n, normalize(vec3(-.55, .70, .45))), 0.0);
	back = max(dot(n, normalize(blow + vec3(0.0, 0.0, -1.2) - VERTEX)), 0.0);
}

void fragment() {
	vec3 t = texture(stone, UV).rgb; float lum = dot(t, vec3(.33));
	vec3 c = rock * t * COLOR.r * (.10 + 1.75 * key * key) * mix(1.0, .18, COLOR.g);
	float crept = smoothstep(0.0, 1.1, reach - away) * heat;
	float vein = smoothstep(.36, .16, lum) * smoothstep(2.6, .4, away - reach * .25);
	// Uneven light: some joints burn, others only smoulder, and it drifts.
	float live = smoothstep(.30, .72, texture(noise, at * vec2(.13, .07) + vec2(TIME * .02, TIME * .05)).g) * 1.15 + .22 + .5 * smoothstep(2.2, .3, away);
	float seam = pow(COLOR.g, 2.6);
	c += glow * crept * live * (seam * 3.0 + COLOR.g * COLOR.g * .28 + vein * .9) + vec3(1.0) * crept * live * pow(COLOR.g, 7.0) * .9;
	c += glow * t * flood * (back * back * back * 1.9 + .03 + .5 * COLOR.g);
	ALBEDO = c;
}
