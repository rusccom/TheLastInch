#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "Features/Foliage/FoliageField.h"
#include "FoliageBender.generated.h"

class UBuggyWheel;
class UMaterialParameterCollection;
class UMaterialParameterCollectionInstance;
class USceneComponent;
class UTextureRenderTarget2D;

/** Stamps 4 real tyres + belly clearance into a toroidal 2D spring-damper RenderTarget for O(1) GPU plant bending. */
UCLASS(ClassGroup = (Foliage))
class THELASTINCH_API UFoliageBender : public UActorComponent
{
	GENERATED_BODY()

public:
	UFoliageBender();

	void Bind(USceneComponent* GroundFrame, const TArray<UBuggyWheel*>& Stations);
	void Reset();
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

protected:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

private:
	void ResolveAssets();
	void StampBuggy(const FTransform& Pose, const FVector2f& MoveDir);
	void UploadField();
	void PushParams(const FTransform& Pose, float ActiveFlag);

	UPROPERTY(EditAnywhere, Category = "Foliage")
	float WheelRadiusCm = 60.f;

	UPROPERTY(EditAnywhere, Category = "Foliage")
	float BellyRadiusCm = 135.f;

	UPROPERTY(EditAnywhere, Category = "Foliage")
	float BellyStrength = 1.0f;

	UPROPERTY(Transient)
	TObjectPtr<USceneComponent> Frame;

	UPROPERTY(Transient)
	TArray<TObjectPtr<UBuggyWheel>> Wheels;

	UPROPERTY(Transient)
	TObjectPtr<UMaterialParameterCollection> Collection;

	UPROPERTY(Transient)
	TObjectPtr<UMaterialParameterCollectionInstance> Instance;

	UPROPERTY(Transient)
	TObjectPtr<UTextureRenderTarget2D> FieldTarget;

	FFoliageField Field;
};
