#pragma once

#include "CoreMinimal.h"
#include "Components/StaticMeshComponent.h"
#include "BuggyLink.generated.h"

struct FBuggyLinkSpec;

/** Suspension arm, tie rod, shaft, damper or spring that keeps joining the chassis to the moving hub. */
UCLASS(ClassGroup = (Buggy))
class THELASTINCH_API UBuggyLink : public UStaticMeshComponent
{
	GENERATED_BODY()

public:
	/** RestHub: hub centre at ride height; LowerPivot: lower A-arm hinge on chassis, buggy space. */
	void Bind(const FBuggyLinkSpec& Spec, const FVector& RestHub, const FVector& InLowerPivot);

	/** Updates link transform for current hub centre, wishbone camber, knuckle steer and lower-arm swing. */
	void Follow(const FVector& Hub, const FQuat& Camber, const FQuat& Steer, const FQuat& LowerSwing);

private:
	FVector RackPivot(const FVector& Moving) const;

	UPROPERTY()
	FVector Pivot = FVector::ZeroVector;

	UPROPERTY()
	FVector FixedJoint = FVector::ZeroVector;

	UPROPERTY()
	FVector HubOffset = FVector::ZeroVector;

	UPROPERTY()
	FVector LowerPivot = FVector::ZeroVector;

	UPROPERTY()
	FVector ArmOffset = FVector::ZeroVector;

	UPROPERTY()
	FVector RestDirection = FVector::ForwardVector;

	UPROPERTY()
	FQuat RestRotation = FQuat::Identity;

	UPROPERTY()
	bool bStretch = false;

	UPROPERTY()
	bool bHubMounted = false;

	UPROPERTY()
	bool bSteered = false;

	UPROPERTY()
	bool bArmMounted = false;
};
