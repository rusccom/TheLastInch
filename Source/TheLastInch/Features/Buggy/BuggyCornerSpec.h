#pragma once

#include "CoreMinimal.h"
#include "BuggyLinkSpec.h"
#include "BuggyPart.h"
#include "BuggyCornerSpec.generated.h"

/** One wheel station: tyre, upright and linkage, with the hub's rest position. */
USTRUCT(BlueprintType)
struct FBuggyCornerSpec
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Buggy")
	FName Name;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Buggy")
	bool bFront = true;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Buggy")
	bool bLeft = true;

	/** Hub centre at ride height, buggy space. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Buggy")
	FVector Hub = FVector::ZeroVector;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Buggy")
	FBuggyPart Wheel;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Buggy")
	FBuggyPart Upright;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Buggy")
	TArray<FBuggyLinkSpec> Links;
};
