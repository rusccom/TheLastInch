#include "Features/Buggy/Tyre.h"

#include "Features/Buggy/WheelCommand.h"
#include "Features/Buggy/WheelSetup.h"

FVector2D FTyre::Grip(const FWheelSetup& Setup, const FVector2D& Velocity, double Load, double DeltaTime, bool bCrawler)
{
	const FVector2D Slip(Velocity.X - Spin * Setup.Radius, Velocity.Y);
	const double Length = Setup.RelaxationLength;
	const double Stiffness = Setup.Stiffness * Load / Length;
	const FVector2D Before = Tread;
	// Implicit relaxation: stable at any speed, and at rest the bristles hold like static friction.
	Tread = (Tread - Slip * DeltaTime) / (1.0 + FMath::Abs(Velocity.X) / Length * DeltaTime);
	FVector2D Force = Tread * Stiffness + (Tread - Before) * (Setup.TreadDamping / DeltaTime);
	const double Rolling = FMath::Max(FMath::Abs(Velocity.X), (double)Setup.SlipFloor);
	const double GripMu = bCrawler ? double(Setup.CrawlFriction) : Friction(Setup, Slip.Size() / Rolling);
	const double Limit = GripMu * Load;
	if (Force.SizeSquared() > Limit * Limit)
	{
		Force = Force.GetSafeNormal() * Limit;
		Tread = Force / Stiffness;
	}
	return Force;
}

void FTyre::Turn(const FWheelSetup& Setup, const FWheelCommand& Order, double Along, double Load, double DeltaTime)
{
	Spin += (Order.DriveTorque - Along * Setup.Radius) / Setup.Inertia * DeltaTime;
	const double Hold = Order.BrakeTorque + Setup.RollingResistance * Load * Setup.Radius;
	Spin = FMath::Sign(Spin) * FMath::Max(FMath::Abs(Spin) - Hold / Setup.Inertia * DeltaTime, 0.0);
}

void FTyre::Steer(double DeltaRad)
{
	if (FMath::Abs(DeltaRad) < 1e-6)
	{
		return;
	}
	double S = 0.0, C = 1.0;
	FMath::SinCos(&S, &C, DeltaRad);
	Tread = FVector2D(C * Tread.X + S * Tread.Y, -S * Tread.X + C * Tread.Y);
}

void FTyre::Rest()
{
	Spin = 0.0;
	Tread = FVector2D::ZeroVector;
}

double FTyre::Friction(const FWheelSetup& Setup, double Slip)
{
	const double Past = FMath::Max(Slip - Setup.PeakSlip, 0.0);
	return Setup.SlideFriction + (Setup.PeakFriction - Setup.SlideFriction) * FMath::Exp(-Past / Setup.SlipFade);
}
