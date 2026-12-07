#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "TrailCamera.generated.h"

class UCameraComponent;
class USpringArmComponent;

/** Third-person orbit behind a subject: mouse or stick orbit and zoom, and while driving it swings
 *  back behind the vehicle once the player stops looking around. The boom handles terrain collision. */
UCLASS(ClassGroup = (Camera), meta = (BlueprintSpawnableComponent))
class THELASTINCH_API UTrailCamera : public UActorComponent
{
	GENERATED_BODY()

public:
	UTrailCamera();

	/** Subject: the point on the ground under the vehicle or walker, facing its heading. */
	void Follow(USceneComponent* Subject, USpringArmComponent* Boom, bool bVehicle);

	/** Mouse: this frame's delta; Stick: -1..1 rates; Zoom: wheel notches. */
	void Look(const FVector2D& Mouse, const FVector2D& Stick, float Zoom);

	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

private:
	void Orbit(float DeltaTime);
	void Trail(float DeltaTime);
	void Place();
	void Focus();

	UPROPERTY(Transient)
	TObjectPtr<USceneComponent> Target;

	UPROPERTY(Transient)
	TObjectPtr<USpringArmComponent> Arm;

	UPROPERTY(Transient)
	TObjectPtr<UCameraComponent> Lens;

	UPROPERTY(EditAnywhere, Category = "Camera")
	float MouseSpeed = 0.235f;

	UPROPERTY(EditAnywhere, Category = "Camera")
	float StickSpeed = 150.f;

	float Yaw = 0.f;
	float Pitch = -8.f;
	float Distance = 560.f;
	float FocusHeight = 113.f;
	float ManualUntil = 0.f;
	bool bDriving = false;
	FVector2D PendingMouse = FVector2D::ZeroVector;
	FVector2D PendingStick = FVector2D::ZeroVector;
	float PendingZoom = 0.f;
};
