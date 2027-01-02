extends "res://scripts/ch1_b/flashback.gd"
## Chapter 1, flashback 1 (L05, late at night). Beatrice comes down for a glass of water, hears her parents coax the savings
## out of Alice, and then meets Alice alone. Flag "flashback_1_done" ends it.

const LINES_PATH := "res://data/dialogue/ch1_flashback_1.json"
const DONE_FLAG := "flashback_1_done"

## Breakfast nook: NOOK and NOOK_SEATS in blender/scripts/locs_ch1.py.
const TABLE := Vector3(11.8, 0.75, -5.85)
const CHAIR_RADIUS := 0.80
const HIPS := 0.57
const SEATS: Dictionary[String, float] = {"father_past": 195.0, "mother_past": 20.0, "alice_diner": -60.0}
## Behind the corner between kitchen and nook, and how far she zooms in on the three.
const HIDING := Vector3(9.15, 0.0, -8.30)
const PEEP_FOV := 36.0
## She has come down the stairs when she is below this height.
const DOWNSTAIRS := 1.9
## Kitchen: x from, z from, z to (Godot).
const KITCHEN := Vector3(7.25, -10.9, -7.7)
## Everything is off but the nook; these glow a little so that the way down can be seen.
const NIGHT: Dictionary[String, float] = {"beatrice": 0.45, "gallery": 0.35, "landing": 0.30, "stairs": 0.40, "hall": 0.22, "corridor": 0.40, "kitchen": 0.25,
	"nook": 1.25, "living": 0.0, "family": 0.0, "dining": 0.0, "open": 0.0, "parents": 0.0, "alice": 0.0, "bath_parents": 0.0, "bath_alice": 0.0, "bath_beatrice": 0.0}

enum Beat {UPSTAIRS, DOWN, LISTENING, WATER, DONE}

var _beat: Beat = Beat.UPSTAIRS
var _people: Dictionary[String, Actor] = {}


func _ready() -> void:
	keep_prompts = ["cup", "fridge", "photos"]
	spawn_id = "beatrice_room"
	super()
	for room in NIGHT:
		set_lamp(room, NIGHT[room])
	for model: String in SEATS:
		_people[model] = _seat(model, deg_to_rad(SEATS[model]))
	_people["father_past"].look_toward(_people["alice_diner"].head_position(), 0.0)
	_people["mother_past"].look_toward(_people["alice_diner"].head_position(), 0.0)
	_people["alice_diner"].look_toward(_people["mother_past"].head_position() + Vector3.DOWN * 0.25, 0.0)
	for id: String in ["cup", "fridge", "photos"]:
		(get_node("interact_" + id) as Interactable).interacted.connect(func(_by: Node) -> void: _use(id))
	Sfx.loop(self, "night_loop", -8.0)
	_begin(LINES_PATH)
	_player.controls_enabled = false
	_wake()


func _wake() -> void:
	await _open_eyes("Trước kia")
	await _talk("wake")


## The player stands still while somebody speaks or thinks.
func _talk(part: String) -> void:
	_player.controls_enabled = false
	await _say(part)
	_player.controls_enabled = true


func _physics_process(_delta: float) -> void:
	if _box == null or _box.is_playing() or not _player.controls_enabled:
		return
	var at := _player.global_position
	if _beat == Beat.UPSTAIRS and at.y < DOWNSTAIRS:
		_beat = Beat.DOWN
		_talk("voices")
	elif _beat <= Beat.DOWN and at.y < 0.5 and at.x > KITCHEN.x and at.z > KITCHEN.y and at.z < KITCHEN.z:
		_beat = Beat.LISTENING
		_listen()


func _listen() -> void:
	_player.controls_enabled = false
	var middle := (_people["father_past"].head_position() + _people["mother_past"].head_position() + _people["alice_diner"].head_position()) / 3.0
	var steps := create_tween()
	steps.tween_property(_player, "global_position", HIDING, 1.4).set_trans(Tween.TRANS_SINE)
	await steps.finished
	_player.look_at_point(middle + Vector3.DOWN * 0.28, 1.0, PEEP_FOV)
	await _wait(1.2)
	await _say("listen")
	await _fade(1.0, 0.6)
	for model: String in ["father_past", "mother_past"]:
		_people[model].visible = false
	_people["alice_diner"].look_toward(TABLE, 0.0)
	_player.look_at_point(TABLE, 0.0)
	await _wait(1.0)
	await _fade(0.0, 0.8)
	_beat = Beat.WATER
	await _talk("water")


func _use(id: String) -> void:
	if _box.is_playing() or not _player.controls_enabled:
		return
	if id != "cup":
		_talk(id)
	elif _beat == Beat.WATER:
		_beat = Beat.DONE
		_drink()


func _drink() -> void:
	_player.controls_enabled = false
	Sfx.play(self, "water_tap")
	await _wait(2.0)
	var alice := _people["alice_diner"]
	alice.look_toward(_player.eye_position(), 0.7)
	_player.look_at_point(alice.head_position() + Vector3.DOWN * 0.12, 1.0, 42.0)
	await _wait(1.1)
	await _say("alone")
	GameState.set_flag(DONE_FLAG)


func _seat(model: String, angle: float) -> Actor:
	var who := _cast(model)
	var out := Vector3(cos(angle), 0.0, -sin(angle))
	who.rotation.y = atan2(-out.x, -out.z)
	who.sit(Vector3(TABLE.x, HIPS, TABLE.z) + out * CHAIR_RADIUS, [Vector3(0.10, -0.50, 0.34), Vector3(-0.10, -0.50, 0.34)],
			[Vector3(0.15, 0.25, 0.36), Vector3(-0.15, 0.25, 0.36)], 1.0)
	return who
