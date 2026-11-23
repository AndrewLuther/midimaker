import os
from pathlib import Path
import datetime
import csv

midi_filepath = "C:\\Git\\midimaker\\test\\maestro.midi"
output_dir = "C:\\Git\\midimaker\\test\\output"

vst_presets = [
    {
        "vst_name": "VST3i: sforzando (Plogue Art et Technologie, Inc)",
        "preset_name": "salamander",
        "dry": True,
        "id": "salamander"
    },
    {
        "vst_name": "VST3i: ARIA Player (Garritan)",
        "preset_name": "steinway",
        "dry": False,
        "id": "garritan_steinway"
    },
    {
        "vst_name": "VST3i: ARIA Player (Garritan)",
        "preset_name": "concert",
        "dry": False,
        "id": "garritan_concert"
    },
    {
        "vst_name": "VST3i: Pianoteq 9 (Modartt)",
        "preset_name": "bechstein",
        "dry": False,
        "id": "modartt_bechstein"
    },
    {
        "vst_name": "VST3i: Pianoteq 9 (Modartt)",
        "preset_name": "steinway",
        "dry": False,
        "id": "modartt_steinway"
    }
]

for vst_preset in vst_presets:
    RPR_InsertTrackAtIndex(0, True)

    track = RPR_GetTrack(0,0)

    RPR_TrackFX_AddByName(track, vst_preset["vst_name"], False, -1)
    RPR_TrackFX_SetPreset(track, 0, vst_preset["preset_name"])

    audio_filename = f"{vst_preset["id"]}.wav"

    RPR_SetEditCurPos(0, True, False)

    RPR_InsertMedia(midi_filepath, 0)

    RPR_GetSetProjectInfo_String(0, "RENDER_FILE", output_dir, True)

    RPR_GetSetProjectInfo_String(0, "RENDER_PATTERN", audio_filename, True)

    #RPR_GetSetProjectInfo(0, "RENDER_CHANNELS", 1, True) # render in mono

    RPR_Main_OnCommand(41824, 0) # render

    item = RPR_GetTrackMediaItem(track, 0)
    RPR_DeleteTrackMediaItem(track, item)

    RPR_UpdateArrange()