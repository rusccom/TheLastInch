#include "Features/Soldier/SoldierCharacter.h"

#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/Engine.h"
#include "Engine/LocalPlayer.h"
#include "EngineUtils.h"
#include "EnhancedInputSubsystems.h"
#include "EnhancedPlayerInput.h"
#include "Features/Buggy/BuggyPawn.h"
#include "Features/Camera/TrailCamera.h"
#include "Features/Soldier/SoldierAnim.h"
#include "Features/Soldier/SoldierControls.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/SpringArmComponent.h"
#include "InputCoreTypes.h"

namespace
{
	constexpr float StandingHalfHeight = 90.f;
	constexpr float CrouchedHalfHeight = 70.f;
	constexpr float WalkSpeed = 148.f;
	constexpr float RunSpeed = 390.f;
	constexpr float CrouchSpeed = 118.f;
	constexpr float BoardRangeCm = 460.f;
}

ASoldierCharacter::ASoldierCharacter()
{
	PrimaryActorTick.bCanEverTick = true;
	bUseControllerRotationPitch = bUseControllerRotationYaw = bUseControllerRotationRoll = false;
	GetCapsuleComponent()->InitCapsuleSize(30.f, StandingHalfHeight);
	GetMesh()->SetRelativeLocationAndRotation(FVector(0.f, 0.f, -StandingHalfHeight), FRotator(0.f, -90.f, 0.f));
	GetMesh()->SetAnimInstanceClass(USoldierAnim::StaticClass());
	BuildMovement();
	BuildCamera();
}

void ASoldierCharacter::BuildMovement()
{
	UCharacterMovementComponent* Move = GetCharacterMovement();
	Move->NavAgentProps.bCanCrouch = true;
	Move->SetCrouchedHalfHeight(CrouchedHalfHeight);
	Move->bOrientRotationToMovement = true;
	Move->RotationRate = FRotator(0.f, 540.f, 0.f);
	Move->MaxWalkSpeed = WalkSpeed;
	Move->MaxWalkSpeedCrouched = CrouchSpeed;
	Move->MaxAcceleration = 1200.f;
	Move->BrakingDecelerationWalking = 1400.f;
	Move->JumpZVelocity = 420.f;
}

void ASoldierCharacter::BuildCamera()
{
	GroundAnchor = CreateDefaultSubobject<USceneComponent>(TEXT("GroundAnchor"));
	GroundAnchor->SetupAttachment(GetMesh());
	GroundAnchor->SetRelativeRotation(FRotator(0.f, 90.f, 0.f));
	Boom = CreateDefaultSubobject<USpringArmComponent>(TEXT("Boom"));
	Boom->SetupAttachment(GroundAnchor);
	Boom->SetUsingAbsoluteLocation(true);
	Boom->SetUsingAbsoluteRotation(true);
	Boom->ProbeSize = 14.f;
	Camera = CreateDefaultSubobject<UCameraComponent>(TEXT("Camera"));
	Camera->SetupAttachment(Boom, USpringArmComponent::SocketName);
	Trail = CreateDefaultSubobject<UTrailCamera>(TEXT("Trail"));
}

void ASoldierCharacter::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);
	ApplyClips();
}

void ASoldierCharacter::BeginPlay()
{
	Super::BeginPlay();
	ApplyClips();
	Trail->Follow(GroundAnchor, Boom, false);
}

void ASoldierCharacter::ApplyClips()
{
	if (USoldierAnim* Anim = Cast<USoldierAnim>(GetMesh()->GetAnimInstance()))
	{
		Anim->Clips = Clips;
	}
}

void ASoldierCharacter::NotifyControllerChanged()
{
	Super::NotifyControllerChanged();
	if (BoundInput.IsValid() && Controls)
	{
		BoundInput->RemoveMappingContext(Controls->Context);
	}
	BoundInput.Reset();
	const APlayerController* Player = Cast<APlayerController>(Controller);
	UEnhancedInputLocalPlayerSubsystem* Input = Player ? ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(Player->GetLocalPlayer()) : nullptr;
	if (!Input) return;
	if (!Controls)
	{
		Controls = NewObject<USoldierControls>(this);
		Controls->Build();
	}
	Input->AddMappingContext(Controls->Context, 1);
	BoundInput = Input;
}

void ASoldierCharacter::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (SeatedBuggy.IsValid())
	{
		CheckExitBuggy();
		return;
	}
	const APlayerController* Player = Cast<APlayerController>(Controller);
	UEnhancedInputLocalPlayerSubsystem* Input = Player ? ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(Player->GetLocalPlayer()) : nullptr;
	if (UEnhancedPlayerInput* PlayerInput = Input ? Input->GetPlayerInput() : nullptr)
	{
		if (Controls) ReadPlayer(*PlayerInput);
	}
	ShowStatus();
}

void ASoldierCharacter::ReadPlayer(UEnhancedPlayerInput& Player)
{
	const float Forward = Player.GetActionValue(Controls->MoveForward).Get<float>();
	const float Right = Player.GetActionValue(Controls->MoveRight).Get<float>();
	const FRotator Heading(0.0, Boom->GetComponentRotation().Yaw, 0.0);
	AddMovementInput(FRotationMatrix(Heading).GetUnitAxis(EAxis::X), Forward);
	AddMovementInput(FRotationMatrix(Heading).GetUnitAxis(EAxis::Y), Right);
	const FVector2D Mouse = Player.GetActionValue(Controls->LookMouse).Get<FVector2D>();
	const FVector2D Stick = Player.GetActionValue(Controls->LookStick).Get<FVector2D>();
	Trail->Look(Mouse, Stick, Player.GetActionValue(Controls->Zoom).Get<float>());
	ReadStance(Player);
}

void ASoldierCharacter::ReadStance(UEnhancedPlayerInput& Player)
{
	const bool bSprint = Player.GetActionValue(Controls->Sprint).Get<bool>();
	if (bSprint && bIsCrouched) UnCrouch();
	GetCharacterMovement()->MaxWalkSpeed = bSprint ? RunSpeed : WalkSpeed;
	const bool bCrouch = Player.GetActionValue(Controls->Crouch).Get<bool>();
	if (bCrouch && !bCrouchHeld) { bIsCrouched ? UnCrouch() : Crouch(); }
	bCrouchHeld = bCrouch;
	const bool bJump = Player.GetActionValue(Controls->Jump).Get<bool>();
	if (bJump && !bJumpHeld) { bIsCrouched ? UnCrouch() : Jump(); }
	bJumpHeld = bJump;
	const bool bInteract = Player.GetActionValue(Controls->Interact).Get<bool>();
	if (bInteract && !bInteractHeld) TryBoardBuggy();
	bInteractHeld = bInteract;
}

ABuggyPawn* ASoldierCharacter::FindClosestBuggy() const
{
	ABuggyPawn* Closest = nullptr;
	double BestDist = BoardRangeCm;
	for (TActorIterator<ABuggyPawn> It(GetWorld()); It; ++It)
	{
		const double Dist = FVector::Dist(GetActorLocation(), It->GetActorLocation());
		if (Dist < BestDist)
		{
			BestDist = Dist;
			Closest = *It;
		}
	}
	return Closest;
}

void ASoldierCharacter::TryBoardBuggy()
{
	APlayerController* Player = Cast<APlayerController>(Controller);
	ABuggyPawn* Closest = FindClosestBuggy();
	if (!Player || !Closest) return;
	SeatedBuggy = Closest;
	SetActorHiddenInGame(true);
	SetActorEnableCollision(false);
	GetCharacterMovement()->DisableMovement();
	Player->Possess(Closest);
}

void ASoldierCharacter::CheckExitBuggy()
{
	APlayerController* Player = Cast<APlayerController>(SeatedBuggy->GetController());
	if (!Player || !Player->WasInputKeyJustPressed(EKeys::F))
	{
		return;
	}
	DismountBuggy(*Player);
}

void ASoldierCharacter::DismountBuggy(APlayerController& Player)
{
	const FTransform BuggyXform = SeatedBuggy->GetActorTransform();
	const FVector Side = BuggyXform.TransformPosition(FVector(0.0, -210.0, 95.0));
	SeatedBuggy.Reset();
	SetActorLocationAndRotation(Side, FRotator(0.0, BuggyXform.Rotator().Yaw, 0.0), false, nullptr, ETeleportType::TeleportPhysics);
	SetActorHiddenInGame(false);
	SetActorEnableCollision(true);
	GetCharacterMovement()->SetMovementMode(MOVE_Walking);
	Player.Possess(this);
}

void ASoldierCharacter::SetPreviewPose(float SpeedCmS, bool bCrouch, float Phase)
{
	ApplyClips();
	if (USoldierAnim* Anim = Cast<USoldierAnim>(GetMesh()->GetAnimInstance()))
	{
		Anim->SetPreviewState(SpeedCmS, bCrouch, Phase);
	}
}

void ASoldierCharacter::ClearPreviewPose()
{
	if (USoldierAnim* Anim = Cast<USoldierAnim>(GetMesh()->GetAnimInstance()))
	{
		Anim->ClearPreviewState();
	}
}

void ASoldierCharacter::ShowStatus() const
{
	if (!GEngine || !IsPlayerControlled())
	{
		return;
	}
	const TCHAR* Stance = bIsCrouched ? TEXT("CROUCH") : (GetVelocity().Size2D() > 210.f ? TEXT("RUN") : TEXT("STAND"));
	const FString Text = FString::Printf(TEXT("%s  %.1f m/s   WASD move  Shift run  C crouch  Space jump  F buggy"), Stance, GetVelocity().Size2D() / 100.f);
	GEngine->AddOnScreenDebugMessage(1, 0.f, FColor(255, 240, 210), Text);
}
