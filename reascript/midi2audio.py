import os
from pathlib import Path
import datetime

RPR_InsertTrackAtIndex(0, True)

track = RPR_GetTrack(0,0)

RPR_TrackFX_AddByName(track, "VST3i: ARIA Player (Garritan)", False, -1)
RPR_TrackFX_SetPreset(track, 0, "piano")

dataset_dir = "C:\\Git\\midimaker\\data\\output\\ruleset_dataset"

midi_dir = os.path.join(dataset_dir, "midi")
audio_dir = os.path.join(dataset_dir, "audio", "dry")

for subfolder in os.listdir(midi_dir):
    subdir = os.path.join(midi_dir, subfolder)
    for subsubfolder in os.listdir(subdir):
        subsubdirectory = os.path.join(subdir, subsubfolder)
        for filename in os.listdir(subsubdirectory):
            midi_filepath = os.path.join(subsubdirectory, filename)
            base_filename = filename.split(".")[0]
            audio_filename = f"{base_filename}.wav"
            audio_path = os.path.join(audio_dir, subfolder, subsubfolder)

            RPR_SetEditCurPos(0, True, False)

            RPR_InsertMedia(midi_filepath, 0)

            RPR_GetSetProjectInfo_String(0, "RENDER_FILE", audio_path, True)

            RPR_GetSetProjectInfo_String(0, "RENDER_PATTERN", audio_filename, True)

            RPR_Main_OnCommand(41824, 0) # render

            item = RPR_GetTrackMediaItem(track, 0)
            RPR_DeleteTrackMediaItem(track, item)

            RPR_UpdateArrange()
