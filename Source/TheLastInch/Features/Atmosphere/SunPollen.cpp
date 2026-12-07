#include "Features/Atmosphere/SunPollen.h"

#include "Camera/PlayerCameraManager.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/CollisionProfile.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "Materials/MaterialInterface.h"

namespace
{
	constexpr int32 MoteCount = 96;
	constexpr double BoxXY = 1600.0;   // 16 m around the active camera
	constexpr double BoxZ = 560.0;     // 5.6 m vertical band
}

ASunPollen::ASunPollen()
{
	PrimaryActorTick.bCanEverTick = true;
	Motes = CreateDefaultSubobject<UInstancedStaticMeshComponent>(TEXT("Motes"));
	Motes->SetMobility(EComponentMobility::Movable);
	Motes->SetCollisionProfileName(UCollisionProfile::NoCollision_ProfileName);
	Motes->SetCastShadow(false);
	Motes->NumCustomDataFloats = 1;
	RootComponent = Motes;
}

void ASunPollen::BeginPlay()
{
	Super::BeginPlay();
	BuildMotes();
}

void ASunPollen::BuildMotes()
{
	UStaticMesh* Sphere = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Sphere.Sphere"));
	UMaterialInterface* Mat = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Features/Atmosphere/M_SunPollen.M_SunPollen"));
	if (!Sphere || !Mat) return;
	Motes->SetStaticMesh(Sphere);
	Motes->SetMaterial(0, Mat);
	FRandomStream Rng(709);
	Seeds.SetNum(MoteCount);
	const FVector Origin = CameraOrigin();
	for (int32 i = 0; i < MoteCount; ++i)
	{
		FMote& M = Seeds[i];
		M.Offset = FVector(Rng.FRandRange(-BoxXY * 0.5, BoxXY * 0.5), Rng.FRandRange(-BoxXY * 0.5, BoxXY * 0.5), Rng.FRandRange(-80.0, BoxZ - 80.0));
		M.Phase = Rng.FRandRange(0.f, TWO_PI);
		M.Speed = Rng.FRandRange(0.45f, 1.25f);
		M.Scale = Rng.FRandRange(0.014f, 0.032f);
		Motes->AddInstance(FTransform(FQuat::Identity, Origin + M.Offset, FVector(M.Scale)), true);
		Motes->SetCustomDataValue(i, 0, 0.5f, false);
	}
	Motes->MarkRenderStateDirty();
}

void ASunPollen::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (Seeds.IsEmpty()) return;
	Elapsed += DeltaSeconds;
	const FVector Origin = CameraOrigin();
	for (int32 i = 0; i < Seeds.Num(); ++i)
	{
		const FMote& M = Seeds[i];
		const float T = Elapsed * M.Speed + M.Phase;
		const double X = WrapCoord(M.Offset.X + Elapsed * 22.0 + FMath::Sin(T) * 28.0 - Origin.X, BoxXY) + Origin.X;
		const double Y = WrapCoord(M.Offset.Y + Elapsed * 11.0 + FMath::Cos(T * 0.8f) * 24.0 - Origin.Y, BoxXY) + Origin.Y;
		const double Z = WrapCoord(M.Offset.Z + FMath::Sin(T * 0.6f) * 18.0 - Origin.Z, BoxZ) + Origin.Z;
		const float Glow = 0.35f + 0.65f * (0.5f + 0.5f * FMath::Sin(T * 1.9f));
		Motes->UpdateInstanceTransform(i, FTransform(FQuat::Identity, FVector(X, Y, Z), FVector(M.Scale)), true, false, true);
		Motes->SetCustomDataValue(i, 0, Glow, false);
	}
	Motes->MarkRenderStateDirty();
}

FVector ASunPollen::CameraOrigin() const
{
	const APlayerController* PC = GetWorld() ? GetWorld()->GetFirstPlayerController() : nullptr;
	if (PC && PC->PlayerCameraManager)
	{
		return PC->PlayerCameraManager->GetCameraLocation();
	}
	return GetActorLocation();
}

double ASunPollen::WrapCoord(double Value, double Span)
{
	const double Half = Span * 0.5;
	double Mod = FMath::Fmod(Value + Half, Span);
	if (Mod < 0.0) Mod += Span;
	return Mod - Half;
}
