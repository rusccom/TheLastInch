#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Pawn.h"
#include "BuggyPawn.generated.h"

class UBoxComponent;
class UBuggyControls;
class UBuggyDynamics;
class UBuggyRig;
class UBuggyWheel;
class UCameraComponent;
class UEnhancedInputLocalPlayerSubsystem;
class UEnhancedPlayerInput;
class UFoliageBender;
class UMaterialInstanceDynamic;
class USpringArmComponent;
class UStaticMeshComponent;
class UTrailCamera;
class UWheelDust;
struct FBuggyCornerSpec;
struct FBuggyInput;
struct FBuggyPart;

/** The field buggy: a two-box chassis on four sphere-probed wheel stations, dressed from a UBuggyRig. */
UCLASS()
class THELASTINCH_API ABuggyPawn : public APawn
{
	GENERATED_BODY()

public:
	ABuggyPawn();

	virtual void PreRegisterAllComponents() override;
	virtual void OnConstruction(const FTransform& Transform) override;
	virtual void Tick(float DeltaSeconds) override;
	virtual void NotifyControllerChanged() override;

	/** Drive without a player, e.g. from a test script. */
	UFUNCTION(BlueprintCallable, Category = "Buggy")
	void SetDriveInput(float Steer, float Throttle, bool bHandbrake);

	/** Lift the buggy, set it back on its wheels facing the same way and stop it. */
	UFUNCTION(BlueprintCallable, Category = "Buggy")
	void ResetUpright();

	/** m/s. */
	UFUNCTION(BlueprintPure, Category = "Buggy")
	float GetSpeed() const;

protected:
	virtual void BeginPlay() override;

private:
	void BuildHull();
	void BuildCage();
	/** A welded collision box of the body, centred at a rig-space point. */
	UBoxComponent* AddPanel(FName Name, const FVector& RigCentre, const FVector& Extent);
	void BuildStations();
	void BuildCamera();
	void Dress();
	void DressCorner(const FBuggyCornerSpec& Spec, UBuggyWheel* Wheel);
	template <class T> T* AddPart(const FBuggyPart& Part);
	void ReadPlayer(UEnhancedPlayerInput& Player);
	void ApplyDrive(const FBuggyInput& Drive);
	void TurnHandwheel();
	void UpdateLights();
	void ShowStatus() const;

	UPROPERTY(EditAnywhere, Category = "Buggy")
	TObjectPtr<UBuggyRig> Rig;

	/** Rig-space centre of mass of the whole buggy, hubs included (cm above the ground point under the frame): battery floor, hub motors,
	 *  driver and cage of a real buggy put it near the hull's middle. */
	UPROPERTY(EditAnywhere, Category = "Buggy")
	FVector CentreOfMass = FVector(0.0, 0.0, 58.0);

	UPROPERTY(VisibleAnywhere, Category = "Buggy")
	TObjectPtr<UBoxComponent> Hull;

	UPROPERTY(VisibleAnywhere, Category = "Buggy")
	TObjectPtr<UBoxComponent> Cage;

	UPROPERTY(VisibleAnywhere, Category = "Buggy")
	TObjectPtr<UBoxComponent> Nose;

	UPROPERTY(VisibleAnywhere, Category = "Buggy")
	TObjectPtr<UBoxComponent> Tail;

	/** Rig space: on the ground under the buggy, X forward. */
	UPROPERTY(VisibleAnywhere, Category = "Buggy")
	TObjectPtr<USceneComponent> Frame;

	UPROPERTY(VisibleAnywhere, Category = "Buggy")
	TArray<TObjectPtr<UBuggyWheel>> Wheels;

	UPROPERTY(VisibleAnywhere, Category = "Buggy")
	TObjectPtr<UBuggyDynamics> Dynamics;

	UPROPERTY(VisibleAnywhere, Category = "Buggy")
	TObjectPtr<UWheelDust> Dust;

	UPROPERTY(VisibleAnywhere, Category = "Buggy")
	TObjectPtr<UFoliageBender> Bender;

	UPROPERTY(VisibleAnywhere, Category = "Camera")
	TObjectPtr<USpringArmComponent> Boom;

	UPROPERTY(VisibleAnywhere, Category = "Camera")
	TObjectPtr<UCameraComponent> Camera;

	UPROPERTY(VisibleAnywhere, Category = "Camera")
	TObjectPtr<UTrailCamera> Trail;

	UPROPERTY(Transient)
	TArray<TObjectPtr<UActorComponent>> Parts;

	UPROPERTY(Transient)
	TObjectPtr<UStaticMeshComponent> BodyMesh;

	UPROPERTY(Transient)
	TObjectPtr<UStaticMeshComponent> Handwheel;

	UPROPERTY(Transient)
	TObjectPtr<UMaterialInstanceDynamic> BrakeLight;

	UPROPERTY(Transient)
	TObjectPtr<UBuggyControls> Controls;

	TWeakObjectPtr<UEnhancedInputLocalPlayerSubsystem> BoundInput;

	FVector Column = FVector::UpVector;
	FQuat HandwheelRest = FQuat::Identity;
	bool bScripted = false;
	bool bResetHeld = false;
	bool bLockHeld = false;
	bool bDiffLock = false;
	bool bBraking = false;
};
