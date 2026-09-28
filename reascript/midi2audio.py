import os
from pathlib import Path
import datetime
import csv

dataset_dir = "C:\\Git\\midimaker\\data\\output\\ruleset_dataset"
metadata_path = os.path.join(dataset_dir, "metadata.csv")
metadata = [["audio_subset", "midi_subset", "structure_subset", "filepath", "labelpath", "fileinfopath"]]

vst_presets = [
    {
        "vst_name": "VST3i: sforzando (Plogue Art et Technologie, Inc)",
        "preset_name": "salamander",
        "dry": True
    },
    {
        "vst_name": "VST3i: ARIA Player (Garritan)",
        "preset_name": "steinway",
        "dry": False
    },
    {
        "vst_name": "VST3i: ARIA Player (Garritan)",
        "preset_name": "concert",
        "dry": False
    },
    {
        "vst_name": "VST3i: Pianoteq 9 (Modartt)",
        "preset_name": "bechstein",
        "dry": False
    },
    {
        "vst_name": "VST3i: Pianoteq 9 (Modartt)",
        "preset_name": "steinway",
        "dry": False
    }
]

basic_only = True
limit = 10000000

i = 1

for vst_preset in vst_presets:
    RPR_InsertTrackAtIndex(0, True)

    track = RPR_GetTrack(0,0)

    RPR_TrackFX_AddByName(track, vst_preset["vst_name"], False, -1)
    RPR_TrackFX_SetPreset(track, 0, vst_preset["preset_name"])

    midi_dir = os.path.join(dataset_dir, "midi")
    if vst_preset["dry"]:
        audio_subset = "dry"
        audio_dir = os.path.join(dataset_dir, "audio", audio_subset)
        
    else:
        audio_subset = f"vst-{i}"
        audio_dir = os.path.join(dataset_dir, "audio", "vst", audio_subset)
        i += 1

    
    j = 0
    for subfolder in os.listdir(midi_dir): # structure subset
        subdir = os.path.join(midi_dir, subfolder)
        for subsubfolder in os.listdir(subdir): # notelevel subset
            if basic_only and subsubfolder != "basic": continue
            subsubdirectory = os.path.join(subdir, subsubfolder)
            for filename in os.listdir(subsubdirectory):
                if j == limit: break
                midi_filepath = os.path.join(subsubdirectory, filename)
                base_filename = filename.split(".")[0]
                audio_filename = f"{base_filename}.wav"
                audio_path = os.path.join(audio_dir, subfolder, subsubfolder)

                fileinfopath = os.path.join("midi_file_info", f"{base_filename}.json")

                metadata.append([audio_subset, subsubfolder, subfolder, os.path.join(os.path.relpath(audio_path, dataset_dir), audio_filename), os.path.relpath(midi_filepath, dataset_dir), fileinfopath])

                RPR_SetEditCurPos(0, True, False)

                RPR_InsertMedia(midi_filepath, 0)

                RPR_GetSetProjectInfo_String(0, "RENDER_FILE", audio_path, True)

                RPR_GetSetProjectInfo_String(0, "RENDER_PATTERN", audio_filename, True)

                RPR_GetSetProjectInfo(0, "RENDER_CHANNELS", 1, True) # render in mono

                RPR_Main_OnCommand(41824, 0) # render

                item = RPR_GetTrackMediaItem(track, 0)
                RPR_DeleteTrackMediaItem(track, item)

                RPR_UpdateArrange()
                j += 1

with open(metadata_path, mode="w", newline='', encoding="utf-8") as f:
    writer = csv.writer(f)
    for row in metadata:
        writer.writerow(row)
