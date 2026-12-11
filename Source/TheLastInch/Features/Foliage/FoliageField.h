#pragma once

#include "CoreMinimal.h"
#include "Math/Float16Color.h"

/** Toroidal world-locked 128x128 2D spring-damper bend field (20 cm/cell = 25.6 m window). */
struct FFoliageField
{
	static constexpr int32 Size = 128;
	static constexpr int32 Mask = Size - 1;
	static constexpr int32 Count = Size * Size;
	static constexpr float CellCm = 20.f;
	static constexpr float SpanCm = Size * CellCm;

	FFoliageField();

	void Reset();
	void Recenter(const FVector2D& WorldXY);
	void Stamp(const FVector2D& CenterXY, const FVector2f& PushDir, float RadiusCm, float Strength);
	bool Step(float DeltaTime);
	void Pack(TArray<FFloat16Color>& OutPixels) const;

private:
	void StampCell(int32 Idx, const FVector2f& Dir, float Weight, float Strength);
	bool StepCell(int32 Idx, float Dt);
	void ClearColumn(int32 Col);
	void ClearRow(int32 Row);
	void ClearCell(int32 Idx);
	void Activate(int32 Idx);
	static int32 CellIndex(int32 Gx, int32 Gy) { return (Gx & Mask) + ((Gy & Mask) << 7); }

	TArray<FVector2f> Bend;
	TArray<FVector2f> Vel;
	TArray<float> Hold;
	TArray<float> Crush;
	TBitArray<> InActive;
	TArray<int32> Active;
	int32 CenterX = 0;
	int32 CenterY = 0;
	bool bCentered = false;
	bool bDirty = true;
};
