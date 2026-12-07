#include "Features/Landscape/LandscapeImporter.h"

#include "Engine/World.h"
#include "Landscape.h"
#include "LandscapeInfo.h"
#include "LandscapeLayerInfoObject.h"
#include "LandscapeUtils.h"
#include "Materials/MaterialInterface.h"
#include "Misc/FileHelper.h"

DEFINE_LOG_CATEGORY_STATIC(LogLandscapeImporter, Log, All);

namespace
{
	// Landscape heights are stored around 32768 in steps of 1/128 of the actor's Z scale.
	constexpr double HeightSteps = 128.0;
	constexpr double MidHeight = 32768.0;

	bool ReadFile(const FString& File, int64 Bytes, TArray<uint8>& Out)
	{
		if (FFileHelper::LoadFileToArray(Out, *File) && Out.Num() == Bytes)
		{
			return true;
		}
		UE_LOG(LogLandscapeImporter, Error, TEXT("%s: expected %lld bytes, read %d"), *File, Bytes, Out.Num());
		return false;
	}

	bool ReadHeights(const FLandscapeImportSpec& Spec, TArray<uint16>& Out)
	{
		const int64 Count = int64(Spec.Resolution) * Spec.Resolution;
		TArray<uint8> Raw;
		if (!ReadFile(Spec.HeightFile, Count * 2, Raw))
		{
			return false;
		}
		Out.SetNumUninitialized(Count);
		FMemory::Memcpy(Out.GetData(), Raw.GetData(), Raw.Num());
		return true;
	}

	bool ReadLayers(const FLandscapeImportSpec& Spec, TArray<FLandscapeImportLayerInfo>& Out)
	{
		for (const FLandscapeLayerSource& Source : Spec.Layers)
		{
			FLandscapeImportLayerInfo& Layer = Out.Emplace_GetRef(Source.Name);
			if (!ReadFile(Source.File, int64(Spec.Resolution) * Spec.Resolution, Layer.LayerData))
			{
				return false;
			}
			const FString AssetName = TEXT("LI_") + Source.Name.ToString();
			Layer.LayerInfo = UE::Landscape::CreateTargetLayerInfo(Source.Name, Spec.LayerInfoFolder, AssetName);
		}
		return true;
	}

	bool FitsComponents(const FLandscapeImportSpec& Spec)
	{
		const int32 ComponentQuads = Spec.QuadsPerSection * Spec.SectionsPerComponent;
		if (ComponentQuads > 0 && Spec.Resolution > 1 && (Spec.Resolution - 1) % ComponentQuads == 0)
		{
			return true;
		}
		UE_LOG(LogLandscapeImporter, Error, TEXT("Resolution %d - 1 is not a multiple of %d quads per component"),
			Spec.Resolution, ComponentQuads);
		return false;
	}

	// Scale and origin that put vertex (0, 0) at the -X -Y corner and height 0 at Z = 0.
	FTransform Placement(const FLandscapeImportSpec& Spec)
	{
		const double Quads = Spec.Resolution - 1;
		const double Step = Spec.SizeMeters * 100.0 / Quads;
		const double Lift = Spec.HeightMeters * 100.0 * HeightSteps / 65535.0;
		const FVector Corner(-Quads * Step / 2, -Quads * Step / 2, MidHeight / HeightSteps * Lift);
		return FTransform(FQuat::Identity, Corner, FVector(Step, Step, Lift));
	}

	void RegisterLayers(ALandscape* Landscape, const TArray<FLandscapeImportLayerInfo>& Layers)
	{
		ULandscapeInfo* Info = Landscape->GetLandscapeInfo();
		Info->UpdateLayerInfoMap(Landscape);
		for (const FLandscapeImportLayerInfo& Layer : Layers)
		{
			Landscape->AddTargetLayer(Layer.LayerName, FLandscapeTargetLayerSettings(Layer.LayerInfo));
			const int32 Index = Info->GetLayerInfoIndex(Layer.LayerName);
			if (Index != INDEX_NONE)
			{
				Info->Layers[Index].LayerInfoObj = Layer.LayerInfo;
			}
		}
	}
}

ALandscape* ULandscapeImporter::ImportLandscape(UWorld* World, const FLandscapeImportSpec& Spec)
{
	TMap<FGuid, TArray<uint16>> Heights;
	TMap<FGuid, TArray<FLandscapeImportLayerInfo>> Layers;
	if (!World || !FitsComponents(Spec) || !ReadHeights(Spec, Heights.Add(FGuid())) || !ReadLayers(Spec, Layers.Add(FGuid())))
	{
		return nullptr;
	}
	const FTransform Transform = Placement(Spec);
	ALandscape* Landscape = World->SpawnActor<ALandscape>(Transform.GetLocation(), FRotator::ZeroRotator);
	Landscape->SetActorRelativeScale3D(Transform.GetScale3D());
	Landscape->LandscapeMaterial = Spec.Material;
	const int32 Quads = Spec.Resolution - 1;
	Landscape->Import(FGuid::NewGuid(), 0, 0, Quads, Quads, Spec.SectionsPerComponent, Spec.QuadsPerSection,
		Heights, *Spec.HeightFile, Layers, ELandscapeImportAlphamapType::Additive, TArrayView<const FLandscapeLayer>());
	RegisterLayers(Landscape, Layers[FGuid()]);
	return Landscape;
}
