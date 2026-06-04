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
from gen.config_parse import load_config
from gen.song import Song
from gen.config_parse import PitchMode, TimingMode

class MidiGenerator():
    def __init__(self, use_deliberate_params:bool, config_path:str=Directories.CONFIG_FILE):
        self.use_deliberate_params = use_deliberate_params
        self.config = load_config(str(config_path))

    def create_midi_file(self, output_path, file_index):
        # ref: https://github.com/craffel/pretty-midi
        midi_file = pretty_midi.PrettyMIDI()

        # the program names link in the pretty_midi docs is broken, use this instead: 
        # https://usermanuals.finalemusic.com/SongWriter2010Mac/Content/General_MIDI_Table.htm
        piano_program = pretty_midi.instrument_name_to_program('Acoustic Grand Piano')
        piano_inst = pretty_midi.Instrument(piano_program)

        # load the config for deliberate parameters if relevant (these allow for locking/cycling of specific generation parameters)
        if self.use_deliberate_params:
            with open(Directories.DELIBERATE_PARAMS) as file:
                deliberate_params = json.load(file)
        else:
            deliberate_params = {}

        # Generate a new song using the config
        song = Song(self.config, deliberate_params, file_index)

        # Add each note in the song to the piano instrument
        for note in song.notes:
            # convert the notes we defined into pretty midi notes
            pm_note = pretty_midi.Note(velocity=note.velocity, pitch=note.pitch, 
                                       start=note.start, end=note.end)
            piano_inst.notes.append(pm_note)

        # Add piano instrument to the file
        midi_file.instruments.append(piano_inst)
        
        # write out the midi
        midi_file.write(str(output_path))

        # return information about the midi file
        if song.config.timing_mode == TimingMode.QUANTIZE and song.config.pitch_mode == PitchMode.MELODY_HARMONY:
            file_info = {
                "number_of_notes": len(song.notes),
                "file_length": song.file_length,
                "harmony_range_lower": song.harmony_range[0],
                "harmony_range_upper": song.harmony_range[1],
                "melody_range_lower": song.melody_range[0],
                "melody_range_upper": song.melody_range[1],
                "key_shift": song.key_shift,
                "num_measures": song.num_measures,
                "beats_per_measure": song.beats_per_measure
            }

        else:
            file_info = {
                "number_of_notes": len(song.notes),
                "file_length": song.file_length,
            }
        
        #self.export_song_json(song, os.path.splitext(os.path.basename(output_path))[0] + ".json")

        return file_info
    
    # def export_song_json(self, song:Song, filename, output_dir = Directories.SONG_METADATA):
    #     os.makedirs(output_dir, exist_ok=True)
    #     notes = []
    #     for note in song.notes:
    #         note_metadata = {
    #             "pitch": note.pitch,
    #             "onset": note.start,
    #             "offset": note.end,
    #             "velocity": note.velocity,
    #             "beat": note.beat
    #         }
            
    #         if song.config.pitch_mode == PitchMode.MELODY_HARMONY: note_metadata["possible_pitches"] = note.possible_pitches,
    #         notes.append(note_metadata)

    #     song_metadata = {
    #         "notes" : notes
    #     }

    #     filepath = os.path.join(output_dir, filename)
    #     with open(filepath, 'w') as f:
    #         json.dump(song_metadata, f, indent=4)

    
    # def _format_harmonic_structure(self, song:Song):
    #     timing_buffer = 0.5
    #     formatted_harmonic_structure = []
    #     i = 0
    #     for harmony in song.harmony_indices:
    #         num_beats = song.beats_per_measure * song.num_measures
    #         quantize_interval = (song.file_length - (2*timing_buffer)) / num_beats
    #         start = ((i) * quantize_interval) + timing_buffer

    #         i += 1