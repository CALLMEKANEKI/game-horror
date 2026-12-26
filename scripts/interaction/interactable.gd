class_name Interactable
extends StaticBody3D
## Look at it and press E. Lives on physics layer 2 ("interactable") and layer 1 ("world").

signal interacted(by: Node)

@export var prompt: String = "[E] Interact"
@export var one_shot: bool = false

var _used: bool = false


func _ready() -> void:
	collision_layer = 1 | 2


func interact(by: Node) -> void:
	if one_shot and _used:
		return
	_used = true
	interacted.emit(by)


func get_prompt() -> String:
	if one_shot and _used:
		return ""
	return prompt