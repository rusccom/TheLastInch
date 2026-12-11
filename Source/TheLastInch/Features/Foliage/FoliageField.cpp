#include "Features/Foliage/FoliageField.h"

namespace
{
	constexpr float SpringStiffness = 22.f;
	constexpr float SpringDamping = 3.0f;
	constexpr float CrushFade = 7.5f;
}

FFoliageField::FFoliageField()
{
	Bend.SetNumZeroed(Count);
	Vel.SetNumZeroed(Count);
	Hold.SetNumZeroed(Count);
	Crush.SetNumZeroed(Count);
	InActive.Init(false, Count);
}

void FFoliageField::Reset()
{
	for (int32 Idx : Active) ClearCell(Idx);
	Active.Reset();
	bCentered = false;
	bDirty = true;
}

void FFoliageField::Recenter(const FVector2D& WorldXY)
{
	const int32 NewX = FMath::FloorToInt(WorldXY.X / CellCm);
	const int32 NewY = FMath::FloorToInt(WorldXY.Y / CellCm);
	if (!bCentered || FMath::Abs(NewX - CenterX) >= Size / 2 || FMath::Abs(NewY - CenterY) >= Size / 2)
	{
		Reset();
		CenterX = NewX;
		CenterY = NewY;
		bCentered = true;
		return;
	}
	while (CenterX < NewX) { ++CenterX; ClearColumn((CenterX + Size / 2) & Mask); }
	while (CenterX > NewX) { --CenterX; ClearColumn((CenterX - Size / 2) & Mask); }
	while (CenterY < NewY) { ++CenterY; ClearRow((CenterY + Size / 2) & Mask); }
	while (CenterY > NewY) { --CenterY; ClearRow((CenterY - Size / 2) & Mask); }
}

void FFoliageField::Stamp(const FVector2D& CenterXY, const FVector2f& PushDir, float RadiusCm, float Strength)
{
	const int32 X0 = FMath::FloorToInt((CenterXY.X - RadiusCm) / CellCm);
	const int32 X1 = FMath::FloorToInt((CenterXY.X + RadiusCm) / CellCm);
	const int32 Y0 = FMath::FloorToInt((CenterXY.Y - RadiusCm) / CellCm);
	const int32 Y1 = FMath::FloorToInt((CenterXY.Y + RadiusCm) / CellCm);
	for (int32 Gy = Y0; Gy <= Y1; ++Gy)
	{
		for (int32 Gx = X0; Gx <= X1; ++Gx)
		{
			const FVector2f Offset(static_cast<float>((Gx + 0.5) * CellCm - CenterXY.X), static_cast<float>((Gy + 0.5) * CellCm - CenterXY.Y));
			const float Dist = Offset.Size();
			if (Dist >= RadiusCm) continue;
			const float T = FMath::Clamp((RadiusCm - Dist) / (RadiusCm * 0.45f), 0.f, 1.f);
			const float Weight = T * T * (3.f - 2.f * T);
			const FVector2f Dir = (PushDir + Offset.GetSafeNormal() * 0.45f).GetSafeNormal();
			StampCell(CellIndex(Gx, Gy), Dir, Weight, Strength);
		}
	}
}

void FFoliageField::StampCell(int32 Idx, const FVector2f& Dir, float Weight, float Strength)
{
	const FVector2f Cur = Bend[Idx];
	const float CurLen = Cur.Size();
	FVector2f FinalDir = Dir;
	if (CurLen > 0.22f)
	{
		const FVector2f OldDir = Cur / CurLen;
		FinalDir = ((Dir | OldDir) < 0.25f ? OldDir * 0.85f + Dir * 0.15f : OldDir * 0.55f + Dir * 0.45f).GetSafeNormal();
	}
	const float NextMag = FMath::Max(CurLen, Strength * Weight);
	Bend[Idx] = FinalDir * FMath::Lerp(CurLen, NextMag, 0.85f);
	Vel[Idx] += FinalDir * (FMath::Max(NextMag - CurLen, 0.f) * 3.8f);
	Hold[Idx] = FMath::Max(Hold[Idx], 0.20f * Weight);
	Crush[Idx] = FMath::Max(Crush[Idx], Weight * Strength);
	Activate(Idx);
}

bool FFoliageField::Step(float DeltaTime)
{
	const float Dt = FMath::Min(DeltaTime, 0.033f);
	for (int32 i = Active.Num() - 1; i >= 0; --i)
	{
		const int32 Idx = Active[i];
		if (!InActive[Idx] || StepCell(Idx, Dt))
		{
			ClearCell(Idx);
			Active.RemoveAtSwap(i, EAllowShrinking::No);
		}
	}
	const bool bChanged = bDirty;
	bDirty = false;
	return bChanged;
}

bool FFoliageField::StepCell(int32 Idx, float Dt)
{
	Crush[Idx] = FMath::Max(Crush[Idx] - CrushFade * Dt, 0.f);
	if (Hold[Idx] > 0.f)
	{
		Hold[Idx] = FMath::Max(Hold[Idx] - Dt, 0.f);
	}
	else
	{
		const FVector2f Acc = -SpringStiffness * Bend[Idx] - SpringDamping * Vel[Idx];
		Vel[Idx] += Acc * Dt;
		Bend[Idx] += Vel[Idx] * Dt;
	}
	bDirty = true;
	return Hold[Idx] <= 0.f && Crush[Idx] <= 0.f && Bend[Idx].SizeSquared() < 1e-5f && Vel[Idx].SizeSquared() < 1e-4f;
}

void FFoliageField::Pack(TArray<FFloat16Color>& OutPixels) const
{
	OutPixels.SetNumUninitialized(Count);
	for (int32 i = 0; i < Count; ++i)
	{
		OutPixels[i] = FFloat16Color(FLinearColor(Bend[i].X, Bend[i].Y, Crush[i], 0.f));
	}
}

void FFoliageField::ClearColumn(int32 Col)
{
	for (int32 y = 0; y < Size; ++y) ClearCell(Col + (y << 7));
}

void FFoliageField::ClearRow(int32 Row)
{
	const int32 Base = Row << 7;
	for (int32 x = 0; x < Size; ++x) ClearCell(Base + x);
}

void FFoliageField::ClearCell(int32 Idx)
{
	Bend[Idx] = FVector2f::ZeroVector;
	Vel[Idx] = FVector2f::ZeroVector;
	Hold[Idx] = 0.f;
	Crush[Idx] = 0.f;
	InActive[Idx] = false;
	bDirty = true;
}

void FFoliageField::Activate(int32 Idx)
{
	if (!InActive[Idx])
	{
		InActive[Idx] = true;
		Active.Add(Idx);
	}
	bDirty = true;
}
