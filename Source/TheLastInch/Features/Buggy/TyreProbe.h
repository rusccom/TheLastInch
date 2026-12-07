#pragma once

#include "CoreMinimal.h"

class UPrimitiveComponent;
class UWorld;
struct FCollisionQueryParams;
struct FHitResult;
struct FWheelSetup;

/** The tyre slid down its strut: a ring of width-sized balls around the hub, one torus as wide and as round
 *  as the real tyre, finds where the tyre first touches the ground. Nothing wider than the tyre can hold it up,
 *  and anything already inside the tyre at the top of the bump stop is a side hit, not ground. */
struct FTyreProbe
{
	bool bHit = false;
	/** Hub drop below the top of travel where the tyre touches, m; negative inside the bump stop. */
	double Reach = 0.0;
	FVector Contact = FVector::ZeroVector;
	/** Contact normal, pointing from the ground into the tyre. */
	FVector Normal = FVector::UpVector;
	/** What the tyre touches; a moving body gets pushed back. */
	UPrimitiveComponent* Component = nullptr;

	/** Top: hub at the top of travel in world metres, X along the wheel's heading, Z up the strut. */
	void Sweep(const UWorld& World, const FTransform& Top, const FWheelSetup& Setup, const FCollisionQueryParams& Params);

private:
	void Keep(const FHitResult& Hit, double Lift, double Travel);

	/** Balls around the lower rim, from the front to the back. */
	static constexpr int32 Balls = 9;
	static constexpr double Spread = 80.0;
};
