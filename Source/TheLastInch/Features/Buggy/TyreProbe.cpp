#include "Features/Buggy/TyreProbe.h"

#include "Engine/HitResult.h"
#include "Engine/World.h"
#include "Features/Buggy/WheelSetup.h"

void FTyreProbe::Sweep(const UWorld& World, const FTransform& Top, const FWheelSetup& Setup, const FCollisionQueryParams& Params)
{
	bHit = false;
	Reach = Setup.Travel;
	Component = nullptr;
	const double Ball = Setup.Width * 0.5;
	const double Lift = Setup.Radius;
	const FCollisionShape Shape = FCollisionShape::MakeSphere(Ball * 100.0);
	const FVector Up = Top.GetUnitAxis(EAxis::Z);
	for (int32 Index = 0; Index < Balls; ++Index)
	{
		const double Angle = FMath::DegreesToRadians(Spread * (2.0 * Index / (Balls - 1) - 1.0));
		const FVector Rim = FVector(FMath::Sin(Angle), 0.0, -FMath::Cos(Angle)) * (Setup.Radius - Ball);
		const FVector Centre = Top.TransformPosition(Rim);
		FHitResult Hit;
		if (World.SweepSingleByChannel(Hit, (Centre + Up * Lift) * 100.0, (Centre - Up * Setup.Travel) * 100.0, FQuat::Identity, ECC_Visibility, Shape, Params))
		{
			Keep(Hit, Lift, Setup.Travel);
		}
	}
}

void FTyreProbe::Keep(const FHitResult& Hit, double Lift, double Travel)
{
	const double Drop = FMath::Lerp(-Lift, Travel, (double)Hit.Time);
	if (Hit.bStartPenetrating || (bHit && Drop >= Reach))
	{
		return;
	}
	bHit = true;
	Reach = Drop;
	Contact = Hit.ImpactPoint / 100.0;
	Normal = Hit.Normal;
	Component = Hit.GetComponent();
}
