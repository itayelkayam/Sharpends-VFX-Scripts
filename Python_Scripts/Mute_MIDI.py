import flvfx as vfx


class ModifiedVoice(vfx.Voice):
    parentVoice = None


def onTriggerVoice(incomingVoice):
    if vfx.context.form.getInputValue("Mute MIDI") == 0:
        v = ModifiedVoice(incomingVoice)
        v.parentVoice = incomingVoice
        v.trigger()


def onTick():
    for v in vfx.context.voices:
        v.copyFrom(v.parentVoice)


def onReleaseVoice(incomingVoice):
    for v in vfx.context.voices:
        if v.parentVoice == incomingVoice:
            v.release()


def createDialog():
    form = vfx.ScriptDialog("Sharpend's Muter", 'One Button Mute/Enable Midi')
    form.addInputCheckbox("Mute MIDI", 0,
                          hint='Mute MIDI notes when enabled')
    return form
