#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "Features/Buggy/AntiRoll.h"
#include "Features/Buggy/BuggyInput.h"
#include "Features/Buggy/ElectricDrive.h"
#include "Features/Buggy/SteeringRack.h"
#include "BuggyDynamics.generated.h"

class UBuggyWheel;
class UPrimitiveComponent;
struct FChassisForces;
struct FChassisState;

/** The buggy's fixed-step physics with nothing but the machine itself: steering rack, hub motors and brakes,
 *  four sprung wheels with real tyres, anti-roll bars and air drag. No driving aids.
 *  Runs on the async physics tick so every step sees the same time step whatever the frame rate. */
UCLASS(ClassGroup = (Buggy))
class THELASTINCH_API UBuggyDynamics : public UActorComponent
{
	GENERATED_BODY()

public:
	UBuggyDynamics();

	/** Wheels in the order front left, front right, rear left, rear right. */
	void Bind(UPrimitiveComponent* Chassis, const TArray<UBuggyWheel*>& Stations);
	void SetInput(const FBuggyInput& Value) { Input = Value; }
	void Reset() { Drive.SyncCrawl(0.0); }
	double GetWheelbase() const;

	virtual void AsyncPhysicsTickComponent(float DeltaTime, float SimTime) override;

private:
	void Step(const FChassisState& State, double DeltaTime, FChassisForces& Forces);
	void StepOpen(const FChassisState& State, double Angle, double DeltaTime, FChassisForces& Forces);
	void StepLocked(const FChassisState& State, double Angle, double DeltaTime, FChassisForces& Forces);
	double ContactWheel(UBuggyWheel& Wheel, const FChassisState& State, double Angle, double DeltaTime, FChassisForces& Forces);
	void ApplyShaftSpin(const FChassisState& State, double Angle, double Spin, double DeltaTime, FChassisForces& Forces);
	void Drag(const FChassisState& State, FChassisForces& Forces) const;
	double SteerAngle(const UBuggyWheel& Wheel, double Angle) const;
	double WheelRatio(const UBuggyWheel& Wheel, double Angle) const;

	UPROPERTY(EditAnywhere, Category = "Buggy")
	FElectricDrive Drive;

	UPROPERTY(EditAnywhere, Category = "Buggy")
	FSteeringRack Steering;

	UPROPERTY(EditAnywhere, Category = "Buggy")
	FAntiRoll FrontRoll = FAntiRoll(7000.f);

	UPROPERTY(EditAnywhere, Category = "Buggy")
	FAntiRoll RearRoll = FAntiRoll(4500.f);

	/** Drag coefficient times frontal area of an open buggy with its driver, m^2. */
	UPROPERTY(EditAnywhere, Category = "Buggy")
	float DragArea = 0.9f;

	UPROPERTY(Transient)
	TObjectPtr<UPrimitiveComponent> Body;

	UPROPERTY(Transient)
	TArray<TObjectPtr<UBuggyWheel>> Wheels;

	FBuggyInput Input;
	FCollisionQueryParams Query;
};
