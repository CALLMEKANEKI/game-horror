extends Node
## Global story state (autoload name: GameState).
## Flags and choices drive branching and the two endings.

signal flag_changed(flag: String, value: Variant)

## One slot. Tests point it somewhere else, so that they never touch the save of the player.
var save_path: String = "user://save.json"

var current_chapter: int = 1
var current_day: int = 1
## Id of the step of StoryFlow that is being played, "" outside the story.
var current_step: String = ""
var flags: Dictionary = {}
var choices: Dictionary = {}


func set_flag(flag: String, value: Variant = true) -> void:
	flags[flag] = value
	flag_changed.emit(flag, value)


func get_flag(flag: String, default_value: Variant = false) -> Variant:
	return flags.get(flag, default_value)


func record_choice(choice_id: String, value: Variant) -> void:
	choices[choice_id] = value


## New game.
func reset() -> void:
	current_chapter = 1
	current_day = 1
	current_step = ""
	flags = {}
	choices = {}


func save_game() -> bool:
	var f := FileAccess.open(save_path, FileAccess.WRITE)
	if f == null:
		push_error("GameState: cannot open save file for writing")
		return false
	f.store_string(JSON.stringify({
		"chapter": current_chapter,
		"day": current_day,
		"step": current_step,
		"flags": flags,
		"choices": choices,
	}))
	return true


## What is in the save file, {} when there is none or it is damaged. Changes nothing.
func read_save() -> Dictionary:
	if not FileAccess.file_exists(save_path):
		return {}
	var json := JSON.new()              # parse_string() would print an error for a damaged file
	if json.parse(FileAccess.get_file_as_string(save_path)) != OK or not json.data is Dictionary:
		return {}
	var data: Dictionary = json.data
	var ok: bool = data.get("step") is String and data.get("day", 1) is float and data.get("chapter", 1) is float
	return data if ok and data.get("flags") is Dictionary and data.get("choices") is Dictionary else {}


func load_game() -> bool:
	var data := read_save()
	if data.is_empty():
		return false
	current_chapter = int(data.get("chapter", 1))
	current_day = int(data.get("day", 1))
	current_step = data["step"]
	flags = data.get("flags", {})
	choices = data.get("choices", {})
	return true