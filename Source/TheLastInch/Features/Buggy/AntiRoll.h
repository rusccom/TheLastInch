#pragma once

#include "CoreMinimal.h"
#include "AntiRoll.generated.h"

class UBuggyWheel;

/** Anti-roll bar: a torsion spring between the two hubs of an axle, twisted by the difference in their travel.
 *  It pushes the hubs and the chassis, never the ground: a wheel in the air just swings, the bar finds no grip there. */
USTRUCT(BlueprintType)
struct FAntiRoll
{
	GENERATED_BODY()

	FAntiRoll() = default;
	explicit FAntiRoll(float BarStiffness) : Stiffness(BarStiffness) {}

	void Apply(UBuggyWheel& Left, UBuggyWheel& Right) const;

private:
	/** N per metre of difference in travel between the two hubs. */
	UPROPERTY(EditAnywhere, Category = "Suspension")
	float Stiffness = 0.f;
};
