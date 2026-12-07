#include "Features/Buggy/BuggyWheel.h"

#include "Components/StaticMeshComponent.h"
#include "Engine/World.h"
#include "Features/Buggy/BuggyCornerSpec.h"
#include "Features/Buggy/BuggyLink.h"
#include "Features/Buggy/ChassisForces.h"
#include "Features/Buggy/ChassisState.h"
#include "Features/Buggy/HubBody.h"
#include "Features/Buggy/WheelCommand.h"

UBuggyWheel::UBuggyWheel()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.TickGroup = TG_PostPhysics;
	bTickInEditor = false;
}

void UBuggyWheel::Mount(const FBuggyCornerSpec& Spec, UStaticMeshComponent* TyrePart, UStaticMeshComponent* Knuckle, const TArray<UBuggyLink*>& Links)
{
	bFront = Spec.bFront;
	Wishbone.Bind(Spec);
	SetRelativeLocation(Spec.Hub + FVector(0.0, 0.0, Setup.Target * Setup.Travel * 100.0));
	Reach = Setup.Target * Setup.Travel;
	TyreMesh = TyrePart;
	KnuckleMesh = Knuckle;
	TyreRest = Spec.Wheel.Rotation;
	KnuckleRest = Spec.Upright.Rotation;
	Linkage.Reset();
	for (int32 Index = 0; Index < Links.Num(); ++Index)
	{
		Links[Index]->Bind(Spec.Links[Index], Spec.Hub, Wishbone.GetLowerPivot());
		Linkage.Add(Links[Index]);
	}
	Pose();
}

FVector UBuggyWheel::Station() const
{
	const USceneComponent* Frame = GetAttachParent();
	return Frame ? Frame->GetRelativeTransform().TransformPosition(GetRelativeLocation()) : GetRelativeLocation();
}

FVector UBuggyWheel::StationWorld(const FChassisState& State) const
{
	return State.WorldPoint(Station());
}

FVector UBuggyWheel::HubRest() const
{
	return Station() - FVector(0.0, 0.0, Setup.Target * Setup.Travel * 100.0);
}

void UBuggyWheel::Hang(UPrimitiveComponent* Chassis)
{
	HubBody = NewObject<UHubBody>(GetOwner(), *(GetName() + TEXT("Hub")));
	HubBody->Hang(Chassis, GetComponentTransform(), Setup);
}

void UBuggyWheel::Rest()
{
	Tyre.Rest();
	Spun = FVector::ZeroVector;
	if (HubBody)
	{
		HubBody->Place(GetComponentTransform(), Setup.Target * Setup.Travel);
	}
}

FVector UBuggyWheel::Heading(const FChassisState& State) const
{
	return FQuat(State.Up(), FMath::DegreesToRadians(SteerDeg)).RotateVector(State.Forward());
}

void UBuggyWheel::Probe(const FChassisState& State, const FCollisionQueryParams& Params)
{
	const FTransform Top(FRotationMatrix::MakeFromXZ(Heading(State), State.Up()).ToQuat(), StationWorld(State));
	Touch.Sweep(*GetWorld(), Top, Setup, Params);
	bGrounded = Touch.bHit;
	Reach = Touch.Reach;
	Contact = Touch.Contact;
	Normal = Touch.Normal;
	Ground.Bind(Touch.Component);
}

void UBuggyWheel::Spring(const FChassisState& State, double DeltaTime, FChassisForces& Forces)
{
	// The tyre stands on the ground along the contact normal: the part along the strut lifts the hub, which the spring
	// holds against the chassis; the arms take the rest straight into the chassis, so an edge in front pushes back too.
	Load = 0.0;
	Unsprung.Bind(HubBody);
	if (!Unsprung.IsBound())
	{
		return;
	}
	const FVector Up = State.Up();
	const FVector Top = StationWorld(State);
	const double Lean = bGrounded ? FMath::Max(Normal | Up, 0.0) : 0.0;
	Measure(State, Top, Lean);
	const FHubPush Push = Hub.Step(Setup, Reach, Lean, SprungMass * 9.81, DeltaTime);
	Load = Lean > 0.0 ? -Push.Tyre / Lean : 0.0;
	Forces.AddAt(Up * Push.Strut, Top, State);
	Forces.AddAt((Normal - Up * Lean) * Load, Unsprung.Centre(), State);
	Unsprung.Push(-Up * (Push.Strut + Push.Tyre), Unsprung.Centre());
}

void UBuggyWheel::Measure(const FChassisState& State, const FVector& Top, double Lean)
{
	const FVector Up = State.Up();
	const FVector HubVelocity = Unsprung.Velocity(Unsprung.Centre());
	Hub.Drop = (Top - Unsprung.Centre()) | Up;
	Hub.Rate = (State.PointVelocity(Top) - HubVelocity) | Up;
	Hub.Sag = 9.81 * Up.Z;
	Hub.GroundBias = Lean > 0.0 ? ((Ground.Velocity(Contact) - HubVelocity) | Normal) - Lean * Hub.Rate : 0.0;
}

void UBuggyWheel::SetSteer(double Steer)
{
	const double Next = bFront ? Steer : 0.0;
	Tyre.Steer(FMath::DegreesToRadians(Next - SteerDeg));
	SteerDeg = Next;
}

double UBuggyWheel::ContactForce(const FChassisState& State, double DeltaTime, FChassisForces& Forces, bool bCrawler)
{
	if (bGrounded && Load > 0.0)
	{
		return Tread(State, DeltaTime, Forces, bCrawler).X;
	}
	Tyre.Lift();
	return 0.0;
}

void UBuggyWheel::Turn(const FWheelCommand& Order, double Along, double DeltaTime)
{
	Tyre.Turn(Setup, Order, Along, Load, DeltaTime);
}

void UBuggyWheel::FinishSpin(const FChassisState& State, double DeltaTime, FChassisForces& Forces)
{
	Recoil(State, DeltaTime, Forces);
	SpinDeg = FMath::Fmod(SpinDeg + FMath::RadiansToDegrees(Tyre.Spin) * DeltaTime, 360.0);
}

void UBuggyWheel::Recoil(const FChassisState& State, double DeltaTime, FChassisForces& Forces)
{
	// Whatever spins the wheel up or down, or turns its axle, the upright gives it: the motor's and the brake's reaction,
	// and the spinning wheel's resistance to being steered or carried round. The upright can't turn on its strut, so it
	// all lands on the chassis. The tyre's own pull on the ground is already in the chassis through the contact.
	const FVector Momentum = (State.Up() ^ Heading(State)) * (Setup.Inertia * Tyre.Spin);
	Forces.Torque -= (Momentum - Spun) / DeltaTime;
	Spun = Momentum;
}

FVector2D UBuggyWheel::Tread(const FChassisState& State, double DeltaTime, FChassisForces& Forces, bool bCrawler)
{
	// The tread grips in the contact plane, slipping against the surface it stands on; that surface is pushed back.
	// The pull's share along the strut goes through the hub and its spring, the rest through the arms.
	const FVector Along = Heading(State);
	const FVector Ahead = (Along - Normal * (Along | Normal)).GetSafeNormal();
	const FVector Side = Normal ^ Ahead;
	const FVector Velocity = State.PointVelocity(Contact) - Ground.Velocity(Contact);
	const FVector2D Force = Tyre.Grip(Setup, FVector2D(Velocity | Ahead, Velocity | Side), Load, DeltaTime, bCrawler);
	const FVector Pull = Ahead * Force.X + Side * Force.Y;
	const FVector Lift = State.Up() * (Pull | State.Up());
	Forces.AddAt(Pull, Contact, State);
	Forces.AddAt(-Lift, Unsprung.Centre(), State);
	Unsprung.Push(Lift, Unsprung.Centre());
	Ground.Push(-(Normal * Load + Pull), Contact);
	return Force;
}

void UBuggyWheel::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
	Pose();
}

void UBuggyWheel::Pose()
{
	if (!TyreMesh || !KnuckleMesh)
	{
		return;
	}
	const double RestDrop = Setup.Target * Setup.Travel;
	const double Drop = HubBody ? ((GetComponentLocation() - HubBody->GetComponentLocation()) | GetUpVector()) / 100.0 : RestDrop;
	const double LiftCm = (RestDrop - FMath::Clamp(Drop, 0.0, (double)Setup.Travel)) * 100.0;
	FVector Centre;
	FQuat Camber, LowerSwing;
	Wishbone.Solve(LiftCm, Centre, Camber, LowerSwing);
	const FQuat Steer(FVector::UpVector, FMath::DegreesToRadians(SteerDeg));
	const FQuat Spin(FVector::RightVector, FMath::DegreesToRadians(SpinDeg));
	TyreMesh->SetRelativeLocationAndRotation(Centre, Camber * Steer * Spin * TyreRest);
	KnuckleMesh->SetRelativeLocationAndRotation(Centre, Camber * Steer * KnuckleRest);
	for (UBuggyLink* Link : Linkage)
	{
		Link->Follow(Centre, Camber, Steer, LowerSwing);
	}
}
