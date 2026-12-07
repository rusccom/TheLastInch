#include "Features/Buggy/BuggyControls.h"

#include "InputAction.h"
#include "InputCoreTypes.h"
#include "InputMappingContext.h"
#include "InputModifiers.h"

void UBuggyControls::Build()
{
	Context = NewObject<UInputMappingContext>(this);
	Steer = Action(EInputActionValueType::Axis1D);
	Map(Steer, EKeys::D);
	Map(Steer, EKeys::A, Negate());
	Map(Steer, EKeys::Gamepad_LeftX, DeadZone());
	Throttle = Action(EInputActionValueType::Axis1D);
	Map(Throttle, EKeys::W);
	Map(Throttle, EKeys::S, Negate());
	Map(Throttle, EKeys::Gamepad_RightTriggerAxis);
	Map(Throttle, EKeys::Gamepad_LeftTriggerAxis, Negate());
	Handbrake = Action(EInputActionValueType::Boolean);
	Map(Handbrake, EKeys::SpaceBar);
	Map(Handbrake, EKeys::Gamepad_FaceButton_Bottom);
	LookMouse = Action(EInputActionValueType::Axis2D);
	Map(LookMouse, EKeys::Mouse2D);
	LookStick = Action(EInputActionValueType::Axis2D);
	Map(LookStick, EKeys::Gamepad_Right2D, DeadZone());
	Zoom = Action(EInputActionValueType::Axis1D);
	Map(Zoom, EKeys::MouseWheelAxis);
	Reset = Action(EInputActionValueType::Boolean);
	Map(Reset, EKeys::R);
	Map(Reset, EKeys::Gamepad_FaceButton_Top);
	DiffLock = Action(EInputActionValueType::Boolean);
	Map(DiffLock, EKeys::L);
	Map(DiffLock, EKeys::Gamepad_DPad_Up);
}

UInputAction* UBuggyControls::Action(EInputActionValueType Type)
{
	UInputAction* Result = NewObject<UInputAction>(this);
	Result->ValueType = Type;
	return Result;
}

void UBuggyControls::Map(UInputAction* Target, const FKey& Key, UInputModifier* Modifier)
{
	FEnhancedActionKeyMapping& Mapping = Context->MapKey(Target, Key);
	if (Modifier)
	{
		Mapping.Modifiers.Add(Modifier);
	}
}

UInputModifier* UBuggyControls::Negate()
{
	return NewObject<UInputModifierNegate>(this);
}

UInputModifier* UBuggyControls::DeadZone()
{
	return NewObject<UInputModifierDeadZone>(this);
}
