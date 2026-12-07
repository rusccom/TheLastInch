#include "Features/Buggy/AntiRoll.h"

#include "Features/Buggy/BuggyWheel.h"

void FAntiRoll::Apply(UBuggyWheel& Left, UBuggyWheel& Right) const
{
	const double Twist = (Left.GetDrop() - Right.GetDrop()) * Stiffness;
	Left.SetBar(-Twist);
	Right.SetBar(Twist);
}
