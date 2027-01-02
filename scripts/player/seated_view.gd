class_name SeatedView
extends Node3D
## Seated first-person camera (car, chair): look around within limits, no walking.
## Same prompt signal as Player so Ps1Hud can be reused.

signal prompt_changed(text: String)

const NORMAL_FOV := 75.0

@export var yaw_limit_deg: float = 130.0
@export var pitch_limit_deg: float = 65.0
@export var mouse_sensitivity: float = 0.0025
@export var interact_distance: float = 1.6
## Who looks over the shoulder leans that way and forward, past the headrest: metres aside (x) and ahead (y).
@export var lean: Vector2 = Vector2.ZERO

var controls_enabled: bool = true

var _camera: Camera3D
var _ray: RayCast3D
var _yaw: float = 0.0
var _pitch: float = 0.0
var _base_yaw: float = 0.0
var _current: Node = null
var _last_prompt: String = ""
var _turning: Tween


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


## Turns the head by itself (cutscenes). Same angles as set_look().
func turn_to(yaw_deg: float, pitch_deg: float, seconds: float, fov: float = NORMAL_FOV) -> void:
	var from := Vector3(_yaw, _pitch, _camera.fov)
	var to := Vector3(deg_to_rad(yaw_deg), deg_to_rad(pitch_deg), fov)
	var step := func(t: float) -> void:
		_yaw = lerpf(from.x, to.x, t)
		_pitch = lerpf(from.y, to.y, t)
		_camera.fov = lerpf(from.z, to.z, t)
		_apply()
	if _turning != null:
		_turning.kill()
	if seconds <= 0.0:
		step.call(1.0)
		return
	_turning = create_tween()
	_turning.tween_method(step, 0.0, 1.0, seconds).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	await get_tree().create_timer(seconds, false).timeout      # a killed tween never emits "finished"


## Turns to a point (conversations). Never the long way round: the head cannot turn through the back.
func look_at_point(point: Vector3, seconds: float, fov: float = NORMAL_FOV) -> void:
	var way := point - eye_position()
	var yaw := rad_to_deg(wrapf(atan2(-way.x, -way.z) - _base_yaw, -PI, PI))
	turn_to(yaw, rad_to_deg(atan2(way.y, Vector2(way.x, way.z).length())), seconds, fov)


## Where the eyes are, before any leaning.
func eye_position() -> Vector3:
	return global_position


## A point straight ahead. look_at_point() with it brings this view back.
func look_point() -> Vector3:
	return global_position - _camera.global_basis.z * 5.0


func current_prompt() -> String:
	return _last_prompt


func yaw_deg() -> float:
	return rad_to_deg(_yaw)


func _apply() -> void:
	rotation.y = _base_yaw + _yaw
	_camera.rotation.x = _pitch
	var turned := smoothstep(deg_to_rad(70.0), deg_to_rad(125.0), absf(_yaw))
	_camera.position = Vector3(-signf(_yaw) * lean.x * turned, 0.0, -lean.y * turned).rotated(Vector3.UP, -_yaw)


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
