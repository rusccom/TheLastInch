#include "Features/Soldier/SoldierControls.h"

#include "InputAction.h"
#include "InputCoreTypes.h"
#include "InputMappingContext.h"
#include "InputModifiers.h"

void USoldierControls::Build()
{
	Context = NewObject<UInputMappingContext>(this);
	BuildMovement();
	BuildActions();
	BuildCamera();
}

void USoldierControls::BuildMovement()
{
	MoveForward = Action(EInputActionValueType::Axis1D);
	Map(MoveForward, EKeys::W);
	Map(MoveForward, EKeys::S, NewObject<UInputModifierNegate>(this));
	Map(MoveForward, EKeys::Gamepad_LeftY, NewObject<UInputModifierDeadZone>(this));
	MoveRight = Action(EInputActionValueType::Axis1D);
	Map(MoveRight, EKeys::D);
	Map(MoveRight, EKeys::A, NewObject<UInputModifierNegate>(this));
	Map(MoveRight, EKeys::Gamepad_LeftX, NewObject<UInputModifierDeadZone>(this));
}

void USoldierControls::BuildActions()
{
	Sprint = Action(EInputActionValueType::Boolean);
	Map(Sprint, EKeys::LeftShift);
	Map(Sprint, EKeys::Gamepad_LeftThumbstick);
	Crouch = Action(EInputActionValueType::Boolean);
	Map(Crouch, EKeys::C);
	Map(Crouch, EKeys::LeftControl);
	Map(Crouch, EKeys::Gamepad_FaceButton_Right);
	Jump = Action(EInputActionValueType::Boolean);
	Map(Jump, EKeys::SpaceBar);
	Map(Jump, EKeys::Gamepad_FaceButton_Bottom);
	Interact = Action(EInputActionValueType::Boolean);
	Map(Interact, EKeys::F);
	Map(Interact, EKeys::Gamepad_FaceButton_Left);
}

void USoldierControls::BuildCamera()
{
	LookMouse = Action(EInputActionValueType::Axis2D);
	Map(LookMouse, EKeys::Mouse2D);
	LookStick = Action(EInputActionValueType::Axis2D);
	Map(LookStick, EKeys::Gamepad_Right2D, NewObject<UInputModifierDeadZone>(this));
	Zoom = Action(EInputActionValueType::Axis1D);
	Map(Zoom, EKeys::MouseWheelAxis);
}

UInputAction* USoldierControls::Action(EInputActionValueType Type)
{
	UInputAction* Result = NewObject<UInputAction>(this);
	Result->ValueType = Type;
	return Result;
}

void USoldierControls::Map(UInputAction* Target, const FKey& Key, UInputModifier* Modifier)
{
	FEnhancedActionKeyMapping& Mapping = Context->MapKey(Target, Key);
	if (Modifier)
	{
		Mapping.Modifiers.Add(Modifier);
	}
}
