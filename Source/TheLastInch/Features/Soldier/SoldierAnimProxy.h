#pragma once

#include "CoreMinimal.h"
#include "Animation/AnimInstanceProxy.h"
#include "SoldierAnimProxy.generated.h"

class UAnimInstance;
class UAnimSequence;

/** Worker-thread animation evaluator blending Idle, Walk, Run, CrouchIdle, and CrouchWalk. */
USTRUCT()
struct FSoldierAnimProxy : public FAnimInstanceProxy
{
	GENERATED_BODY()

	FSoldierAnimProxy() = default;
	explicit FSoldierAnimProxy(UAnimInstance* InAnimInstance) : FAnimInstanceProxy(InAnimInstance) {}

	virtual void InitializeObjects(UAnimInstance* InAnimInstance) override;
	virtual void ClearObjects() override;
	virtual void PreUpdate(UAnimInstance* InAnimInstance, float DeltaSeconds) override;
	virtual bool Evaluate(FPoseContext& Output) override;

private:
	void EvalStanding(FPoseContext& Output) const;
	void EvalCrouched(FPoseContext& Output) const;
	static void Sample(const UAnimSequence* Seq, float Time, FPoseContext& Out);
	static void SamplePhase(const UAnimSequence* Seq, float Phase, FPoseContext& Out);
	static void BlendInto(FPoseContext& Target, FPoseContext& Source, float Alpha);

	UPROPERTY(Transient)
	TObjectPtr<UAnimSequence> Idle;

	UPROPERTY(Transient)
	TObjectPtr<UAnimSequence> Walk;

	UPROPERTY(Transient)
	TObjectPtr<UAnimSequence> Run;

	UPROPERTY(Transient)
	TObjectPtr<UAnimSequence> CrouchIdle;

	UPROPERTY(Transient)
	TObjectPtr<UAnimSequence> CrouchWalk;

	float MoveAlpha = 0.f;
	float RunAlpha = 0.f;
	float CrouchAlpha = 0.f;
	float IdleTime = 0.f;
	float MovePhase = 0.f;
};
