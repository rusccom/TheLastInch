#include "Features/Buggy/ElectricDrive.h"

#include "Features/Buggy/BuggyInput.h"
#include "Features/Buggy/BuggyWheel.h"

namespace
{
	// Shares of the total torque per wheel: rear-biased drive, front-biased brakes.
	constexpr double FrontDrive = 0.225;
	constexpr double RearDrive = 0.275;
	constexpr double FrontBrake = 0.3;
	constexpr double RearBrake = 0.2;
}

FWheelCommand FElectricDrive::Wheel(const FBuggyInput& Input, double Speed, const UBuggyWheel& Station) const
{
	const bool bFront = Station.IsFront();
	const double Brake = Input.bOccupied ? Braking(Input.Throttle, Speed) : BrakeTorque;
	const double Throttle = Input.bOccupied && Brake <= 0.0 ? Input.Throttle : 0.0;
	const double Share = bFront ? FrontDrive : RearDrive;
	FWheelCommand Order;
	Order.DriveTorque = Motor(Throttle, Station.GetRimSpeed(), Station.GetRadius()) * Share;
	Order.BrakeTorque = WheelBrake(Input, Speed, Station);
	return Order;
}

double FElectricDrive::WheelBrake(const FBuggyInput& Input, double Speed, const UBuggyWheel& Station) const
{
	const bool bFront = Station.IsFront();
	const double Brake = Input.bOccupied ? Braking(Input.Throttle, Speed) : BrakeTorque;
	const double Hand = Input.bHandbrake && !bFront ? HandbrakeTorque : 0.0;
	return Brake * (bFront ? FrontBrake : RearBrake) + Hand;
}

double FElectricDrive::StepCrawl(const FBuggyInput& Input, double Speed, double DeltaTime)
{
	if (IsCrawlBraking(Input, Speed))
	{
		CrawlSpeed = Speed;
		return CrawlSpeed;
	}
	const double Goal = Input.Throttle > 0.0 ? Input.Throttle * LockTopSpeed : Input.Throttle * LockReverseSpeed;
	const bool bAccelerating = FMath::Abs(Goal) > FMath::Abs(CrawlSpeed) && Goal * CrawlSpeed >= 0.0;
	const double Rate = bAccelerating ? LockAccel : LockDecel;
	CrawlSpeed = FMath::FInterpConstantTo(CrawlSpeed, Goal, DeltaTime, Rate);
	return CrawlSpeed;
}

bool FElectricDrive::IsCrawlBraking(const FBuggyInput& Input, double Speed) const
{
	return !Input.bOccupied || Input.bHandbrake || Braking(Input.Throttle, Speed) > 0.0;
}

double FElectricDrive::CrawlTorque(double TargetSpin, double ShaftSpin, double ResistTorque, double TotalInertia) const
{
	constexpr double Response = 0.02;
	const double Needed = ResistTorque + TotalInertia * (TargetSpin - ShaftSpin) / Response;
	return FMath::Clamp(Needed, -double(LockTorque), double(LockTorque));
}

double FElectricDrive::Braking(double Throttle, double Speed) const
{
	return Speed * Throttle < -0.5 ? BrakeTorque * FMath::Abs(Throttle) : 0.0;
}

double FElectricDrive::Motor(double Throttle, double RimSpeed, double Radius) const
{
	if (FMath::Abs(Throttle) < 0.01)
	{
		return -FMath::Sign(RimSpeed) * RegenTorque * FMath::Clamp(FMath::Abs(RimSpeed) / 1.5, 0.0, 1.0);
	}
	const double Along = FMath::Max(RimSpeed * FMath::Sign(Throttle), 0.0);
	const double Limit = Throttle > 0.0 ? TopSpeed : ReverseSpeed;
	const double Limiter = FMath::Clamp((Limit - Along) / 2.5, 0.0, 1.0);
	const double ConstantPower = Power * Radius / FMath::Max(Along, 0.1);
	return Throttle * FMath::Min<double>(PeakTorque, ConstantPower) * Limiter;
}
