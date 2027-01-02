extends Node
## Order of the scenes in Chapter 1 (autoload name: StoryFlow). Every step is saved when it begins.
## Listens to GameState.flag_changed: the flag in "done" ends the step, the screen fades and the next scene opens.
## Scenes opened one by one from the menu are not affected (is_active() is false).

const MENU := "res://scenes/location_menu.tscn"
const FADE_TIME := 0.5
const END_TEXT := "Hết Chương 1"
const END_SECONDS := 2.5
const CARD_SECONDS := 3.0

## "wait": seconds before the fade, so that the door is seen opening.
## "card" instead of "scene": words on the black screen, then the next step.
const STEPS: Array[Dictionary] = [
	{"id": "l02_morning", "day": 1, "scene": "res://scenes/ch1_b/beatrice_room.tscn", "done": "door_front", "wait": Door.SWING_TIME},
	{"id": "l01_office", "day": 1, "scene": "res://scenes/ch1_b/office_day.tscn", "done": "office_done"},
	{"id": "l04_drive", "day": 1, "scene": "res://scenes/ch1_b/evening_drive.tscn", "done": "drive_done"},
	{"id": "l05_dinner", "day": 1, "scene": "res://scenes/ch1_b/family_dinner.tscn", "done": "dinner_done"},
	{"id": "l04_home", "day": 1, "scene": "res://scenes/ch1_b/drive_home.tscn", "done": "home_done"},
	{"id": "flashback_1", "day": 1, "scene": "res://scenes/ch1_b/flashback_1.tscn", "done": "flashback_1_done"},
	{"id": "day2_morning", "day": 2, "scene": "res://scenes/ch1_b/beatrice_room.tscn", "done": "door_front", "wait": Door.SWING_TIME},
	{"id": "day2_work", "day": 2, "card": "Ngày 2\n[CHỜ K THIẾT KẾ]"},
	{"id": "flashback_2", "day": 2, "scene": "res://scenes/ch1_b/flashback_2.tscn", "done": "flashback_2_done"},
	{"id": "nightmare", "day": 2, "scene": "res://scenes/ch1_b/nightmare.tscn", "done": "nightmare_done"},
	{"id": "day3_morning", "day": 3, "scene": "res://scenes/ch1_b/beatrice_room.tscn", "done": "door_front", "wait": Door.SWING_TIME},
	{"id": "day3_work", "day": 3, "card": "Ngày 3\n[CHỜ K THIẾT KẾ]"},
	{"id": "l03_drinks", "day": 3, "scene": "res://scenes/ch1_b/kai_drinks.tscn", "done": "drinks_done"},
]

var _index: int = -1
var _busy: bool = false
## Changes on every start() and stop(), so a transition that is still waiting knows it is out of date.
var _run: int = 0
var _tween: Tween
var _black: ColorRect
var _label: Label


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	var layer := CanvasLayer.new()
	layer.layer = 10
	add_child(layer)
	_black = ColorRect.new()
	_black.color = Color.BLACK
	_black.modulate.a = 0.0
	_black.mouse_filter = Control.MOUSE_FILTER_IGNORE
	layer.add_child(_black)
	_black.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_label = Label.new()
	_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_black.add_child(_label)
	_label.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	GameState.flag_changed.connect(_on_flag_changed)


func is_active() -> bool:
	return _index >= 0


## Id of the current step, "" when the player is not in the story.
func step_id() -> String:
	return STEPS[_index]["id"] if is_active() else ""


## New game: forgets every flag and choice, then opens the first scene, or the step the menu asks for.
func start(index: int = 0) -> void:
	stop()
	GameState.reset()
	_go_to(index, 0.0)


## Day -> index of its first step.
func days() -> Dictionary[int, int]:
	var found: Dictionary[int, int] = {}
	for i in STEPS.size():
		if not found.has(STEPS[i]["day"]):
			found[STEPS[i]["day"]] = i
	return found


## Index of the step in the save file, -1 when there is nothing to go on with.
func saved_step() -> int:
	var id: String = GameState.read_save().get("step", "")
	return STEPS.find_custom(func(step: Dictionary) -> bool: return step["id"] == id)


## Goes on at the beginning of the step where the player left.
func resume() -> void:
	var index := saved_step()
	stop()
	if index >= 0 and GameState.load_game():
		_go_to(index, 0.0)


## Leaves the story. The menu calls this, so F1 does it too.
func stop() -> void:
	_run += 1
	_index = -1
	_busy = false
	if _tween != null:
		_tween.kill()
	_black.modulate.a = 0.0
	_label.text = ""
	get_tree().paused = false


func _on_flag_changed(flag: String, value: Variant) -> void:
	if is_active() and not _busy and value and flag == STEPS[_index].get("done", ""):
		_go_to(_index + 1, float(STEPS[_index].get("wait", 0.0)))


## The tree is paused while the screen is black or fading out: nobody walks or presses E in a scene that is leaving.
func _go_to(index: int, wait: float) -> void:
	var run := _run
	_busy = true
	if wait > 0.0:
		await get_tree().create_timer(wait).timeout
		if run != _run:
			return
	get_tree().paused = true
	await _fade(1.0)
	if run != _run:
		return
	if index >= STEPS.size():
		_label.text = END_TEXT
		await get_tree().create_timer(END_SECONDS).timeout
		if run == _run:
			get_tree().change_scene_to_file(MENU)
		return
	_index = index
	GameState.current_day = STEPS[index]["day"]
	GameState.current_step = STEPS[index]["id"]
	GameState.save_game()
	if STEPS[index].has("card"):
		_label.text = STEPS[index]["card"]
		await get_tree().create_timer(CARD_SECONDS).timeout
		if run == _run:
			_label.text = ""
			_go_to(index + 1, 0.0)
		return
	var error := get_tree().change_scene_to_file(STEPS[index]["scene"])
	if error != OK:
		push_error("StoryFlow: cannot open %s" % STEPS[index]["scene"])
		get_tree().change_scene_to_file(MENU)
		return
	await get_tree().scene_changed
	if run != _run:
		return
	get_tree().paused = false
	_busy = false
	await _fade(0.0)


## A killed tween never emits "finished", so wait for the time instead.
func _fade(alpha: float) -> void:
	if _tween != null:
		_tween.kill()
	_tween = create_tween()
	_tween.tween_property(_black, "modulate:a", alpha, FADE_TIME)
	await get_tree().create_timer(FADE_TIME).timeout
