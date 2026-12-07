#pragma once

#include "CoreMinimal.h"

struct FWheelCommand;
struct FWheelSetup;

/** One tyre and its spinning wheel. The tread is a brush: its bristles stretch with slip and relax over
 *  a rolling length, and one friction budget caps driving, braking and cornering together, so wheels spin,
 *  lock and slide on their own. Force axes: X along the rolling direction, Y to the right. */
struct FTyre
{
	/** Contact patch force (N) for the patch velocity (m/s) over the ground and the load (N). */
	FVector2D Grip(const FWheelSetup& Setup, const FVector2D& Velocity, double Load, double DeltaTime, bool bCrawler = false);

	/** Motor and brakes turn the wheel; Along (N) is the tyre's own force holding it back. */
	void Turn(const FWheelSetup& Setup, const FWheelCommand& Order, double Along, double Load, double DeltaTime);

	/** Rotates the contact patch stretch opposite to wheel steer so ground friction stays world-fixed. */
	void Steer(double DeltaRad);

	/** Off the ground the tread springs back. */
	void Lift() { Tread = FVector2D::ZeroVector; }

	void Rest();

	/** Wheel spin, rad/s, positive rolling forward. */
	double Spin = 0.0;

private:
	static double Friction(const FWheelSetup& Setup, double Slip);

	/** Bristle stretch at the contact patch, m. */
	FVector2D Tread = FVector2D::ZeroVector;
};
