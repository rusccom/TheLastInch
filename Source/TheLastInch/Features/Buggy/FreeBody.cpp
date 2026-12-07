#include "Features/Buggy/FreeBody.h"

#include "Components/PrimitiveComponent.h"
#include "Features/Buggy/ChassisForces.h"
#include "PhysicsProxy/SingleParticlePhysicsProxy.h"

void FFreeBody::Bind(UPrimitiveComponent* Component)
{
	Handle = nullptr;
	if (!Component)
	{
		return;
	}
	FBodyInstanceAsyncPhysicsTickHandle Body = Component->GetBodyInstanceAsyncPhysicsTickHandle();
	Chaos::FRigidBodyHandle_Internal* Found = Body ? Body.operator->() : nullptr;
	const bool bMoving = Found && (Found->ObjectState() == Chaos::EObjectStateType::Dynamic || Found->ObjectState() == Chaos::EObjectStateType::Sleeping);
	if (bMoving)
	{
		Handle = Found;
		State = FChassisState::Read(*Handle);
	}
}

FVector FFreeBody::Velocity(const FVector& Point) const
{
	return Handle ? State.PointVelocity(Point) : FVector::ZeroVector;
}

void FFreeBody::Push(const FVector& Force, const FVector& Point) const
{
	if (!Handle)
	{
		return;
	}
	FChassisForces Back;
	Back.AddAt(Force, Point, State);
	Back.Apply(*Handle);
}
