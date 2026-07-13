# import warnings
# warnings.filterwarnings(
#     "ignore",
#     category=UserWarning,
#     module="pretty_midi.instrument"
# )
import pretty_midi
import json
import os

from misc.directories import Directories
from misc.util import Util
from gen.config_parse import load_config
from gen.song import Song
from gen.config_parse import PitchMode, TimingMode

class MidiGenerator():
    def __init__(self, config_path:str=Directories.CONFIG_FILE, delib_params_path:str=Directories.DELIBERATE_PARAMS):
        self.delib_params = Util.load_json_into_dict(delib_params_path)
        self.config = load_config(str(config_path))

    def create_midi_file(self, output_path, file_index, total_files):
        # ref: https://github.com/craffel/pretty-midi
        midi_file = pretty_midi.PrettyMIDI()

        # the program names link in the pretty_midi docs is broken, use this instead: 
        # https://usermanuals.finalemusic.com/SongWriter2010Mac/Content/General_MIDI_Table.htm
        piano_program = pretty_midi.instrument_name_to_program('Acoustic Grand Piano')
        piano_inst = pretty_midi.Instrument(piano_program)

        # Generate a new song using the config
        song = Song(self.config, self.delib_params, file_index, total_files)

        # useful stats to know about notes (get put in file info below)
        velocities = []
        pitches = []
        lengths = []

        # Add each note in the song to the piano instrument
        for note in song.notes:
            # convert the notes we defined into pretty midi notes
            pm_note = pretty_midi.Note(velocity=note.velocity, pitch=note.pitch, 
                                       start=note.start, end=note.end)
            piano_inst.notes.append(pm_note)
            velocities.append(note.velocity)
            pitches.append(note.pitch)
            lengths.append(note.end - note.start)

        # Add piano instrument to the file
        midi_file.instruments.append(piano_inst)
        
        # write out the midi
        midi_file.write(str(output_path))

        file_info = {
            "number_of_notes": len(song.notes),
            "file_length": song.file_length,
            "note_velocity_range": song.note_velocity_range,
            "min_vel" : min(velocities),
            "max_vel" : max(velocities),
            "pitch_range" : song.pitch_range,
            "min_pitch": min(pitches),
            "max_pitch": max(pitches),
            "note_duration_range": song.note_duration_range,
            "min_duration":min(lengths),
            "max_duration":max(lengths)
        }

        if song.config.timing_mode == TimingMode.MEASURE:
            file_info["num_measures"] = song.num_measures
            file_info["beats_per_measure"] = song.beats_per_measure

        if song.config.pitch_mode == PitchMode.MELODY_HARMONY:
            file_info["key_shift"] = song.key_shift
        
        return file_info