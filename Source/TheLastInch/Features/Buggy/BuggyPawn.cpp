#include "Features/Buggy/BuggyPawn.h"

#include "Camera/CameraComponent.h"
#include "Components/BoxComponent.h"
#include "Components/StaticMeshComponent.h"
#include "EnhancedInputSubsystems.h"
#include "EnhancedPlayerInput.h"
#include "Engine/Engine.h"
#include "Engine/LocalPlayer.h"
#include "Features/Buggy/BuggyBalance.h"
#include "Features/Buggy/BuggyControls.h"
#include "Features/Buggy/BuggyDynamics.h"
#include "Features/Buggy/BuggyLink.h"
#include "Features/Buggy/BuggyRig.h"
#include "Features/Buggy/BuggyWheel.h"
#include "Features/Buggy/WheelDust.h"
#include "Features/Camera/TrailCamera.h"
#include "Features/Foliage/FoliageBender.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/SpringArmComponent.h"
#include "Materials/MaterialInstanceDynamic.h"

namespace
{
	const TCHAR* const StationNames[] = {TEXT("WheelFL"), TEXT("WheelFR"), TEXT("WheelRL"), TEXT("WheelRR")};
	constexpr double HullHeight = 58.0;     // hull box centre above the rig's ground point, cm
}

ABuggyPawn::ABuggyPawn()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PostPhysics;
	BuildHull();
	BuildCage();
	BuildStations();
	BuildCamera();
}

void ABuggyPawn::BuildHull()
{
	Hull = CreateDefaultSubobject<UBoxComponent>(TEXT("Hull"));
	// The floor pan between the nose and the tail, where the body's underside sits low (measured from SM_BuggyBody).
	// The chassis weighs 430 kg with the cage and panels; the four hubs ride their own bodies, 610 kg in all.
	Hull->SetBoxExtent(FVector(140.0, 68.0, 18.0));
	Hull->SetCollisionProfileName(TEXT("Vehicle"));
	Hull->SetSimulatePhysics(true);
	Hull->SetLinearDamping(0.f);      // air drag and every other loss are modelled by the dynamics
	Hull->SetAngularDamping(0.f);
	Hull->BodyInstance.bUseCCD = true;
	Hull->BodyInstance.bGyroscopicTorqueEnabled = true;   // a tumbling body keeps its angular momentum, not its spin
	RootComponent = Hull;
}

void ABuggyPawn::BuildCage()
{
	Cage = AddPanel(TEXT("Cage"), FVector(-3.0, 0.0, 120.0), FVector(65.5, 61.0, 55.0));
	// Nose and tail panels ride high: the body's underside climbs to 62 cm in front and 45 cm behind.
	Nose = AddPanel(TEXT("Nose"), FVector(160.5, 0.0, 81.0), FVector(20.5, 85.0, 19.0));
	Tail = AddPanel(TEXT("Tail"), FVector(-160.5, 0.0, 70.0), FVector(20.5, 75.0, 25.0));
	Frame = CreateDefaultSubobject<USceneComponent>(TEXT("Frame"));
	Frame->SetupAttachment(Hull);
	Frame->SetRelativeLocation(FVector(0.0, 0.0, -HullHeight));
}

UBoxComponent* ABuggyPawn::AddPanel(FName Name, const FVector& RigCentre, const FVector& Extent)
{
	UBoxComponent* Panel = CreateDefaultSubobject<UBoxComponent>(Name);
	Panel->SetupAttachment(Hull);
	Panel->SetRelativeLocation(RigCentre - FVector(0.0, 0.0, HullHeight));
	Panel->SetBoxExtent(Extent);
	Panel->SetCollisionProfileName(TEXT("Vehicle"));
	return Panel;
}

void ABuggyPawn::BuildStations()
{
	for (int32 Index = 0; Index < 4; ++Index)
	{
		UBuggyWheel* Wheel = CreateDefaultSubobject<UBuggyWheel>(StationNames[Index]);
		Wheel->SetupAttachment(Frame);
		Wheels.Add(Wheel);
	}
	Dynamics = CreateDefaultSubobject<UBuggyDynamics>(TEXT("Dynamics"));
	Dust = CreateDefaultSubobject<UWheelDust>(TEXT("Dust"));
	Bender = CreateDefaultSubobject<UFoliageBender>(TEXT("Bender"));
}

void ABuggyPawn::BuildCamera()
{
	Boom = CreateDefaultSubobject<USpringArmComponent>(TEXT("Boom"));
	Boom->SetupAttachment(Frame);
	Boom->SetUsingAbsoluteLocation(true);
	Boom->SetUsingAbsoluteRotation(true);
	Boom->ProbeSize = 14.f;
	Camera = CreateDefaultSubobject<UCameraComponent>(TEXT("Camera"));
	Camera->SetupAttachment(Boom, USpringArmComponent::SocketName);
	Trail = CreateDefaultSubobject<UTrailCamera>(TEXT("Trail"));
}

void ABuggyPawn::PreRegisterAllComponents()
{
	Super::PreRegisterAllComponents();
	Hull->SetMassOverrideInKg(NAME_None, 300.f, true);
	Cage->SetMassOverrideInKg(NAME_None, 110.f, true);
	Nose->SetMassOverrideInKg(NAME_None, 10.f, true);
	Tail->SetMassOverrideInKg(NAME_None, 10.f, true);
}

void ABuggyPawn::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);
	Dress();
}

void ABuggyPawn::BeginPlay()
{
	Super::BeginPlay();
	if (Parts.Contains(nullptr) || Parts.IsEmpty()) Dress();
	TArray<UBuggyWheel*> Stations(Wheels);
	for (UBuggyWheel* Wheel : Stations) Wheel->Hang(Hull);
	Dynamics->Bind(Hull, Stations);
	Dust->Bind(Stations);
	Bender->Bind(Frame, Stations);
	FBuggyBalance::Settle(*Hull, Frame->GetRelativeTransform().TransformPosition(CentreOfMass), Stations);
	Trail->Follow(Frame, Boom, true);
}

void ABuggyPawn::Dress()
{
	for (UActorComponent* Part : Parts)
	{
		if (Part) Part->DestroyComponent();
	}
	Parts.Reset();
	if (!Rig || Rig->Corners.Num() != Wheels.Num()) return;
	BodyMesh = AddPart<UStaticMeshComponent>(Rig->Body);
	BrakeLight = nullptr;
	Handwheel = AddPart<UStaticMeshComponent>(Rig->Handwheel);
	HandwheelRest = Rig->Handwheel.Rotation;
	Column = (Rig->SteeringAxis - Rig->Handwheel.Location).GetSafeNormal();
	for (int32 Index = 0; Index < Wheels.Num(); ++Index) DressCorner(Rig->Corners[Index], Wheels[Index]);
}

void ABuggyPawn::DressCorner(const FBuggyCornerSpec& Spec, UBuggyWheel* Wheel)
{
	TArray<UBuggyLink*> Links;
	for (const FBuggyLinkSpec& LinkSpec : Spec.Links)
	{
		Links.Add(AddPart<UBuggyLink>(LinkSpec.Part));
	}
	UStaticMeshComponent* Tyre = AddPart<UStaticMeshComponent>(Spec.Wheel);
	Wheel->Mount(Spec, Tyre, AddPart<UStaticMeshComponent>(Spec.Upright), Links);
}

template <class T>
T* ABuggyPawn::AddPart(const FBuggyPart& Part)
{
	T* Mesh = NewObject<T>(this, NAME_None, RF_Transient | RF_TextExportTransient);
	Mesh->CreationMethod = EComponentCreationMethod::UserConstructionScript;
	Mesh->SetupAttachment(Frame);
	Mesh->SetStaticMesh(Part.Mesh);
	Mesh->SetRelativeLocationAndRotation(Part.Location, Part.Rotation);
	Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Mesh->SetCanEverAffectNavigation(false);
	Mesh->RegisterComponent();
	Parts.Add(Mesh);
	return Mesh;
}

void ABuggyPawn::NotifyControllerChanged()
{
	Super::NotifyControllerChanged();
	if (BoundInput.IsValid() && Controls) BoundInput->RemoveMappingContext(Controls->Context);
	BoundInput.Reset();
	const APlayerController* Player = Cast<APlayerController>(Controller);
	UEnhancedInputLocalPlayerSubsystem* Input = Player ? ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(Player->GetLocalPlayer()) : nullptr;
	if (!Input)
	{
		if (!bScripted && Dynamics) ApplyDrive(FBuggyInput{});
		return;
	}
	if (!Controls)
	{
		Controls = NewObject<UBuggyControls>(this);
		Controls->Build();
	}
	Input->AddMappingContext(Controls->Context, 0);
	BoundInput = Input;
}

void ABuggyPawn::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	const APlayerController* Player = Cast<APlayerController>(Controller);
	UEnhancedInputLocalPlayerSubsystem* Input = Player ? ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(Player->GetLocalPlayer()) : nullptr;
	UEnhancedPlayerInput* PlayerInput = Input ? Input->GetPlayerInput() : nullptr;
	if (PlayerInput && Controls && !bScripted)
	{
		ReadPlayer(*PlayerInput);
	}
	TurnHandwheel();
	UpdateLights();
	ShowStatus();
}

void ABuggyPawn::ReadPlayer(UEnhancedPlayerInput& Player)
{
	const bool bLock = Player.GetActionValue(Controls->DiffLock).Get<bool>();
	if (bLock && !bLockHeld) bDiffLock = !bDiffLock;
	bLockHeld = bLock;
	FBuggyInput Drive;
	Drive.Steer = Player.GetActionValue(Controls->Steer).Get<float>();
	Drive.Throttle = Player.GetActionValue(Controls->Throttle).Get<float>();
	Drive.bHandbrake = Player.GetActionValue(Controls->Handbrake).Get<bool>();
	Drive.bDiffLock = bDiffLock;
	Drive.bOccupied = true;
	ApplyDrive(Drive);
	const FVector2D Mouse = Player.GetActionValue(Controls->LookMouse).Get<FVector2D>();
	const FVector2D Stick = Player.GetActionValue(Controls->LookStick).Get<FVector2D>();
	Trail->Look(Mouse, Stick, Player.GetActionValue(Controls->Zoom).Get<float>());
	const bool bReset = Player.GetActionValue(Controls->Reset).Get<bool>();
	if (bReset && !bResetHeld) ResetUpright();
	bResetHeld = bReset;
}

void ABuggyPawn::SetDriveInput(float Steer, float Throttle, bool bHandbrake)
{
	bScripted = true;
	FBuggyInput Drive;
	Drive.Steer = FMath::Clamp(Steer, -1.f, 1.f);
	Drive.Throttle = FMath::Clamp(Throttle, -1.f, 1.f);
	Drive.bHandbrake = bHandbrake;
	Drive.bOccupied = true;
	ApplyDrive(Drive);
}

void ABuggyPawn::ApplyDrive(const FBuggyInput& Drive)
{
	Dynamics->SetInput(Drive);
	const double Forward = Hull->GetComponentTransform().InverseTransformVectorNoScale(Hull->GetPhysicsLinearVelocity()).X / 100.0;
	bBraking = Drive.bHandbrake || Forward * Drive.Throttle < -0.5;
}

void ABuggyPawn::ResetUpright()
{
	const FRotator Heading(0.0, GetActorRotation().Yaw, 0.0);
	Hull->SetWorldLocationAndRotation(GetActorLocation() + FVector(0.0, 0.0, 150.0), Heading, false, nullptr, ETeleportType::ResetPhysics);
	Hull->SetPhysicsLinearVelocity(FVector::ZeroVector);
	Hull->SetPhysicsAngularVelocityInDegrees(FVector::ZeroVector);
	for (UBuggyWheel* Wheel : Wheels)
	{
		Wheel->Rest();
	}
	if (Dynamics) Dynamics->Reset();
	if (Bender) Bender->Reset();
}

float ABuggyPawn::GetSpeed() const
{
	return Hull->GetPhysicsLinearVelocity().Size() / 100.f;
}

void ABuggyPawn::TurnHandwheel()
{
	if (Handwheel && Wheels.Num() > 0)
	{
		const double Turn = -FMath::DegreesToRadians(Wheels[0]->GetSteerDeg() * 4.2);
		Handwheel->SetRelativeRotation(FQuat(Column, Turn) * HandwheelRest);
	}
}

void ABuggyPawn::UpdateLights()
{
	if (!BodyMesh || !HasActorBegunPlay())
	{
		return;
	}
	if (!BrakeLight)
	{
		const int32 Slot = BodyMesh->GetMaterialIndex(TEXT("TailLamp"));
		BrakeLight = Slot != INDEX_NONE ? BodyMesh->CreateAndSetMaterialInstanceDynamic(Slot) : nullptr;
	}
	if (BrakeLight)
	{
		BrakeLight->SetScalarParameterValue(TEXT("EmissionScale"), bBraking ? 14000.f : 4000.f);
	}
}

void ABuggyPawn::ShowStatus() const
{
	if (!GEngine || !IsPlayerControlled()) return;
	const TCHAR* Mode = bDiffLock ? TEXT("[4x4 LOCK]") : TEXT("[NORMAL]");
	const FColor Color = bDiffLock ? FColor(255, 190, 90) : FColor(255, 240, 210);
	const FString Status = FString::Printf(TEXT("%.0f km/h  %s   WASD drive  Space brake  L 4x4 lock  R reset  F exit"), GetSpeed() * 3.6f, Mode);
	GEngine->AddOnScreenDebugMessage(1, 0.f, Color, Status);
}
