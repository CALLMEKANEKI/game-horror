extends Node3D
## L02 - Beatrice's apartment (Chapter 1 and 2).
## Loads the Blender GLB, converts materials to PS1, and swaps the marker empties for
## the player spawn, lights, doors and Interactable nodes.

const ROOM_SCENE: PackedScene = preload("res://assets/models/beatrice_room.glb")
const DOOR_SCENE: PackedScene = preload("res://scenes/shared/door.tscn")
const OUTFITS_PATH := "res://data/ch1/outfits.json"
## Days 2 and 3: the outfits of day 1 are still there but locked, only the one of this file can be worn.
const LATER_OUTFITS_PATH := "res://data/ch1/outfits_later.json"
const LINES_PATH := "res://data/dialogue/ch1_day%d_morning.json"
## What she told Kaine on the evening of day 1, "speak_up" or "stay_silent".
const ANGER_CHOICE := "ch1_day1_anger"
const GOALS: Array[String] = ["Thay đồ và soi gương", "Đi làm"]
const NOT_DRESSED_PROMPT := "Chưa thay đồ"

## Yaw of the player at spawn, degrees. 135 looks toward the bed.
@export var spawn_yaw_deg: float = 135.0

## How far from the marker of the mirror she stands while the player looks at her.
const MIRROR_DISTANCE := 1.3

const PROMPTS := {
	"interact_wardrobe": "[E] Chọn trang phục",
	"interact_mirror": "[E] Soi gương",
	"interact_necklace_box": "[E] Mở hộp",
	"interact_window": "[E] Nhìn ra cửa sổ",
	"interact_bed": "[E] Nằm xuống",
	"interact_sofa": "[E] Ngồi xuống",
	"interact_fridge": "[E] Mở tủ lạnh",
	"interact_bookshelf": "[E] Xem kệ sách",
	"interact_bath_sink": "[E] Rửa tay",
	"interact_bath_mirror": "[E] Soi gương",
	"interact_bath_toilet": "[E] Xả nước",
}

## Day 3 begins in bed, after the nightmare. Floor below the pillow, floor beside the bed, and the height of the eyes on the pillow and sitting up.
const PILLOW := Vector3(-3.0, 0.05, 2.95)
const BESIDE_BED := Vector3(-1.70, 0.05, 1.75)
const LYING_EYES := 0.82
const SITTING_EYES := 1.22

## marker name -> Door.setup() settings. Sizes are printed by build_beatrice_room.py ("DOORS:").
const DOORS := {
	"door_front": {"angle": 90.0, "prompt": "[E] Mở cửa", "hinge": -1, "width": 0.895, "height": 2.115},
	"door_bath": {"angle": -90.0, "prompt": "[E] Mở cửa", "hinge": 1, "width": 0.895, "height": 2.115},
}

## marker name -> [color, energy, range]
const LIGHTS := {
	"light_ceiling": [Color(1.0, 0.92, 0.8), 1.1, 9.0],
	"light_ceiling_l": [Color(1.0, 0.92, 0.8), 0.9, 7.0],
	"light_ceiling_r": [Color(1.0, 0.92, 0.8), 0.9, 7.0],
	"light_kitchen": [Color(1.0, 0.95, 0.85), 0.8, 4.5],
	"light_bath": [Color(1.0, 0.93, 0.84), 0.9, 2.8],
	"light_lamp_l": [Color(1.0, 0.75, 0.45), 0.7, 3.5],
	"light_lamp_r": [Color(1.0, 0.75, 0.45), 0.7, 3.5],
	"light_window": [Color(0.55, 0.7, 1.0), 0.6, 4.5],
}

var _spawn: Vector3 = Vector3(0.0, 0.05, 0.0)
var _outfits: Dictionary = {}
var _player: Player
var _hud: Ps1Hud
var _panel: ChoicePanel
var _bathroom: Bathroom
var _box: DialogueBox
var _lines: Dictionary = {}
var _mirror: MirrorView
var _day: int = 1


func _ready() -> void:
	if StoryFlow.is_active():
		_day = GameState.current_day
	var room := ROOM_SCENE.instantiate()
	add_child(room)
	if not _arg("--no-ps1-mat"):
		Ps1Material.apply_to_tree(room)
	_build_environment()
	_process_markers(room)

	_player = Player.new()
	add_child(_player)
	_player.global_position = _spawn
	var yaw := spawn_yaw_deg
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--yaw="):
			yaw = float(a.substr(6))
	_player.rotation.y = deg_to_rad(yaw)

	_hud = Ps1Hud.new()
	_hud.enable_post = not _arg("--no-post")
	add_child(_hud)
	_player.prompt_changed.connect(_hud.set_prompt)

	Sfx.loop(self, "room_loop", -16.0)
	_bathroom = Bathroom.new(_player, _hud, "beatrice_room")
	add_child(_bathroom)

	_box = DialogueBox.new()
	add_child(_box)
	_lines = DialogueBox.load_parts(LINES_PATH % _day)
	# she stands in front of the mirror and looks into it, the camera is at the mirror
	_mirror = MirrorView.new()
	add_child(_mirror)
	_mirror.position = Vector3(_marker_floor("interact_mirror").x, 0.0, _marker_floor("interact_mirror").z - MIRROR_DISTANCE)
	_mirror.closed.connect(_on_mirror_closed)

	_panel = ChoicePanel.new()
	add_child(_panel)
	_panel.chosen.connect(_on_outfit_chosen)
	_panel.closed.connect(_on_panel_closed)
	_outfits = _load_outfits()
	# In the story she does not leave before she is dressed. Opened from the menu, the room stays free.
	if StoryFlow.is_active() and not _outfits.is_empty():
		_set_front_door(true, NOT_DRESSED_PROMPT)
		if _day == 3:
			await _wake_up()
		_hud.set_goals(GOALS)
		await _say("start")
		_say("start_%s" % GameState.choices.get(ANGER_CHOICE, ""))


## Out of the nightmare with a start, two thoughts at the ceiling, then she gets up.
func _wake_up() -> void:
	_player.controls_enabled = false
	_player.lie_down(PILLOW, LYING_EYES)
	_player.look_at_point(PILLOW + Vector3(0.0, 2.6, -1.3), 0.0)
	await get_tree().create_timer(0.5, false).timeout
	Sfx.play(self, "gasp", -4.0)
	_player.look_at_point(PILLOW + Vector3(0.5, 1.5, -2.4), 0.25)
	await get_tree().create_timer(1.3, false).timeout
	_player.look_at_point(PILLOW + Vector3(0.0, 2.6, -1.6), 1.4)
	await _say("wake")
	Sfx.play(self, "clothes", -12.0)
	_player.look_at_point(PILLOW + Vector3(0.6, 1.1, -3.0), 1.0)
	await _player.rise(PILLOW + Vector3(0.0, 0.0, -0.35), SITTING_EYES, 1.0)
	await get_tree().create_timer(0.5, false).timeout
	await _player.rise(BESIDE_BED, Player.EYE_HEIGHT, 1.3)
	_player.get_up()
	_player.controls_enabled = true


func _load_outfits() -> Dictionary:
	var data := _read_outfits(OUTFITS_PATH)
	if _day == 1 or data.is_empty():
		return data
	var later := _read_outfits(LATER_OUTFITS_PATH)
	if later.is_empty():
		return {}
	var locked: Array = data["options"].map(func(option: Dictionary) -> Dictionary:
		return {"id": option["id"], "label": option["label"], "text": option["text"], "locked": later["locked_line"]})
	later["options"] = locked + later["options"]
	later["choice_id"] = "ch1_day%d_outfit" % _day
	return later


func _read_outfits(path: String) -> Dictionary:
	var data: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	var ok: bool = typeof(data) == TYPE_DICTIONARY and data.has_all(["title", "options"]) and (data.has("choice_id") or data.has("locked_line")) and data["options"] is Array and not data["options"].is_empty()
	if ok:
		for option: Variant in data["options"]:
			ok = ok and option is Dictionary and option.has_all(["id", "label", "text"])
	if not ok:
		push_error("BeatriceRoom: bad file %s" % path)
		return {}
	return data


func _set_front_door(locked: bool, prompt: String) -> void:
	var door := get_node("door_front") as Door
	door.locked = locked
	door.prompt = prompt


func _open_wardrobe() -> void:
	if _outfits.is_empty():
		return
	_player.controls_enabled = false
	_hud.set_prompt("")
	await _say("wardrobe")
	_player.controls_enabled = false
	_panel.open(_outfits["title"], _outfits["options"])


func _on_outfit_chosen(id: String) -> void:
	GameState.record_choice(_outfits["choice_id"], id)
	Sfx.play(self, "clothes")
	_set_front_door(false, DOORS["door_front"]["prompt"])
	(get_node("interact_mirror") as Interactable).prompt = PROMPTS["interact_mirror"]
	if StoryFlow.is_active():
		_hud.set_goals(GOALS, 1)


## Lines of the morning. A missing file is reported by DialogueBox and must not stop the story.
func _say(part: String) -> void:
	if _lines.has(part):
		await _box.play(_lines[part])


func _marker_floor(id: String) -> Vector3:
	return (get_node(id) as Node3D).position


## In the outfit she has on. Not dressed yet: there is nothing to see.
func _look_in_mirror() -> void:
	var outfit: String = GameState.choices.get(_outfits.get("choice_id", ""), "")
	if not MirrorView.has_model(outfit):
		(get_node("interact_mirror") as Interactable).prompt = NOT_DRESSED_PROMPT
		return
	_player.controls_enabled = false
	_hud.set_prompt("")
	_mirror.open(outfit)


func _on_mirror_closed() -> void:
	_player.make_current()
	_player.controls_enabled = true
	_hud.set_prompt(_player.current_prompt())


## The player could not turn away while the panel was open, so the wardrobe is still in view.
func _on_panel_closed() -> void:
	_player.controls_enabled = true
	_hud.set_prompt(PROMPTS["interact_wardrobe"])


func _build_environment() -> void:
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.02, 0.02, 0.03)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.35, 0.33, 0.4)
	var world_env := WorldEnvironment.new()
	world_env.environment = env
	add_child(world_env)


func _process_markers(room: Node) -> void:
	var markers: Array[Node3D] = []
	for node in room.find_children("*", "Node3D", true, false):
		var n := String(node.name)
		if n.begins_with("spawn_") or n.begins_with("light_") or n.begins_with("interact_") or n.begins_with("door_"):
			markers.append(node as Node3D)
	for marker in markers:
		var n := String(marker.name)
		var pos := marker.global_position
		if n == "spawn_player":
			_spawn = Vector3(pos.x, 0.05, pos.z)
		elif LIGHTS.has(n):
			var cfg: Array = LIGHTS[n]
			_add_light(n, pos, cfg[0], cfg[1], cfg[2])
		elif PROMPTS.has(n):
			_add_interactable(n, pos)
		elif DOORS.has(n):
			_add_door(n, marker)


func _add_light(id: String, pos: Vector3, color: Color, energy: float, light_range: float) -> void:
	var light := OmniLight3D.new()
	light.light_color = color
	light.light_energy = energy
	light.omni_range = light_range
	light.position = pos
	if id == "light_bath":
		light.light_cull_mask &= ~Ps1Material.CEILING_LAYER
	add_child(light)


func _add_interactable(id: String, pos: Vector3) -> void:
	var item := Interactable.new()
	item.name = id
	item.prompt = PROMPTS[id]
	item.blocks_movement = false
	item.needs_sight = id.begins_with("interact_bath_")
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(0.45, 0.9, 0.45)
	shape.shape = box
	item.add_child(shape)
	item.position = pos
	item.interacted.connect(_on_interacted.bind(id))
	add_child(item)


func _add_door(id: String, marker: Node3D) -> void:
	var door := DOOR_SCENE.instantiate() as Door
	door.name = id
	door.setup(DOORS[id])
	door.transform = marker.global_transform
	add_child(door)
	for part in marker.get_children():
		part.reparent(door)
	door.interacted.connect(_on_interacted.bind(id))


func _on_interacted(_by: Node, id: String) -> void:
	GameState.set_flag(id)
	print("Interacted: ", id)
	if id == "interact_wardrobe":
		if not _box.is_playing():
			_open_wardrobe()
	elif id == "interact_mirror":
		_look_in_mirror()
	elif id.begins_with("interact_bath_"):
		_bathroom.use(id, (get_node(id) as Node3D).global_position)


## Debug flags after "--" on the command line: --no-post, --no-ps1-mat, --yaw=<degrees>
func _arg(flag: String) -> bool:
	return flag in OS.get_cmdline_user_args()
