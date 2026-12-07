#pragma once

#include "CoreMinimal.h"
#include "Features/Buggy/ChassisState.h"

class UPrimitiveComponent;

/** A free rigid body the buggy works against for one physics step: a hub riding its strut, or a log, crate or drum
 *  under a tyre. Reads how it moves and pushes it as hard as it pushes back. Static ground binds to nothing. */
struct FFreeBody
{
	/** Finds the moving body behind the component for this physics step. */
	void Bind(UPrimitiveComponent* Component);
	bool IsBound() const { return Handle != nullptr; }
	/** Centre of mass, world metres. */
	FVector Centre() const { return State.Com; }
	/** Velocity of the body at a world point, m/s; zero when nothing is bound. */
	FVector Velocity(const FVector& Point) const;
	/** Force in newtons at a world point in metres. */
	void Push(const FVector& Force, const FVector& Point) const;

private:
	Chaos::FRigidBodyHandle_Internal* Handle = nullptr;
	FChassisState State;
};
