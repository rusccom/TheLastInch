#include "Features/Scatter/ScatterField.h"

#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/CollisionProfile.h"
#include "Engine/StaticMesh.h"

AScatterField::AScatterField()
{
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	RootComponent->SetMobility(EComponentMobility::Static);
}

void AScatterField::AddInstances(UStaticMesh* Mesh, const TArray<FTransform>& Transforms, bool bCollide)
{
	if (Mesh && !Transforms.IsEmpty())
	{
		Layer(Mesh, bCollide)->AddInstances(Transforms, false, true);
	}
}

UInstancedStaticMeshComponent* AScatterField::Layer(UStaticMesh* Mesh, bool bCollide)
{
	TInlineComponentArray<UInstancedStaticMeshComponent*> Present(this);
	for (UInstancedStaticMeshComponent* Existing : Present)
	{
		const bool bHasCol = Existing->GetCollisionEnabled() != ECollisionEnabled::NoCollision;
		if (Existing->GetStaticMesh() == Mesh && bHasCol == bCollide)
		{
			return Existing;
		}
	}
	const FName CompName(*FString::Printf(TEXT("%s_%s"), *Mesh->GetName(), bCollide ? TEXT("Solid") : TEXT("Decor")));
	UInstancedStaticMeshComponent* Added = NewObject<UInstancedStaticMeshComponent>(this, CompName, RF_Transactional);
	Added->SetMobility(EComponentMobility::Static);
	Added->SetupAttachment(RootComponent);
	Added->SetStaticMesh(Mesh);
	Added->SetCollisionProfileName(bCollide ? UCollisionProfile::BlockAll_ProfileName : UCollisionProfile::NoCollision_ProfileName);
	AddInstanceComponent(Added);
	Added->RegisterComponent();
	return Added;
}
