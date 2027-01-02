class_name DialogueBox
extends CanvasLayer
## Conversation at the bottom of the screen, read from data/dialogue/*.json.
## E, Enter, Space or a click: shows the whole line, then goes to the next one. The player can still look around.
## Usage: var parts := DialogueBox.load_parts(path); await box.play(parts["drive"])
##
## "zoom": "Kaine" is optional too, see TalkCamera.
## A line: {"who": "Kaine", "text": "...", "thought": true}. "thought" is optional and puts the text in brackets.
## "shake": true is optional too: the letters tremble with anger.
## A choice: {"choice": {"id", "title", "options": [{"id", "label", "text", "lines"}]}}, saved with GameState.record_choice().

const DIR := "res://data/dialogue/"
## Name colours, docs/ART-BIBLE.md. The name is always written out, the colour only helps.
const COLORS := {
	"Beatrice": Color("#E8A0B4"),
	"Kaine": Color("#8FB8DE"),
	"Alice": Color("#E05A4E"),
	"Kai": Color("#E6C35C"),
	"Mẹ": Color("#D9A7C7"),
	"Bố": Color("#C9A679"),
	"Đồng nghiệp": Color("#A9C48F"),
	"Bản tin": Color("#9FC7C9"),
}
const OTHER_COLOR := Color(0.72, 0.72, 0.72)
const THOUGHT_COLOR := Color(0.74, 0.74, 0.80)
const LETTERS_PER_SECOND := 45.0
const TEXT_AT := Vector2(40.0, 32.0)
const SHAKE := 2.0                   # pixels

signal started(lines: Array)
signal line_shown(line: Dictionary)
signal ended
signal _advanced

var _box: Control
var _name_label: Label
var _text_label: Label
var _panel: ChoicePanel
var _shown: float = 0.0
var _shaking: bool = false
var _depth: int = 0                 # play() calls itself for the lines after a choice


func _init() -> void:
	layer = 3


func _ready() -> void:
	_box = ColorRect.new()
	(_box as ColorRect).color = Color(0.0, 0.0, 0.0, 0.78)
	_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_box)
	_box.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	_box.offset_top = -92.0
	_box.offset_bottom = 0.0
	_name_label = Label.new()
	_name_label.position = Vector2(40.0, 6.0)
	_box.add_child(_name_label)
	_text_label = Label.new()
	_text_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_box.add_child(_text_label)
	_text_label.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_text_label.offset_left = 40.0
	_text_label.offset_right = -40.0
	_text_label.offset_top = 32.0
	_box.visible = false
	_panel = ChoicePanel.new()
	_panel.can_cancel = false
	add_child(_panel)


## Parts of a file, {} when something in it is wrong.
static func load_parts(path: String) -> Dictionary:
	var data: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	if not (data is Dictionary and data.get("parts") is Dictionary):
		push_error("DialogueBox: bad file %s" % path)
		return {}
	for part: String in data["parts"]:
		if not _valid_lines(data["parts"][part]):
			push_error("DialogueBox: bad part '%s' in %s" % [part, path])
			return {}
	return data["parts"]


static func _valid_lines(lines: Variant) -> bool:
	if not lines is Array:
		return false
	for line: Variant in lines:
		if not line is Dictionary:
			return false
		if line.has("choice"):
			var choice: Variant = line["choice"]
			if not (choice is Dictionary and choice.has_all(["id", "title", "options"]) and choice["options"] is Array and not choice["options"].is_empty()):
				return false
			for option: Variant in choice["options"]:
				if not (option is Dictionary and option.has_all(["id", "label"]) and _valid_lines(option.get("lines", []))):
					return false
		elif not (line.get("who") is String and line.get("text") is String):
			return false
	return true


func is_playing() -> bool:
	return _box.visible or _panel.is_open()


## words: replacements, {"outfit": "..."} fills in "{outfit}".
func play(lines: Array, words: Dictionary = {}) -> void:
	if _depth == 0:
		started.emit(lines)
	_depth += 1
	for line: Dictionary in lines:
		if line.has("choice"):
			await _ask(line["choice"], words)
			continue
		var who: String = line["who"]
		var thought: bool = line.get("thought", false)
		var text: String = (line["text"] as String).format(words)
		_name_label.text = who
		_name_label.add_theme_color_override("font_color", COLORS.get(who, OTHER_COLOR))
		_text_label.text = "(%s)" % text if thought else text
		_text_label.add_theme_color_override("font_color", THOUGHT_COLOR if thought else Color.WHITE)
		_text_label.visible_characters = 0
		_shown = 0.0
		_shaking = line.get("shake", false)
		_text_label.position = TEXT_AT
		_box.visible = true
		line_shown.emit(line)
		await _advanced
	_box.visible = false
	_depth -= 1
	if _depth == 0:
		ended.emit()


func _ask(choice: Dictionary, words: Dictionary) -> void:
	_box.visible = false
	_panel.open(choice["title"], choice["options"])
	var id: String = await _panel.chosen
	GameState.record_choice(choice["id"], id)
	for option: Dictionary in choice["options"]:
		if option["id"] == id:
			await play(option.get("lines", []), words)


func _process(delta: float) -> void:
	if _box.visible and _shaking:
		_text_label.position = TEXT_AT + Vector2(randf_range(-SHAKE, SHAKE), randf_range(-SHAKE, SHAKE)).round()
	if _box.visible and not _is_line_complete():
		_shown += delta * LETTERS_PER_SECOND
		_text_label.visible_characters = mini(int(_shown), _text_label.get_total_character_count())


func _is_line_complete() -> bool:
	return _text_label.visible_characters >= _text_label.get_total_character_count()


## _input runs before the player and the seated view, so E does not also press what they look at.
func _input(event: InputEvent) -> void:
	if not _box.visible or event.is_echo():
		return
	var click: bool = event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT
	if not (click or event.is_action_pressed("interact") or event.is_action_pressed("ui_accept")):
		return
	get_viewport().set_input_as_handled()
	if _is_line_complete():
		_advanced.emit()
	else:
		_text_label.visible_characters = _text_label.get_total_character_count()
