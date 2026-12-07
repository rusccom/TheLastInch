#include "Features/Buggy/SteeringRack.h"

double FSteeringRack::Step(double Input, double Speed, double DeltaTime)
{
	const double SafeSpeed = FMath::Max(FMath::Abs(Speed), 1.0);
	const double SpeedLock = FMath::RadiansToDegrees(FMath::Atan(2.27 * 8.5 / (SafeSpeed * SafeSpeed)));
	const double Limit = FMath::Clamp(SpeedLock, double(MinLock), double(Lock));
	const double Target = FMath::Clamp(Input, -1.0, 1.0) * Limit;
	const bool bLettingGo = FMath::Abs(Target) < FMath::Abs(Angle) || Target * Angle < 0.0;
	Angle = FMath::FInterpConstantTo(Angle, Target, DeltaTime, bLettingGo ? ReturnRate : TurnRate);
	return Angle;
}
