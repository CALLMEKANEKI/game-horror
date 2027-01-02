extends "res://scripts/core/location_scene.gd"
## What both flashbacks of Chapter 1 share (L05, before Beatrice went abroad): the caption, the black screen, the conversation box.

const CAPTION_SECONDS := 2.2

## Markers interact_<id> that stay in this scene.
var keep_prompts: Array[String] = []

var _box: DialogueBox
var _lines: Dictionary = {}
var _black: ColorRect
var _caption: Label


func _load_config() -> Dictionary:
	var cfg := super()
	for id: String in (cfg.get("prompts", {}) as Dictionary).keys():
		if not keep_prompts.has(id.trim_prefix("interact_")):
			cfg["prompts"].erase(id)
	return cfg


## Call at the end of _ready(). The screen is black until open_eyes().
func _begin(path: String) -> void:
	_lines = DialogueBox.load_parts(path)
	_box = DialogueBox.new()
	add_child(_box)
	var layer := CanvasLayer.new()
	layer.layer = 5
	add_child(layer)
	_black = ColorRect.new()
	_black.color = Color.BLACK
	_black.mouse_filter = Control.MOUSE_FILTER_IGNORE
	layer.add_child(_black)
	_black.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_caption = Label.new()
	_caption.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_caption.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_black.add_child(_caption)
	_caption.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)


func _open_eyes(caption: String) -> void:
	_caption.text = caption
	await _wait(CAPTION_SECONDS)
	_caption.text = ""
	await _fade(0.0, 0.8)


## Broken data must not lock the story: a missing part is skipped.
func _say(part: String) -> void:
	if _lines.has(part):
		await _box.play(_lines[part])


func _fade(alpha: float, seconds: float) -> void:
	var tween := create_tween()
	tween.tween_property(_black, "modulate:a", alpha, seconds)
	await tween.finished


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds, false).timeout


## Floor point from Blender metres, as in locs_ch1.py.
static func _at(x: float, y: float) -> Vector3:
	return Vector3(x, 0.0, -y)


func _cast(model: String) -> Actor:
	var who := Actor.create(model)
	add_child(who)
	var apron := who.find_child("Apron", true, false) as Node3D
	if apron != null:
		apron.visible = false
	return who
