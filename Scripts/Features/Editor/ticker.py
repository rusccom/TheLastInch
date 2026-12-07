"""Run editor steps across engine ticks so the viewport renders between them."""
import traceback
import unreal

AGAIN = object()  # returned by a step that wants to run again next tick


def run(steps):
    """Steps are callables (run once, or again while they return AGAIN) or ints (frames to wait).
    Any error logs its traceback, drops the remaining steps and quits the editor."""
    queue = list(steps)
    wait = [0]

    def tick(_delta):
        if wait[0] > 0:
            wait[0] -= 1
            return True
        if not queue:
            return False
        step = queue.pop(0)
        if isinstance(step, int):
            wait[0] = step
        elif not attempt(step, queue):
            queue.clear()
        return True

    unreal.register_ticker_callback(tick)


def attempt(step, queue):
    try:
        if step() is AGAIN:
            queue.insert(0, step)
        return True
    except Exception:
        unreal.log_error(traceback.format_exc())
        unreal.SystemLibrary.quit_editor()
        return False


def assets_scanned():
    """Step that waits for the asset registry's startup scan."""
    return AGAIN if unreal.AssetRegistryHelpers.get_asset_registry().is_loading_assets() else None
