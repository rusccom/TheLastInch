#pragma once

#include "CoreMinimal.h"

struct FChassisState;

namespace Chaos
{
	class FRigidBodyHandle_Internal;
}

/** Force (N) and torque (N m) gathered over one physics step, applied once at its end. */
struct FChassisForces
{
	FVector Force = FVector::ZeroVector;
	FVector Torque = FVector::ZeroVector;

	void AddAt(const FVector& WorldForce, const FVector& WorldPoint, const FChassisState& State);
	void Apply(Chaos::FRigidBodyHandle_Internal& Body) const;
};
