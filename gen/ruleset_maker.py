from misc.util import Util
from misc.directories import Directories
from gen.midi_generator import MidiGenerator

import os
import json

class RulesetMaker():
    def __init__(self):
        self.ruleset_params = Util.load_json_into_dict(Directories.RULESET_PARAMS)

    def create_ruleset(self, output_path=Directories.RULESET_OUTPUT):
        Util.delete_files_in_dir(output_path)

        # Create MIDI data
        midi_output_path = os.path.join(output_path, "midi")
        for structure_subset_params in self.ruleset_params["structure_subsets"]:
            for param_subset_params in self.ruleset_params["param_subsets"]:

                self._create_subset(midi_output_path, structure_subset_params, param_subset_params)

    def _create_subset(self, output_path, structure_subset_params, param_subset_params):
        config_filepath = os.path.join(Directories.RULESET_CONFIGS, structure_subset_params["id"] + ".yaml")
        delib_param_filepath = os.path.join(Directories.RULESET_DELIB_PARAMS, param_subset_params["id"] + ".json")

        print(config_filepath)
        print(delib_param_filepath)

        file_info_output_path = os.path.join(output_path, "file_info")

        file_output_path = os.path.join(output_path, structure_subset_params["id"])
        file_output_path = os.path.join(file_output_path, param_subset_params["id"])


        os.makedirs(file_output_path, exist_ok=True)
        os.makedirs(file_info_output_path, exist_ok=True)
        midi_generator = MidiGenerator(config_filepath, delib_param_filepath)
        for i in range(self.ruleset_params["songs_per_subset"]):
            filename_base = f"{structure_subset_params["short_id"]}_{param_subset_params["short_id"]}_{i}"
            midi_filename = f"{filename_base}.mid"
            midi_filepath = os.path.join(file_output_path, midi_filename)
            file_info = midi_generator.create_midi_file(midi_filepath, i, self.ruleset_params["songs_per_subset"])
            file_info_filename = f"{filename_base}.json"
            file_info_filepath = os.path.join(file_info_output_path, file_info_filename)

            with open(file_info_filepath, "w") as fp:
                json.dump(file_info, fp, indent=2)

