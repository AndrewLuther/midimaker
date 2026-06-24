import os
from pathlib import Path
import datetime

base_dir = "C:\Git\midimaker\data\output\gen_dataset\\2026"

RPR_InsertTrackAtIndex(0, True)

track = RPR_GetTrack(0,0)

RPR_TrackFX_AddByName(track, "VST3i: ARIA Player (Garritan)", False, -1)
RPR_TrackFX_SetPreset(track, 0, "piano")

for filename in os.listdir(base_dir):
    RPR_SetEditCurPos(0, True, False)

    midi_file = os.path.join(base_dir, filename)

    RPR_InsertMedia(midi_file, 0)

    RPR_GetSetProjectInfo_String(0, "RENDER_FILE", base_dir, True)

    base_filename = filename.split(".")[0]

    RPR_GetSetProjectInfo_String(0, "RENDER_PATTERN", f"{base_filename}.wav", True)

    RPR_Main_OnCommand(41824, 0) # render

    item = RPR_GetTrackMediaItem(track, 0)
    RPR_DeleteTrackMediaItem(track, item)

    RPR_UpdateArrange()
