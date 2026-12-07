#include "Features/Buggy/BuggyDynamics.h"

#include "Components/PrimitiveComponent.h"
#include "Features/Buggy/BuggyWheel.h"
#include "Features/Buggy/ChassisForces.h"
#include "Features/Buggy/ChassisState.h"
#include "PhysicsProxy/SingleParticlePhysicsProxy.h"

UBuggyDynamics::UBuggyDynamics()
{
	PrimaryComponentTick.bCanEverTick = false;
	bAutoActivate = true;
}

void UBuggyDynamics::Bind(UPrimitiveComponent* Chassis, const TArray<UBuggyWheel*>& Stations)
{
	Body = Chassis;
	Wheels.Reset();
	Wheels.Append(Stations);
	Query = FCollisionQueryParams(SCENE_QUERY_STAT(BuggyWheel), false, GetOwner());
	SetAsyncPhysicsTickEnabled(true);
}

double UBuggyDynamics::GetWheelbase() const
{
	return Wheels.Num() == 4 ? (Wheels[0]->Station().X - Wheels[2]->Station().X) / 100.0 : 2.27;
}

void UBuggyDynamics::AsyncPhysicsTickComponent(float DeltaTime, float SimTime)
{
	Super::AsyncPhysicsTickComponent(DeltaTime, SimTime);
	if (!Body || Wheels.Num() != 4)
	{
		return;
	}
	FBodyInstanceAsyncPhysicsTickHandle Handle = Body->GetBodyInstanceAsyncPhysicsTickHandle();
	if (!Handle)
	{
		return;
	}
	Chaos::FRigidBodyHandle_Internal& Chassis = *Handle.operator->();
	FChassisForces Forces;
	Step(FChassisState::Read(Chassis), DeltaTime, Forces);
	Forces.Apply(Chassis);
}

void UBuggyDynamics::Step(const FChassisState& State, double DeltaTime, FChassisForces& Forces)
{
	const double Angle = Steering.Step(Input.Steer, State.Velocity.Size2D(), DeltaTime);
	FrontRoll.Apply(*Wheels[0], *Wheels[1]);
	RearRoll.Apply(*Wheels[2], *Wheels[3]);
	if (Input.bDiffLock)
	{
		StepLocked(State, Angle, DeltaTime, Forces);
	}
	else
	{
		StepOpen(State, Angle, DeltaTime, Forces);
	}
	Drag(State, Forces);
}

void UBuggyDynamics::StepOpen(const FChassisState& State, double Angle, double DeltaTime, FChassisForces& Forces)
{
	const double Speed = State.Local(State.Velocity).X;
	Drive.SyncCrawl(Speed);
	for (UBuggyWheel* Wheel : Wheels)
	{
		const FWheelCommand Order = Drive.Wheel(Input, Speed, *Wheel);
		const double Along = ContactWheel(*Wheel, State, Angle, DeltaTime, Forces);
		Wheel->Turn(Order, Along, DeltaTime);
		Wheel->FinishSpin(State, DeltaTime, Forces);
	}
}

void UBuggyDynamics::StepLocked(const FChassisState& State, double Angle, double DeltaTime, FChassisForces& Forces)
{
	const double Speed = State.Local(State.Velocity).X;
	const double TargetRim = Drive.StepCrawl(Input, Speed, DeltaTime);
	double Spin = 0.0, Resist = 0.0, Roll = 0.0, Brake = 0.0, Inertia = 0.0;
	for (UBuggyWheel* Wheel : Wheels)
	{
		const double Ratio = WheelRatio(*Wheel, Angle);
		const double Along = ContactWheel(*Wheel, State, Angle, DeltaTime, Forces);
		Spin += Wheel->GetSpin() * Wheel->GetInertia() * Ratio;
		Resist += Along * Wheel->GetRadius() * Ratio;
		Roll += Wheel->GetRollTorque() * Ratio;
		Brake += Drive.WheelBrake(Input, Speed, *Wheel) * Ratio;
		Inertia += Wheel->GetInertia() * Ratio * Ratio;
	}
	const double Shaft = Spin / Inertia;
	const double Dir = FMath::Abs(Shaft) > 1e-4 ? FMath::Sign(Shaft) : FMath::Sign(TargetRim);
	const double Motor = Drive.IsCrawlBraking(Input, Speed) ? 0.0 : Drive.CrawlTorque(TargetRim / Wheels[0]->GetRadius(), Shaft, Resist + Roll * Dir, Inertia);
	const double Next = Shaft + (Motor - Resist) / Inertia * DeltaTime;
	ApplyShaftSpin(State, Angle, FMath::Sign(Next) * FMath::Max(FMath::Abs(Next) - (Brake + Roll) / Inertia * DeltaTime, 0.0), DeltaTime, Forces);
}

double UBuggyDynamics::ContactWheel(UBuggyWheel& Wheel, const FChassisState& State, double Angle, double DeltaTime, FChassisForces& Forces)
{
	Wheel.SetSteer(SteerAngle(Wheel, Angle));
	Wheel.Probe(State, Query);
	Wheel.Spring(State, DeltaTime, Forces);
	return Wheel.ContactForce(State, DeltaTime, Forces, Input.bDiffLock);
}

void UBuggyDynamics::ApplyShaftSpin(const FChassisState& State, double Angle, double Spin, double DeltaTime, FChassisForces& Forces)
{
	for (UBuggyWheel* Wheel : Wheels)
	{
		Wheel->SetSpin(Spin * WheelRatio(*Wheel, Angle));
		Wheel->FinishSpin(State, DeltaTime, Forces);
	}
}

void UBuggyDynamics::Drag(const FChassisState& State, FChassisForces& Forces) const
{
	constexpr double AirDensity = 1.2;
	Forces.Force -= State.Velocity * (State.Velocity.Size() * 0.5 * AirDensity * DragArea);
}

double UBuggyDynamics::SteerAngle(const UBuggyWheel& Wheel, double Angle) const
{
	// Ackermann: the inner front wheel turns tighter around the common turning centre.
	if (FMath::Abs(Angle) < 0.1)
	{
		return Angle;
	}
	const double Base = GetWheelbase();
	const double Radius = Base / FMath::Tan(FMath::DegreesToRadians(FMath::Abs(Angle)));
	const double Side = FMath::Sign(Angle) * Wheel.Station().Y / 100.0;
	return FMath::Sign(Angle) * FMath::RadiansToDegrees(FMath::Atan(Base / (Radius - Side)));
}

double UBuggyDynamics::WheelRatio(const UBuggyWheel& Wheel, double Angle) const
{
	if (FMath::Abs(Angle) < 0.1)
	{
		return 1.0;
	}
	const double Base = GetWheelbase();
	const double Radius = Base / FMath::Tan(FMath::DegreesToRadians(FMath::Abs(Angle)));
	const double Track = Radius - FMath::Sign(Angle) * Wheel.Station().Y / 100.0;
	const double Front = Wheel.IsFront() ? Base : 0.0;
	return FMath::Sqrt(Front * Front + Track * Track) / FMath::Sqrt(Base * Base * 0.25 + Radius * Radius);
}
