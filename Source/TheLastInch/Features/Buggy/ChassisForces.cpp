#include "Features/Buggy/ChassisForces.h"

#include "Features/Buggy/ChassisState.h"
#include "PhysicsProxy/SingleParticlePhysicsProxy.h"

void FChassisForces::AddAt(const FVector& WorldForce, const FVector& WorldPoint, const FChassisState& State)
{
	Force += WorldForce;
	Torque += (WorldPoint - State.Com) ^ WorldForce;
}

void FChassisForces::Apply(Chaos::FRigidBodyHandle_Internal& Body) const
{
	// Unreal units: kg cm / s^2 and kg cm^2 / s^2.
	Body.AddForce(Force * 100.0);
	Body.AddTorque(Torque * 10000.0);
}
