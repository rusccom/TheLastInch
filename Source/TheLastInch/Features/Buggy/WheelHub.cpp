#include "Features/Buggy/WheelHub.h"

#include "Features/Buggy/WheelSetup.h"

FHubPush FWheelHub::Step(const FWheelSetup& Setup, double Touch, double Lean, double Preload, double DeltaTime) const
{
	// Forces on the hub down the strut, linear over the step: spring, bump stop, tyre carcass/rim, gravity.
	const double Coil = Seat(Setup, Preload);
	const bool bSeated = Coil - Setup.Spring * Drop > 0.0;
	const bool bBump = Drop < 0.0;
	const bool bTyre = TyreActive(Setup, Touch, Lean);
	const bool bRim = RimActive(Setup, Touch, Lean);
	const double Stiff = (bSeated ? Setup.Spring : 0.0) + (bBump ? Setup.BumpStop : 0.0)
		+ ((bTyre ? Setup.TyreRate : 0.0) + (bRim ? Setup.RimStop : 0.0)) * Lean * Lean;
	const double Damp = Setup.Damper + (bBump ? Setup.BumpDamper : 0.0)
		+ ((bTyre ? Setup.TyreDamper : 0.0) + (bRim ? Setup.RimDamper : 0.0)) * Lean * Lean;
	const double Push = Bar + (bSeated ? Coil : 0.0) + Setup.HubMass * Sag + TyrePush(Setup, Touch, Lean);
	const double Step = DeltaTime / Setup.HubMass;
	const double Next = (Rate + Step * (Push - Stiff * Drop)) / (1.0 + Step * Damp + Step * DeltaTime * Stiff);
	const double End = Drop + Next * DeltaTime;
	return {Strut(Setup, Preload, End, Next), Tyre(Setup, Touch, Lean, End, Next)};
}

bool FWheelHub::TyreActive(const FWheelSetup& Setup, double Touch, double Lean) const
{
	const double Squish = (Drop - Touch) * Lean;
	const double Speed = Lean * Rate + GroundBias;
	return Lean > 0.0 && Squish > 0.0 && Setup.TyreRate * Squish + Setup.TyreDamper * Speed > 0.0;
}

bool FWheelHub::RimActive(const FWheelSetup& Setup, double Touch, double Lean) const
{
	const double Excess = (Drop - Touch) * Lean - Setup.Sidewall;
	const double Speed = Lean * Rate + GroundBias;
	return Lean > 0.0 && Excess > 0.0 && Setup.RimStop * Excess + Setup.RimDamper * Speed > 0.0;
}

double FWheelHub::TyrePush(const FWheelSetup& Setup, double Touch, double Lean) const
{
	const bool bTyre = TyreActive(Setup, Touch, Lean);
	const bool bRim = RimActive(Setup, Touch, Lean);
	const double Carcass = bTyre ? Setup.TyreRate * Lean * Touch - Setup.TyreDamper * GroundBias : 0.0;
	const double Rim = bRim ? Setup.RimStop * (Lean * Touch + Setup.Sidewall) - Setup.RimDamper * GroundBias : 0.0;
	return (Carcass + Rim) * Lean;
}

double FWheelHub::Tyre(const FWheelSetup& Setup, double Touch, double Lean, double End, double Next) const
{
	const double Squish = (End - Touch) * Lean;
	if (Lean <= 0.0 || Squish <= 0.0)
	{
		return 0.0;
	}
	const double Speed = Lean * Next + GroundBias;
	const double Carcass = FMath::Max(Setup.TyreRate * Squish + Setup.TyreDamper * Speed, 0.0);
	const double Excess = Squish - Setup.Sidewall;
	const double Rim = Excess > 0.0 ? FMath::Max(Setup.RimStop * Excess + Setup.RimDamper * Speed, 0.0) : 0.0;
	return -Lean * (Carcass + Rim);
}

double FWheelHub::Strut(const FWheelSetup& Setup, double Preload, double End, double Next) const
{
	const double Coil = FMath::Max(Seat(Setup, Preload) - Setup.Spring * End, 0.0);
	const double Bump = End < 0.0 ? FMath::Max(Setup.BumpStop * -End - Setup.BumpDamper * Next, 0.0) : 0.0;
	return Bar + Coil + Bump - Setup.Damper * Next;
}

double FWheelHub::Seat(const FWheelSetup& Setup, double Preload)
{
	// The coil carries Preload with the hub at ride height, Target of the travel down.
	return Preload + Setup.Spring * Setup.Target * Setup.Travel;
}
