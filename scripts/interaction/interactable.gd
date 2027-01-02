class_name Interactable
extends StaticBody3D
## Look at it and press E. Lives on physics layer 2 ("interactable").
## If blocks_movement is true it is also on layer 1 ("world") so the player cannot walk through it.

signal interacted(by: Node)

@export var prompt: String = "[E] Interact"
@export var one_shot: bool = false
@export var blocks_movement: bool = true
## Not usable through a wall or a closed door. Off by default: many markers sit inside the furniture they stand for.
@export var needs_sight: bool = false

var _used: bool = false


func _ready() -> void:
	collision_layer = 2 | (1 if blocks_movement else 0)


func interact(by: Node) -> void:
	if one_shot and _used:
		return
	_used = true
	interacted.emit(by)


func get_prompt() -> String:
	if one_shot and _used:
		return ""
	return prompt
