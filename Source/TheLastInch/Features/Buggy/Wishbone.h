#pragma once

#include "CoreMinimal.h"

struct FBuggyCornerSpec;

/** Double-wishbone four-bar linkage solver in buggy space (cm, YZ plane): keeps lower and upper A-arms
 *  pinned to their ball joints with zero gap and produces true camber gain across suspension travel. */
struct FWishbone
{
	void Bind(const FBuggyCornerSpec& Spec);
	void Solve(double LiftCm, FVector& OutHub, FQuat& OutCamber, FQuat& OutLowerSwing) const;
	const FVector& GetLowerPivot() const { return LowerPivot; }

private:
	bool FindArms(const FBuggyCornerSpec& Spec);
	FVector LowerBall(double LiftCm) const;
	FVector UpperBall(const FVector& LowerEndNow) const;

	FVector RestHub = FVector::ZeroVector;
	FVector LowerPivot = FVector::ZeroVector;
	FVector LowerEnd = FVector::ZeroVector;
	FVector UpperPivot = FVector::ZeroVector;
	FVector UpperEnd = FVector::ZeroVector;
	double LowerLen = 0.0;
	double UpperLen = 0.0;
	double KingpinLen = 0.0;
	bool bValid = false;
};
