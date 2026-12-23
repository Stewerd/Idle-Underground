extends RefCounted
# Original vector badges. Rasterized once per session at high DPI.
const PATHS := {
"pick":"""<path fill="#bd6836" d="M7 51L44 8l8 7L16 59l-8 1z"/><path stroke="#ffd18b" d="M13 51l27-32"/><path fill="#a6c7d6" d="M8 7Q52 2 58 54L44 35 29 20z"/><path stroke="#f4ffff" d="M21 10q23 3 29 21"/><path fill="#ffb434" d="M28 22l9-12 13 11-10 12z"/><path stroke="#fff3a5" d="M35 20l4-5 6 5"/>""",
"crew":"""<path fill="#da7d48" d="M12 29h41v13Q49 59 32 60T12 41z"/><path fill="#ffd293" d="M16 32h33v13l-6 6-11-4-10 4-6-7z"/><path d="M24 38v3m16-3v3"/><path fill="#ffab22" d="M9 29Q10 8 32 7q22 1 23 22l5 2v5H4v-5z"/><path stroke="#ffed94" d="M16 23q2-7 7-9M11 30h42"/><path fill="#946134" d="M26 5h12v22H26z"/><circle fill="#568496" cx="32" cy="22" r="11"/><circle fill="#fff69c" cx="32" cy="22" r="7"/><path stroke="#fff" d="M29 21l2-2"/>""",
"research":"""<path fill="#caedf4" d="M23 7h18v6h-3v13l18 23q4 9-7 10H14Q4 57 9 49l17-23V13h-3z"/><path fill="#a36cea" d="M23 36q9 4 18 0l11 15q2 4-5 4H17q-7 0-5-4z"/><path fill="#ffc953" d="M20 5h24v8H20z"/><path stroke="white" d="M20 48l5-7m6-23v9"/><circle cx="37" cy="47" r="4" fill="#f5d5ff" stroke="none"/><path fill="#ffda53" d="M51 12l2 6 6 2-6 2-2 6-2-6-6-2 6-2z"/>""",
"museum":"""<path fill="#c78347" d="M9 22h46v33H9z"/><path fill="#ffde8e" d="M11 23h8v30h-8zm17 0h8v30h-8zm17 0h8v30h-8z"/><path fill="#f5b454" d="M4 18L32 4l28 14v7H4zM5 52h54v7H5z"/><path stroke="#ffe7a4" d="M9 19L32 8l23 11M11 55h42"/><path fill="#5ee2bd" d="M25 16l7-6 7 6-7 6z"/>""",
"shop":"""<path fill="#edb76e" d="M9 20h46v37H9z"/><path fill="#547489" d="M16 37h14v20H16zm21 0h12v11H37z"/><path fill="#f26043" d="M11 9h42l7 15q-1 13-14 6-6 6-14 0-7 6-14 0-13 7-14-6z"/><path fill="#fff1bf" d="M20 9h9l-3 19q-6 7-11 0zm15 0h9l5 19q-5 7-11 0z"/><path stroke="#fff4ba" d="M16 14h33"/>""",
"coin":"""<circle fill="#e8861c" cx="32" cy="34" r="27"/><circle fill="#ffda43" cx="32" cy="30" r="26"/><circle stroke="#e08714" fill="#ffb619" cx="32" cy="30" r="19"/><path stroke="#fff5aa" d="M11 27Q14 10 31 9"/><path fill="#fff399" stroke="#e58e16" d="M32 15l10 15-10 15-10-15z"/>""",
"cart":"""<path fill="#94aeca" d="M10 26l7-14 12 4L40 6l13 9 3 13z"/><path fill="#a36236" d="M6 24h52l-7 24H13z"/><path stroke="#f6b76e" d="M16 32h32m-30 8h28"/><path fill="#7d99ac" d="M4 21h56v7H4zM11 44h42v6H11z"/><circle fill="#68859a" cx="18" cy="54" r="6"/><circle fill="#68859a" cx="46" cy="54" r="6"/>""",
"lift":"""<path fill="#8caabb" d="M10 9h44v46H10z"/><path fill="#394958" d="M17 15h30v34H17z"/><path stroke="#ffc855" stroke-width="5" d="M22 18l20 28m0-28L22 46"/><path fill="#f4ae40" d="M5 5h54v8H5zm0 46h54v8H5z"/>""",
"mill":"""<path fill="#bf684c" d="M19 5h26l2 18 10 12v23H7V35l10-12z"/><path fill="#624450" d="M17 55V42a15 15 0 0 1 30 0v13z"/><path fill="#ffb12e" d="M26 55q-9-6 0-15l3 5 7-13q15 18 2 23z"/><path fill="#ffc26d" d="M14 6h36v8H14zm-3 15h42v7H11z"/>""",
"rock":"""<path fill="#8495aa" d="M4 41l13-26 22-6 18 14 4 22-16 10H18z"/><path fill="#dce4e9" d="M17 15l22-6 10 10-18 14-17-3z"/><path fill="#a9c7d2" d="M14 30l17 3 8 21H18L4 41z"/><path d="M31 33l26-10m-18 31 8-14" fill="none"/>""",
"shaft":"""<path fill="#9b643c" d="M9 5h10v54H9zm36 0h10v54H45z"/><path fill="#ffbf56" d="M6 10h52v7H6zm0 18h52v7H6zm0 18h52v7H6z"/>""",
"gear":"""<path fill="#9bb4c2" d="M25 4h14l2 8 7 3 7-3 6 12-7 6v6l6 5-7 11-8-3-5 3-2 8H25l-2-8-6-3-7 3-7-12 7-5v-7l-6-5 7-11 7 3 6-3z"/><circle fill="#fff1c0" cx="32" cy="32" r="12"/><circle fill="#725344" cx="32" cy="32" r="7"/>""",
"gift":"""<path fill="#e95437" d="M9 25h46v32H9zM4 17h56v12H4z"/><path fill="#ffcd45" d="M26 16h12v41H26zM32 16C3 22 11-11 32 16 52-11 60 22 32 16z"/>""",
"medal":"""<path fill="#dd5540" d="M7 4h16l10 24L42 4h16L40 36H24z"/><circle fill="#ffc140" cx="32" cy="40" r="20"/><path fill="#fff1a4" stroke="#c7771c" d="M32 26l4 9 11 1-8 7 2 10-9-5-9 5 2-10-8-7 11-1z"/>""",
"lock":"""<path fill="#8195a6" d="M15 32V20a17 17 0 0 1 34 0v12h-9V20a8 8 0 0 0-16 0v12z"/><rect fill="#e3a640" x="9" y="26" width="46" height="32" rx="6"/><path d="M32 39v9" stroke-width="7"/>"""
}
static var cache := {}

static func get_icon(id: String) -> Texture2D:
	if not cache.has(id):
		var img := Image.new()
		var svg := '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64"><g stroke="#432a26" stroke-width="3" stroke-linejoin="round" stroke-linecap="round">'+str(PATHS[id])+'</g></svg>'
		if img.load_svg_from_string(svg,2.0) != OK:
			push_error(id)
		img.generate_mipmaps()
		cache[id] = ImageTexture.create_from_image(img)
	return cache[id]
