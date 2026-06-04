from misc.util import Util
from misc.directories import Directories
from gen.midi_generator import MidiGenerator

import os

class RulesetMaker():
    def __init__(self):
        self.ruleset_params = Util.load_json_into_dict(Directories.RULESET_PARAMS)

    def create_ruleset(self, output_path=Directories.RULESET_OUTPUT):
        for filename in os.listdir(Directories.RULESET_CONFIGS):
            config_filepath = os.path.join(Directories.RULESET_CONFIGS, filename)
            subset_output_path = os.path.join(output_path, os.path.splitext(filename)[0])
            self._create_subset(subset_output_path, config_filepath)

    def _create_subset(self, output_path, config_filepath):

        midi_generator = MidiGenerator(True, config_filepath)

        for i in range(self.ruleset_params["songs_per_subset"]):
            filename = f"output{i}"
            midi_filepath = os.path.join(output_path, filename)
            file_info = midi_generator.create_midi_file(midi_filepath, i)