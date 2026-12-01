from misc.util import Util
from misc.directories import Directories
from gen.midi_generator import MidiGenerator

import os
import json
import warnings
import random
import sys
from datetime import datetime
import subprocess
import shutil
import csv

from pedalboard.io import AudioFile
from pedalboard import Pedalboard, Reverb, Gain, Limiter
import numpy as np
import librosa
from audiomentations import Compose, AddBackgroundNoise, AddGaussianNoise
import soundfile as sf


class MidiMaker():
    def __init__(self):
        self.dataset = Util.load_json_into_dict(Directories.DATASET_PARAMS)

    def create_dataset(self, output_path=Directories.DATASET_OUTPUT, random_seed=None):
        self._copy_current_dataset_into_backups(output_path)
        Util.delete_files_in_dir(output_path)

        # set the seed for random events
        if random_seed == None:
            random_seed = random.randrange(sys.maxsize)
        random.seed(random_seed)

        # Create MIDI data
        midi_output_path = os.path.join(output_path, "midi")
        for structure_subset_params in self.dataset["structure_subsets"]:
            for param_subset_params in self.dataset["param_subsets"]:

                self._create_subset(midi_output_path, structure_subset_params, param_subset_params)

        dataset_creation_data = {
            "random_seed": random_seed,
            "date_created": str(datetime.now()),
            "dataset_params": self.dataset,
            "git_commit_id": self.get_git_revision_short_hash()
        }

        with open(os.path.join(output_path, "dataset_creation_data.json"), "w") as f:
            json.dump(dataset_creation_data, f, indent=2)

    def _copy_current_dataset_into_backups(self, output_path=Directories.DATASET_OUTPUT):

        creation_data_path = os.path.join(output_path, "dataset_creation_data.json")
        print(os.path.isfile(creation_data_path))
        if os.path.isfile(creation_data_path):
            with open(creation_data_path, "r") as f:
                data = json.load(f)
                timestamp = data["date_created"]
                dt = datetime.strptime(timestamp, "%Y-%m-%d %H:%M:%S.%f")
                formatted_timestamp = dt.strftime("%Y-%m-%d_%H-%M-%S")
                destination = os.path.join(Directories.DATASET_BACKUPS, formatted_timestamp)

                shutil.copytree(output_path, destination)

    # https://stackoverflow.com/questions/14989858/get-the-current-git-hash-in-a-python-script
    def get_git_revision_short_hash(self) -> str:
        return subprocess.check_output(['git', 'rev-parse', '--short', 'HEAD']).decode('ascii').strip()

    def _create_subset(self, output_path, structure_subset_params, param_subset_params):
        config_filepath = os.path.join(Directories.DATASET_CONFIGS, structure_subset_params["id"] + ".yaml")
        delib_param_filepath = os.path.join(Directories.DATASET_DELIB_PARAMS, param_subset_params["id"] + ".json")

        file_output_path = os.path.join(output_path, structure_subset_params["id"])
        file_output_path = os.path.join(file_output_path, param_subset_params["id"])

        os.makedirs(file_output_path, exist_ok=True)
        os.makedirs(Directories.DATASET_MIDI_FILE_INFO, exist_ok=True)
        midi_generator = MidiGenerator(config_filepath, delib_param_filepath)
        for i in range(self.dataset["songs_per_subset"]):
            filename_base = f"{structure_subset_params["short_id"]}_{param_subset_params["short_id"]}_{i}"
            midi_filename = f"{filename_base}.mid"
            midi_filepath = os.path.join(file_output_path, midi_filename)
            file_info = midi_generator.create_midi_file(midi_filepath, i, self.dataset["songs_per_subset"])
            file_info_filename = f"{filename_base}.json"
            file_info_filepath = os.path.join(Directories.DATASET_MIDI_FILE_INFO, file_info_filename)

            with open(file_info_filepath, "w") as fp:
                json.dump(file_info, fp, indent=2)

    # Make sure to render the dry subset before running this
    def _create_effect_subsets(self):
        basic_only = self.dataset["effect_basic_only"]
        effect_settings:dict = self.dataset["effects"]

        metadata = []

        for id in effect_settings.keys():
            print(f"Creating {id} effect subset ... ")
            for effect_setting in effect_settings[id]:
                output_dir = os.path.join(Directories.DATASET_AUDIO_OUTPUT, id, effect_setting["id"])
                print(f"     subfolder: {effect_setting["id"]}")
                Util.delete_files_in_dir(output_dir)
                for subfolder in os.listdir(Directories.DATASET_DRY):
                    subdir = os.path.join(Directories.DATASET_DRY, subfolder)
                    for subsubfolder in os.listdir(subdir):
                        if basic_only and subsubfolder != "basic": continue
                        subsubdirectory = os.path.join(subdir, subsubfolder)
                        for filename in os.listdir(subsubdirectory):
                            dry_filepath = os.path.join(subsubdirectory, filename)
                            wet_filepath = os.path.join(output_dir, subfolder, subsubfolder, filename)

                            os.makedirs(os.path.join(output_dir, subfolder, subsubfolder), exist_ok=True)
                            filepath = os.path.relpath(wet_filepath, Directories.DATASET_OUTPUT)
                            labelpath = os.path.join("midi", subfolder, subsubfolder, os.path.splitext(filename)[0] + ".mid")
                            fileinfopath = os.path.join("midi_file_info", os.path.splitext(filename)[0] + ".json")
                            metadata_row = [effect_setting["id"], subsubfolder, subfolder, filepath, labelpath, fileinfopath]
                            metadata.append(metadata_row)
                            
                            if id == "reverb":
                                self._add_reverb(dry_filepath, wet_filepath, effect_setting["room_size"])
                            elif id == "noise":
                                self._add_noise(dry_filepath, wet_filepath, effect_setting["snr_db"])
                            else:
                                warnings.warn(f"Effect type {id} has not been implemented.", stacklevel=2)
                                return

        # update the metadata file
        metadata_path = os.path.join(Directories.DATASET_OUTPUT, "metadata.csv")
        with open(metadata_path, mode="a", newline='', encoding="utf-8") as f:
            writer = csv.writer(f)
            for row in metadata:
                writer.writerow(row)

    def _add_reverb(self, dry_filepath, wet_filepath, room_size):
        with AudioFile(dry_filepath) as f:
            audio = f.read(f.frames)
            board = Pedalboard([Reverb(room_size=room_size), Gain(gain_db=5), Limiter(threshold_db=-1)])
            effected = board(audio, f.samplerate)

        with AudioFile(wet_filepath, "w", f.samplerate, f.num_channels) as o:
            o.write(effected)

    def _add_noise(self, dry_filepath, wet_filepath, snr_db, noise_path=os.path.join(Directories.NOISE_FILES, "wind_rain_mono_short.wav")):
        audio, sr = librosa.load(dry_filepath, sr=None, mono=True)
        augment = Compose([
            AddBackgroundNoise(noise_path, p=1.0, min_snr_db=snr_db, max_snr_db=snr_db)
        ])

        augmented_audio = augment(samples=audio, sample_rate=sr)
        sf.write(wet_filepath, augmented_audio, sr)


