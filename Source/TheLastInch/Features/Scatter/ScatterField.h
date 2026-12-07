#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "ScatterField.generated.h"

class UInstancedStaticMeshComponent;
class UStaticMesh;

/** Static meshes repeated across a map (stones, pebbles): one instanced, colliding component per mesh. Filled by map build scripts. */
UCLASS()
class THELASTINCH_API AScatterField : public AActor
{
	GENERATED_BODY()

public:
	AScatterField();

	/** Adds Mesh at each world-space transform; the mesh gets its own instanced component on first use. */
	UFUNCTION(BlueprintCallable, Category = "Scatter")
	void AddInstances(UStaticMesh* Mesh, const TArray<FTransform>& Transforms, bool bCollide = true);

private:
	UInstancedStaticMeshComponent* Layer(UStaticMesh* Mesh, bool bCollide);
};
