#pragma once

#include "CoreMinimal.h"
#include "Engine/DataAsset.h"
#include "BuggyCornerSpec.h"
#include "BuggyPart.h"
#include "BuggyRig.generated.h"

/** Meshes and rest poses of the buggy, written by the asset build from ArtSource/Buggy/BuggyRig.json. */
UCLASS(BlueprintType)
class THELASTINCH_API UBuggyRig : public UPrimaryDataAsset
{
	GENERATED_BODY()

public:
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Buggy")
	FBuggyPart Body;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Buggy")
	FBuggyPart Handwheel;

	/** A point on the steering column above the handwheel, buggy space. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Buggy")
	FVector SteeringAxis = FVector::ZeroVector;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Buggy")
	FVector DriverMount = FVector::ZeroVector;

	/** Front left, front right, rear left, rear right. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Buggy")
	TArray<FBuggyCornerSpec> Corners;
};
