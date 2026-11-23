import os
from datetime import datetime

class Directories():
    BASE = os.path.dirname(os.path.abspath(os.path.join(__file__, "..")))

    DATA = os.path.join(BASE, "data")

    SETTINGS = os.path.join(DATA, "settings")
    DELIBERATE_PARAMS = os.path.join(SETTINGS, "deliberate_params.json")
    HARMONY_SETTINGS = os.path.join(SETTINGS, "harmonies.json")
    CONFIG_FILE = os.path.join(SETTINGS, "config.yaml")

    DATA_OUTPUT = os.path.join(DATA, "output")

    NOISE_FILES = os.path.join(DATA, "noise")

    # Dataset Creation

    DATASET_SETTINGS = os.path.join(SETTINGS, "dataset")
    DATASET_PARAMS = os.path.join(DATASET_SETTINGS, "dataset.json")
    DATASET_CONFIGS = os.path.join(DATASET_SETTINGS, "configs")
    DATASET_DELIB_PARAMS = os.path.join(DATASET_SETTINGS, "deliberate_params")

    DATASET_OUTPUT = os.path.join(DATA_OUTPUT, "dataset")
    DATASET_MIDI_OUTPUT = os.path.join(DATASET_OUTPUT, "midi")
    DATASET_AUDIO_OUTPUT = os.path.join(DATASET_OUTPUT, "audio")

    DATASET_MIDI_FILE_INFO = os.path.join(DATASET_OUTPUT, "midi_file_info")

    DATASET_DRY = os.path.join(DATASET_AUDIO_OUTPUT, "dry")
    DATASET_REVERB = os.path.join(DATASET_AUDIO_OUTPUT, "reverb")


    DATASET_BACKUPS = os.path.join(DATA_OUTPUT, "dataset_backups")