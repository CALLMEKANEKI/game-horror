extends "res://scripts/core/location_scene.gd"
## Chapter 1, end of day 3, drinks at Kaine's flat (L03). The player is Kaine on the sofa, Kai sits beside him.
## Kai drinks between the parts of the conversation. Then the news on television bring them to the case of Kai.
## The last words are heard over the face of Kaine, who drinks. Flag "drinks_done" ends it.

const LINES_PATH := "res://data/dialogue/ch1_day3_drinks.json"
const DONE_FLAG := "drinks_done"
## Kai drinks after each of them, but not after the ones in NO_DRINK.
const PARTS: Array[String] = ["arrive", "beatrice", "ideal", "news", "case", "profile", "end"]
const NO_DRINK: Array[String] = ["news", "end"]

## The markers seat_kaine and seat_kai of blender/scripts/locs_ch2.py, Godot coordinates.
const SEAT_KAINE := Vector3(7.55, 0.49, -1.75)
const SEAT_KAI := Vector3(7.55, 0.49, -2.65)
## Eyes above the seat, a little ahead of it. Hips of the two above and ahead of theirs: on the cushion and clear of the one behind them.
const EYES := Vector3(0.10, 0.74, 0.05)
const KAI_HIPS := Vector3(0.24, 0.155, -0.04)
const KAINE_HIPS := Vector3(0.17, 0.125, 0.0)
## 90 = straight to the television, 0 = Kai looks at Kaine. The chest of Kai turns the rest of the way, then his head.
const KAI_YAW := 64.0
const KAI_TWIST := -16.0
const KAINE_YAW := 88.0
## Left and right foot of both, from the seat, in the room: in front of the sofa.
const FEET: Array[Vector3] = [Vector3(0.70, -0.39, -0.20), Vector3(0.67, -0.39, 0.13)]
## Glass in his left hand, the right one is on the side of Kaine and would hide it. In the space of Kai: resting above the knee, and its axis when he drinks.
const GLASS_REST := Vector3(0.17, 0.19, 0.38)
const GLASS_TILT := Vector3(0.0, 0.62, -0.78)
const GLASS_HEIGHT := 0.09
## His belly is in the way of an elbow that hangs down.
const SIP_ELBOW := Vector3(0.9, -0.8, 0.5)
const LOOK_LOWER := 0.20
## In the close picture of Kai: his face stands above the text.
const FACE_LOWER := 0.07
const SIP_SECONDS := 1.1
const HOLD_SECONDS := 0.9

## The screen on the wall, Godot coordinates, and its size.
const TV := Vector3(11.862, 1.35, -2.3)
const TV_SIZE := Vector2(1.42, 0.77)
const TV_PIXELS := Vector2i(320, 174)
const NEWS_PICTURE: Texture2D = preload("res://assets/textures/l03_kaine_apartment/v2_news.png")
const FILM_PICTURE: Texture2D = preload("res://assets/textures/l03_kaine_apartment/night_skyline.png")
const TICKER := "CẢNH SÁT CHƯA TÌM RA HUNG THỦ LOẠT ÁN MẠNG   ***   NGƯỜI DÂN HẠN CHẾ RA ĐƯỜNG BAN ĐÊM   ***   "
const TICKER_SPEED := 38.0               # pixels per second
## The last picture: from the television side towards the face of Kaine. Ahead of his eyes, above them, towards Kai.
const CLOSE_FROM := Vector3(1.45, 0.06, -0.42)
const CLOSE_TO := Vector3(0.74, 0.0, -0.20)
const CLOSE_SECONDS := 5.0

var _view: SeatedView
var _box: DialogueBox
var _talk: TalkCamera
var _kai: Actor
var _kaine: Actor
var _rest: Array
var _sip: Array
var _kaine_rest: Array
var _kaine_sip: Array
var _news: Control
var _ticker: Label
var _tv_light: OmniLight3D


func _ready() -> void:
	super()
	if _bathroom != null:
		_bathroom.queue_free()
	_player.queue_free()
	_view = SeatedView.new()
	_view.yaw_limit_deg = 75.0
	add_child(_view)
	_view.position = SEAT_KAINE + EYES
	_view.set_look(-55.0, 20.0, -8.0)
	var lamp := OmniLight3D.new()            # the floor lamp stands behind him: this is its light on the near side of his face
	lamp.light_color = Color(1.0, 0.80, 0.54)
	lamp.light_energy = 0.9
	lamp.omni_range = 2.6
	lamp.position = Vector3(8.55, 1.75, -1.60)
	add_child(lamp)
	_kai = _seat("kai_casual", SEAT_KAI, KAI_HIPS, KAI_YAW, KAI_TWIST, _view.eye_position())
	_rest = _hold_glass(_kai)
	_sip = _raise_glass(_kai, _rest)
	_kaine = _seat("kaine_home", SEAT_KAINE, KAINE_HIPS, KAINE_YAW, 0.0, SEAT_KAINE + Vector3(3.0, 0.45, 0.0))
	_kaine_rest = _hold_glass(_kaine)
	_kaine_sip = _raise_glass(_kaine, _kaine_rest)
	_kaine.visible = false                   # the player looks out of his eyes until the last picture
	_build_screen()
	_box = DialogueBox.new()
	add_child(_box)
	_talk = TalkCamera.new(_box, _view)
	add_child(_talk)
	var chest := Node3D.new()                # looking a little below his eyes keeps the glass in the picture
	add_child(chest)
	chest.global_position = _kai.head_position() + Vector3.DOWN * LOOK_LOWER
	var face := Node3D.new()
	add_child(face)
	face.global_position = _kai.head_position() + Vector3.DOWN * FACE_LOWER
	_talk.faces = {"Kai": face} as Dictionary[String, Node3D]
	var screen := Node3D.new()
	add_child(screen)
	screen.position = TV + Vector3.DOWN * 0.18
	_talk.people = {"Kai": chest, "Bản tin": screen} as Dictionary[String, Node3D]
	Sfx.loop(self, "room_loop", 0.0)
	_play_story()


func _play_story() -> void:
	var lines := DialogueBox.load_parts(LINES_PATH)
	await get_tree().create_timer(1.2, false).timeout
	for part in PARTS:
		if part == "news":
			await _news_begin()
		if lines.has(part):                  # broken data must not lock the story
			await _box.play(lines[part])
		if part == "news":
			_kai.look_toward(_view.eye_position(), 0.7)
			_view.look_at_point(_talk.people["Kai"].global_position, 0.8)
			await get_tree().create_timer(0.9, false).timeout
		if not part in NO_DRINK:
			await _drink(_kai, _rest, _sip)
	await _last_picture(lines.get("last", []))
	GameState.set_flag(DONE_FLAG)


# ------------------------------------------------------------------ the television
## The film is cut off, both of them look up.
func _news_begin() -> void:
	_news.visible = true
	Sfx.play_at(_talk.people["Bản tin"], "tv_news", 6.0)
	_view.controls_enabled = false
	await get_tree().create_timer(0.5, false).timeout
	_kai.look_toward(TV, 0.7)
	_view.look_at_point(_talk.people["Bản tin"].global_position, 0.9, TalkCamera.ZOOM_FOV)
	await get_tree().create_timer(1.3, false).timeout


## A film until the news come: a picture drawn by a small viewport, shown on the wall.
func _build_screen() -> void:
	var port := SubViewport.new()
	port.size = TV_PIXELS
	port.disable_3d = true
	port.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(port)
	_picture(port, FILM_PICTURE, Rect2(0, 0, 1, 1), TV_PIXELS.y)
	_news = Control.new()
	_news.visible = false
	port.add_child(_news)
	_picture(_news, NEWS_PICTURE, Rect2(0, 0.06, 1, 0.68), 118.0)       # the reader and the photo, without the English lines below
	_bar(_news, 118.0, 30.0, Color(0.50, 0.06, 0.07))
	_words(_news, "BẢN TIN ĐÊM", Vector2(10.0, 118.0), 18, Color(0.96, 0.94, 0.88))
	_bar(_news, 148.0, 26.0, Color(0.86, 0.84, 0.77))
	_ticker = _words(_news, TICKER + TICKER, Vector2(0.0, 150.0), 14, Color(0.10, 0.10, 0.12))
	var quad := QuadMesh.new()
	quad.size = TV_SIZE
	var glow := StandardMaterial3D.new()
	glow.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	glow.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	glow.albedo_texture = port.get_texture()
	glow.albedo_color = Color(0.88, 0.90, 0.95)
	quad.material = glow
	var face := MeshInstance3D.new()
	face.mesh = quad
	face.position = TV
	face.rotation.y = -PI / 2.0
	add_child(face)
	_tv_light = OmniLight3D.new()            # what the screen throws on the two of them
	_tv_light.position = Vector3(9.9, 1.25, -2.2)
	_tv_light.light_color = Color(0.55, 0.70, 1.0)
	_tv_light.omni_range = 3.0
	add_child(_tv_light)


func _picture(parent: Node, texture: Texture2D, part: Rect2, height: float) -> void:
	var cut := AtlasTexture.new()
	cut.atlas = texture
	cut.region = Rect2(part.position * texture.get_size(), part.size * texture.get_size())
	var node := TextureRect.new()
	node.texture = cut
	node.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	node.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	node.size = Vector2(TV_PIXELS.x, height)
	parent.add_child(node)


func _bar(parent: Node, top: float, height: float, color: Color) -> void:
	var bar := ColorRect.new()
	bar.color = color
	bar.position = Vector2(0.0, top)
	bar.size = Vector2(TV_PIXELS.x, height)
	parent.add_child(bar)


func _words(parent: Node, text: String, at: Vector2, size: int, color: Color) -> Label:
	var label := Label.new()
	label.text = text
	label.position = at
	label.add_theme_font_size_override("font_size", size)
	label.add_theme_color_override("font_color", color)
	parent.add_child(label)
	return label


func _process(delta: float) -> void:
	_tv_light.light_energy = 0.30 + 0.06 * sin(Time.get_ticks_msec() * 0.0031) + 0.04 * sin(Time.get_ticks_msec() * 0.0083)
	if _news.visible:                        # the same words twice: after one of them it starts again unseen
		_ticker.position.x = fposmod(_ticker.position.x - TICKER_SPEED * delta, _ticker.size.x * 0.5) - _ticker.size.x * 0.5


# ------------------------------------------------------------------ the two of them
## On the sofa, glass hand and the other one ready. turn: chest against the hips. looks_at: a point in the world.
func _seat(id: String, seat: Vector3, above: Vector3, yaw: float, turn: float, looks_at: Vector3) -> Actor:
	var who := Actor.create(id)
	add_child(who)
	who.rotation.y = deg_to_rad(yaw)
	var feet: Array[Vector3] = []
	for foot in FEET:
		feet.append((foot - above).rotated(Vector3.UP, -who.rotation.y))
	who.sit(seat + above, feet, [Vector3(0.20, 0.17, 0.30), Vector3(-0.16, 0.13, 0.34)], 10.0)
	who.bend(0.0, turn, 0.0)
	who.look_toward(looks_at, 0.0)
	return who


## The glass is fixed to the left hand once, upright; after that it tips with the hand. Returns the pose.
func _hold_glass(who: Actor) -> Array:
	var hips := Vector3(0.0, who._hips_height, 0.0)
	who.grip("r", hips + Vector3(-0.17, 0.11, 0.40), Vector3(0.15, -0.15, 1.0), Vector3.DOWN, 20.0)
	who.grip("l", hips + GLASS_REST, Vector3(-0.25, 0.0, 1.0), Vector3(-1.0, 0.0, -0.25), 62.0)
	var hand := BoneAttachment3D.new()
	hand.bone_name = "hand_l"
	who.skeleton.add_child(hand)
	var glass := _make_glass()
	hand.add_child(glass)
	var bone := who.skeleton.global_transform * who.skeleton.get_bone_global_pose(who.skeleton.find_bone("hand_l"))
	glass.transform = bone.affine_inverse() * Transform3D(who.global_basis, who.to_global(hips + GLASS_REST))
	return who.capture()


## The sip: rim at the lips. Returns the pose and puts the glass down again.
func _raise_glass(who: Actor, rest: Array) -> Array:
	var axis := GLASS_TILT.normalized()
	var along := Vector3(-0.22, 0.76, 0.61)
	along = (along - axis * along.dot(axis)).normalized()
	who._turn("head", Vector3.RIGHT, -9.0)
	who.grip("l", who.to_local(who.mouth_position()) - axis * GLASS_HEIGHT * 0.5 + Vector3(0.0, -0.012, 0.034), along, along.cross(axis), 62.0, SIP_ELBOW)
	var sip := who.capture()
	who.blend(0.0, rest, sip)
	return sip


func _drink(who: Actor, rest: Array, sip: Array) -> void:
	var to := create_tween()
	to.tween_method(who.blend.bind(rest, sip), 0.0, 1.0, SIP_SECONDS).set_trans(Tween.TRANS_SINE)
	to.tween_interval(HOLD_SECONDS)
	to.tween_method(who.blend.bind(rest, sip), 1.0, 0.0, SIP_SECONDS).set_trans(Tween.TRANS_SINE)
	await to.finished


## Out of his eyes for the first time: Kaine lifts his glass, the camera comes closer, and his thought is heard while he drinks.
func _last_picture(lines: Array) -> void:
	_view.controls_enabled = false
	_kaine.visible = true
	_kai.look_toward(SEAT_KAI + Vector3(2.0, 0.1, 0.0), 0.0)          # into his glass
	var eyes := _kaine.head_position()
	var camera := Camera3D.new()
	camera.fov = 42.0
	add_child(camera)
	var step := func(t: float) -> void:
		camera.look_at_from_position(eyes + CLOSE_FROM.lerp(CLOSE_TO, t), eyes + Vector3(0.0, -0.07, 0.0))
	step.call(0.0)
	camera.make_current()
	create_tween().tween_method(step, 0.0, 1.0, CLOSE_SECONDS).set_trans(Tween.TRANS_SINE)
	await get_tree().create_timer(0.6, false).timeout
	var lift := create_tween()
	lift.tween_method(_kaine.blend.bind(_kaine_rest, _kaine_sip), 0.0, 1.0, SIP_SECONDS).set_trans(Tween.TRANS_SINE)
	await lift.finished
	await get_tree().create_timer(HOLD_SECONDS, false).timeout
	if not lines.is_empty():
		await _box.play(lines)
	var lower := create_tween()
	lower.tween_method(_kaine.blend.bind(_kaine_rest, _kaine_sip), 1.0, 0.0, SIP_SECONDS).set_trans(Tween.TRANS_SINE)
	await lower.finished
	await get_tree().create_timer(0.8, false).timeout


## Tumbler with whisky in it, like the ones on the table.
func _make_glass() -> Node3D:
	var root := Node3D.new()
	for part: Array in [[0.034, 0.029, GLASS_HEIGHT, 0.0, Color(0.62, 0.68, 0.70, 0.45)], [0.030, 0.026, GLASS_HEIGHT * 0.42, -GLASS_HEIGHT * 0.25, Color(0.50, 0.24, 0.06)]]:
		var mesh := CylinderMesh.new()
		mesh.top_radius = part[0]
		mesh.bottom_radius = part[1]
		mesh.height = part[2]
		mesh.radial_segments = 8
		mesh.rings = 1
		mesh.cap_top = part[3] != 0.0
		var material := StandardMaterial3D.new()
		material.albedo_color = part[4]
		if (part[4] as Color).a < 1.0:
			material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			material.cull_mode = BaseMaterial3D.CULL_DISABLED
		mesh.material = material
		var node := MeshInstance3D.new()
		node.mesh = mesh
		node.position.y = part[3]
		root.add_child(node)
	return root
