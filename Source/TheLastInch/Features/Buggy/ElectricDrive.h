#pragma once

#include "CoreMinimal.h"
#include "Features/Buggy/WheelCommand.h"
#include "ElectricDrive.generated.h"

class UBuggyWheel;
struct FBuggyInput;

/** Four hub motors on one pedal, each torqued by its own wheel's speed: constant torque, then constant power
 *  up to the speed limit, regen when coasting. Friction brakes when the pedal opposes the motion, no ABS;
 *  the handbrake grabs the rear wheels; an empty buggy stands on its parking brake. */
USTRUCT(BlueprintType)
struct FElectricDrive
{
	GENERATED_BODY()

	/** Motor and brake torque of one wheel; Speed is the buggy's forward speed (m/s). */
	FWheelCommand Wheel(const FBuggyInput& Input, double Speed, const UBuggyWheel& Station) const;
	/** Friction and handbrake torque on one wheel (N m). */
	double WheelBrake(const FBuggyInput& Input, double Speed, const UBuggyWheel& Station) const;
	/** Smoothly updates and returns the locked 4x4 target rim speed (m/s). */
	double StepCrawl(const FBuggyInput& Input, double Speed, double DeltaTime);
	/** True when brakes or parking hold override crawl drive. */
	bool IsCrawlBraking(const FBuggyInput& Input, double Speed) const;
	/** Closed-loop locked-shaft torque (N m) holding TargetSpin up to full LockTorque. */
	double CrawlTorque(double TargetSpin, double ShaftSpin, double ResistTorque, double TotalInertia) const;
	void SyncCrawl(double Speed) { CrawlSpeed = Speed; }

private:
	double Braking(double Throttle, double Speed) const;
	/** Total torque of the motors (N m) if every wheel turned at this rim speed (m/s). */
	double Motor(double Throttle, double RimSpeed, double Radius) const;

	/** All four motors from standstill: about 0.45 g on flat ground, short of what the tyres hold, so a launch doesn't spin them. */
	UPROPERTY(EditAnywhere, Category = "Drive", meta = (Units = "NewtonMeters"))
	float PeakTorque = 1600.f;

	/** W; the pull starts to fade past about 45 km/h. */
	UPROPERTY(EditAnywhere, Category = "Drive")
	float Power = 40000.f;

	/** 75 km/h. */
	UPROPERTY(EditAnywhere, Category = "Drive", meta = (Units = "MetersPerSecond"))
	float TopSpeed = 21.f;

	/** 23 km/h. */
	UPROPERTY(EditAnywhere, Category = "Drive", meta = (Units = "MetersPerSecond"))
	float ReverseSpeed = 6.5f;

	/** 4x4 low-range diff-lock crawler peak torque (N m) across all four locked wheels. */
	UPROPERTY(EditAnywhere, Category = "Drive", meta = (Units = "NewtonMeters"))
	float LockTorque = 16000.f;

	/** 4x4 low-range crawler top speed (~9 km/h). */
	UPROPERTY(EditAnywhere, Category = "Drive", meta = (Units = "MetersPerSecond"))
	float LockTopSpeed = 2.5f;

	/** 4x4 low-range crawler reverse speed (~5.4 km/h). */
	UPROPERTY(EditAnywhere, Category = "Drive", meta = (Units = "MetersPerSecond"))
	float LockReverseSpeed = 1.5f;

	/** Smooth launch ramp in 4x4 lock (m/s^2) so flat starts roll away without wheelspin. */
	UPROPERTY(EditAnywhere, Category = "Drive")
	float LockAccel = 1.6f;

	/** Smooth crawler engine-braking deceleration (m/s^2) on lift-off or downshift. */
	UPROPERTY(EditAnywhere, Category = "Drive")
	float LockDecel = 4.5f;

	UPROPERTY(EditAnywhere, Category = "Drive", meta = (Units = "NewtonMeters"))
	float RegenTorque = 420.f;

	/** All four friction brakes at full pedal. */
	UPROPERTY(EditAnywhere, Category = "Drive", meta = (Units = "NewtonMeters"))
	float BrakeTorque = 7600.f;

	/** Each rear wheel. */
	UPROPERTY(EditAnywhere, Category = "Drive", meta = (Units = "NewtonMeters"))
	float HandbrakeTorque = 3000.f;

	double CrawlSpeed = 0.0;
};
