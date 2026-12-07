#include "Features/Soldier/SoldierAnim.h"

#include "Features/Soldier/SoldierAnimProxy.h"
#include "Features/Soldier/SoldierCharacter.h"
#include "GameFramework/Character.h"

namespace
{
	constexpr float WalkRefSpeed = 148.f;
	constexpr float CrouchRefSpeed = 118.f;
	constexpr float RunStartSpeed = 158.f;
	constexpr float RunSpanSpeed = 195.f;
	constexpr float WalkCycleCm = 117.2f;
	constexpr float RunCycleCm = 236.7f;
	constexpr float CrouchCycleCm = 93.6f;
}

void USoldierAnim::NativeInitializeAnimation()
{
	Super::NativeInitializeAnimation();
	if (const ASoldierCharacter* Scout = Cast<ASoldierCharacter>(TryGetPawnOwner()))
	{
		Clips = Scout->GetClips();
	}
}

void USoldierAnim::NativeUpdateAnimation(float DeltaSeconds)
{
	Super::NativeUpdateAnimation(DeltaSeconds);
	if (bPreview || DeltaSeconds <= 0.f)
	{
		return;
	}
	const ACharacter* Owner = Cast<ACharacter>(TryGetPawnOwner());
	const float Speed = Owner ? Owner->GetVelocity().Size2D() : 0.f;
	const bool bCrouched = Owner && Owner->bIsCrouched;
	UpdateWeights(Speed, bCrouched, DeltaSeconds);
	AdvanceClocks(Speed, DeltaSeconds);
}

void USoldierAnim::SetPreviewState(float SpeedCmS, bool bCrouched, float Phase)
{
	bPreview = true;
	const float RefSpeed = bCrouched ? CrouchRefSpeed : WalkRefSpeed;
	MoveAlpha = FMath::Clamp(SpeedCmS / RefSpeed, 0.f, 1.f);
	RunAlpha = bCrouched ? 0.f : FMath::Clamp((SpeedCmS - RunStartSpeed) / RunSpanSpeed, 0.f, 1.f);
	CrouchAlpha = bCrouched ? 1.f : 0.f;
	MovePhase = FMath::Fmod(FMath::Max(0.f, Phase), 1.f);
	IdleTime = MovePhase * 3.f;
}

void USoldierAnim::ClearPreviewState()
{
	bPreview = false;
}

FAnimInstanceProxy* USoldierAnim::CreateAnimInstanceProxy()
{
	return new FSoldierAnimProxy(this);
}

void USoldierAnim::DestroyAnimInstanceProxy(FAnimInstanceProxy* InProxy)
{
	delete InProxy;
}

void USoldierAnim::UpdateWeights(float Speed, bool bCrouched, float Dt)
{
	const float RefSpeed = bCrouched ? CrouchRefSpeed : WalkRefSpeed;
	const float TargetMove = FMath::Clamp(Speed / RefSpeed, 0.f, 1.f);
	const float TargetRun = bCrouched ? 0.f : FMath::Clamp((Speed - RunStartSpeed) / RunSpanSpeed, 0.f, 1.f);
	const float MoveBlend = 1.f - FMath::Exp(-10.f * Dt);
	const float CrouchBlend = 1.f - FMath::Exp(-12.f * Dt);
	MoveAlpha = FMath::Lerp(MoveAlpha, TargetMove, MoveBlend);
	RunAlpha = FMath::Lerp(RunAlpha, TargetRun, MoveBlend);
	CrouchAlpha = FMath::Lerp(CrouchAlpha, bCrouched ? 1.f : 0.f, CrouchBlend);
}

void USoldierAnim::AdvanceClocks(float Speed, float Dt)
{
	IdleTime += Dt;
	if (MoveAlpha <= 0.02f)
	{
		return;
	}
	const float StandingCycle = FMath::Lerp(WalkCycleCm, RunCycleCm, RunAlpha);
	const float CycleDist = FMath::Lerp(StandingCycle, CrouchCycleCm, CrouchAlpha);
	const float StepRate = FMath::Max(Speed, 40.f) / CycleDist;
	MovePhase = FMath::Fmod(MovePhase + StepRate * Dt, 1.f);
}
