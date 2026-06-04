import os
import random
import sys
from datetime import datetime
import json
from pathlib import Path

import pandas as pd
import numpy as np
import mido
#import fluidsynth
import soundfile as sf

from misc.directories import Directories
from misc.util import Util

from gen.midi_generator import MidiGenerator

class DatasetGenerator():
    def __init__(self):
        self.metadata = []
        self.params = self._get_params()
        self.num_samples = self.params["num_samples"]
        self.metadata_cols = self._get_metadata_columns()
        self.percent_test = self.params["percent_test"]
        self.percent_val = self.params["percent_val"]
        self.use_deliberate_params = self.params["deliberate_params"] == "True"
        self.midi_gen = MidiGenerator(self.use_deliberate_params)

    def create_dataset(self, output_path, random_seed=None, create_audio=False, soundfont=Directories.DEFAULT_SOUNDFONT):
        # clear out the dataset folder if it already exists
        if os.path.exists(output_path):
            Util.delete_files_in_dir(output_path)

        # set the seed for random events
        if random_seed == None:
            random_seed = random.randrange(sys.maxsize)
        random.seed(random_seed)

        current_year = datetime.now().year

        test_indices, val_indices = self._get_test_val_indices()

        for i in range(self.num_samples):
            filename = f"output{i}.mid"
            print(f"Creating {filename} ...")
            filepath = str(Path(output_path) / Path(str(current_year)))
            if not os.path.exists(filepath):
                os.makedirs(filepath)

            midi_filepath = os.path.join(filepath, filename)
            file_info = self.midi_gen.create_midi_file(midi_filepath, i)

            # once we have first midi file, take the song params and populate them in metadata columns
            if i == 0:
                if self.params["metadata_columns"]["song_params"] == "True":
                    for param in file_info.keys(): 
                        # file_length added based on if duration column is true in dataset_parameters.json
                        if param != "file_length": self.metadata_cols.append(param)
            
            if create_audio: self._create_audio_file(midi_filepath, filepath / Path(f"output{i}.wav"), soundfont=soundfont)

            metadata_row = self._create_metadata_row(i, file_info, test_indices, val_indices)
            self.metadata.append(metadata_row)

        metadata = pd.DataFrame(self.metadata, columns=self.metadata_cols)
        metadata.to_csv(str(output_path / Path("metadata.csv")), index=False)

        self._create_dataset_parameter_file(output_path, random_seed)

    
    def _get_params(self):
        with open(Directories.DATASET_PARAMS) as file:
            params = json.load(file)
        return params
    

    def _get_metadata_columns(self):
        columns = []
        
        for col in self.params["metadata_columns"].keys():
            if col == "song_params":
                pass
            elif self.params["metadata_columns"][col] == "True": columns.append(col)

        return columns
    
    def _create_metadata_row(self, sample_number, file_info:dict[str, any], test_indices, val_indices):
        row = []

        for col in self.metadata_cols:
            match col:
                case "canonical_composer": row_value = "music-gen"
                case "canonical_title": row_value = f"output{sample_number}"
                case "split":
                    if sample_number in test_indices:
                        row_value = "test"
                    elif sample_number in val_indices:
                        row_value = "validation"
                    else:
                        row_value = "train"
                case "year": row_value = datetime.now().year
                case "midi_filename": row_value = f"{datetime.now().year}/output{sample_number}.midi"
                case "audio_filename": row_value = f"{datetime.now().year}/output{sample_number}.wav"
                case "duration": row_value = file_info["file_length"]
                case _:
                    # if it's not defined here, it's a parameter from the file info
                    row_value = file_info.get(col)

            row.append(row_value)

        return row
    
    def _get_test_val_indices(self):
        indices = [i for i in range(self.num_samples)]
        test_indices = random.sample(indices, int(self.num_samples*self.percent_test))
        indices = [i for i in indices if not(i in test_indices)]
        val_indices = random.sample(indices, int(self.num_samples*self.percent_val))

        return test_indices, val_indices
    
    def _create_dataset_parameter_file(self, output_path, random_seed):
        midi_gen_config = self.midi_gen.config
        dataset_config = self.params
        with open(Directories.HARMONY_SETTINGS) as file:
            harmony_config = json.load(file)

        json_dict = {
                        "description": dataset_config["description"],
                        "num_samples": dataset_config["num_samples"],
                        "seed": random_seed,
                        "harmony_config": json.dumps(harmony_config),
                        "midi_gen_config": str(midi_gen_config)
                     }
        
        json_string = json.dumps(json_dict, indent=4)

        filename = "creation_parameters.json"
        with open(output_path / Path(filename), "w") as f:
            f.write(json_string)
    
    def _create_audio_file(self, midi_filepath, audio_filepath, soundfont=Directories.DEFAULT_SOUNDFONT):
        midi_data = mido.MidiFile(str(midi_filepath))

        sr = 44100
        # fs = fluidsynth.Synth(gain=0.01)
        # sfid = fs.sfload(str(soundfont))
        # fs.program_select(0, sfid, 0, 0)

        # # https://pypi.org/project/pyfluidsynth/
        # samples = []
        # for msg in midi_data:
        #     frames = sr * msg.time
        #     samples = np.append(samples, fs.get_samples(int(frames)))
        #     if msg.type == "note_on": fs.noteon(0, msg.note, msg.velocity)
        #     if msg.type == "note_off": fs.noteoff(0, msg.note)
        # # add a second of silence at end of file
        # samples = np.append(samples, fs.get_samples(int(sr*1)))
        # audio = np.asarray(samples, dtype=np.float32).reshape(-1, 2)
        # audio /= np.abs(audio).max()
        # sf.write(audio_filepath, audio, sr)