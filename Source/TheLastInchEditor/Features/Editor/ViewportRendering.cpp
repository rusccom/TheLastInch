#include "Features/Editor/ViewportRendering.h"

#include "Editor/EditorPerformanceSettings.h"

void UViewportRendering::KeepDrawingInBackground()
{
	GetMutableDefault<UEditorPerformanceSettings>()->bThrottleCPUWhenNotForeground = false;
}
