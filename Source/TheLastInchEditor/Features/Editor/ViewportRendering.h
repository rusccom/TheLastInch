#pragma once

#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "ViewportRendering.generated.h"

// Lets build scripts keep the level viewport drawing while another application is in front.
UCLASS()
class UViewportRendering : public UBlueprintFunctionLibrary
{
	GENERATED_BODY()

public:
	// Turns off the editor's background CPU throttling for this session only (not saved).
	UFUNCTION(BlueprintCallable, Category = "Editor")
	static void KeepDrawingInBackground();
};
