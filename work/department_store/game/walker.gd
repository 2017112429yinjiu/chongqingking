extends CharacterBody3D

signal look_capture_changed(captured: bool)

const WALK_SPEED := 4.1
const FAST_SPEED := 6.2

@onready var eye: Camera3D = $Eye
@onready var eye_rest := eye.position
var previous_step := Vector3.ZERO
var current_step := Vector3.ZERO


func _ready() -> void:
	current_step=global_position
	previous_step=current_step
	var keys := {
		"walk_left": KEY_A, "walk_right": KEY_D,
		"walk_forward": KEY_W, "walk_back": KEY_S, "walk_fast": KEY_SHIFT,
	}
	for action: String in keys:
		if InputMap.has_action(action): continue
		InputMap.add_action(action)
		var key := InputEventKey.new()
		key.physical_keycode = keys[action]
		InputMap.action_add_event(action, key)
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		rotate_y(-event.relative.x * 0.0024)
		eye.rotation.x = clampf(eye.rotation.x - event.relative.y * 0.0024, -1.35, 1.35)
	elif event is InputEventKey and event.pressed and event.keycode == KEY_ESCAPE:
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
		look_capture_changed.emit(false)
	elif event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
		look_capture_changed.emit(true)


func _physics_process(delta: float) -> void:
	previous_step=global_position
	var input := Input.get_vector("walk_left", "walk_right", "walk_forward", "walk_back")
	var direction := transform.basis * Vector3(input.x, 0, input.y)
	var speed := FAST_SPEED if Input.is_action_pressed("walk_fast") else WALK_SPEED
	velocity.x = direction.x * speed
	velocity.z = direction.z * speed
	velocity.y = minf(velocity.y, 0.0) if is_on_floor() else velocity.y - 20.0 * delta
	move_and_slide()
	current_step=global_position


func _process(_delta: float) -> void:
	# The body owns collisions at the physics rate. Only the eye translates
	# between completed steps; mouse look remains immediate at display rate.
	var offset:=Vector3.ZERO
	if global_position.is_equal_approx(current_step):
		offset=(previous_step-current_step)*(1.0-Engine.get_physics_interpolation_fraction())
	eye.position=eye_rest+global_basis.inverse()*offset
