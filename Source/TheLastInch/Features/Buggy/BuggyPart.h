#pragma once

#include "CoreMinimal.h"
#include "BuggyPart.generated.h"

class UStaticMesh;

/** A mesh and its rest pose in buggy space: cm, X forward, Y right, Z up, origin on the ground. */
USTRUCT(BlueprintType)
struct FBuggyPart
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Buggy")
	TObjectPtr<UStaticMesh> Mesh;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Buggy")
	FVector Location = FVector::ZeroVector;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Buggy")
	FQuat Rotation = FQuat::Identity;
};
