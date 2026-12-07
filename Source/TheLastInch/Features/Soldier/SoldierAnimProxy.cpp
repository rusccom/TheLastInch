#include "Features/Soldier/SoldierAnimProxy.h"

#include "Animation/AnimNodeBase.h"
#include "Animation/AnimSequence.h"
#include "Animation/AnimationPoseData.h"
#include "AnimationRuntime.h"
#include "Features/Soldier/SoldierAnim.h"

void FSoldierAnimProxy::InitializeObjects(UAnimInstance* InAnimInstance)
{
	FAnimInstanceProxy::InitializeObjects(InAnimInstance);
	const USoldierAnim* Owner = Cast<USoldierAnim>(InAnimInstance);
	if (!Owner)
	{
		return;
	}
	Idle = Owner->Clips.Idle;
	Walk = Owner->Clips.Walk;
	Run = Owner->Clips.Run;
	CrouchIdle = Owner->Clips.CrouchIdle;
	CrouchWalk = Owner->Clips.CrouchWalk;
}

void FSoldierAnimProxy::ClearObjects()
{
	Idle = Walk = Run = CrouchIdle = CrouchWalk = nullptr;
	FAnimInstanceProxy::ClearObjects();
}

void FSoldierAnimProxy::PreUpdate(UAnimInstance* InAnimInstance, float DeltaSeconds)
{
	FAnimInstanceProxy::PreUpdate(InAnimInstance, DeltaSeconds);
	const USoldierAnim* Owner = Cast<USoldierAnim>(InAnimInstance);
	if (!Owner)
	{
		return;
	}
	MoveAlpha = Owner->GetMoveAlpha();
	RunAlpha = Owner->GetRunAlpha();
	CrouchAlpha = Owner->GetCrouchAlpha();
	IdleTime = Owner->GetIdleTime();
	MovePhase = Owner->GetMovePhase();
}

bool FSoldierAnimProxy::Evaluate(FPoseContext& Output)
{
	if (!Idle && !Walk && !Run && !CrouchIdle && !CrouchWalk)
	{
		Output.ResetToRefPose();
		return true;
	}
	if (CrouchAlpha <= 0.001f)
	{
		EvalStanding(Output);
		return true;
	}
	if (CrouchAlpha >= 0.999f)
	{
		EvalCrouched(Output);
		return true;
	}
	EvalStanding(Output);
	FPoseContext Crouched(Output.AnimInstanceProxy);
	EvalCrouched(Crouched);
	BlendInto(Output, Crouched, CrouchAlpha);
	return true;
}

void FSoldierAnimProxy::EvalStanding(FPoseContext& Output) const
{
	Sample(Idle, IdleTime, Output);
	if (MoveAlpha > 0.001f && Walk)
	{
		FPoseContext MovePose(Output.AnimInstanceProxy);
		SamplePhase(Walk, MovePhase, MovePose);
		if (RunAlpha > 0.001f && Run)
		{
			FPoseContext RunPose(Output.AnimInstanceProxy);
			SamplePhase(Run, MovePhase, RunPose);
			BlendInto(MovePose, RunPose, RunAlpha);
		}
		BlendInto(Output, MovePose, MoveAlpha);
	}
}

void FSoldierAnimProxy::EvalCrouched(FPoseContext& Output) const
{
	Sample(CrouchIdle ? CrouchIdle.Get() : Idle.Get(), IdleTime, Output);
	if (MoveAlpha > 0.001f && CrouchWalk)
	{
		FPoseContext StepPose(Output.AnimInstanceProxy);
		SamplePhase(CrouchWalk, MovePhase, StepPose);
		BlendInto(Output, StepPose, MoveAlpha);
	}
}

void FSoldierAnimProxy::Sample(const UAnimSequence* Seq, float Time, FPoseContext& Out)
{
	if (!Seq)
	{
		Out.ResetToRefPose();
		return;
	}
	const float Len = Seq->GetPlayLength();
	const double Wrapped = Len > KINDA_SMALL_NUMBER ? FMath::Fmod(FMath::Max(0.f, Time), Len) : 0.0;
	FAnimationPoseData Data(Out);
	Seq->GetAnimationPose(Data, FAnimExtractContext(Wrapped, false));
}

void FSoldierAnimProxy::SamplePhase(const UAnimSequence* Seq, float Phase, FPoseContext& Out)
{
	const float Len = Seq ? Seq->GetPlayLength() : 0.f;
	Sample(Seq, FMath::Fmod(FMath::Max(0.f, Phase), 1.f) * Len, Out);
}

void FSoldierAnimProxy::BlendInto(FPoseContext& Target, FPoseContext& Source, float Alpha)
{
	FAnimationPoseData OutData(Target);
	const FAnimationPoseData SrcData(Source);
	FAnimationRuntime::BlendTwoPosesTogetherInPlace(OutData, SrcData, 1.f - FMath::Clamp(Alpha, 0.f, 1.f));
}
