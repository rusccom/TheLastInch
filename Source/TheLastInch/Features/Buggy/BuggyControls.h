#pragma once

#include "CoreMinimal.h"
#include "InputActionValue.h"
#include "UObject/Object.h"
#include "BuggyControls.generated.h"

class UInputAction;
class UInputMappingContext;
class UInputModifier;
struct FKey;

/** Driving controls built in code: keyboard and mouse plus a gamepad. */
UCLASS()
class THELASTINCH_API UBuggyControls : public UObject
{
	GENERATED_BODY()

public:
	void Build();

	UPROPERTY()
	TObjectPtr<UInputMappingContext> Context;

	UPROPERTY()
	TObjectPtr<UInputAction> Steer;

	UPROPERTY()
	TObjectPtr<UInputAction> Throttle;

	UPROPERTY()
	TObjectPtr<UInputAction> Handbrake;

	UPROPERTY()
	TObjectPtr<UInputAction> LookMouse;

	UPROPERTY()
	TObjectPtr<UInputAction> LookStick;

	UPROPERTY()
	TObjectPtr<UInputAction> Zoom;

	UPROPERTY()
	TObjectPtr<UInputAction> Reset;

	UPROPERTY()
	TObjectPtr<UInputAction> DiffLock;

private:
	UInputAction* Action(EInputActionValueType Type);
	void Map(UInputAction* Target, const FKey& Key, UInputModifier* Modifier = nullptr);
	UInputModifier* Negate();
	UInputModifier* DeadZone();
};
