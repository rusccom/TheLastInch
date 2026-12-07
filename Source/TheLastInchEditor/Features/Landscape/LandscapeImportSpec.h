#pragma once

#include "CoreMinimal.h"
#include "Features/Landscape/LandscapeLayerSource.h"
#include "LandscapeImportSpec.generated.h"

class UMaterialInterface;

// A square landscape centred on the world origin, built from raw files.
USTRUCT(BlueprintType)
struct FLandscapeImportSpec
{
	GENERATED_BODY()

	// Little-endian 16-bit heights, Resolution x Resolution, rows along +Y;
	// 0..65535 spans 0..HeightMeters above the world origin.
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Landscape")
	FString HeightFile;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Landscape")
	int32 Resolution = 0;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Landscape")
	int32 QuadsPerSection = 127;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Landscape")
	int32 SectionsPerComponent = 2;

	// Edge length of the whole landscape.
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Landscape")
	double SizeMeters = 0.0;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Landscape")
	double HeightMeters = 0.0;

	// Weights of all layers add up to 255 at every vertex.
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Landscape")
	TArray<FLandscapeLayerSource> Layers;

	// Content folder that receives one layer info asset per layer, e.g. /Game/Maps/Garden/Landscape.
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Landscape")
	FString LayerInfoFolder;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Landscape")
	TObjectPtr<UMaterialInterface> Material;
};
