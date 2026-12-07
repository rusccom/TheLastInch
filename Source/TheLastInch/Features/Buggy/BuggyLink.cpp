#include "Features/Buggy/BuggyLink.h"

#include "Features/Buggy/BuggyLinkSpec.h"

void UBuggyLink::Bind(const FBuggyLinkSpec& Spec, const FVector& RestHub, const FVector& InLowerPivot)
{
	Pivot = Spec.Part.Location;
	RestRotation = Spec.Part.Rotation;
	FixedJoint = Spec.End;
	bStretch = Spec.bStretch;
	bHubMounted = Spec.bHubMounted;
	LowerPivot = InLowerPivot;
	const FVector MovingRest = bHubMounted ? Pivot : FixedJoint;
	HubOffset = MovingRest - RestHub;
	ArmOffset = MovingRest - LowerPivot;
	RestDirection = FixedJoint - Pivot;
	bSteered = !bHubMounted && FMath::Abs(HubOffset.X) > 5.0;
	bArmMounted = FMath::Abs(RestDirection.Z) > 20.0;
	SetRelativeLocationAndRotation(Pivot, RestRotation);
}

void UBuggyLink::Follow(const FVector& Hub, const FQuat& Camber, const FQuat& Steer, const FQuat& LowerSwing)
{
	const FVector Moving = bArmMounted
		? LowerPivot + LowerSwing.RotateVector(ArmOffset)
		: Hub + (bSteered ? (Camber * Steer).RotateVector(HubOffset) : Camber.RotateVector(HubOffset));
	const FVector Anchor = bSteered ? RackPivot(Moving) : Pivot;
	const FVector Base = bHubMounted ? Moving : Anchor;
	const FVector Direction = (bHubMounted ? FixedJoint : Moving) - Base;
	const FQuat Swing = FQuat::FindBetweenVectors(RestDirection, Direction);
	const double Length = bStretch ? Direction.Size() / RestDirection.Size() : 1.0;
	SetRelativeTransform(FTransform(Swing * RestRotation, Base, FVector(1.0, 1.0, Length)));
}

FVector UBuggyLink::RackPivot(const FVector& Moving) const
{
	const double Dx = Moving.X - Pivot.X;
	const double Dz = Moving.Z - Pivot.Z;
	const double Dy = FMath::Sqrt(FMath::Max(RestDirection.SizeSquared() - Dx * Dx - Dz * Dz, 1.0));
	return FVector(Pivot.X, Moving.Y - FMath::Sign(RestDirection.Y) * Dy, Pivot.Z);
}
