import os
from datetime import datetime

class Directories():
    BASE = os.path.dirname(os.path.abspath(os.path.join(__file__, "..")))

    DATA = os.path.join(BASE, "data")

    SOUNDFONTS = os.path.join(DATA, "soundfonts")
    DEFAULT_SOUNDFONT = os.path.join(SOUNDFONTS, "000_Grand_Piano-1.sf2")

    SETTINGS = os.path.join(DATA, "settings")
    DATASET_PARAMS = os.path.join(SETTINGS, "dataset_parameters.json")
    DELIBERATE_PARAMS = os.path.join(SETTINGS, "deliberate_params.json")
    HARMONY_SETTINGS = os.path.join(SETTINGS, "harmonies.json")
    CONFIG_FILE = os.path.join(SETTINGS, "config.yaml")

    DATA_OUTPUT = os.path.join(DATA, "output")
    DATASET_OUTPUT = os.path.join(DATA_OUTPUT, "gen_dataset")

    NOISE_FILES = os.path.join(DATA, "noise")

    # Ruleset Creation

    RULESET_SETTINGS = os.path.join(SETTINGS, "ruleset")
    RULESET_PARAMS = os.path.join(RULESET_SETTINGS, "ruleset.json")
    RULESET_CONFIGS = os.path.join(RULESET_SETTINGS, "configs")
    RULESET_DELIB_PARAMS = os.path.join(RULESET_SETTINGS, "deliberate_params")

    RULESET_OUTPUT = os.path.join(DATA_OUTPUT, "ruleset_dataset")
    RULESET_MIDI_OUTPUT = os.path.join(RULESET_OUTPUT, "midi")
    RULESET_AUDIO_OUTPUT = os.path.join(RULESET_OUTPUT, "audio")

    RULESET_MIDI_FILE_INFO = os.path.join(RULESET_OUTPUT, "midi_file_info")

    RULESET_DRY = os.path.join(RULESET_AUDIO_OUTPUT, "dry")
    RULESET_REVERB = os.path.join(RULESET_AUDIO_OUTPUT, "reverb")


    RULESET_BACKUPS = os.path.join(DATA_OUTPUT, "ruleset_backups")