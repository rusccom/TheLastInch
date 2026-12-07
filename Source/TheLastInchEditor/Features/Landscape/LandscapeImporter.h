#pragma once

#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "Features/Landscape/LandscapeImportSpec.h"
#include "LandscapeImporter.generated.h"

class ALandscape;

// Script entry point: builds a landscape with painted layers from raw height and weight files.
UCLASS()
class ULandscapeImporter : public UBlueprintFunctionLibrary
{
	GENERATED_BODY()

public:
	// Spawns the landscape in World. Returns null and logs the reason if a file does not match the spec.
	UFUNCTION(BlueprintCallable, Category = "Landscape")
	static ALandscape* ImportLandscape(UWorld* World, const FLandscapeImportSpec& Spec);
};
