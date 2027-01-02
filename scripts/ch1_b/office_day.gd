extends "res://scripts/core/location_scene.gd"
## Chapter 1, day 1, at work: L01 with the data entry on Beatrice's computer. Flag "office_done" ends the day at the office.

const TASK_PATH := "res://data/minigames/ch1_day1.json"
const LINES_PATH := "res://data/dialogue/ch1_day1_office.json"
const DONE_FLAG := "office_done"
## Whoever comes from the door meets the marker of the desk first.
const WORK_SPOTS: Array[String] = ["interact_computer", "interact_desk_beatrice"]

var _task: OfficeTask
var _box: DialogueBox
var _lines: Dictionary = {}


func _ready() -> void:
	super()
	_player.prompt_changed.disconnect(_hud.set_prompt)
	_box = DialogueBox.new()
	add_child(_box)
	_task = OfficeTask.new()
	add_child(_task)
	_lines = DialogueBox.load_parts(LINES_PATH)
	if _lines.is_empty() or not _task.load_file(TASK_PATH):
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
	_box.play(_lines["start"])


func _process(_delta: float) -> void:
	_hud.set_prompt("" if _box.is_playing() or _task.is_open() else _player.current_prompt())


func _on_interacted(by: Node, id: String) -> void:
	super(by, id)
	if id in WORK_SPOTS and not _task.is_done() and not _box.is_playing():
		_player.controls_enabled = false
		_task.open()


func _on_task_finished() -> void:
	await _box.play(_lines["end"])
	GameState.set_flag(DONE_FLAG)
