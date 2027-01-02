extends Node
## Global story state (autoload name: GameState).
## Flags and choices drive branching and the two endings.

signal flag_changed(flag: String, value: Variant)

const SAVE_PATH := "user://save.json"

var current_chapter: int = 1
var current_day: int = 1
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
	flags = {}
	choices = {}


func save_game() -> bool:
	var f := FileAccess.open(SAVE_PATH, FileAccess.WRITE)
	if f == null:
		push_error("GameState: cannot open save file for writing")
		return false
	f.store_string(JSON.stringify({
		"chapter": current_chapter,
		"day": current_day,
		"flags": flags,
		"choices": choices,
	}))
	return true


func load_game() -> bool:
	if not FileAccess.file_exists(SAVE_PATH):
		return false
	var f := FileAccess.open(SAVE_PATH, FileAccess.READ)
	if f == null:
		return false
	var data: Variant = JSON.parse_string(f.get_as_text())
	if typeof(data) != TYPE_DICTIONARY:
		return false
	current_chapter = int(data.get("chapter", 1))
	current_day = int(data.get("day", 1))
	flags = data.get("flags", {})
	choices = data.get("choices", {})
	return true