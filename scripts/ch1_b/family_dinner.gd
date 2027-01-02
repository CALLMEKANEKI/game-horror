extends "res://scripts/core/location_scene.gd"
## Chapter 1, day 1, dinner at the parents' house (L05). Beatrice (the player) sits beside Kaine, across from her mother and Alice.
## Flag "dinner_done" ends it.

const LINES_PATH := "res://data/dialogue/ch1_day1_dinner.json"
const DONE_FLAG := "dinner_done"
const DISHES: PackedScene = preload("res://assets/models/dinner_set.glb")

## The dining table of L05, Godot coordinates. Chairs: DINING and DINNER_SEATS in blender/scripts/locs_ch1.py.
const TABLE := Vector3(12.0, 0.75, -2.1)
const HIPS := 0.57
## Name in the dialogue file -> model, chair from the middle of the table, side of the table in degrees (0 = east, 90 = north).
## Beatrice has the chair (-0.48, 0.77): Kaine is next to her, her mother across from her, Alice next to the mother and across from Kaine.
const GUESTS: Dictionary[String, Array] = {
	"Kaine": ["kaine_out", Vector3(0.48, 0.0, 0.77), -90.0],
	"Bố": ["father", Vector3(1.25, 0.0, 0.0), 0.0],
	"Mẹ": ["mother", Vector3(-0.48, 0.0, -0.77), 90.0],
	"Alice": ["alice_now", Vector3(0.48, 0.0, -0.77), 90.0],
}
## A little behind her chair, so that all four are in the picture.
const EYE := Vector3(11.30, 1.28, -1.13)

var _view: SeatedView
var _box: DialogueBox
var _talk: TalkCamera
var _people: Dictionary[String, Node3D] = {}


func _ready() -> void:
	super()
	_player.queue_free()
	var dishes := DISHES.instantiate() as Node3D
	Ps1Material.apply_to_tree(dishes)
	dishes.position = TABLE
	add_child(dishes)
	var lamp := OmniLight3D.new()            # over the table, the faces are turned towards it
	lamp.light_color = Color(1.0, 0.86, 0.64)
	lamp.light_energy = 1.1
	lamp.omni_range = 3.2
	lamp.position = TABLE + Vector3(-0.10, 1.15, 0.1)
	add_child(lamp)
	_view = SeatedView.new()
	_view.yaw_limit_deg = 80.0
	add_child(_view)
	_view.position = EYE
	_view.set_look(-45.0, 0.0, -10.0)
	for who: String in GUESTS:
		_people[who] = _seat(GUESTS[who][0], GUESTS[who][1], deg_to_rad(GUESTS[who][2]))
	_box = DialogueBox.new()
	add_child(_box)
	_talk = TalkCamera.new(_box, _view)
	add_child(_talk)
	_talk.people = _people
	_talk.wide_lower_deg = 13.0
	Sfx.loop(self, "dinner_loop", 2.0)
	_play_story()


## The four sit still, only the view moves. Kaine and Alice sit across from each other, so he looks at her by himself.
func _play_story() -> void:
	var lines := DialogueBox.load_parts(LINES_PATH)
	if lines.has("dinner"):                 # broken data must not lock the story
		await get_tree().create_timer(1.5, false).timeout
		await _box.play(lines["dinner"])
	GameState.set_flag(DONE_FLAG)


func _seat(model: String, chair: Vector3, angle: float) -> Actor:
	var who := Actor.create(model)
	add_child(who)
	var out := Vector3(cos(angle), 0.0, -sin(angle))
	who.rotation.y = atan2(-out.x, -out.z)
	who.sit(Vector3(TABLE.x, HIPS, TABLE.z) + chair, [Vector3(0.10, -0.50, 0.36), Vector3(-0.10, -0.50, 0.36)],
			[Vector3(0.17, 0.215, 0.31), Vector3(-0.17, 0.215, 0.31)], 1.0)
	return who

