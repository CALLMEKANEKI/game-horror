extends "res://scripts/ch1_b/flashback.gd"
## Chapter 1, the nightmare after flashback 2 (L26, docs/script/CH1-DAY2-3.md): a warning that can skip all of it, the window to the
## past, the arm, the black figure and the run through the corridor (GAME OVER: the run starts again), the room with the rope.

const LINES_PATH := "res://data/dialogue/ch1_nightmare.json"
const DONE_FLAG := "nightmare_done"
const KNIFE: PackedScene = preload("res://assets/models/knife.glb")
const ARM: PackedScene = preload("res://assets/models/night_arm.glb")
## 0 = scars only, then one letter more each time. Made by blender/scripts/build_night_arm.py.
const ARM_SHEETS := "res://assets/textures/night_arm/night_arm_%d.png"
const LETTERS := 4
const ARM_LOW := Vector3(-0.24, -0.60, -0.30)
const ARM_UP := Vector3(-0.19, -0.07, -0.31)
## In front of the eyes, the hand to the right and the inner side towards her: the letters can be read.
const ARM_ALONG := Vector3(0.93, 0.24, -0.18)
const ARM_INNER := Vector3(0.0, 0.25, 1.0)
## The last picture of flashback 2. Made again with tools/capture_window.gd when that scene changes.
const PAST: Texture2D = preload("res://assets/textures/nightmare/window_past.png")
## From the glass: where the camera starts (the picture fills the screen), where it ends, where Beatrice stands. Right, up, away.
const PAST_NEAR := Vector3(0.0, 0.0, 0.72)
const PAST_FAR := Vector3(0.52, 0.10, 3.1)
const PAST_BEATRICE := Vector2(-0.52, 1.45)
const SHADOW := Color(0.055, 0.050, 0.060)
const PAINT := Color(0.62, 0.05, 0.05)

## The player sprints at 5.0 m/s and walks at 3.0. The figure is a little slower than a sprint, and never far behind.
const START_GAP := 5.6
const MAX_GAP := 7.0
const CHASE_SPEED := 4.1
## The figure sets off this much later: time to find the keys.
const HEAD_START := 1.2
const CATCH_DISTANCE := 1.0
## Further than this from the way = ran into a dead end. The corridor reaches 1.2 m to each side.
const LOST_DISTANCE := 1.9
const HALF_WIDTH := 1.2
## The words of a corner are shown below as well, from this many metres before it.
const READ_AHEAD := 9.0
const HINT_SECONDS := 4.0
const STABS := 5

var _points: Array[Vector3] = []
var _starts: Array[float] = []       # metres from the beginning of the way to each point
var _turns: Array = []
var _alice: Actor
var _leg: int = 0                    # the player is between _points[_leg] and the next one
var _behind: float = 0.0             # place of the figure on the way, metres
var _running: bool = false
var _waits: float = 0.0
var _ending: String = ""             # of the last run: "escaped", "lost" (wrong way) or "slow" (caught up with)
var _raised: Array = []
var _struck: Array = []
var _lamps: Dictionary[OmniLight3D, float] = {}
var _heart: AudioStreamPlayer
var _thought: Label
var _blood: ColorRect
var _arm: Node3D
var _rope: Interactable
var _kaine: Actor


func _ready() -> void:
	super()
	_begin(LINES_PATH)
	_turns = _lines.get("turns", [])
	var metres := 0.0
	for p: Array in _cfg["route"]:
		var at := _at(p[0], p[1])
		if not _points.is_empty():
			metres += _points[-1].distance_to(at)
		_points.append(at)
		_starts.append(metres)
	for i in mini(_turns.size(), _points.size() - 2):
		_write_on_wall(i)
	for light: OmniLight3D in find_children("light_hall*", "OmniLight3D", false, false):
		_lamps[light] = light.light_energy
	_make_alice()
	_make_overlay()
	Sfx.loop(self, "nightmare_loop", -6.0)
	_heart = Sfx.loop(self, "heartbeat_loop", -60.0)
	_play_story()


func _play_story() -> void:
	_player.controls_enabled = false
	_set_back()
	if await _skipped():
		GameState.set_flag(DONE_FLAG)
		return
	await _look_at_past()
	await _stitch()
	await _threat()
	while not await _run_once():
		await _game_over()
	await _last_room()
	GameState.set_flag(DONE_FLAG)


## The warning stands on the black screen. Without its lines the nightmare is just played.
func _skipped() -> bool:
	GameState.choices.erase("ch1_nightmare")
	_box._panel.layer = _black.get_parent().layer + 1
	await _say("warning")
	return GameState.choices.get("ch1_nightmare", "") == "skip"


# ------------------------------------------------------------------ the window
func _look_at_past() -> void:
	var at: Array = _cfg["window"]
	var glass := Vector3(at[0], at[2], -at[1])
	var picture := MeshInstance3D.new()
	var quad := QuadMesh.new()
	quad.size = Vector2(at[3], at[4])
	picture.mesh = quad
	var paint := StandardMaterial3D.new()
	paint.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	paint.disable_fog = true
	paint.albedo_texture = PAST
	paint.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	picture.material_override = paint
	picture.position = glass + Vector3(0.0, 0.0, 0.012)
	add_child(picture)
	var beatrice := _cast("beatrice_night")
	beatrice.position = Vector3(glass.x + PAST_BEATRICE.x, 0.0, glass.z + PAST_BEATRICE.y)
	beatrice.rotation.y = PI
	beatrice.play("idle")
	beatrice.visible = false             # the camera begins in front of her and comes out behind her
	var eye := Camera3D.new()
	eye.fov = Player.NORMAL_FOV
	add_child(eye)
	eye.position = glass + PAST_NEAR
	eye.make_current()
	await _fade(0.0, 0.5)
	await _wait(0.9)
	var back := create_tween()
	back.tween_method(func(t: float) -> void:
		eye.position = glass + PAST_NEAR.lerp(PAST_FAR, t)
		beatrice.visible = eye.position.z > beatrice.position.z + 0.45, 0.0, 1.0, 5.0).set_trans(Tween.TRANS_SINE)
	await back.finished
	await _wait(0.5)
	await _say("window")
	var lamp := get_node("light_past") as OmniLight3D
	var dark := create_tween().set_parallel()
	dark.tween_property(paint, "albedo_color", Color.BLACK, 1.8)
	dark.tween_property(lamp, "light_energy", 0.0, 1.8)
	await dark.finished
	await _wait(0.5)
	await _fade(1.0, 0.4)
	_player.make_current()
	for node: Node in [eye, picture, beatrice]:
		node.queue_free()


# ------------------------------------------------------------------ the arm
## Four times E, four letters. The screen goes black for each of them: what is shown is the arm before and after, never the needle.
func _stitch() -> void:
	_arm = ARM.instantiate() as Node3D
	Ps1Material.apply_to_tree(_arm)
	_player._camera.add_child(_arm)
	_arm.position = ARM_LOW
	var back := -ARM_ALONG.normalized()
	var down := ARM_INNER.cross(back).normalized()
	_arm.basis = Basis(down, back.cross(down), back)
	var glow := OmniLight3D.new()
	glow.omni_range = 0.9
	glow.light_energy = 0.55
	glow.light_color = Color(1.0, 0.84, 0.68)
	glow.position = Vector3(-0.05, 0.42, -0.10)
	_arm.add_child(glow)
	_drip()
	_show_letters(0)
	_heart.volume_db = -10.0
	await _wait(0.6)
	await _fade(0.0, 0.9)
	await _move_arm(ARM_UP, 1.6)
	for i in LETTERS:
		_hud.set_prompt("[E] Khâu")
		await _pressed()
		_hud.set_prompt("")
		await _fade(1.0, 0.10)
		Sfx.play(_player, "stitch", -4.0, 1.0 - 0.05 * i)
		_show_letters(i + 1)
		await _wait(0.45)
		if i % 2 == 1:
			Sfx.play(_player, "gasp", -14.0, 0.9)
		await _fade(0.0, 0.25)
		_heart.pitch_scale = 1.0 + 0.1 * i
		await _wait(0.5)
	await _wait(1.4)
	await _move_arm(ARM_LOW, 0.9)
	_arm.queue_free()


func _show_letters(count: int) -> void:
	for mesh: MeshInstance3D in _arm.find_children("*", "MeshInstance3D", true, false):
		(mesh.get_surface_override_material(0) as ShaderMaterial).set_shader_parameter("albedo_tex", load(ARM_SHEETS % count))


func _move_arm(to: Vector3, seconds: float) -> void:
	var tween := create_tween()
	tween.tween_property(_arm, "position", to, seconds).set_trans(Tween.TRANS_SINE)
	await tween.finished


func _drip() -> void:
	var drops := CPUParticles3D.new()
	drops.amount = 7
	drops.lifetime = 0.9
	drops.local_coords = false
	drops.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	drops.emission_box_extents = Vector3(0.01, 0.0, 0.09)
	drops.direction = Vector3.DOWN
	drops.spread = 0.0
	drops.initial_velocity_min = 0.0
	drops.initial_velocity_max = 0.1
	drops.gravity = Vector3(0.0, -4.0, 0.0)
	var drop := BoxMesh.new()
	drop.size = Vector3(0.004, 0.010, 0.004)
	var red := StandardMaterial3D.new()
	red.albedo_color = Color(0.28, 0.01, 0.02)
	drop.material = red
	drops.mesh = drop
	drops.position = Vector3(0.0, -0.045, -0.14)
	_arm.add_child(drops)


func _pressed() -> void:
	await get_tree().process_frame       # not the press that closed the last thing
	while not Input.is_action_just_pressed("interact"):
		await get_tree().process_frame


## Everybody at the beginning of the corridor.
func _set_back() -> void:
	_leg = 0
	_behind = -START_GAP
	_player.velocity = Vector3.ZERO
	_player.global_position = _points[0] + Vector3.UP * 0.05
	_player.look_at_point(_player.eye_position() + (_points[1] - _points[0]), 0.0)
	_alice.skeleton.reset_bone_poses()
	_alice.play("idle")
	_alice.animation.speed_scale = 1.0
	_place_alice()
	_blood.color.a = 0.0


func _threat() -> void:
	await _wait(1.0)
	Sfx.play(_player, "gasp", -8.0)
	_player.look_at_point(_alice.head_position(), 0.7)
	await _wait(1.1)
	await _say("threat")


# ------------------------------------------------------------------ the run
## true: reached the room at the end.
func _run_once() -> bool:
	_player.look_at_point(_player.eye_position() + (_points[1] - _points[0]), 0.4)
	await _wait(0.4)
	_hud.set_prompt("Giữ [Shift] để chạy")
	_player.controls_enabled = true
	_alice.animation.speed_scale = CHASE_SPEED / Actor.RUN_SPEED
	_ending = ""
	_waits = HEAD_START
	_running = true
	while _running:
		await get_tree().process_frame
	_hud.set_prompt("")
	return _ending == "escaped"


func _physics_process(delta: float) -> void:
	if not _running:
		return
	var off_way := _follow_player()
	var ahead := _progress()
	_waits -= delta
	if _waits <= 0.0:
		if _alice.animation.current_animation != "run":
			_alice.play("run")
		_behind = maxf(_behind + CHASE_SPEED * delta, ahead - MAX_GAP)
	_place_alice()
	var near := _flat(_alice.global_position).distance_to(_flat(_player.global_position))
	_heart.volume_db = remap(clampf(near, 1.0, MAX_GAP), 1.0, MAX_GAP, 0.0, -14.0)
	_heart.pitch_scale = remap(clampf(near, 1.0, MAX_GAP), 1.0, MAX_GAP, 1.5, 1.0)
	_show_thought(ahead)
	if ahead > HINT_SECONDS * _player.sprint_speed:
		_hud.set_prompt("")
	if _leg == _points.size() - 2 and ahead > _starts[-1] - 0.1:
		_finish("escaped")
	elif off_way > LOST_DISTANCE:
		_finish("lost")
	elif near < CATCH_DISTANCE or _behind > ahead:
		_finish("slow")


func _finish(ending: String) -> void:
	_ending = ending
	_running = false
	_player.controls_enabled = false


## Moves on to the next part of the way once it is the nearer one. Returns how far the player is from the way.
func _follow_player() -> float:
	var here := _off_leg(_leg)
	if _leg < _points.size() - 2:
		var next := _off_leg(_leg + 1)
		if next < here:
			_leg += 1
			return next
	return here


func _off_leg(leg: int) -> float:
	var at := _flat(_player.global_position)
	return at.distance_to(Geometry2D.get_closest_point_to_segment(at, _flat(_points[leg]), _flat(_points[leg + 1])))


func _progress() -> float:
	var from := _flat(_points[_leg])
	return _starts[_leg] + from.distance_to(Geometry2D.get_closest_point_to_segment(_flat(_player.global_position), from, _flat(_points[_leg + 1])))


static func _flat(p: Vector3) -> Vector2:
	return Vector2(p.x, p.z)


func _place_alice() -> void:
	var leg := 0
	while leg < _points.size() - 2 and _behind > _starts[leg + 1]:
		leg += 1
	var way := (_points[leg + 1] - _points[leg]).normalized()
	_alice.position = _points[leg] + way * (_behind - _starts[leg])
	_alice.rotation.y = lerp_angle(_alice.rotation.y, atan2(way.x, way.z), 0.25 if _running else 1.0)


func _show_thought(ahead: float) -> void:
	var text := ""
	if _leg < _turns.size() and _starts[_leg + 1] - ahead < READ_AHEAD:
		text = "(%s)" % _turns[_leg]["text"]
	_thought.text = text


# ------------------------------------------------------------------ caught
## Held from behind, the knife in the chest, black. E starts the run again.
func _game_over() -> void:
	_player.controls_enabled = false
	_player.velocity = Vector3.ZERO
	_thought.text = ""
	_heart.volume_db = -60.0
	var ahead := -_player.global_basis.z
	_alice.animation.stop()
	_alice.global_position = _player.global_position - ahead * 0.18 - Vector3.UP * 0.05
	_alice.rotation.y = atan2(ahead.x, ahead.z)
	_alice.blend(0.0, _raised, _struck)
	var eye := _player.eye_position()
	var down := eye + ahead * 1.0 + Vector3.DOWN * 0.42
	_player.look_at_point(eye + ahead + Vector3.UP * 0.25, 0.12)
	Sfx.play(_player, "gasp", -4.0)
	await _wait(0.16)
	_player.look_at_point(down, 0.3)
	await _wait(0.4)
	for i in STABS:
		var stab := create_tween()
		stab.tween_method(_alice.blend.bind(_raised, _struck), 0.0, 1.0, 0.09).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		stab.tween_callback(func() -> void:
			Sfx.play(_player, "stab", -3.0, randf_range(0.9, 1.1))
			_blood.color.a = minf(_blood.color.a + 0.15, 0.6)
			_player.look_at_point(down + Vector3.DOWN * 0.14 + _player.global_basis.x * randf_range(-0.06, 0.06), 0.05))
		stab.tween_interval(0.08)
		stab.tween_method(_alice.blend.bind(_raised, _struck), 1.0, 0.0, 0.17).set_trans(Tween.TRANS_SINE)
		await stab.finished
		_player.look_at_point(down, 0.05)
	await _fade(1.0, 0.25)
	_caption.text = "GAME OVER\n\n[E] Chạy lại"
	await _pressed()
	_caption.text = ""
	_set_back()
	await _fade(0.0, 0.4)


# ------------------------------------------------------------------ the room at the end
## She walks in by herself. E at the rope: she never touches it, somebody speaks behind her.
func _last_room() -> void:
	var door := _points[-1]
	var way := (door - _points[-2]).normalized()
	_alice.visible = false
	_alice.play("idle")
	_thought.text = ""
	_hud.set_prompt("")
	_heart.pitch_scale = 1.0
	_heart.volume_db = -12.0
	_close_behind(door - way * 0.75)
	_player.controls_enabled = true
	var rope := door + way * 3.4
	_rope = Interactable.new()
	_rope.prompt = "Nhấn [E] để kết thúc"
	_rope.blocks_movement = false
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(0.8, 2.3, 0.8)
	shape.shape = box
	_rope.add_child(shape)
	_rope.position = rope + Vector3.UP * 1.15
	add_child(_rope)
	await _rope.interacted
	_player.controls_enabled = false
	_rope.queue_free()
	_hud.set_prompt("")
	_player.velocity = Vector3.ZERO
	var step := create_tween()
	step.tween_property(_player, "global_position", rope - way * 0.85 + Vector3.UP * _player.global_position.y, 1.1).set_trans(Tween.TRANS_SINE)
	_player.look_at_point(rope + Vector3.UP * 1.72, 1.0)
	await _wait(1.9)
	_kaine = _cast("kaine_home")
	_darken(_kaine, SHADOW)
	_kaine.position = door + way * 0.35
	_kaine.rotation.y = atan2(way.x, way.z)
	_kaine.play("idle")
	_heart.volume_db = -60.0
	Sfx.play_at(_kaine, "footstep", 2.0, 0.8)
	await _wait(0.5)
	await _say("voice")
	_player.look_at_point(_kaine.head_position(), 0.9)
	await _wait(1.1)
	await _say("shadow")
	await _jump_at_her()


## Close to the face, and then all of him at once.
func _jump_at_her() -> void:
	var face := OmniLight3D.new()
	face.omni_range = 1.1
	face.light_energy = 0.0
	face.light_color = Color(1.0, 0.72, 0.55)
	add_child(face)
	var ahead := _kaine.global_basis.z
	face.global_position = _kaine.head_position() + ahead * 0.55 + Vector3.DOWN * 0.25
	_heart.volume_db = -2.0
	_heart.pitch_scale = 1.6
	var glow := create_tween()
	glow.tween_method(func(t: float) -> void:
		face.light_energy = 0.9 * t
		_darken(_kaine, SHADOW.lerp(Color(0.34, 0.30, 0.30), t)), 0.0, 1.0, 2.4)
	_player.look_at_point(_kaine.head_position() + Vector3.DOWN * 0.03, 2.6, 9.0)
	await _wait(2.9)
	_heart.volume_db = -60.0
	Sfx.play(self, "scream", 0.0)
	_kaine.animation.stop(true)
	for side: String in ["l", "r"]:
		_kaine.reach(side, Vector3(0.20 if side == "l" else -0.20, 1.52, 0.46))
	_kaine.bend(0.0, 0.0, 12.0)
	var from := _kaine.position
	var to := _flat(_player.global_position) - Vector2(ahead.x, ahead.z) * 0.42
	var jump := create_tween()
	jump.tween_method(func(t: float) -> void:
		_kaine.position = from.lerp(Vector3(to.x, from.y - 0.04, to.y), t)
		face.global_position = _kaine.head_position() + ahead * 0.4 + Vector3.DOWN * 0.2
		_player.look_at_point(_kaine.head_position() + Vector3(randf_range(-0.03, 0.03), randf_range(-0.03, 0.03), randf_range(-0.03, 0.03)), 0.0), 0.0, 1.0, 0.16)
	await jump.finished
	for i in 8:
		_player.look_at_point(_kaine.head_position() + Vector3(randf_range(-0.03, 0.03), randf_range(-0.03, 0.03), randf_range(-0.03, 0.03)), 0.0)
		await _wait(0.04)
	_black.modulate.a = 1.0
	await _wait(1.3)


## The way back is gone.
func _close_behind(at: Vector3) -> void:
	var wall := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(0.3, 2.5, 2.0 * HALF_WIDTH)
	shape.shape = box
	wall.add_child(shape)
	wall.position = at + Vector3.UP * 1.25
	add_child(wall)


# ------------------------------------------------------------------ building
func _make_alice() -> void:
	_alice = _cast("alice_diner")
	_darken(_alice, SHADOW)
	_alice.position = Vector3.ZERO
	# right fist around the handle, blade on the side of the little finger
	var fist := Vector3(-0.27, 1.60, 0.40)
	_alice.play("idle")
	_alice.animation.seek(0.0, true)
	_alice.animation.stop(true)
	_hold(fist, Vector3(0.0, -0.45, -0.90))
	var hand := BoneAttachment3D.new()
	hand.bone_name = "hand_r"
	_alice.skeleton.add_child(hand)
	var knife := KNIFE.instantiate() as Node3D
	Ps1Material.apply_to_tree(knife)
	_darken(knife, Color(0.55, 0.55, 0.60))
	hand.add_child(knife)
	var bone := _alice.skeleton.get_bone_global_pose(_alice.skeleton.find_bone("hand_r"))
	var blade := Vector3(0.0, -0.45, -0.90).normalized()
	var grip := Transform3D(Basis(Vector3.RIGHT, blade.cross(Vector3.RIGHT), blade), fist)
	knife.transform = (_alice.skeleton.global_transform * bone).affine_inverse() * _alice.global_transform * grip
	_raised = _alice.capture()
	_hold(Vector3(-0.07, 1.27, 0.43), Vector3(0.0, -0.20, -1.0))
	_struck = _alice.capture()


## Both arms round somebody who stands in front of her: the left one holds, the right one has the knife.
func _hold(fist: Vector3, blade: Vector3) -> void:
	var thumb := -blade.normalized()
	_alice.grip("l", Vector3(-0.08, 1.20, 0.42), Vector3(-1.0, 0.1, 0.15), Vector3.FORWARD, 35.0, Vector3(1.0, -0.4, 0.2))
	_alice.grip("r", fist, Vector3.RIGHT, thumb.cross(Vector3.RIGHT), 75.0, Vector3(1.0, -0.2, 0.0))


func _darken(root: Node, tint: Color) -> void:
	for mesh: MeshInstance3D in root.find_children("*", "MeshInstance3D", true, false):
		for i in mesh.get_surface_override_material_count():
			var material := mesh.get_surface_override_material(i) as ShaderMaterial
			if material != null:
				material.set_shader_parameter("tint", tint)


## Below the painted arrow, on the wall the player runs towards.
func _write_on_wall(turn: int) -> void:
	var way := (_points[turn + 1] - _points[turn]).normalized()
	var words := Label3D.new()
	words.text = _turns[turn]["text"]
	words.font_size = 32
	words.pixel_size = 0.0062
	words.width = 2.15 / words.pixel_size
	words.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	words.outline_size = 0
	words.modulate = PAINT
	words.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	words.vertical_alignment = VERTICAL_ALIGNMENT_TOP
	words.position = _points[turn + 1] + way * (HALF_WIDTH - 0.025) + Vector3.UP * 1.62
	words.rotation.y = atan2(-way.x, -way.z)
	add_child(words)


func _make_overlay() -> void:
	var layer := CanvasLayer.new()
	layer.layer = 2
	add_child(layer)
	_blood = ColorRect.new()
	_blood.color = Color(0.45, 0.0, 0.0, 0.0)
	_blood.mouse_filter = Control.MOUSE_FILTER_IGNORE
	layer.add_child(_blood)
	_blood.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_thought = Label.new()
	_thought.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_thought.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_thought.add_theme_color_override("font_color", DialogueBox.THOUGHT_COLOR)
	_thought.add_theme_constant_override("outline_size", 6)
	_thought.add_theme_color_override("font_outline_color", Color.BLACK)
	layer.add_child(_thought)
	_thought.vertical_alignment = VERTICAL_ALIGNMENT_BOTTOM
	_thought.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	_thought.offset_left = 60.0
	_thought.offset_right = -60.0
	_thought.offset_top = -92.0
	_thought.offset_bottom = -46.0


## Bad contacts: a lamp drops out for a moment. Never quite dark, the arrows must stay readable.
func _process(delta: float) -> void:
	for light: OmniLight3D in _lamps:
		var full := _lamps[light]
		if randf() < 0.9 * delta:
			light.light_energy = full * randf_range(0.35, 0.6)
		else:
			light.light_energy = move_toward(light.light_energy, full, full * delta * 5.0)
