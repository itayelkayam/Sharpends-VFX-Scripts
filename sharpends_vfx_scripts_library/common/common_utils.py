import flvfx as vfx


def get_group_controller(group, name):
    return vfx.context.form.getInputValue(f"{group.NAME}: {name}")
