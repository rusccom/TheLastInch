#pragma once

#include "CoreMinimal.h"
#include "Components/SphereComponent.h"
#include "HubBody.generated.h"

class UPhysicsConstraintComponent;
struct FWheelSetup;

/** The unsprung corner as a rigid body of its own: hub motor, upright, brake, wheel and tyre under their own weight.
 *  A sliding joint holds it to the chassis, free only along the strut, between the strut's metal end and the droop
 *  stop. It touches nothing itself; the tyre probe finds the ground for it. */
UCLASS(ClassGroup = (Buggy))
class THELASTINCH_API UHubBody : public USphereComponent
{
	GENERATED_BODY()

public:
	UHubBody();

	/** Top: the top of travel in world space, cm, Z up the strut. Hangs the hub at ride height and joins it to the chassis. */
	void Hang(UPrimitiveComponent* Chassis, const FTransform& Top, const FWheelSetup& Setup);
	/** Puts the hub at rest Drop metres below Top, after the chassis was teleported. */
	void Place(const FTransform& Top, double Drop);

private:
	void Join(UPrimitiveComponent* Chassis, const FTransform& Top, const FWheelSetup& Setup);

	UPROPERTY(Transient)
	TObjectPtr<UPhysicsConstraintComponent> Strut;
};
