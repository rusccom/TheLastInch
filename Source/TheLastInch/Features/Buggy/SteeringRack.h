#pragma once

#include "CoreMinimal.h"
#include "SteeringRack.generated.h"

/** The steering wheel in the driver's hands: full lock at any speed, turned and let go at a hand's pace. */
USTRUCT(BlueprintType)
struct FSteeringRack
{
	GENERATED_BODY()

	/** Road-wheel angle (deg, positive right) for input -1..1 at horizontal Speed (m/s). */
	double Step(double Input, double Speed, double DeltaTime);

private:
	UPROPERTY(EditAnywhere, Category = "Steering", meta = (Units = "Degrees"))
	float Lock = 30.f;

	/** Minimum full-lock steering angle at top speed so high-speed turns hold grip instead of plowing. */
	UPROPERTY(EditAnywhere, Category = "Steering", meta = (Units = "Degrees"))
	float MinLock = 6.f;

	/** Road-wheel degrees per second while turning in, and while letting go. */
	UPROPERTY(EditAnywhere, Category = "Steering")
	float TurnRate = 160.f;

	UPROPERTY(EditAnywhere, Category = "Steering")
	float ReturnRate = 340.f;

	double Angle = 0.0;
};
