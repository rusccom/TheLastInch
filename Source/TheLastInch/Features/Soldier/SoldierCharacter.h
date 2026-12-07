#pragma once

#include "CoreMinimal.h"
#include "Features/Soldier/SoldierClips.h"
#include "GameFramework/Character.h"
#include "SoldierCharacter.generated.h"

class ABuggyPawn;
class UCameraComponent;
class UEnhancedInputLocalPlayerSubsystem;
class UEnhancedPlayerInput;
class USceneComponent;
class USoldierControls;
class USpringArmComponent;
class UTrailCamera;

/** Playable ant-scale Field Scout with walk, sprint, crouch, jump, and buggy boarding. */
UCLASS()
class THELASTINCH_API ASoldierCharacter : public ACharacter
{
	GENERATED_BODY()

public:
	ASoldierCharacter();

	virtual void OnConstruction(const FTransform& Transform) override;
	virtual void Tick(float DeltaSeconds) override;
	virtual void NotifyControllerChanged() override;

	const FSoldierClips& GetClips() const { return Clips; }

	/** Lock a locomotion or crouch pose directly for verification captures. */
	UFUNCTION(BlueprintCallable, Category = "Soldier")
	void SetPreviewPose(float SpeedCmS, bool bCrouch, float Phase);

	UFUNCTION(BlueprintCallable, Category = "Soldier")
	void ClearPreviewPose();

protected:
	virtual void BeginPlay() override;

private:
	void BuildMovement();
	void BuildCamera();
	void ApplyClips();
	void ReadPlayer(UEnhancedPlayerInput& Player);
	void ReadStance(UEnhancedPlayerInput& Player);
	ABuggyPawn* FindClosestBuggy() const;
	void TryBoardBuggy();
	void CheckExitBuggy();
	void DismountBuggy(APlayerController& Player);
	void ShowStatus() const;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Animation", meta = (AllowPrivateAccess = "true"))
	FSoldierClips Clips;

	UPROPERTY(VisibleAnywhere, Category = "Camera")
	TObjectPtr<USceneComponent> GroundAnchor;

	UPROPERTY(VisibleAnywhere, Category = "Camera")
	TObjectPtr<USpringArmComponent> Boom;

	UPROPERTY(VisibleAnywhere, Category = "Camera")
	TObjectPtr<UCameraComponent> Camera;

	UPROPERTY(VisibleAnywhere, Category = "Camera")
	TObjectPtr<UTrailCamera> Trail;

	UPROPERTY(Transient)
	TObjectPtr<USoldierControls> Controls;

	TWeakObjectPtr<UEnhancedInputLocalPlayerSubsystem> BoundInput;
	TWeakObjectPtr<ABuggyPawn> SeatedBuggy;
	bool bCrouchHeld = false;
	bool bJumpHeld = false;
	bool bInteractHeld = false;
};
