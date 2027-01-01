extends "res://scripts/core/location_scene.gd"
## Sample room for props_v2: row and item signs, and only the lamps near the camera burn
## (the Compatibility renderer draws at most 32 lights).

const MAX_LAMPS := 16

var _lamps: Array[OmniLight3D] = []


func _ready() -> void:
	super()
	for child in get_children():
		if child is OmniLight3D:
			_lamps.append(child as OmniLight3D)
	for entry: Dictionary in _cfg.get("labels", []):
		var label := Label3D.new()
		label.text = entry["text"]
		label.font_size = 64
		label.pixel_size = float(entry["size"]) / 64.0
		label.modulate = Color(0.1, 0.1, 0.12)
		label.outline_size = 0
		label.position = Vector3(entry["pos"][0], entry["pos"][1], entry["pos"][2])
		add_child(label)


func _process(_delta: float) -> void:
	var camera := get_viewport().get_camera_3d()
	if camera == null:
		return
	var eye := camera.global_position
	_lamps.sort_custom(func(a: OmniLight3D, b: OmniLight3D) -> bool:
		return a.position.distance_squared_to(eye) < b.position.distance_squared_to(eye))
	for i in _lamps.size():
		_lamps[i].visible = i < MAX_LAMPS
