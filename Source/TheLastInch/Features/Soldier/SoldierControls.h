#pragma once

#include "CoreMinimal.h"
#include "InputActionValue.h"
#include "UObject/Object.h"
#include "SoldierControls.generated.h"

class UInputAction;
class UInputMappingContext;
class UInputModifier;
struct FKey;

/** On-foot controls built in code: keyboard, mouse, and gamepad. */
UCLASS()
class THELASTINCH_API USoldierControls : public UObject
{
	GENERATED_BODY()

public:
	void Build();

	UPROPERTY()
	TObjectPtr<UInputMappingContext> Context;

	UPROPERTY()
	TObjectPtr<UInputAction> MoveForward;

	UPROPERTY()
	TObjectPtr<UInputAction> MoveRight;

	UPROPERTY()
	TObjectPtr<UInputAction> Sprint;

	UPROPERTY()
	TObjectPtr<UInputAction> Crouch;

	UPROPERTY()
	TObjectPtr<UInputAction> Jump;

	UPROPERTY()
	TObjectPtr<UInputAction> Interact;

	UPROPERTY()
	TObjectPtr<UInputAction> LookMouse;

	UPROPERTY()
	TObjectPtr<UInputAction> LookStick;

	UPROPERTY()
	TObjectPtr<UInputAction> Zoom;

private:
	void BuildMovement();
	void BuildActions();
	void BuildCamera();
	UInputAction* Action(EInputActionValueType Type);
	void Map(UInputAction* Target, const FKey& Key, UInputModifier* Modifier = nullptr);
};
