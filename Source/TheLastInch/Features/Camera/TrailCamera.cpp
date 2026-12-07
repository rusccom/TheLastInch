#include "Features/Camera/TrailCamera.h"

#include "Camera/CameraComponent.h"
#include "Engine/World.h"
#include "GameFramework/Actor.h"
#include "GameFramework/SpringArmComponent.h"

UTrailCamera::UTrailCamera()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.TickGroup = TG_PostPhysics;
}

void UTrailCamera::Follow(USceneComponent* Subject, USpringArmComponent* Boom, bool bVehicle)
{
	Target = Subject;
	Arm = Boom;
	Lens = GetOwner() ? GetOwner()->FindComponentByClass<UCameraComponent>() : nullptr;
	bDriving = bVehicle;
	Pitch = bDriving ? -8.f : 8.5f;
	Distance = bDriving ? 560.f : 520.f;
	FocusHeight = bDriving ? 113.f : 129.f;
	Yaw = Subject ? Subject->GetComponentRotation().Yaw : 0.f;
	Place();
}

void UTrailCamera::Look(const FVector2D& Mouse, const FVector2D& Stick, float Zoom)
{
	PendingMouse += Mouse;
	PendingStick = Stick;
	PendingZoom += Zoom;
}

void UTrailCamera::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
	if (!Target || !Arm)
	{
		return;
	}
	Orbit(DeltaTime);
	Trail(DeltaTime);
	Place();
}

void UTrailCamera::Orbit(float DeltaTime)
{
	const FVector2D Turn = PendingMouse * MouseSpeed + PendingStick * StickSpeed * DeltaTime;
	if (!Turn.IsNearlyZero(0.01))
	{
		ManualUntil = GetWorld()->GetTimeSeconds() + 1.6f;
	}
	Yaw += Turn.X;
	Pitch = FMath::Clamp(Pitch + Turn.Y * 0.72f, -60.f, 23.f);
	Distance = FMath::Clamp(Distance - PendingZoom * 45.f, 230.f, 800.f);
	PendingMouse = FVector2D::ZeroVector;
	PendingZoom = 0.f;
}

void UTrailCamera::Trail(float DeltaTime)
{
	const bool bMoving = GetOwner()->GetVelocity().SizeSquared() > 100.f * 100.f;
	if (!bDriving || !bMoving || GetWorld()->GetTimeSeconds() < ManualUntil)
	{
		return;
	}
	const float Heading = Target->GetComponentRotation().Yaw;
	const float Blend = 1.f - FMath::Exp(-3.5f * DeltaTime);
	Yaw += FMath::FindDeltaAngleDegrees(Yaw, Heading) * Blend;
}

void UTrailCamera::Place()
{
	if (!Target || !Arm)
	{
		return;
	}
	const FVector FocusPoint = Target->GetComponentLocation() + FVector(0.f, 0.f, FocusHeight);
	Arm->SetWorldLocationAndRotation(FocusPoint, FRotator(Pitch, Yaw, 0.f));
	Arm->TargetArmLength = Distance;
	Focus();
}

void UTrailCamera::Focus()
{
	if (!Lens)
	{
		return;
	}
	FPostProcessSettings& PP = Lens->PostProcessSettings;
	PP.bOverride_DepthOfFieldFocalDistance = true;
	PP.DepthOfFieldFocalDistance = Distance;
	PP.bOverride_DepthOfFieldFstop = true;
	PP.DepthOfFieldFstop = bDriving ? 5.6f : 4.2f;
	PP.bOverride_DepthOfFieldSensorWidth = true;
	PP.DepthOfFieldSensorWidth = 36.f;
}
