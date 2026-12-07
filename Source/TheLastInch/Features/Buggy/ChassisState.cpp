#include "Features/Buggy/ChassisState.h"

#include "PhysicsProxy/SingleParticlePhysicsProxy.h"

FChassisState FChassisState::Read(const Chaos::FRigidBodyHandle_Internal& Body)
{
	FChassisState State;
	const FQuat Rotation(Body.R());
	State.Pose = FTransform(Rotation, FVector(Body.X()) / 100.0);
	State.Com = State.Pose.TransformPosition(FVector(Body.CenterOfMass()) / 100.0);
	State.Velocity = FVector(Body.V()) / 100.0;
	State.Spin = FVector(Body.W());
	State.Mass = Body.M();
	return State;
}

FVector FChassisState::PointVelocity(const FVector& Point) const
{
	return Velocity + (Spin ^ (Point - Com));
}

FVector FChassisState::WorldPoint(const FVector& LocalCm) const
{
	return Pose.TransformPosition(LocalCm / 100.0);
}

FVector FChassisState::Local(const FVector& WorldDirection) const
{
	return Pose.InverseTransformVectorNoScale(WorldDirection);
}
