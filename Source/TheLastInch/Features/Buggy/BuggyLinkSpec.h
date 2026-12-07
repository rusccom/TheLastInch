#pragma once

#include "CoreMinimal.h"
#include "BuggyPart.h"
#include "BuggyLinkSpec.generated.h"

/** A suspension link that swings (and optionally telescopes) between the chassis and the hub. */
USTRUCT(BlueprintType)
struct FBuggyLinkSpec
{
	GENERATED_BODY()

	/** Mesh and rest pose; the pose origin is the link's own joint. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Buggy")
	FBuggyPart Part;

	/** The far joint in buggy space: on the hub for chassis links, on the chassis for hub links. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Buggy")
	FVector End = FVector::ZeroVector;

	/** Scales along its local Z to keep reaching the far joint. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Buggy")
	bool bStretch = false;

	/** Rides with the hub and points at a chassis joint. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Buggy")
	bool bHubMounted = false;
};
