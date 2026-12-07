#pragma once

#include "CoreMinimal.h"

/** Driver input sampled on the game thread and consumed by the physics steps. */
struct FBuggyInput
{
	float Steer = 0.f;
	float Throttle = 0.f;
	bool bHandbrake = false;
	bool bDiffLock = false;
	bool bOccupied = false;
};
