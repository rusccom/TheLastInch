#include "Features/Buggy/HubBody.h"

#include "Features/Buggy/WheelSetup.h"
#include "PhysicsEngine/PhysicsConstraintComponent.h"

UHubBody::UHubBody()
{
	InitSphereRadius(20.f);
}

void UHubBody::Hang(UPrimitiveComponent* Chassis, const FTransform& Top, const FWheelSetup& Setup)
{
	SetCollisionEnabled(ECollisionEnabled::PhysicsOnly);
	SetCollisionObjectType(ECC_PhysicsBody);
	SetCollisionResponseToAllChannels(ECR_Ignore);
	SetGenerateOverlapEvents(false);
	SetCanEverAffectNavigation(false);
	SetSimulatePhysics(true);
	SetLinearDamping(0.f);
	SetAngularDamping(0.f);
	SetMassOverrideInKg(NAME_None, Setup.HubMass, true);
	Place(Top, Setup.Target * Setup.Travel);
	RegisterComponent();
	Join(Chassis, Top, Setup);
}

void UHubBody::Place(const FTransform& Top, double Drop)
{
	const FVector At = Top.GetLocation() - Top.GetUnitAxis(EAxis::Z) * (Drop * 100.0);
	SetWorldLocationAndRotation(At, Top.GetRotation(), false, nullptr, ETeleportType::ResetPhysics);
	SetPhysicsLinearVelocity(FVector::ZeroVector);
	SetPhysicsAngularVelocityInDegrees(FVector::ZeroVector);
}

void UHubBody::Join(UPrimitiveComponent* Chassis, const FTransform& Top, const FWheelSetup& Setup)
{
	Strut = NewObject<UPhysicsConstraintComponent>(GetOwner());
	Strut->SetWorldTransform(Top);
	Strut->SetLinearXLimit(LCM_Locked, 0.f);
	Strut->SetLinearYLimit(LCM_Locked, 0.f);
	Strut->SetLinearZLimit(LCM_Limited, (Setup.Travel + Setup.BumpRoom) * 50.f);
	Strut->SetAngularSwing1Limit(ACM_Locked, 0.f);
	Strut->SetAngularSwing2Limit(ACM_Locked, 0.f);
	Strut->SetAngularTwistLimit(ACM_Locked, 0.f);
	Strut->SetDisableCollision(true);
	// No projection or mass conditioning: they move the hub without the chassis feeling it, which breaks momentum.
	Strut->ConstraintInstance.DisableProjection();
	Strut->ConstraintInstance.DisableMassConditioning();
	Strut->RegisterComponent();
	Strut->SetConstrainedComponents(this, NAME_None, Chassis, NAME_None);
	// The joint's free stroke is centred on its frames: the hub's centre, and the middle of the stroke on the chassis.
	const FVector Middle = Top.GetLocation() - Top.GetUnitAxis(EAxis::Z) * ((Setup.Travel - Setup.BumpRoom) * 50.0);
	Strut->SetConstraintReferencePosition(EConstraintFrame::Frame1, FVector::ZeroVector);
	Strut->SetConstraintReferencePosition(EConstraintFrame::Frame2, Chassis->GetComponentTransform().InverseTransformPosition(Middle));
}
