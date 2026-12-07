#include "Features/Buggy/Wishbone.h"

#include "Features/Buggy/BuggyCornerSpec.h"
#include "Features/Buggy/BuggyLinkSpec.h"

void FWishbone::Bind(const FBuggyCornerSpec& Spec)
{
	RestHub = Spec.Hub;
	bValid = false;
	if (!FindArms(Spec))
	{
		return;
	}
	LowerLen = (LowerEnd - LowerPivot).Size();
	UpperLen = (UpperEnd - UpperPivot).Size();
	KingpinLen = (UpperEnd - LowerEnd).Size();
	bValid = LowerLen > 1.0 && UpperLen > 1.0 && KingpinLen > 1.0;
}

bool FWishbone::FindArms(const FBuggyCornerSpec& Spec)
{
	bool bLower = false, bUpper = false;
	for (const FBuggyLinkSpec& Link : Spec.Links)
	{
		const bool bArm = !Link.bStretch && !Link.bHubMounted && FMath::Abs(Link.End.X - Spec.Hub.X) < 5.0
			&& FMath::Abs(Link.Part.Location.Z - Link.End.Z) < 20.0;
		if (!bArm)
		{
			continue;
		}
		const bool bIsLower = Link.End.Z < Spec.Hub.Z;
		(bIsLower ? LowerPivot : UpperPivot) = Link.Part.Location;
		(bIsLower ? LowerEnd : UpperEnd) = Link.End;
		(bIsLower ? bLower : bUpper) = true;
	}
	return bLower && bUpper;
}

void FWishbone::Solve(double LiftCm, FVector& OutHub, FQuat& OutCamber, FQuat& OutLowerSwing) const
{
	if (!bValid)
	{
		OutHub = RestHub + FVector(0.0, 0.0, LiftCm);
		OutCamber = FQuat::Identity;
		OutLowerSwing = FQuat::Identity;
		return;
	}
	const FVector EL = LowerBall(LiftCm);
	const FVector EU = UpperBall(EL);
	OutLowerSwing = FQuat::FindBetweenVectors(LowerEnd - LowerPivot, EL - LowerPivot);
	OutCamber = FQuat::FindBetweenVectors(UpperEnd - LowerEnd, EU - EL);
	OutHub = EL + OutCamber.RotateVector(RestHub - LowerEnd);
}

FVector FWishbone::LowerBall(double LiftCm) const
{
	const double Z = LowerEnd.Z + LiftCm;
	const double Dz = Z - LowerPivot.Z;
	const double Side = FMath::Sign(LowerEnd.Y - LowerPivot.Y);
	const double Dy = FMath::Sqrt(FMath::Max(LowerLen * LowerLen - Dz * Dz, 1.0));
	return FVector(LowerEnd.X, LowerPivot.Y + Side * Dy, Z);
}

FVector FWishbone::UpperBall(const FVector& LowerEndNow) const
{
	const FVector2D PU(UpperPivot.Y, UpperPivot.Z);
	const FVector2D EL(LowerEndNow.Y, LowerEndNow.Z);
	const FVector2D D = EL - PU;
	const double Dist = FMath::Max(D.Size(), 1e-3);
	const double A = (UpperLen * UpperLen - KingpinLen * KingpinLen + Dist * Dist) / (2.0 * Dist);
	const double H = FMath::Sqrt(FMath::Max(UpperLen * UpperLen - A * A, 0.0));
	FVector2D Perp(-D.Y / Dist, D.X / Dist);
	const FVector2D RestArm(UpperEnd.Y - UpperPivot.Y, UpperEnd.Z - UpperPivot.Z);
	if ((Perp | RestArm) < 0.0)
	{
		Perp = -Perp;
	}
	const FVector2D EU = PU + D * (A / Dist) + Perp * H;
	return FVector(UpperEnd.X, EU.X, EU.Y);
}
