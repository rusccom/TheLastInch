#pragma once

#include "CoreMinimal.h"

class UBuggyWheel;
class UPrimitiveComponent;

/** Where the buggy's mass sits. The hubs hang at their own corners, so the chassis balances what is left: together
 *  they put the whole buggy's centre of mass at the rig's chosen point, and each spring carries its share of the chassis. */
struct FBuggyBalance
{
	/** Whole: the whole buggy's centre of mass in actor space, cm. */
	static void Settle(UPrimitiveComponent& Hull, const FVector& Whole, const TArray<UBuggyWheel*>& Wheels);

private:
	static FVector ChassisCentre(const UPrimitiveComponent& Hull, const FVector& Whole, const TArray<UBuggyWheel*>& Wheels);
	static void ShareWeight(double Mass, double ComX, const TArray<UBuggyWheel*>& Wheels);
};
