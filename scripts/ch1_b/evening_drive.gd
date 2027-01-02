extends "res://scripts/shared/car_interior.gd"
## Chapter 1, day 1, evening. One scene from getting into the car to the end of the day:
## Kaine drives, Beatrice (the player) falls asleep beside him -> nightmare, she is driving -> awake again, they pick up Alice.
## The car stands still at the origin, looking along -Z. The street moves past it.

signal stopped

const STREET: PackedScene = preload("res://assets/models/drive_street.glb")
const ROADSIDE: PackedScene = preload("res://assets/models/l08_roadside_alice.glb")
const TRUCK: PackedScene = preload("res://assets/models/truck.glb")
const DRIVE_LINES := "res://data/dialogue/ch1_day1_drive.json"
const PICKUP_LINES := "res://data/dialogue/ch1_day1_pickup.json"
const OUTFITS_PATH := "res://data/ch1/outfits.json"

const TILE := 56.0                  # length of drive_street, see blender/scripts/build_drive.py
const FLOOR_HEIGHT := 0.28          # car floor above the road
const LANE := 1.9                   # right lane
const KERB_LANE := 2.45             # where the car stops
const CRUISE := 9.0
const BRAKE := 2.2
const PULL := 2.5                   # acceleration
const LAMP_REACH := 36.0            # lamps further away are switched off, the fog hides them
const PAVEMENT := 0.15
## Steering wheel: V.car_wheel() in blender/scripts/v2_cars.py, Godot coordinates.
const WHEEL := Vector3(-0.45, 0.95, -0.58)
const WHEEL_RADIUS := 0.185
const WHEEL_TILT := 0.39
const HANDS_ON_WHEEL := 20.0        # degrees above the spokes, on both sides
const TRUCK_FAR := -95.0
const TRUCK_SECONDS := 1.1          # from the first light to the crash
const TRUCK_HEARD := 3.5            # only heard, she still looks back. Both together: length of truck_approach.wav
const TRUCK_TURN := 0.25
const CRASH_SECONDS := 0.9          # white screen, as long as truck_crash.wav

## L08, in the coordinates of that street.
const START_Z := 100.0
const ALICE_SPOT := Vector3(4.9, PAVEMENT, -4.5)
const DOOR_TO_ALICE := 1.35         # she waits this far behind the driver's seat once the car has stopped

const NIGHT := {"bg": Color(0.03, 0.04, 0.08), "fog": Color(0.05, 0.06, 0.11), "density": 0.03, "ambient": Color(0.25, 0.27, 0.35), "lamp": Color(1.0, 0.85, 0.55), "energy": 1.5, "pitch": 1.0}
const DREAM := {"bg": Color(0.02, 0.03, 0.035), "fog": Color(0.03, 0.05, 0.055), "density": 0.055, "ambient": Color(0.17, 0.22, 0.25), "lamp": Color(0.55, 0.85, 0.75), "energy": 0.9, "pitch": 0.72}

var speed: float = 0.0

var _environment: Environment
var _loop: Node3D
var _roadside: Node3D
var _world: Node3D
var _travelled: float = 0.0
var _stop_at: float = INF
var _left_at: float = INF             # where the car pulled away from the kerb
var _lamps: Array[OmniLight3D] = []
var _kaine: Actor
var _alice: Actor
var _lovers: Node3D
var _him: Actor
var _her: Actor
## Poses of him and her: faces apart, and kissing.
var _apart: Array[Array] = []
var _kissing: Array[Array] = []
var _truck: Node3D
var _box: DialogueBox
var _talk: TalkCamera
var _engine: AudioStreamPlayer
var _engine_pitch: float = 1.0
var _cover: ColorRect
var _looked_back: bool = false


func _ready() -> void:
	super()
	_view.lean = Vector2(0.20, 0.08)
	_view.prompt_changed.disconnect(_hud.set_prompt)
	for id: String in PROMPTS:
		_allow(id, false)
	_build_streets()
	_build_people()
	_build_lights()
	_box = DialogueBox.new()
	add_child(_box)
	_talk = TalkCamera.new(_box, _view)
	add_child(_talk)
	_talk.people = {"Kaine": _kaine}
	_engine = Sfx.loop(self, "car_engine_loop", -14.0)
	Sfx.loop(self, "night_loop", -14.0)
	var layer := CanvasLayer.new()
	layer.layer = 4
	add_child(layer)
	_cover = ColorRect.new()
	_cover.color = Color.BLACK
	_cover.modulate.a = 0.0
	_cover.mouse_filter = Control.MOUSE_FILTER_IGNORE
	layer.add_child(_cover)
	_cover.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_set_mood(NIGHT)
	_enter_street(_loop, 0.0)
	_sit_in("cam_passenger", -4.0)
	if not _arg("--hold"):
		_play_story()


# ------------------------------------------------------------------ the story
func _play_story() -> void:
	var drive := DialogueBox.load_parts(DRIVE_LINES)
	var pickup := DialogueBox.load_parts(PICKUP_LINES)
	if drive.is_empty() or pickup.is_empty():
		_finish()
		return
	await _wait(2.5)
	await _box.play(drive["drive"])
	await _wait(1.5)
	await _fade(1.0, 1.6)
	await _nightmare(drive)
	await _wake_up(drive)
	await _pick_up_alice()
	_talk.people["Alice"] = _alice
	await _box.play(pickup["talk"])
	_drive_off()
	await _wait(2.5)
	_finish()


func _nightmare(lines: Dictionary) -> void:
	_talk.enabled = false                   # the dream has its own camera, and the player has to turn round by hand
	await _wait(0.8)
	_set_mood(DREAM)
	var drone := Sfx.loop(self, "dream_loop", -14.0)
	_kaine.visible = false
	_enter_street(_loop, 0.0)
	_sit_in("cam_driver", -5.0)
	await _fade(0.0, 1.2)
	await _box.play(lines["dream_start"])
	await _wait(1.2)
	_lovers.visible = true
	_sound("seat_rustle")
	await _wait(0.9)
	await _box.play(lines["dream_noise"])
	_looked_back = false
	_allow("interact_rear_seat", true)
	while not _looked_back:                 # E on the rear seat, or simply turning round
		_looked_back = absf(_view.yaw_deg()) > 105.0
		await get_tree().process_frame
	_allow("interact_rear_seat", false)
	_view.controls_enabled = false
	await _view.turn_to(-142.0, -6.0, 0.7)
	await _wait(1.0)
	_box.line_shown.connect(_on_dream_line)
	await _box.play(lines["dream_back"])
	_box.line_shown.disconnect(_on_dream_line)
	_sound("truck_approach", 0.0)           # far away at first, she still looks at the two
	await _wait(TRUCK_HEARD)
	_truck.visible = true
	var rush := create_tween()
	rush.tween_property(_truck, "position:z", -3.4, TRUCK_SECONDS).from(TRUCK_FAR)
	_view.turn_to(0.0, -2.0, TRUCK_TURN)
	await rush.finished
	drone.queue_free()
	_sound("truck_crash", 0.0)              # the loudest thing in the game, on purpose
	_cover.color = Color.WHITE
	_cover.modulate.a = 1.0
	_engine.stop()
	await _wait(CRASH_SECONDS)
	_cover.color = Color.BLACK
	_sound("ear_ring", -8.0)
	_truck.visible = false
	_lovers.visible = false
	await _wait(2.4)


## "Kaine. Hôn em đi.": the last line in the dark, the two of them kiss.
func _on_dream_line(line: Dictionary) -> void:
	if line["who"] == "???":
		_kiss_in_dream()


func _kiss_in_dream() -> void:
	var step := func(t: float) -> void:
		_him.blend(t, _apart[0], _kissing[0])
		_him.position = (_apart[0][0] as Vector3).lerp(_kissing[0][0], t)
		_her.blend(t, _apart[1], _kissing[1])
		_her.position = (_apart[1][0] as Vector3).lerp(_kissing[1][0], t)
	var tween := create_tween()
	tween.tween_method(step, 0.0, 1.0, 1.3).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	await tween.finished


func _wake_up(lines: Dictionary) -> void:
	_talk.enabled = true
	_set_mood(NIGHT)
	_kaine.visible = true
	_engine.play()
	_stop_at = START_Z - (ALICE_SPOT.z - DOOR_TO_ALICE)
	_enter_street(_roadside, 0.0)
	_sit_in("cam_passenger", 0.0)
	_view.controls_enabled = true
	_sound("gasp")
	await _fade(0.0, 0.25)
	await _wait(0.6)
	await _box.play(lines["wake"], {"outfit": _outfit_line()})
	await _view.turn_to(-20.0, 0.0, 0.8)    # back to the street: Alice stands under the lamp
	if speed > 0.0:
		await stopped


func _pick_up_alice() -> void:
	_view.controls_enabled = false
	await _view.turn_to(-118.0, -4.0, 0.9)
	var door := _car.find_child("door_rear_r", true, false) as Node3D
	_alice.reparent(self)
	_alice.play("walk")
	var outside := Vector3(1.62, PAVEMENT - FLOOR_HEIGHT, DOOR_TO_ALICE)
	var walk := create_tween()
	walk.tween_property(_alice, "position", outside, 0.8)
	await walk.finished
	_alice.play("idle")
	_sound("car_door_open")
	_view.turn_to(-146.0, -6.0, 0.7)
	await _swing(door, 72.0, 0.7)
	await _get_in()
	await _swing(door, 0.0, 0.35)
	_sound("car_door_close")
	await _view.turn_to(148.0, -5.0, 1.8)
	_view.controls_enabled = true


## From standing beside the car to the middle of the rear bench: bend first, then slide in.
func _get_in() -> void:
	var from := _alice.capture()
	var turn := _alice.rotation.y
	_seat_alice()
	var to := _alice.capture()
	var turn_to := _alice.rotation.y
	await _slide(from, to, turn, turn_to, 0.0, 1.0)


## Between standing (t = 0) and sitting (t = 1).
func _slide(from: Array, to: Array, turn: float, turn_to: float, start: float, end: float) -> void:
	var step := func(t: float) -> void:
		var bend := smoothstep(0.0, 0.55, t)
		var slide := smoothstep(0.25, 1.0, t)
		_alice.blend(bend, from, to)
		_alice.rotation.y = lerp_angle(turn, turn_to, smoothstep(0.35, 1.0, t))
		_alice.position.x = lerpf(from[0].x, to[0].x, slide)
		_alice.position.z = lerpf(from[0].z, to[0].z, smoothstep(0.0, 0.5, t))
		_alice.position.y = lerpf(from[0].y, to[0].y, bend)
	step.call(start)
	var tween := create_tween()
	tween.tween_method(step, start, end, 1.5)
	await tween.finished


func _finish() -> void:
	GameState.set_flag("drive_done")


## What Kaine says about her clothes. She always wears something: opened from the menu it is the first outfit.
func _outfit_line() -> String:
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(OUTFITS_PATH))
	for option: Dictionary in data["options"]:
		if option["id"] == GameState.choices.get(data["choice_id"]):
			return option["kaine_line"]
	return data["options"][0]["kaine_line"]


func _on_interacted(by: Node, id: String) -> void:
	super(by, id)
	if id == "interact_rear_seat":
		_looked_back = true


# ------------------------------------------------------------------ driving
func _process(delta: float) -> void:
	_hud.set_prompt("" if _box.is_playing() or not _view.controls_enabled else _view.current_prompt())
	if _world == null:
		return
	if speed > 0.0:
		var left := _stop_at - _travelled
		_travelled += minf(speed * delta, left)
		speed = minf(minf(CRUISE, speed + PULL * delta), sqrt(2.0 * BRAKE * maxf(left, 0.0)) + 0.05)
		if left < 0.01:
			speed = 0.0
			stopped.emit()
	_place_street()
	_engine.pitch_scale = move_toward(_engine.pitch_scale, _engine_pitch * lerpf(0.62, 1.0, speed / CRUISE), delta)


func _place_street() -> void:
	var lane := LANE
	if _world == _loop:
		_world.position.z = fposmod(_travelled, TILE)
	else:
		_world.position.z = _travelled - START_Z
		var on_the_way := smoothstep(0.0, 14.0, _travelled - _left_at) if _left_at < INF else smoothstep(1.0, 22.0, _stop_at - _travelled)
		lane = lerpf(KERB_LANE, LANE, on_the_way)
	_world.position.x = -lane
	for lamp in _lamps:
		lamp.visible = _world.is_ancestor_of(lamp) and absf(lamp.global_position.z) < LAMP_REACH


func _enter_street(street: Node3D, travelled: float, new_speed: float = CRUISE) -> void:
	_world = street
	_travelled = travelled
	speed = new_speed
	if street == _loop:
		_stop_at = INF
	_loop.visible = street == _loop
	_roadside.visible = street == _roadside
	_place_street()


func _drive_off() -> void:
	_left_at = _travelled
	_stop_at = INF
	speed = 0.1


# ------------------------------------------------------------------ building
func _build_streets() -> void:
	_loop = Node3D.new()
	for i in range(-2, 2):
		var piece := STREET.instantiate() as Node3D
		piece.position.z = i * TILE
		_loop.add_child(piece)
	_roadside = ROADSIDE.instantiate()
	for street: Node3D in [_loop, _roadside]:
		for body in street.find_children("*", "StaticBody3D", true, false):
			body.queue_free()               # nobody walks here
		Ps1Material.apply_to_tree(street)
		street.position.y = -FLOOR_HEIGHT
		add_child(street)
		for marker in street.find_children("light_*", "Node3D", true, false):
			var lamp := OmniLight3D.new()
			lamp.omni_range = 9.0
			marker.add_child(lamp)
			_lamps.append(lamp)
	_truck = TRUCK.instantiate()
	Ps1Material.apply_to_tree(_truck)
	_truck.rotation.y = PI
	_truck.position = Vector3(-0.3, -FLOOR_HEIGHT, -75.0)
	_truck.visible = false
	add_child(_truck)
	for mesh: MeshInstance3D in _truck.find_children("*lamps*", "MeshInstance3D", true, false):
		(mesh.get_surface_override_material(0) as ShaderMaterial).set_shader_parameter("emission_strength", 6.0)
	for side: float in [-0.86, 0.86]:
		var beam := OmniLight3D.new()
		beam.light_color = Color(1.0, 0.95, 0.8)
		beam.light_energy = 5.0
		beam.omni_range = 16.0
		beam.position = Vector3(side, 1.1, -2.4)
		_truck.add_child(beam)


func _build_people() -> void:
	_kaine = Actor.create("kaine_out")
	add_child(_kaine)
	_kaine.rotation.y = PI
	_kaine.sit(Vector3(-0.45, 0.43, 0.02), [Vector3(0.13, -0.30, 0.72), Vector3(-0.13, -0.30, 0.72)], [Vector3(0.17, 0.52, 0.50), Vector3(-0.17, 0.52, 0.50)], 6.0)
	_hold_wheel(_kaine)
	_alice = Actor.create("alice_now")
	_roadside.add_child(_alice)
	_alice.position = ALICE_SPOT
	_alice.rotation.y = -PI / 2.0
	_alice.play("idle")
	var porch := OmniLight3D.new()          # the lamp of the house behind her: she is seen before the car stops
	porch.light_color = Color(1.0, 0.85, 0.6)
	porch.light_energy = 1.6
	porch.omni_range = 5.0
	porch.position = ALICE_SPOT + Vector3(0.2, 2.6, 1.0)
	_roadside.add_child(porch)
	_lovers = Node3D.new()
	_lovers.visible = false
	add_child(_lovers)
	_him = Actor.create("kaine_out")
	_her = Actor.create("alice_now")
	_lovers.add_child(_him)
	_lovers.add_child(_her)
	_embrace(0.16, 8.0)
	_apart = [_him.capture(), _her.capture()]
	_embrace(0.004, 17.0)
	_kissing = [_him.capture(), _her.capture()]
	for i in 2:
		[_him, _her][i].blend(0.0, _apart[i], _kissing[i])
		[_him, _her][i].position = _apart[i][0]


## The two on the rear bench, arms round each other. gap: between their lips, metres. roll: heads to the side, degrees.
func _embrace(gap: float, roll: float) -> void:
	var feet: Array[Vector3] = [Vector3(0.12, -0.33, 0.45), Vector3(-0.12, -0.33, 0.45)]
	var lap: Array[Vector3] = [Vector3(0.15, 0.10, 0.35), Vector3(-0.15, 0.10, 0.35)]
	# the legs stay side by side in front of the bench, only the upper bodies turn to each other
	_him.rotation.y = PI - 0.08
	_her.rotation.y = PI + 0.08
	_him.sit(Vector3(0.02, 0.45, 1.10), feet, lap, -7.0)
	_her.sit(Vector3(0.48, 0.49, 1.07), feet, lap, -7.0)
	_him._turn("spine", Vector3.UP, -14.0)
	_her._turn("spine", Vector3.UP, 14.0)
	_him.bend(13.0, -18.0, 4.0)          # and lean over, so that the hips keep their distance
	_her.bend(-13.0, 18.0, 4.0)
	var his_face := _him.head_position()
	_him.look_toward(_her.head_position(), 0.0)
	_her.look_toward(his_face, 0.0)
	_him.turn_head(0.0, 0.0, roll)
	_her.turn_head(0.0, 0.0, roll)
	var between := _her.mouth_position() - _him.mouth_position()
	var move := (between - between.normalized() * gap) / 2.0
	_him.global_position += move
	_her.global_position -= move
	# the near hands lie on shoulder and waist, the far ones are hidden behind the two
	var shoulder := _him.joint("upper_arm_l")
	var waist := _her.to_global(Vector3(0.0, 1.10, 0.0))
	_lay_hand(_her, "r", shoulder + Vector3(0.05, 0.00, -0.08), Vector3(-0.75, 0.55, 0.1), Vector3(-0.3, -0.5, 0.8), 30.0)
	_lay_hand(_him, "l", waist + Vector3(0.00, 0.02, -0.13), Vector3(1.0, 0.15, 0.25), Vector3(-0.2, 0.0, 1.0), 30.0)
	_her.reach("l", _her.to_local(_him.joint("upper_arm_r") + Vector3(0.02, 0.04, 0.10)))
	_him.reach("r", _him.to_local(waist + Vector3(-0.02, 0.05, 0.13)))


## A hand in world coordinates, see Actor.grip().
func _lay_hand(who: Actor, side: String, point: Vector3, along: Vector3, palm: Vector3, curl: float) -> void:
	var turned := who.global_basis.inverse()
	who.grip(side, who.to_local(point), turned * along, turned * palm, curl)


## Both hands round the rim, thumbs up.
func _hold_wheel(driver: Actor) -> void:
	for side: String in ["l", "r"]:
		var aside := -1.0 if side == "l" else 1.0
		var a := deg_to_rad(HANDS_ON_WHEEL)
		var rim := WHEEL + Vector3(aside * cos(a), sin(a) * cos(WHEEL_TILT), -sin(a) * sin(WHEEL_TILT)) * WHEEL_RADIUS
		_lay_hand(driver, side, rim, Vector3(-aside * 0.25, 0.15, -1.0), Vector3(-aside, -0.25, 0.0), 95.0)


func _seat_alice() -> void:
	_alice.rotation.y = PI
	_alice.sit(Vector3(-0.14, 0.49, 1.05), [Vector3(0.09, -0.36, 0.48), Vector3(-0.09, -0.36, 0.48)], [Vector3(0.07, 0.08, 0.33), Vector3(-0.07, 0.08, 0.33)])


func _build_lights() -> void:
	var dials := OmniLight3D.new()
	dials.light_color = Color(0.55, 1.0, 0.75)
	dials.light_energy = 0.12
	dials.omni_range = 1.3
	dials.position = Vector3(-0.35, 0.98, -0.52)
	add_child(dials)
	var beam := SpotLight3D.new()
	beam.light_color = Color(1.0, 0.93, 0.75)
	beam.light_energy = 4.0
	beam.spot_range = 26.0
	beam.spot_angle = 34.0
	beam.position = Vector3(0.0, 0.45, -2.2)
	beam.rotation.x = deg_to_rad(-5.0)
	add_child(beam)


## The parent calls this from _ready(). Colours come from _set_mood().
func _build_environment() -> void:
	_environment = Environment.new()
	_environment.background_mode = Environment.BG_COLOR
	_environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	_environment.fog_enabled = true
	var world_env := WorldEnvironment.new()
	world_env.environment = _environment
	add_child(world_env)


func _set_mood(mood: Dictionary) -> void:
	_environment.background_color = mood["bg"]
	_environment.fog_light_color = mood["fog"]
	_environment.fog_density = mood["density"]
	_environment.ambient_light_color = mood["ambient"]
	_engine_pitch = mood["pitch"]
	for lamp in _lamps:
		lamp.light_color = mood["lamp"]
		lamp.light_energy = mood["energy"]


# ------------------------------------------------------------------ small tools
func _sit_in(seat: String, pitch: float) -> void:
	_view.position = _seats[seat]
	_view.set_look(0.0, 0.0, pitch)


func _allow(id: String, on: bool) -> void:
	(get_node(id) as Interactable).collision_layer = 2 if on else 0


func _swing(door: Node3D, degrees: float, seconds: float) -> void:
	var tween := create_tween()
	tween.tween_property(door, "rotation:y", deg_to_rad(degrees), seconds).set_trans(Tween.TRANS_SINE)
	await tween.finished


func _fade(alpha: float, seconds: float) -> void:
	var tween := create_tween()
	tween.tween_property(_cover, "modulate:a", alpha, seconds)
	await tween.finished


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds, false).timeout


func _sound(id: String, volume_db: float = -6.0) -> void:
	Sfx.play(self, id, volume_db)
