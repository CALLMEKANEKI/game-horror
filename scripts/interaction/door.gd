class_name Door
extends Interactable
## Door leaf that turns around its hinge (the node origin). Settings come from "doors" in the location JSON.
## Closing: the leaf is solid and stops before it touches the player, waits, and goes on closing once the way is free.
## Opening with E: the leaf lets the player through, and turns solid once nobody is inside it.

const SWING_TIME := 0.5
const LOCKED_TEXT := "Đã khóa"
const LOCKED_SECONDS := 1.5
const CLOSE_PROMPT := "[E] Đóng cửa"
const THICKNESS := 0.08
## Free space wanted around the leaf before it turns solid.
const CLEARANCE := 0.04
## A closing leaf stops this far from the player.
const STOP_GAP := 0.10
const WORLD_LAYER := 1

var locked: bool = false
var is_open: bool = false

var _open_angle: float = PI / 2.0
var _to_scene: String = ""
var _angle: float = 0.0
var _closed_yaw: float = 0.0
var _locked_left: float = 0.0
var _shape: CollisionShape3D


## Call before the door enters the tree.
func setup(cfg: Dictionary) -> void:
	locked = bool(cfg.get("locked", false))
	prompt = str(cfg.get("prompt", "[E] Mở cửa"))
	_open_angle = deg_to_rad(clampf(float(cfg.get("angle", 90.0)), -170.0, 170.0))
	_to_scene = str(cfg.get("to_scene", ""))
	if _to_scene != "" and not (_to_scene.begins_with("res://") and ResourceLoader.exists(_to_scene)):
		push_error("Door: to_scene not found: %s" % _to_scene)
		_to_scene = ""
	var size := Vector3(float(cfg.get("width", 0.9)), float(cfg.get("height", 2.1)), THICKNESS)
	var box := BoxShape3D.new()
	box.size = size
	_shape = $Shape as CollisionShape3D
	_shape.shape = box
	_shape.position = Vector3(-signf(float(cfg.get("hinge", -1.0))) * size.x / 2.0, size.y / 2.0, 0.0)


func _ready() -> void:
	super()
	_closed_yaw = rotation.y
	set_physics_process(false)


func interact(by: Node) -> void:
	set_physics_process(true)
	if locked:
		if _locked_left <= 0.0:
			Sfx.play_at(self, "door_locked")
		_locked_left = LOCKED_SECONDS
		return
	is_open = not is_open
	Sfx.play_at(self, "door_open" if is_open else "door_close")
	if is_open:
		_set_solid(false)
		interacted.emit(by)


func get_prompt() -> String:
	if _locked_left > 0.0:
		return LOCKED_TEXT
	return CLOSE_PROMPT if is_open else prompt


func is_moving() -> bool:
	return not is_equal_approx(_angle, _target())


func is_solid() -> bool:
	return collision_layer & WORLD_LAYER != 0


func _physics_process(delta: float) -> void:
	_locked_left = maxf(_locked_left - delta, 0.0)
	if is_moving():
		var next := move_toward(_angle, _target(), absf(_open_angle) / SWING_TIME * delta)
		if not is_open:
			if _is_character_in_way(next) or (not is_solid() and _is_character_inside()):
				return
			_set_solid(true)
		_angle = next
		rotation.y = _closed_yaw + _angle
		if not is_moving() and is_open and _to_scene != "":
			get_tree().change_scene_to_file(_to_scene)
	elif not is_solid():
		if not _is_character_inside():
			_set_solid(true)
	elif _locked_left <= 0.0:
		set_physics_process(false)


func _target() -> float:
	return _open_angle if is_open else 0.0


## The interaction ray (layer 2) keeps working while the leaf is passable.
func _set_solid(solid: bool) -> void:
	if solid:
		collision_layer |= WORLD_LAYER
	else:
		collision_layer &= ~WORLD_LAYER


func _is_character_inside() -> bool:
	return _hits_character(_shape.global_transform, Vector3.ONE * CLEARANCE * 2.0)


## Looks at the leaf turned to `angle`, plus STOP_GAP on the side it is moving to and CLEARANCE at the tip.
func _is_character_in_way(angle: float) -> bool:
	var turned := global_transform
	turned.basis = turned.basis * Basis(Vector3.UP, angle - _angle)
	# A leaf along +X turning counter-clockwise (positive) moves toward -Z.
	var ahead := -signf(angle - _angle) * signf(_shape.position.x) * STOP_GAP / 2.0
	var tip := signf(_shape.position.x) * CLEARANCE / 2.0
	var pose := turned * Transform3D(Basis.IDENTITY, _shape.position + Vector3(tip, 0.0, ahead))
	return _hits_character(pose, Vector3(CLEARANCE, 0.0, STOP_GAP))


func _hits_character(pose: Transform3D, grow: Vector3) -> bool:
	var probe := BoxShape3D.new()
	probe.size = (_shape.shape as BoxShape3D).size + grow
	var query := PhysicsShapeQueryParameters3D.new()
	query.shape = probe
	query.transform = pose
	query.exclude = [get_rid()]
	query.collision_mask = WORLD_LAYER
	for hit in get_world_3d().direct_space_state.intersect_shape(query):
		if hit["collider"] is CharacterBody3D:
			return true
	return false
