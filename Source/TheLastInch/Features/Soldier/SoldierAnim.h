#pragma once

#include "CoreMinimal.h"
#include "Animation/AnimInstance.h"
#include "Features/Soldier/SoldierClips.h"
#include "SoldierAnim.generated.h"

struct FAnimInstanceProxy;

/** Native locomotion and crouch animation driver for the Field Scout. */
UCLASS()
class THELASTINCH_API USoldierAnim : public UAnimInstance
{
	GENERATED_BODY()

public:
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Animation")
	FSoldierClips Clips;

	virtual void NativeInitializeAnimation() override;
	virtual void NativeUpdateAnimation(float DeltaSeconds) override;

	/** Lock locomotion blend weights and normalized gait phase (0..1) for deterministic preview. */
	void SetPreviewState(float SpeedCmS, bool bCrouched, float Phase);
	void ClearPreviewState();

	float GetMoveAlpha() const { return MoveAlpha; }
	float GetRunAlpha() const { return RunAlpha; }
	float GetCrouchAlpha() const { return CrouchAlpha; }
	float GetIdleTime() const { return IdleTime; }
	float GetMovePhase() const { return MovePhase; }

protected:
	virtual FAnimInstanceProxy* CreateAnimInstanceProxy() override;
	virtual void DestroyAnimInstanceProxy(FAnimInstanceProxy* InProxy) override;

private:
	void UpdateWeights(float Speed, bool bCrouched, float Dt);
	void AdvanceClocks(float Speed, float Dt);

	float MoveAlpha = 0.f;
	float RunAlpha = 0.f;
	float CrouchAlpha = 0.f;
	float IdleTime = 0.f;
	float MovePhase = 0.f;
	bool bPreview = false;
};
