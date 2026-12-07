#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "SunPollen.generated.h"

class UInstancedStaticMeshComponent;

/** Ambient backlit pollen & sunlit dust motes drifting softly around the active camera (1 draw call). */
UCLASS()
class THELASTINCH_API ASunPollen : public AActor
{
	GENERATED_BODY()

public:
	ASunPollen();

	virtual void Tick(float DeltaSeconds) override;

protected:
	virtual void BeginPlay() override;

private:
	struct FMote
	{
		FVector Offset = FVector::ZeroVector;
		float Phase = 0.f;
		float Speed = 1.f;
		float Scale = 0.02f;
	};

	void BuildMotes();
	FVector CameraOrigin() const;
	static double WrapCoord(double Value, double Span);

	UPROPERTY(VisibleAnywhere, Category = "Atmosphere")
	TObjectPtr<UInstancedStaticMeshComponent> Motes;

	TArray<FMote> Seeds;
	float Elapsed = 0.f;
};
