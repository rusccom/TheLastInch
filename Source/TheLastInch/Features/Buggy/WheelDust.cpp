#include "Features/Buggy/WheelDust.h"

#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/CollisionProfile.h"
#include "Engine/StaticMesh.h"
#include "Features/Buggy/BuggyWheel.h"
#include "GameFramework/Actor.h"
#include "Materials/MaterialInterface.h"

namespace
{
	constexpr int32 PoolSize = 48;
	constexpr float MinSpeedMps = 1.6f;
	constexpr float MaxSpeedMps = 12.f;
}

UWheelDust::UWheelDust()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.TickGroup = TG_PostPhysics;
}

void UWheelDust::Bind(const TArray<UBuggyWheel*>& InWheels)
{
	Wheels.Reset();
	for (UBuggyWheel* Wheel : InWheels)
	{
		Wheels.Add(Wheel);
	}
	BuildCloud();
}

void UWheelDust::BuildCloud()
{
	UStaticMesh* Sphere = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Sphere.Sphere"));
	UMaterialInterface* Mat = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Features/Atmosphere/M_SoilDust.M_SoilDust"));
	if (!Sphere || !Mat || !GetOwner()) return;
	Cloud = NewObject<UInstancedStaticMeshComponent>(GetOwner(), TEXT("WheelDustCloud"));
	Cloud->SetUsingAbsoluteLocation(true);
	Cloud->SetUsingAbsoluteRotation(true);
	Cloud->SetUsingAbsoluteScale(true);
	Cloud->SetStaticMesh(Sphere);
	Cloud->SetMaterial(0, Mat);
	Cloud->SetCollisionProfileName(UCollisionProfile::NoCollision_ProfileName);
	Cloud->SetCastShadow(false);
	Cloud->NumCustomDataFloats = 1;
	Cloud->RegisterComponent();
	SeedPool();
}

void UWheelDust::SeedPool()
{
	Pool.SetNum(PoolSize);
	const FTransform Hidden(FQuat::Identity, FVector(0.f, 0.f, -50000.f), FVector::ZeroVector);
	for (int32 i = 0; i < PoolSize; ++i)
	{
		Cloud->AddInstance(Hidden, true);
		Cloud->SetCustomDataValue(i, 0, 0.f, false);
	}
}

void UWheelDust::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
	if (!Cloud || Wheels.IsEmpty()) return;
	Emit(DeltaTime);
	Advance(DeltaTime);
	Cloud->MarkRenderStateDirty();
}

void UWheelDust::Emit(float DeltaTime)
{
	const FVector Vel = GetOwner()->GetVelocity();
	const float SpeedMps = Vel.Size2D() / 100.f;
	if (SpeedMps < MinSpeedMps) return;
	Cooldown -= DeltaTime;
	if (Cooldown > 0.f) return;
	const float Intensity = FMath::Clamp((SpeedMps - MinSpeedMps) / (MaxSpeedMps - MinSpeedMps), 0.15f, 1.f);
	Cooldown = FMath::Lerp(0.09f, 0.032f, Intensity);
	const FVector Drift = -Vel.GetSafeNormal2D() * (35.f + SpeedMps * 8.f);
	for (UBuggyWheel* Wheel : Wheels)
	{
		if (Wheel && Wheel->IsGrounded()) SpawnPuff(Wheel->GetContact(), Drift, SpeedMps);
	}
}

void UWheelDust::SpawnPuff(const FVector& Ground, const FVector& Drift, float SpeedMps)
{
	FPuff& Puff = Pool[Cursor];
	Cursor = (Cursor + 1) % PoolSize;
	const FVector Jitter(FMath::FRandRange(-18.f, 18.f), FMath::FRandRange(-18.f, 18.f), FMath::FRandRange(10.f, 22.f));
	Puff.Pos = Ground + Jitter;
	Puff.Vel = Drift + FVector(FMath::FRandRange(-25.f, 25.f), FMath::FRandRange(-25.f, 25.f), FMath::FRandRange(35.f, 85.f));
	Puff.Age = 0.f;
	Puff.Life = FMath::FRandRange(0.75f, 1.35f);
	Puff.BaseScale = FMath::FRandRange(0.24f, 0.42f) * FMath::Clamp(SpeedMps / 5.f, 0.65f, 1.45f);
}

void UWheelDust::Advance(float DeltaTime)
{
	const FTransform Hidden(FQuat::Identity, FVector(0.f, 0.f, -50000.f), FVector::ZeroVector);
	for (int32 i = 0; i < Pool.Num(); ++i)
	{
		FPuff& Puff = Pool[i];
		if (Puff.Age >= Puff.Life) continue;
		Puff.Age += DeltaTime;
		const bool bDone = Puff.Age >= Puff.Life;
		const float T = FMath::Clamp(Puff.Age / Puff.Life, 0.f, 1.f);
		Puff.Vel *= FMath::Exp(-2.4f * DeltaTime);
		Puff.Pos += Puff.Vel * DeltaTime;
		const float Scale = Puff.BaseScale * (1.f + T * 2.8f);
		const float Fade = bDone ? 0.f : FMath::Sin(T * PI) * (1.f - T * 0.45f) * 0.55f;
		Cloud->UpdateInstanceTransform(i, bDone ? Hidden : FTransform(FQuat::Identity, Puff.Pos, FVector(Scale)), true, false, true);
		Cloud->SetCustomDataValue(i, 0, Fade, false);
	}
}
