#pragma once

#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "CompileQueue.generated.h"

// Lets build scripts wait for shaders and assets before taking captures.
UCLASS()
class UCompileQueue : public UBlueprintFunctionLibrary
{
	GENERATED_BODY()

public:
	// Shader jobs plus assets (meshes, textures, distance fields) still compiling.
	UFUNCTION(BlueprintCallable, Category = "Editor")
	static int32 RemainingJobs();

	// Blocks until every pending shader and asset compilation has finished.
	UFUNCTION(BlueprintCallable, Category = "Editor")
	static void FinishAll();
};
