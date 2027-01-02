extends "res://scripts/ch1_b/flashback.gd"
## Chapter 1, flashback 2 (living room of L05). Alice knows, slaps Beatrice (the player); the parents come home, the father slaps Alice to the floor.
## Then the picture goes to the eyes of Alice on the floor: Beatrice smiles. Flag "flashback_2_done" ends it.
## Floor points in Blender metres, see _ground_floor() in blender/scripts/locs_ch1.py: the south half of the room is free.

const LINES_PATH := "res://data/dialogue/ch1_flashback_2.json"
const DONE_FLAG := "flashback_2_done"
const SMIRK: Texture2D = preload("res://assets/textures/beatrice_young/beatrice_young_smirk.png")

const BEATRICE := Vector2(3.20, 3.35)
const EYES := 1.55
const ALICE_TALKS := 1.45            # metres in front of Beatrice
const ALICE_FALLS := Vector2(3.10, 1.60)
const FRONT_DOOR := Vector2(7.40, 0.95)
const HALL := Vector2(6.30, 1.85)
const MOTHER_ENTERS := Vector2(4.85, 2.15)
const MOTHER_COMFORTS := Vector2(3.95, 3.30)
## Until the hand of Blows.slap() arrives.
const SLAP_LANDS := 0.56

var _view: SeatedView
var _alice: Actor
var _beatrice: Actor                 # only seen by Alice
var _father: Actor
var _mother: Actor
var _flash: ColorRect


func _ready() -> void:
	super()
	_player.queue_free()
	for room: String in ["family", "dining", "nook", "kitchen", "open", "parents", "alice", "beatrice"]:
		set_lamp(room, 0.0)
	_beatrice = _cast("beatrice_young")
	_beatrice.position = _at(BEATRICE.x, BEATRICE.y)      # the models look along +Z: to the south
	_beatrice.play("idle")
	_beatrice.visible = false
	_alice = _cast("alice_diner")
	_alice.position = _at(HALL.x, HALL.y + 2.2)
	_father = _cast("father_past")
	_mother = _cast("mother_past")
	for who: Actor in [_father, _mother]:
		who.position = _at(FRONT_DOOR.x, FRONT_DOOR.y)
		who.visible = false
	for lamp: Array in [[_at(3.5, 2.35) + Vector3.UP * 2.3, 1.0, 3.6], [_at(2.7, 2.6) + Vector3.UP * 1.3, 0.45, 2.4]]:      # on the faces, from in front and from Alice's side
		var light := OmniLight3D.new()
		light.light_color = Color(1.0, 0.86, 0.66)
		light.light_energy = lamp[1]
		light.omni_range = lamp[2]
		light.position = lamp[0]
		add_child(light)
	_view = SeatedView.new()
	_view.yaw_limit_deg = 70.0
	add_child(_view)
	_view.position = _at(BEATRICE.x, BEATRICE.y) + Vector3.UP * EYES
	_view.set_look(180.0, 0.0, -4.0)
	_view.controls_enabled = false
	Sfx.loop(self, "room_loop", 0.0)
	_begin(LINES_PATH)
	_flash = ColorRect.new()
	_flash.color = Color(1.0, 0.95, 0.92)
	_flash.modulate.a = 0.0
	_flash.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_black.get_parent().add_child(_flash)
	_flash.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_play_story()


func _play_story() -> void:
	await _open_eyes("Trước kia")
	_view.controls_enabled = true
	await _say("before")
	_view.controls_enabled = false
	await _alice_comes()
	await _say("argue")
	await _slap()
	await _say("rage")
	await _parents_come()
	await _say("floor")
	await _through_her_eyes()
	GameState.set_flag(DONE_FLAG)


func _alice_comes() -> void:
	_look(_at(5.5, 2.0) + Vector3.UP * 1.3, 0.8)
	var spot := _at(BEATRICE.x, BEATRICE.y - ALICE_TALKS)
	await _alice.walk_along([_at(HALL.x, HALL.y), _at(4.9, 1.9), spot] as Array[Vector3], 1.35)
	_look(_face_of(_alice), 0.6)
	await _turn(_alice, _beatrice.position, 0.4)


func _slap() -> void:
	await _alice.walk_along([_at(BEATRICE.x, BEATRICE.y - Blows.SLAP_DISTANCE)] as Array[Vector3], 1.5)
	await _turn(_alice, _beatrice.position, 0.1)
	_alice.animation.stop(true)
	_look(_face_of(_alice), 0.2)
	await _wait(0.35)
	_hit_eyes()
	await Blows.slap(_alice, _beatrice)
	_alice.play("idle")
	await _wait(0.3)
	# she backs away from what she has done
	_alice.animation.play_backwards("walk")
	var back := create_tween()
	back.tween_property(_alice, "position", _at(ALICE_FALLS.x, ALICE_FALLS.y), 1.5)
	await back.finished
	_alice.play("idle")
	_look(_face_of(_alice), 0.5)


## The view of Beatrice: thrown to her right, white for a moment, ears ringing.
func _hit_eyes() -> void:
	await _wait(SLAP_LANDS)
	_flash.modulate.a = 0.85
	create_tween().tween_property(_flash, "modulate:a", 0.0, 0.5)
	Sfx.play(self, "ear_ring", -12.0)
	await _view.turn_to(-52.0, -24.0, 0.09)
	await _wait(0.8)
	_look(_face_of(_alice), 0.9)


func _parents_come() -> void:
	var door := get_node("door_front") as Door
	door.locked = false
	door.interact(self)
	_father.visible = true
	_look(_at(6.6, 1.2) + Vector3.UP * 1.3, 0.6)
	_turn(_alice, _at(HALL.x, HALL.y), 0.5)
	_walk_mother()
	await _father.walk_along([_at(HALL.x, HALL.y)] as Array[Vector3], 1.5)
	await _say("caught")
	_look(_at(3.5, 1.6) + Vector3.UP * 0.95, 1.1)
	await _father.walk_along([_at(4.7, 1.72), _at(ALICE_FALLS.x + Blows.SLAP_DISTANCE, ALICE_FALLS.y)] as Array[Vector3], 2.1)
	_turn(_father, _alice.position, 0.1)
	await _turn(_alice, _father.position, 0.12)
	await Blows.slap(_father, _alice, true)
	_father.play("idle")
	_look(_at(3.2, 1.6) + Vector3.UP * 0.75, 0.8)
	await _wait(0.6)


func _walk_mother() -> void:
	await _wait(1.3)
	_mother.visible = true
	await _mother.walk_along([_at(6.6, 1.5), _at(MOTHER_ENTERS.x, MOTHER_ENTERS.y)] as Array[Vector3], 1.25)
	_turn(_mother, _alice.position, 0.4)


func _through_her_eyes() -> void:
	await _fade(1.0, 0.12)
	var eyes := _alice.head_position()
	_alice.visible = false
	_beatrice.visible = true
	_beatrice.play("idle")
	_mother.position = _at(MOTHER_COMFORTS.x, MOTHER_COMFORTS.y)
	_mother.play("idle")
	_turn(_mother, _beatrice.position, 0.0)
	_view.position = eyes
	_view.set_look(180.0, 0.0, 0.0)
	_look(_face_of(_beatrice) + Vector3.DOWN * 0.25, 0.0)
	await _wait(0.5)
	await _fade(0.0, 0.5)
	await _say("comfort")
	# when the mother no longer looks, the smile is for Alice alone
	_beatrice.look_toward(eyes, 0.6)
	await _wait(0.7)
	for mesh: MeshInstance3D in _beatrice.find_children("Body*", "MeshInstance3D", true, false):
		(mesh.get_surface_override_material(0) as ShaderMaterial).set_shader_parameter("albedo_tex", SMIRK)
	_view.look_at_point(_face_of(_beatrice), 2.2, 13.0)
	await _wait(2.6)
	await _say("smile")
	await _wait(0.4)


static func _face_of(who: Actor) -> Vector3:
	return who.head_position() + Vector3.DOWN * 0.06


func _look(point: Vector3, seconds: float) -> void:
	_view.look_at_point(point, seconds)


func _turn(who: Actor, to: Vector3, seconds: float) -> void:
	var way := to - who.position
	var yaw := who.rotation.y + angle_difference(who.rotation.y, atan2(way.x, way.z))
	if seconds <= 0.0:
		who.rotation.y = yaw
		return
	var tween := create_tween()
	tween.tween_property(who, "rotation:y", yaw, seconds)
	await tween.finished
