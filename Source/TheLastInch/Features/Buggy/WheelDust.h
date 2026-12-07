#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "WheelDust.generated.h"

class UBuggyWheel;
class UInstancedStaticMeshComponent;

/** Pooled instanced soil-dust puffs kicked up behind grounded buggy tyres (1 draw call, zero runtime allocations). */
UCLASS(ClassGroup = (Buggy))
class THELASTINCH_API UWheelDust : public UActorComponent
{
	GENERATED_BODY()

public:
	UWheelDust();

	void Bind(const TArray<UBuggyWheel*>& InWheels);
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

private:
	struct FPuff
	{
		FVector Pos = FVector::ZeroVector;
		FVector Vel = FVector::ZeroVector;
		float Age = 10.f;
		float Life = 1.f;
		float BaseScale = 0.25f;
	};

	void BuildCloud();
	void SeedPool();
	void Emit(float DeltaTime);
	void SpawnPuff(const FVector& Ground, const FVector& Drift, float SpeedMps);
	void Advance(float DeltaTime);

	UPROPERTY(Transient)
	TArray<TObjectPtr<UBuggyWheel>> Wheels;

	UPROPERTY(Transient)
	TObjectPtr<UInstancedStaticMeshComponent> Cloud;

	TArray<FPuff> Pool;
	int32 Cursor = 0;
	float Cooldown = 0.f;
};
