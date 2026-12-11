#include "Features/Foliage/FoliageBender.h"

#include "Components/SceneComponent.h"
#include "Engine/TextureRenderTarget2D.h"
#include "Engine/World.h"
#include "Features/Buggy/BuggyWheel.h"
#include "GameFramework/Actor.h"
#include "Materials/MaterialParameterCollection.h"
#include "Materials/MaterialParameterCollectionInstance.h"
#include "RenderingThread.h"
#include "RHI.h"
#include "RHICommandList.h"
#include "TextureResource.h"

namespace
{
	const TCHAR* CollectionPath = TEXT("/Game/Features/Foliage/MPC_FoliageBend.MPC_FoliageBend");
	const TCHAR* TargetPath = TEXT("/Game/Features/Foliage/RT_FoliageBend.RT_FoliageBend");
	constexpr double BellyOffsetsCm[] = {145.0, 50.0, -50.0, -140.0};
	constexpr float CarHalfLengthCm = 186.f;
	constexpr float CarHalfWidthCm = 122.f;
	constexpr float CarBellyCm = 32.f;

	FLinearColor PackVec(const FVector& V, float W)
	{
		return FLinearColor(static_cast<float>(V.X), static_cast<float>(V.Y), static_cast<float>(V.Z), W);
	}
}

UFoliageBender::UFoliageBender()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.TickGroup = TG_PostPhysics;
}

void UFoliageBender::Bind(USceneComponent* GroundFrame, const TArray<UBuggyWheel*>& Stations)
{
	Frame = GroundFrame;
	Wheels.Reset();
	for (UBuggyWheel* Wheel : Stations) Wheels.Add(Wheel);
	Reset();
}

void UFoliageBender::Reset()
{
	Field.Reset();
	UploadField();
}

void UFoliageBender::BeginPlay()
{
	Super::BeginPlay();
	ResolveAssets();
	Reset();
}

void UFoliageBender::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	Field.Reset();
	UploadField();
	PushParams(FTransform::Identity, 0.f);
	Super::EndPlay(EndPlayReason);
}

void UFoliageBender::ResolveAssets()
{
	if (!Collection) Collection = LoadObject<UMaterialParameterCollection>(nullptr, CollectionPath);
	if (!FieldTarget) FieldTarget = LoadObject<UTextureRenderTarget2D>(nullptr, TargetPath);
	if (Collection && GetWorld()) Instance = GetWorld()->GetParameterCollectionInstance(Collection);
}

void UFoliageBender::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
	if (!Frame) return;
	if (!Instance || !FieldTarget) ResolveAssets();
	if (!Instance || !FieldTarget) return;
	const FTransform Pose = Frame->GetComponentTransform();
	const FVector Origin = Pose.GetLocation();
	const FVector Vel = GetOwner() ? GetOwner()->GetVelocity() : FVector::ZeroVector;
	const FVector Fwd = Pose.GetUnitAxis(EAxis::X);
	const FVector2f MoveDir = Vel.SizeSquared2D() > 900.0
		? FVector2f(static_cast<float>(Vel.X), static_cast<float>(Vel.Y)).GetSafeNormal()
		: FVector2f(static_cast<float>(Fwd.X), static_cast<float>(Fwd.Y)).GetSafeNormal();
	Field.Recenter(FVector2D(Origin.X, Origin.Y));
	StampBuggy(Pose, MoveDir);
	if (Field.Step(DeltaTime)) UploadField();
	PushParams(Pose, 1.f);
}

void UFoliageBender::StampBuggy(const FTransform& Pose, const FVector2f& MoveDir)
{
	for (const UBuggyWheel* Wheel : Wheels)
	{
		if (!Wheel || !Wheel->IsGrounded()) continue;
		const FVector ContactCm = Wheel->GetContact() * 100.0;
		Field.Stamp(FVector2D(ContactCm.X, ContactCm.Y), MoveDir, WheelRadiusCm, 1.f);
	}
	for (double OffsetX : BellyOffsetsCm)
	{
		const FVector P = Pose.TransformPosition(FVector(OffsetX, 0.0, 0.0));
		Field.Stamp(FVector2D(P.X, P.Y), MoveDir, BellyRadiusCm, BellyStrength);
	}
}

void UFoliageBender::UploadField()
{
	if (!FieldTarget) return;
	FTextureRenderTargetResource* Resource = FieldTarget->GameThread_GetRenderTargetResource();
	if (!Resource) return;
	TArray<FFloat16Color> Pixels;
	Field.Pack(Pixels);
	ENQUEUE_RENDER_COMMAND(UploadFoliageField)([Resource, Data = MoveTemp(Pixels)](FRHICommandListImmediate& RHICmdList)
	{
		FRHITexture* Tex = Resource->GetShaderResourceTexture();
		if (!Tex || Tex->GetSizeX() != FFoliageField::Size || Tex->GetSizeY() != FFoliageField::Size) return;
		const FUpdateTextureRegion2D Region(0, 0, 0, 0, FFoliageField::Size, FFoliageField::Size);
		const uint32 Pitch = FFoliageField::Size * sizeof(FFloat16Color);
		RHICmdList.Transition(FRHITransitionInfo(Tex, ERHIAccess::Unknown, ERHIAccess::CopyDest));
		RHICmdList.UpdateTexture2D(Tex, 0, Region, Pitch, reinterpret_cast<const uint8*>(Data.GetData()));
		RHICmdList.Transition(FRHITransitionInfo(Tex, ERHIAccess::CopyDest, ERHIAccess::SRVMask));
	});
}

void UFoliageBender::PushParams(const FTransform& Pose, float ActiveFlag)
{
	if (!Instance) return;
	const FVector Origin = Pose.GetLocation();
	const bool bOn = ActiveFlag > 0.5f;
	Instance->SetVectorParameterValue(TEXT("FieldOrigin"), PackVec(Origin, bOn ? FFoliageField::SpanCm : 0.f));
	Instance->SetVectorParameterValue(TEXT("CarPos"), PackVec(Origin, bOn ? CarHalfLengthCm : 0.f));
	Instance->SetVectorParameterValue(TEXT("CarFwd"), PackVec(Pose.GetUnitAxis(EAxis::X), CarHalfWidthCm));
	Instance->SetVectorParameterValue(TEXT("CarRight"), PackVec(Pose.GetUnitAxis(EAxis::Y), CarBellyCm));
}
