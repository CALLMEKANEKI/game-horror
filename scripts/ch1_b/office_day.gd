extends "res://scripts/core/location_scene.gd"
## Chapter 1, day 1, at work: a colleague at the next seat, the data entry, messages from Kaine, then Kaine and five others go into
## the meeting room and it is evening. Flag "office_done" ends the day at the office.

const TASK_PATH := "res://data/minigames/ch1_day1.json"
const LINES_PATH := "res://data/dialogue/ch1_day1_office.json"
const DONE_FLAG := "office_done"
## Her seat is at the window, face to face with Kaine. Whoever comes along the wall meets the marker of the desk first.
const WORK_SPOTS: Array[String] = ["interact_computer", "interact_desk_beatrice"]
const COLLEAGUE := "Đồng nghiệp"
## The colleague speaks when Beatrice is this close to her computer, metres on the floor.
const TALK_DISTANCE := 1.5
const EVENING := "18:00"

## Chairs of l01_office (locs_ch1.py) in Godot coordinates, and which way the one on it looks: 1 = the window, -1 = Kaine's side.
const COLLEAGUE_SEAT := Vector3(5.3, 0.6, -1.15)
## The five who go to the meeting, then the two who stay.
const SEATS: Array[Array] = [
	["npc_m1", Vector3(8.2, 0.6, -7.65), 1.0], ["npc_f2", Vector3(12.7, 0.6, -7.65), 1.0], ["npc_m2", Vector3(14.3, 0.6, -7.65), 1.0],
	["npc_f3", Vector3(8.2, 0.6, -5.35), -1.0], ["npc_m3", Vector3(12.7, 0.6, -5.35), -1.0],
	["npc_m4", Vector3(12.7, 0.6, -1.15), -1.0], ["npc_f2", Vector3(5.3, 0.6, -7.65), 1.0],
]
const GOING := 5
## The chair at her computer. Coming within TALK_DISTANCE she sits down, and she stays there until the evening.
const OWN_SEAT := Vector3(3.7, 0.0, -1.24)
const SEATED_EYES := 1.22
const SIT_SECONDS := 1.0

## Ways to the meeting room: the aisles along the desks, the gaps between them, the door. Everybody starts beside the own chair.
const DOOR_OUTSIDE := Vector3(8.4, 0.0, -8.5)
const DOOR_INSIDE := Vector3(8.4, 0.0, -9.75)
const DOOR_LOOK := Vector3(8.4, 1.25, -9.0)
const DOOR_FOV := 27.0
const BACK_AISLE := -8.5
const MIDDLE_AISLE := -4.4
const STEP_ASIDE := 0.42             # from the chair towards the middle of the bench
const GAPS: Array[float] = [6.75, 11.25]
const WALK_SPEED := 1.35
const LAST_PLACE := 14.6             # x of the first one in the meeting room, the next ones stop WALK_GAP before
const WALK_GAP := 0.9

var _task: OfficeTask
var _box: DialogueBox
var _talk: TalkCamera
var _messages: MessageScreen
var _cover: ColorRect
var _clock: Label
var _lines: Dictionary = {}
var _kaine: Actor
var _seated: Array[Actor] = []
var _talked: bool = false
var _met: bool = false                 # the others are in the meeting, she does the rest of the work


func _ready() -> void:
	super()
	_player.prompt_changed.disconnect(_hud.set_prompt)
	_kaine = _seat("kaine_home", (get_node("interact_desk_kaine") as Node3D).position + Vector3(0.0, -0.30, 0.04), 1.0)
	_kaine.turn_head(0.0, 10.0)
	for entry: Array in SEATS:
		_seated.append(_seat(entry[0], entry[1], entry[2]))
	var colleague := _seat("npc_f1", COLLEAGUE_SEAT, -1.0)
	_box = DialogueBox.new()
	add_child(_box)
	_talk = TalkCamera.new(_box, _player)
	add_child(_talk)
	_talk.people = {COLLEAGUE: colleague, "Kaine": _kaine}
	_messages = MessageScreen.new()
	add_child(_messages)
	_build_cover()
	_task = OfficeTask.new()
	add_child(_task)
	_lines = DialogueBox.load_parts(LINES_PATH)
	if not _lines.has_all(["start", "conversation", "message", "meeting", "end"]) or not _task.load_file(TASK_PATH):
		GameState.set_flag.call_deferred(DONE_FLAG)     # broken data must not lock the story
		return
	(get_node(WORK_SPOTS[1]) as Interactable).prompt = (get_node(WORK_SPOTS[0]) as Interactable).prompt
	_task.closed.connect(func() -> void: _player.controls_enabled = true)
	_task.finished.connect(_on_task_finished)
	# the screen of her own computer lights up the desk, so that it can be found
	var glow := OmniLight3D.new()
	glow.light_color = Color(0.45, 1.0, 0.65)
	glow.light_energy = 1.2
	glow.omni_range = 2.2
	glow.position = (get_node("interact_computer") as Node3D).position + Vector3.UP * 0.5
	add_child(glow)
	Sfx.loop(self, "office_loop", -12.0)
	_box.play(_lines["start"])


func _process(_delta: float) -> void:
	_hud.set_prompt("" if _is_busy() else _player.current_prompt())
	if not _talked and not _lines.is_empty() and not _is_busy():
		var way := (get_node(WORK_SPOTS[0]) as Node3D).position - _player.position
		if Vector2(way.x, way.z).length() < TALK_DISTANCE:
			_talked = true
			_sit_and_talk()


func _sit_and_talk() -> void:
	var screen := (get_node(WORK_SPOTS[0]) as Node3D).position
	_player.controls_enabled = false
	_player.look_at_point(screen, SIT_SECONDS)
	Sfx.play(self, "chair", -8.0)
	await _player.sit_down(OWN_SEAT, SEATED_EYES, SIT_SECONDS)
	_player.look_at_point(screen, 0.3)
	await _wait(0.4)
	_player.controls_enabled = true         # the conversation locks the view and gives it back
	await _box.play(_lines["conversation"])
	_player.look_at_point(screen, 0.7)


func _is_busy() -> bool:
	return _box.is_playing() or _task.is_open() or _messages.is_open() or not _player.controls_enabled


func _on_interacted(by: Node, id: String) -> void:
	super(by, id)
	if id in WORK_SPOTS and not _task.is_done() and not _box.is_playing():
		_player.controls_enabled = false
		_task.open()


## On a chair, hands on the keyboard.
func _seat(model: String, at: Vector3, facing: float) -> Actor:
	var who := Actor.create(model)
	add_child(who)
	who.rotation.y = 0.0 if facing > 0.0 else PI
	who.sit(at, [Vector3(0.12, -0.52, 0.36), Vector3(-0.12, -0.52, 0.36)], [Vector3(0.14, 0.22, 0.50), Vector3(-0.14, 0.22, 0.50)], 2.0)
	return who


func _build_cover() -> void:
	var layer := CanvasLayer.new()
	layer.layer = 2                         # over the scene, under the dialogue
	add_child(layer)
	_cover = ColorRect.new()
	_cover.color = Color.BLACK
	_cover.modulate.a = 0.0
	_cover.mouse_filter = Control.MOUSE_FILTER_IGNORE
	layer.add_child(_cover)
	_cover.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_clock = Label.new()
	_clock.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_clock.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_cover.add_child(_clock)
	_clock.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)


func _on_task_finished() -> void:
	_player.controls_enabled = false
	if _met:
		_end_day()
		return
	_met = true
	await _wait(0.8)
	await _messages.play(_lines["message"], "Beatrice")
	await _go_to_meeting()
	if _task.load_file(TASK_PATH, "lines_after_meeting"):
		_player.controls_enabled = true     # E on the computer again
	else:
		_end_day()                          # broken data must not lock the story


func _end_day() -> void:
	var fade := create_tween()
	fade.tween_property(_cover, "modulate:a", 1.0, 1.0)
	await fade.finished
	_kaine.visible = false                  # it is evening, he waits in the car
	for who: Actor in _seated.slice(0, GOING):
		who.visible = false
	_clock.text = EVENING
	await _wait(2.0)
	await _box.play(_lines["end"])
	GameState.set_flag(DONE_FLAG)


## She looks at the door the whole time. Kaine goes in alone, only then the other five get up.
func _go_to_meeting() -> void:
	var door := get_node("door_meeting") as Door
	_player.look_at_point(DOOR_LOOK, 1.0, DOOR_FOV)
	await _wait(0.7)
	_leave_desk(_kaine, 0)
	await _wait(1.4)
	if not door.is_open:
		door.interact(_player)
	while _kaine.position.z > DOOR_INSIDE.z + 0.1:
		await get_tree().process_frame
	for i in GOING:
		_leave_desk(_seated[i], i + 1)
	await _box.play(_lines["meeting"])
	while _seated.slice(0, GOING).any(func(who: Actor) -> bool: return who.position.z > DOOR_INSIDE.z + 0.1):
		await get_tree().process_frame
	await _wait(0.5)
	if door.is_open:
		door.interact(_player)
	_player.look_at_point((get_node(WORK_SPOTS[0]) as Node3D).position, 0.9)      # back to her own screen
	await _wait(1.4)


func _leave_desk(who: Actor, place: int) -> void:
	await _wait(0.3 * place)
	var bench: float = 4.5 if who.position.x < 7.0 else (9.0 if who.position.x < 11.0 else 13.5)
	var beside := Vector3(move_toward(who.position.x, bench, STEP_ASIDE), 0.0, who.position.z)
	await who.stand_up(beside, 1.2)
	var way: Array[Vector3] = []
	if beside.z > -6.5:                     # the far side of the bench: round it through the nearest gap
		var gap: float = GAPS[0] if beside.x < 9.0 else GAPS[1]
		way.append_array([Vector3(beside.x, 0.0, MIDDLE_AISLE), Vector3(gap, 0.0, MIDDLE_AISLE), Vector3(gap, 0.0, BACK_AISLE)])
	else:
		way.append(Vector3(beside.x, 0.0, BACK_AISLE))
	way.append_array([DOOR_OUTSIDE, DOOR_INSIDE, Vector3(LAST_PLACE - place * WALK_GAP, 0.0, DOOR_INSIDE.z)])
	await who.walk_along(way, WALK_SPEED)


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds, false).timeout
