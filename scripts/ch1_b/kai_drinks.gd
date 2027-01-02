extends "res://scripts/core/location_scene.gd"
## Chapter 1, end of day 3, drinks at Kaine's flat (L03). The player is Kaine on the sofa, Kai sits beside him.
## Kai drinks between the parts of the conversation. Flag "drinks_done" ends it.

const LINES_PATH := "res://data/dialogue/ch1_day3_drinks.json"
const DONE_FLAG := "drinks_done"
const PARTS: Array[String] = ["arrive", "beatrice", "ideal", "end"]

## The markers seat_kaine and seat_kai of blender/scripts/locs_ch2.py, Godot coordinates.
const SEAT_KAINE := Vector3(7.55, 0.49, -1.75)
const SEAT_KAI := Vector3(7.55, 0.49, -2.65)
## Eyes above the seat, a little ahead of it, and the hips of Kai above and ahead of his.
const EYES := Vector3(0.10, 0.74, 0.05)
const HIPS := Vector3(0.06, 0.10, -0.02)
## Kai sits turned from the television (90) towards Kaine (0).
const KAI_YAW := 52.0
## Glass in his left hand, the right one is on the side of Kaine and would hide it. In the space of Kai: resting above the knee, and its axis when he drinks.
const GLASS_REST := Vector3(0.17, 0.19, 0.38)
const GLASS_TILT := Vector3(0.0, 0.62, -0.78)
const GLASS_HEIGHT := 0.09
## His belly is in the way of an elbow that hangs down.
const SIP_ELBOW := Vector3(0.9, -0.8, 0.5)
const LOOK_LOWER := 0.16
const SIP_SECONDS := 1.1
const HOLD_SECONDS := 0.9

var _view: SeatedView
var _box: DialogueBox
var _talk: TalkCamera
var _kai: Actor
var _rest: Array
var _sip: Array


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
	_seat_kai()
	_box = DialogueBox.new()
	add_child(_box)
	_talk = TalkCamera.new(_box, _view)
	add_child(_talk)
	var chest := Node3D.new()                # looking a little below his eyes keeps the glass in the picture
	add_child(chest)
	chest.global_position = _kai.head_position() + Vector3.DOWN * LOOK_LOWER
	_talk.people = {"Kai": chest} as Dictionary[String, Node3D]
	Sfx.loop(self, "room_loop", 0.0)
	_play_story()


func _play_story() -> void:
	var lines := DialogueBox.load_parts(LINES_PATH)
	await get_tree().create_timer(1.2, false).timeout
	for part in PARTS:
		if lines.has(part):                  # broken data must not lock the story
			await _box.play(lines[part])
		if part != PARTS[-1]:
			await _drink()
	GameState.set_flag(DONE_FLAG)


func _seat_kai() -> void:
	_kai = Actor.create("kai_casual")
	add_child(_kai)
	_kai.rotation.y = deg_to_rad(KAI_YAW)
	_kai.sit(SEAT_KAI + HIPS, [Vector3(0.19, -0.49, 0.42), Vector3(-0.17, -0.49, 0.44)], [Vector3(0.20, 0.17, 0.30), Vector3(-0.16, 0.13, 0.34)], 10.0)
	_kai.look_toward(_view.eye_position(), 0.0)
	var hips := Vector3(0.0, _kai._hips_height, 0.0)
	_kai.grip("r", hips + Vector3(-0.17, 0.11, 0.40), Vector3(0.15, -0.15, 1.0), Vector3.DOWN, 20.0)
	_kai.grip("l", hips + GLASS_REST, Vector3(-0.25, 0.0, 1.0), Vector3(-1.0, 0.0, -0.25), 62.0)
	_rest = _kai.capture()
	# the glass is fixed to the hand once, upright; after that it tips with the hand
	var hand := BoneAttachment3D.new()
	hand.bone_name = "hand_l"
	_kai.skeleton.add_child(hand)
	var glass := _make_glass()
	hand.add_child(glass)
	var bone := _kai.skeleton.global_transform * _kai.skeleton.get_bone_global_pose(_kai.skeleton.find_bone("hand_l"))
	glass.transform = bone.affine_inverse() * Transform3D(_kai.global_basis, _kai.to_global(hips + GLASS_REST))
	# the sip: rim at the lips
	var axis := GLASS_TILT.normalized()
	var along := Vector3(-0.22, 0.76, 0.61)
	along = (along - axis * along.dot(axis)).normalized()
	_kai._turn("head", Vector3.RIGHT, -9.0)
	_kai.grip("l", _kai.to_local(_kai.mouth_position()) - axis * GLASS_HEIGHT * 0.5 + Vector3(0.0, -0.012, 0.034), along, along.cross(axis), 62.0, SIP_ELBOW)
	_sip = _kai.capture()
	_kai.blend(0.0, _rest, _sip)


func _drink() -> void:
	var to := create_tween()
	to.tween_method(_kai.blend.bind(_rest, _sip), 0.0, 1.0, SIP_SECONDS).set_trans(Tween.TRANS_SINE)
	to.tween_interval(HOLD_SECONDS)
	to.tween_method(_kai.blend.bind(_rest, _sip), 1.0, 0.0, SIP_SECONDS).set_trans(Tween.TRANS_SINE)
	await to.finished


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
