#include "Features/Buggy/BuggyBalance.h"

#include "Components/PrimitiveComponent.h"
#include "Features/Buggy/BuggyWheel.h"

void FBuggyBalance::Settle(UPrimitiveComponent& Hull, const FVector& Whole, const TArray<UBuggyWheel*>& Wheels)
{
	// Move the hull's share of mass so the welded chassis balances where the hubs need it.
	const FTransform Body = Hull.GetComponentTransform();
	const FVector Target = ChassisCentre(Hull, Whole, Wheels);
	const FVector Now = Body.InverseTransformPosition(Hull.GetCenterOfMass());
	const double Shift = Hull.GetMass() / Hull.BodyInstance.GetMassOverride();
	Hull.SetCenterOfMass(Hull.BodyInstance.COMNudge + (Target - Now) * Shift);
	ShareWeight(Hull.GetMass(), Target.X / 100.0, Wheels);
	UE_LOG(LogTemp, Log, TEXT("Buggy chassis %.1f kg, centre of mass %s (wanted %s, whole buggy at %s)"), Hull.GetMass(),
		*Body.InverseTransformPosition(Hull.GetCenterOfMass()).ToString(), *Target.ToString(), *Whole.ToString());
}

FVector FBuggyBalance::ChassisCentre(const UPrimitiveComponent& Hull, const FVector& Whole, const TArray<UBuggyWheel*>& Wheels)
{
	double Hubs = 0.0;
	FVector Moment = FVector::ZeroVector;
	for (const UBuggyWheel* Wheel : Wheels)
	{
		Hubs += Wheel->GetHubMass();
		Moment += Wheel->HubRest() * Wheel->GetHubMass();
	}
	const double Chassis = Hull.GetMass();
	return (Whole * (Chassis + Hubs) - Moment) / Chassis;
}

void FBuggyBalance::ShareWeight(double Mass, double ComX, const TArray<UBuggyWheel*>& Wheels)
{
	const double Front = Wheels[0]->Station().X / 100.0;
	const double Rear = Wheels[2]->Station().X / 100.0;
	for (UBuggyWheel* Wheel : Wheels)
	{
		const double Lever = Wheel->IsFront() ? ComX - Rear : Front - ComX;
		Wheel->SetSprungMass(Mass * Lever / (Front - Rear) / 2.0);
	}
}
