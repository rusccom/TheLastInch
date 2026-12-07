"""Fill an AScatterField with a relief layout's placement lines: kind X Y Z (cm) qx qy qz qw sx sy sz."""
import unreal


def place(layout, meshes, label):
    """One ScatterField holding every placement whose kind is a key of meshes."""
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    field = actors.spawn_actor_from_class(unreal.ScatterField, unreal.Vector(0, 0, 0))
    field.set_actor_label(label)
    for kind, transforms in read(layout, meshes).items():
        field.add_instances(meshes[kind], transforms)
        unreal.log(f"{label}: {len(transforms)} x {kind}")
    return field


def read(layout, kinds):
    """World transforms by kind."""
    found = {kind: [] for kind in kinds}
    with open(layout, encoding="utf-8") as fh:
        for line in fh:
            parts = line.split()
            if parts and parts[0] in found:
                found[parts[0]].append(transform([float(v) for v in parts[1:]]))
    return found


def transform(v):
    rotation = unreal.Quat(v[3], v[4], v[5], v[6]).rotator()
    return unreal.Transform(unreal.Vector(*v[:3]), rotation, unreal.Vector(*v[7:10]))
