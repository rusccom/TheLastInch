#pragma once

#include "CoreMinimal.h"
#include "LandscapeLayerSource.generated.h"

// One painted landscape layer: its name in the landscape material and a raw weight file
// holding one byte per heightmap vertex, rows along +Y.
USTRUCT(BlueprintType)
struct FLandscapeLayerSource
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Landscape")
	FName Name;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Landscape")
	FString File;
};
