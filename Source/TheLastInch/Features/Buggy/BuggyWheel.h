#pragma once

#include "CoreMinimal.h"
#include "Components/SceneComponent.h"
#include "Features/Buggy/FreeBody.h"
#include "Features/Buggy/Tyre.h"
#include "Features/Buggy/TyreProbe.h"
#include "Features/Buggy/WheelHub.h"
#include "Features/Buggy/WheelSetup.h"
#include "Features/Buggy/Wishbone.h"
#include "BuggyWheel.generated.h"

class UBuggyLink;
class UHubBody;
class UPrimitiveComponent;
class UStaticMeshComponent;
struct FBuggyCornerSpec;
struct FChassisForces;
struct FChassisState;
struct FWheelCommand;

/** A wheel station at the top of the suspension travel: probes the ground with the tyre's own shape, springs the
 *  chassis against its hub's own body, drives it through its tyre, and poses the tyre, upright and links of its corner. */
UCLASS(ClassGroup = (Buggy))
class THELASTINCH_API UBuggyWheel : public USceneComponent
{
	GENERATED_BODY()

public:
	UBuggyWheel();

	void Mount(const FBuggyCornerSpec& Spec, UStaticMeshComponent* TyrePart, UStaticMeshComponent* Knuckle, const TArray<UBuggyLink*>& Links);
	/** Gives the corner its hub body, hung at ride height and joined to the chassis; at the start of play. */
	void Hang(UPrimitiveComponent* Chassis);
	void SetSprungMass(double Kilograms) { SprungMass = Kilograms; }

	/** Updates steering angle before probing and keeps tyre tread stretch world-fixed. */
	void SetSteer(double Steer);
	void Probe(const FChassisState& State, const FCollisionQueryParams& Params);
	/** Anti-roll bar force on this hub for the coming step; positive pushes the hub down and the chassis up. */
	void SetBar(double Newtons) { Hub.Bar = Newtons; }
	/** Pushes the hub and the chassis apart with the strut, the hub with the tyre, the chassis with the ground across it. */
	void Spring(const FChassisState& State, double DeltaTime, FChassisForces& Forces);
	/** Applies tyre tread contact grip to the chassis and returns the longitudinal tread force (N). */
	double ContactForce(const FChassisState& State, double DeltaTime, FChassisForces& Forces, bool bCrawler = false);
	/** Advances this wheel's free spin from its own drive and brake command. */
	void Turn(const FWheelCommand& Order, double Along, double DeltaTime);
	/** Applies wheel rotational recoil torque and advances visual spin angle. */
	void FinishSpin(const FChassisState& State, double DeltaTime, FChassisForces& Forces);

	/** Station in actor space, cm. */
	FVector Station() const;
	FVector StationWorld(const FChassisState& State) const;
	/** Hub centre at ride height in actor space, cm. */
	FVector HubRest() const;
	double GetHubMass() const { return Setup.HubMass; }
	bool IsFront() const { return bFront; }
	bool IsGrounded() const { return bGrounded; }
	FVector GetContact() const { return Contact; }
	/** How far the hub hangs below the top of its travel, m. */
	double GetDrop() const { return Hub.Drop; }
	double GetRadius() const { return Setup.Radius; }
	double GetInertia() const { return Setup.Inertia; }
	double GetRollTorque() const { return Setup.RollingResistance * Load * Setup.Radius; }
	double GetSteerDeg() const { return SteerDeg; }
	/** Tread speed of the spinning wheel, m/s. */
	double GetRimSpeed() const { return Tyre.Spin * Setup.Radius; }
	double GetSpin() const { return Tyre.Spin; }
	void SetSpin(double NewSpin) { Tyre.Spin = NewSpin; }
	/** Stops the wheel and puts the hub back at ride height, after the chassis was teleported. */
	void Rest();

	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

private:
	FVector Heading(const FChassisState& State) const;
	void Measure(const FChassisState& State, const FVector& Top, double Lean);
	FVector2D Tread(const FChassisState& State, double DeltaTime, FChassisForces& Forces, bool bCrawler);
	void Recoil(const FChassisState& State, double DeltaTime, FChassisForces& Forces);
	void Pose();

	UPROPERTY(EditAnywhere, Category = "Wheel")
	FWheelSetup Setup;

	UPROPERTY(VisibleAnywhere, Category = "Wheel")
	bool bFront = true;

	UPROPERTY(Transient)
	TObjectPtr<UStaticMeshComponent> TyreMesh;

	UPROPERTY(Transient)
	TObjectPtr<UStaticMeshComponent> KnuckleMesh;

	UPROPERTY(Transient)
	TArray<TObjectPtr<UBuggyLink>> Linkage;

	UPROPERTY(Transient)
	TObjectPtr<UHubBody> HubBody;

	FQuat TyreRest = FQuat::Identity;
	FQuat KnuckleRest = FQuat::Identity;
	double SprungMass = 150.0;

	// Physics step results, read by the game thread for posing.
	bool bGrounded = false;
	double Reach = 0.0;
	double Load = 0.0;
	double SteerDeg = 0.0;
	double SpinDeg = 0.0;
	FTyre Tyre;
	FTyreProbe Touch;
	FWheelHub Hub;
	FWishbone Wishbone;
	FFreeBody Unsprung;
	FFreeBody Ground;
	FVector Contact = FVector::ZeroVector;
	FVector Normal = FVector::UpVector;
	/** The spinning wheel's angular momentum after the last step, world, kg m^2/s. */
	FVector Spun = FVector::ZeroVector;
};
