#pragma once

#include "CoreMinimal.h"

namespace Chaos
{
	class FRigidBodyHandle_Internal;
}

/** Chassis rigid body for one physics step in SI units: metres, m/s, rad/s, kg. */
struct FChassisState
{
	/** Actor frame; translation in metres. */
	FTransform Pose;
	FVector Com = FVector::ZeroVector;
	FVector Velocity = FVector::ZeroVector;
	FVector Spin = FVector::ZeroVector;
	double Mass = 1.0;

	static FChassisState Read(const Chaos::FRigidBodyHandle_Internal& Body);

	FVector PointVelocity(const FVector& Point) const;

	/** Actor-space point in cm to world metres. */
	FVector WorldPoint(const FVector& LocalCm) const;

	FVector Local(const FVector& WorldDirection) const;
	FVector Forward() const { return Pose.GetUnitAxis(EAxis::X); }
	FVector Right() const { return Pose.GetUnitAxis(EAxis::Y); }
	FVector Up() const { return Pose.GetUnitAxis(EAxis::Z); }
};
