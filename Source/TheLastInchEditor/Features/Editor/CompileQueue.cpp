#include "Features/Editor/CompileQueue.h"

#include "AssetCompilingManager.h"
#include "ShaderCompiler.h"

int32 UCompileQueue::RemainingJobs()
{
	return GShaderCompilingManager->GetNumRemainingJobs() + FAssetCompilingManager::Get().GetNumRemainingAssets();
}

void UCompileQueue::FinishAll()
{
	FAssetCompilingManager::Get().FinishAllCompilation();
	GShaderCompilingManager->FinishAllCompilation();
}
