class_name SeatedView
extends Node3D
## Seated first-person camera (car, chair): look around within limits, no walking.
## Same prompt signal as Player so Ps1Hud can be reused.

signal prompt_changed(text: String)

@export var yaw_limit_deg: float = 130.0
@export var pitch_limit_deg: float = 65.0
@export var mouse_sensitivity: float = 0.0025
@export var interact_distance: float = 1.6

var controls_enabled: bool = true

var _camera: Camera3D
var _ray: RayCast3D
var _yaw: float = 0.0
var _pitch: float = 0.0
var _base_yaw: float = 0.0
var _current: Node = null
var _last_prompt: String = ""


func _ready() -> void:
	_camera = Camera3D.new()
	_camera.current = true
	add_child(_camera)
	_ray = RayCast3D.new()
	_ray.target_position = Vector3(0.0, 0.0, -interact_distance)
	_ray.collision_mask = 2
	_ray.collide_with_areas = false
	_camera.add_child(_ray)
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


## Facing direction at the start, in degrees. 0 looks toward -Z (car forward).
func set_look(base_yaw_deg: float, yaw_deg: float = 0.0, pitch_deg: float = 0.0) -> void:
	_base_yaw = deg_to_rad(base_yaw_deg)
	_yaw = deg_to_rad(yaw_deg)
	_pitch = deg_to_rad(pitch_deg)
	_apply()


func _apply() -> void:
	rotation.y = _base_yaw + _yaw
	_camera.rotation.x = _pitch


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		if Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
			Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
		else:
			Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
		return
	if not controls_enabled:
		return
	if event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		_yaw = clampf(_yaw - event.relative.x * mouse_sensitivity, -deg_to_rad(yaw_limit_deg), deg_to_rad(yaw_limit_deg))
		_pitch = clampf(_pitch - event.relative.y * mouse_sensitivity, -deg_to_rad(pitch_limit_deg), deg_to_rad(pitch_limit_deg))
		_apply()
	elif event.is_action_pressed("interact") and _current != null:
		_current.interact(self)


func _physics_process(_delta: float) -> void:
	var hit: Object = _ray.get_collider()
	if hit != null and hit.has_method("interact"):
		_current = hit as Node
	else:
		_current = null
	var text := ""
	if _current != null and _current.has_method("get_prompt"):
		text = _current.get_prompt()
	if text != _last_prompt:
		_last_prompt = text
		prompt_changed.emit(text)
