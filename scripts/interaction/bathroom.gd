class_name Bathroom
extends Node
## Tap, mirror and toilet, the same in both apartments (markers interact_bath_*).

const LINES_PATH := "res://data/dialogue/bathroom.json"
const SFX := "res://assets/audio/sfx/%s.wav"
const WATER_FALL := 0.21            # from the spout (marker interact_bath_sink) down into the basin

var _player: Player
var _hud: Ps1Hud
var _thought: Array = []
var _box: DialogueBox
var _water: MeshInstance3D
var _sounds: Dictionary[String, AudioStreamPlayer3D] = {}


## part: what is thought in front of this mirror, a part of bathroom.json.
func _init(player: Player, hud: Ps1Hud, part: String) -> void:
	_player = player
	_hud = hud
	_thought = DialogueBox.load_parts(LINES_PATH).get(part, [])
	_box = DialogueBox.new()
	add_child(_box)


func use(id: String, at: Vector3) -> void:
	match id:
		"interact_bath_sink":
			_wash(at)
		"interact_bath_toilet":
			_sound("toilet_flush", at)
		"interact_bath_mirror":
			_look()


func _wash(at: Vector3) -> void:
	var sound := _sound("water_tap", at)
	if sound == null:
		return
	if _water == null:
		var mesh := BoxMesh.new()
		mesh.size = Vector3(0.016, WATER_FALL, 0.016)
		var mat := StandardMaterial3D.new()
		mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		mat.albedo_color = Color(0.62, 0.74, 0.82)
		mesh.material = mat
		_water = MeshInstance3D.new()
		_water.mesh = mesh
		add_child(_water)
		_water.global_position = at + Vector3.DOWN * WATER_FALL / 2.0
	_water.visible = true
	await sound.finished
	_water.visible = false


func _look() -> void:
	_player.controls_enabled = false
	_hud.set_prompt("")
	await _box.play(_thought)
	_player.controls_enabled = true
	_hud.set_prompt(_player.current_prompt())


## null while the same sound is still playing: pressing E again does nothing.
func _sound(id: String, at: Vector3) -> AudioStreamPlayer3D:
	if not _sounds.has(id):
		_sounds[id] = AudioStreamPlayer3D.new()
		_sounds[id].stream = load(SFX % id)
		add_child(_sounds[id])
		_sounds[id].global_position = at
	if _sounds[id].playing:
		return null
	_sounds[id].play()
	return _sounds[id]
