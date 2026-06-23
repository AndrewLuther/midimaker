import random
from typing import Tuple
import json
import warnings
from itertools import combinations, combinations_with_replacement

from gen.config_parse import PitchMode, TimingMode
from misc.util import Util
from misc.directories import Directories


class Song():
    TIMING_BUFFER = 0.5
    def __init__(self, config, deliberate_params:dict, song_index:int, total_files:int):
        self.config = config
        self.song_index = song_index
        self.total_files = total_files
        self.deliberate_params:dict = deliberate_params
        self.notes:list[Note] = []

        self.timing_config = self.config.get_timing_config()
        self.pitch_config = self.config.get_pitch_config()

        # parameter function

        self._set_song_specific_parmeters()

        # generate song
        
        self._generate_song()

    def _determine_song_specific_parameter_value(self, param, param_name):
        locked_params = self.deliberate_params.get("locked_params")
        explore_params = self.deliberate_params.get("explore_params")

        if locked_params is not None and explore_params is not None:
            if param_name in locked_params.keys():
                return locked_params[param_name]
            elif param_name in explore_params.keys():
                explore_vals = explore_params[param_name]
                if type(explore_vals) is not list:
                    return explore_vals
                if self.total_files == 1: incr = 0
                else: incr = (explore_vals[1] - explore_vals[0]) / (self.total_files - 1)
                return round(explore_vals[0] + (self.song_index*incr))

        if type(param) is not list: return param    
        elif len(param) > 2: return Util.get_random_value_from_list(param)
        else: return Util.get_random_value_in_range(param)

    def _determine_song_specific_range_parameter_value(self, param, param_name, with_replacement=False, round=False):
        locked_params = self.deliberate_params.get("locked_params")
        explore_params = self.deliberate_params.get("explore_params")

        if locked_params is not None and explore_params is not None:
            if param_name in locked_params.keys():
                return locked_params[param_name]
            elif param_name in explore_params.keys():
                value_range = explore_params[param_name]

                if not(Util.is_valid_n_choose_2(self.total_files)): warnings.warn("The number of files is not in the binomial dist.", stacklevel=2)

                range_splits = Util.inverse_choose_2(self.total_files)
                # With replacement, we get one less split because we need an additional combination for each split
                if with_replacement: range_splits -= 1
                incr = (value_range[1] - value_range[0]) / (range_splits - 1)

                if round:
                    split_values = [int(split*incr) + value_range[0] for split in range(range_splits)]
                else:
                    split_values = [split*incr + value_range[0] for split in range(range_splits)]
                if with_replacement:
                    file_ranges = [combination for combination in combinations_with_replacement(split_values, 2)]
                else:
                    file_ranges = [combination for combination in combinations(split_values, 2)]

                file_ranges
                return file_ranges[self.song_index]
            
        return param


    def _set_song_specific_parmeters(self):

        self.file_length = self._determine_song_specific_parameter_value(self.timing_config.file_length, "timing_config.file_length")
        self.num_notes = self._determine_song_specific_parameter_value(self.config.num_notes, "config.num_notes")
        self.note_duration_range = self._determine_song_specific_range_parameter_value(self.config.note_duration, "config.note_duration", with_replacement=True)
        self.note_velocity_range = self._determine_song_specific_range_parameter_value(self.config.velocity.note_velocity, "config.velocity.note_velocity", with_replacement=True, round=True)
        self.pitch_range = self._determine_song_specific_range_parameter_value(self.pitch_config.pitch_range, "pitch_config.pitch_range", with_replacement=False, round=True)       

        if self.config.timing_mode == TimingMode.MEASURE:
            self.equally_split_beat_strength_velocity = self._determine_song_specific_parameter_value(self.timing_config.equally_split_beat_strength_velocity, "timing_config.equally_split_beat_strength_velocity")

        # Timing song specific parameters
        if self.config.timing_mode == TimingMode.MEASURE:
            self.num_measures = self._determine_song_specific_parameter_value(self.timing_config.num_measures, "timing_config.num_measures")
            self.beats_per_measure = self._determine_song_specific_parameter_value(self.timing_config.beats_per_measure, "timing_config.beats_per_measure")
            
        # Tracking to ensure it doesn't generate the same pitches on the same beats
        self.pitch_beats = {}

        # Tracking for random timing to ensure notes don't overlap with each other, has timing ranges availible for each pitch to be placed in
        # which can be randomly selected from
        self.pitch_timings = {}
        
        # Pitch song specific parameters
        if self.config.pitch_mode == PitchMode.SUBSET or self.config.pitch_mode == PitchMode.MELODY_HARMONY:
            if self.pitch_config.randomize_key:
                # shift to be applied to all pitches to randomly change the key of the song
                self.key_shift = random.randint(0, 11)
                #print(f"key shift is {self.key_shift}")
            else:
                self.key_shift = 0

        if self.config.pitch_mode == PitchMode.MELODY_HARMONY:
            self.equally_split_melody_harmony = self.pitch_config.equally_split_melody_harmony
            if self.equally_split_melody_harmony:
                halfway_point = self.pitch_range[0] + ((self.pitch_range[1] - self.pitch_range[0]) // 2)
                self.melody_range = [halfway_point, self.pitch_range[1]]
                self.harmony_range = [self.pitch_range[0], halfway_point - 1]
            else:
                self.melody_range = self._choose_pitch_range(self.pitch_config.melody_range, self.pitch_config.melody_range_subset)
                self.harmony_range = self._choose_pitch_range(self.pitch_config.harmony_range, self.pitch_config.harmony_range_subset)

            if self.pitch_config.change_harmonies:
                if self.config.timing_mode != TimingMode.MEASURE: raise Exception("Timing mode must be set to 'measure' for harmonies to change.")
                self.harmonic_structure = self._create_harmonic_structure()

    def _create_harmonic_structure(self):
        # load harmonies from harmonies.json
        with open(Directories.HARMONY_SETTINGS) as file:
            harmonies = json.load(file)

        note_subsets = harmonies["note_subsets"]

        # add pitch shift to the harmonies
        for note_subset in note_subsets:
            for i in range(len(note_subset["melody"])):
                note_subset["melody"][i] = (note_subset["melody"][i] + self.key_shift) % 12 
            for i in range(len(note_subset["harmony"])):
                note_subset["harmony"][i] = (note_subset["harmony"][i] + self.key_shift) % 12 

        harmonic_structure = []

        previous_harmony_index = None

        measure_number = 0
        while measure_number < self.num_measures:
            # if the start/end on tonic setting is on, and its the first or last measure, use first harmony defined
            if self.pitch_config.start_and_end_on_tonic and (measure_number == 0 or measure_number >= self.num_measures-self.pitch_config.harmony_measure_interval):
                harmony_index = 0
            else:
                exclusions = []
                if self.pitch_config.change_harmony_every_measure: exclusions.append(previous_harmony_index)
                if self.pitch_config.start_and_end_on_tonic and measure_number == self.num_measures-2: exclusions.append(0)
                if len(exclusions) == len(note_subsets): raise Exception("Not enough harmonies defined for given harmony settings.")
                harmony_index = random.choice([i for i in range(0,len(note_subsets)) if i not in exclusions])

            harmony = note_subsets[harmony_index]

            for i in range (self.pitch_config.harmony_measure_interval):
                harmonic_structure.append(harmony)
                measure_number += 1
                if measure_number == self.num_measures:
                    break

            previous_harmony_index = harmony_index
            
        return harmonic_structure

    def _choose_pitch_range(self, pitch_range, pitch_range_subset):
        pitch_range_lower = random.randint(pitch_range[0], pitch_range[1]-(pitch_range_subset-1))
        pitch_range_upper = pitch_range_lower + (pitch_range_subset - 1)
        return [pitch_range_lower, pitch_range_upper]

    def _generate_song(self):
        for i in range(self.num_notes):
            # create a note
            note = Note(self, i)
                
            if note.velocity and note.start and note.end and note.pitch:
                self.notes.append(note)
            else:
                warnings.warn(f"Ran out of room for notes! Song:{self.song_index}")

    # simple getter to access config from other classes
    def get_config(self):
        return self.config

class Note():
    def __init__(self, song:Song, note_number:int):
        self.note_number = note_number
        self.song = song

        self.velocity = None
        self.start = None
        self.duration = None
        self.end = None
        self.pitch = None

        self.beat = None
        self.is_melody_note = False # This is used for melody/harmony generation only

        self._create_note()

    def _get_pitches_in_range(self, pitch_classes, pitch_range):
        pitches = []

        for pitch in range(pitch_range[0], pitch_range[1] + 1):
            for pitch_class in pitch_classes:
                pitch_class = (pitch_class + self.song.key_shift) % 12 
                if pitch % 12 == pitch_class: pitches.append(pitch)

        if len(pitches) == 0:
            raise Exception("The pitch subsets you specified did not yield any valid set of pitches. Adjust pitch-related parameters and try again.")

        return pitches
        
    # get a random valid combination of pitch and onset out of the options left availible    
    def _get_random_valid_onset_and_pitch(self, possible_pitches:list[int]):
        possible_timings = []
        for pitch in possible_pitches:
            unoccupied_time_ranges = self.song.pitch_timings.setdefault(pitch, [(self.song.TIMING_BUFFER, self.song.file_length - self.song.TIMING_BUFFER)])
            for unoccupied_time_range in unoccupied_time_ranges:
                if (unoccupied_time_range[1] - unoccupied_time_range[0]) >= self.duration:
                    possible_timings.append({
                        "min_onset": unoccupied_time_range[0],
                        "max_onset": unoccupied_time_range[1]-self.duration,
                        "pitch": pitch
                    })

        if len(possible_timings) == 0:
            return None, None
        else:
            unoccupied_time_range = random.choice(possible_timings)
            onset = random.uniform(unoccupied_time_range["min_onset"], unoccupied_time_range["max_onset"])
            pitch = unoccupied_time_range["pitch"]
            return onset, pitch
        
    # checking this ensures that a note on a different beat hasn't been jittered enough to overlap with the beats
    def _is_start_and_end_availible(self, pitch, beat_range):
        num_beats = self.song.beats_per_measure * self.song.num_measures
        quantize_interval = (self.song.file_length - (2*Song.TIMING_BUFFER)) / num_beats
        start = ((beat_range[0] - 1) * quantize_interval) + Song.TIMING_BUFFER
        end = start + self.duration

        timings = self.song.pitch_timings.setdefault(pitch, [(self.song.TIMING_BUFFER, self.song.file_length - self.song.TIMING_BUFFER)])
        for timing in timings: 
            if start >= timing[0] and start <= timing[1] and end >= timing[0] and end <= timing[1]:
                return True
            
        return False
        
    def _get_random_valid_beat_and_pitch(self, possible_pitches:list[int], pitch_mode):
        possible_beats_ranges = []

        beats_needed = self._get_num_beats_from_duration(self.duration + self._get_max_possible_jitter())

        for pitch in possible_pitches:
            unoccupied_beat_ranges = self.song.pitch_beats.setdefault(pitch, self._get_valid_beats_for_pitch(pitch, pitch_mode))
            for unoccupied_beat_range in unoccupied_beat_ranges:
                if (unoccupied_beat_range[1] - unoccupied_beat_range[0]) + 1 >= beats_needed:
                    if self._is_start_and_end_availible(pitch, unoccupied_beat_range):
                        possible_beats_ranges.append({
                            "min_beat": unoccupied_beat_range[0],
                            "max_beat": unoccupied_beat_range[1] - (beats_needed - 1),
                            "pitch": pitch
                        })

        if len(possible_beats_ranges) == 0:
            warnings.warn("There were no valid beat ranges to place a note.", stacklevel=2)
            return None, None
        else:
            unoccupied_beat_range = random.choice(possible_beats_ranges)
            beat = random.randint(unoccupied_beat_range["min_beat"], unoccupied_beat_range["max_beat"])
            pitch = unoccupied_beat_range["pitch"]
            return beat, pitch

    def _get_valid_beats_for_pitch(self, pitch, pitch_mode):
        if pitch_mode == PitchMode.MELODY_HARMONY:
            beat_ranges = []
            # for each measure, find if this pitch is in the harmonic structure
            for measure in range(0, self.song.num_measures):
                if self.is_melody_note: pitch_classes = self.song.harmonic_structure[measure]["melody"]
                else: pitch_classes = self.song.harmonic_structure[measure]["harmony"]
                # if so, add the measure's beat range to the list of beat ranges for this pitch
                if (pitch % 12) in pitch_classes: 
                    beat_first = measure*self.song.beats_per_measure + 1
                    beat_last = (measure+1)*self.song.beats_per_measure
                    beat_ranges.append((beat_first, beat_last))

            # merge ranges for pitches which are allowed in consecutive measures
            merged_beat_ranges = []
            if len(beat_ranges) != 0:
                last_beat_range = None
                new_range_first = None
                for beat_range in beat_ranges:
                    if last_beat_range != None:
                        if beat_range[0] != last_beat_range[1] + 1:
                            merged_beat_ranges.append((new_range_first, last_beat_range[1]))
                            new_range_first = beat_range[0]
                    else:
                        new_range_first = beat_range[0]
                    last_beat_range = beat_range
                merged_beat_ranges.append((new_range_first, beat_ranges[-1][1]))
            return merged_beat_ranges
        else:
            num_beats = self.song.beats_per_measure * self.song.num_measures
            return [(1, num_beats)]
                
        
    def _update_pitch_beats(self):
        beat_ranges = self.song.pitch_beats.get(self.pitch)

        removed_range = None
        for beat_range in beat_ranges[:]:
            if self.beat >= beat_range[0] and self.beat <= beat_range[1]:
                beat_ranges.remove(beat_range)
                removed_range = beat_range
        
        if removed_range == None:
            warnings.warn("Attempted to add note at an invalid beat.", stacklevel=2)
            return
        
        end_beat = int(self.beat + (self._get_num_beats_from_duration(self.duration) - 1))

        if self.beat > removed_range[0]:
            beat_ranges.append((removed_range[0], self.beat - 1))

        if end_beat < removed_range[1]:
            beat_ranges.append((end_beat + 1, removed_range[1]))

        # for melody pitches, if we want one at a time remove the beat from any relevant pitches
        if self.is_melody_note and not self.song.pitch_config.chords_in_melody:
            for possible_melody_pitch in range(self.song.melody_range[0], self.song.melody_range[1] + 1):
                melody_beat_ranges = self.song.pitch_beats.get(possible_melody_pitch)
                mel_removed_range = None
                for mel_beat_range in melody_beat_ranges[:]:
                    if self.beat >= mel_beat_range[0] and self.beat <= mel_beat_range[1]:
                        melody_beat_ranges.remove(mel_beat_range)
                        mel_removed_range = mel_beat_range
                if mel_removed_range != None:
                    if self.beat > mel_removed_range[0]:
                        melody_beat_ranges.append((mel_removed_range[0], self.beat - 1))
                    if self.beat < mel_removed_range[1]:
                        melody_beat_ranges.append((self.beat + 1, mel_removed_range[1]))


    def _update_pitch_timings(self, buffer=0.05):
        timings = self.song.pitch_timings.get(self.pitch)

        removed_timing = None
        for timing in timings[:]:
            if self.start >= timing[0] and self.start <= timing[1]:
                timings.remove(timing)
                removed_timing = timing

        if removed_timing == None:
            warnings.warn("Attempted to add note at an invalid onset timing.", stacklevel=2)
            return

        # TODO maybe should handle scenario where randomly get a start/end at the exact start/end of range? 
        # Does that matter? Would potentially need some weird handling for buffer time, but could just make it so
        # There's no buffer in this rare edge case

        if self.start-buffer > removed_timing[0]:
            timings.append((removed_timing[0], self.start-buffer))

        if self.end+buffer < removed_timing[1]:
            timings.append((self.end+buffer, removed_timing[1]))

    def _create_note(self):
        config = self.song.get_config()

        # Choose random duration from duration range rounded to a precision
        self.duration = random.uniform(self.song.note_duration_range[0], self.song.note_duration_range[1])

        velocity_multiplier = 1

        # Decide which pitch to use
        match config.pitch_mode:
            case PitchMode.RANDOM:
                possible_pitches = [pitch for pitch in range(self.song.pitch_range[0], self.song.pitch_range[1]+1)]
            case PitchMode.SUBSET:
                possible_pitches = self._get_pitches_in_range(self.song.pitch_config.note_subset, self.song.pitch_range)
            case PitchMode.MELODY_HARMONY:
                if (self.note_number / self.song.num_notes) < self.song.pitch_config.percent_melody:
                    # create a melody note
                    possible_pitches = [pitch for pitch in range(self.song.melody_range[0], self.song.melody_range[1] + 1)]
                    velocity_multiplier *= config.velocity.melody_velocity_multiplier
                    self.is_melody_note = True
                else:
                    # create a harmony note
                    possible_pitches = [pitch for pitch in range(self.song.harmony_range[0], self.song.harmony_range[1] + 1)]
                    velocity_multiplier *= config.velocity.harmony_velocity_multiplier
                    self.is_melody_note = False

        # Decide where the note goes
        match config.timing_mode:
            case TimingMode.RANDOM:
                if config.pitch_mode == PitchMode.MELODY_HARMONY: raise Exception("Melody/harmony pitch generation mode not compatible with random timings")
                self.start, self.pitch = self._get_random_valid_onset_and_pitch(possible_pitches)
                if self.start == None: return # This should only happen if there is no possible onset/pitch combo left to place a new note
                self.end = self.start + self.duration
                self._update_pitch_timings()
            case TimingMode.MEASURE:
                self.beat, self.pitch = self._get_random_valid_beat_and_pitch(possible_pitches, config.pitch_mode)
                if self.beat == None: return # This should only happen if there is no possible onset/pitch combo left to place a new note
                # Find a start timing for the note, which also includes adding jitter
                self.start = self._get_note_start_from_beat(self.beat, self.song.file_length)
                self.end = self.start + self.duration
                self._update_pitch_beats()
                self._update_pitch_timings(buffer=0)

                beat_in_measure = ((self.beat-1)%self.song.beats_per_measure) + 1
                # this is the fraction of the measure that this beat is on (halfway through measure, at the start)
                measure_progress = (beat_in_measure-1)/self.song.beats_per_measure

                if self.song.equally_split_beat_strength_velocity:
                    min_vel = self.song.note_velocity_range[0]
                    max_vel = self.song.note_velocity_range[1]
                    vel_split_incr = (max_vel - min_vel) // 3

                if measure_progress == 0.0:
                    if self.song.equally_split_beat_strength_velocity:
                        self.velocity = random.randint(min(min_vel + 2*vel_split_incr+1, max_vel), max_vel)
                    else:
                        self.velocity = Util.get_random_value_in_range(self.song.timing_config.strong_beat_velocity)
                elif measure_progress == 0.5:
                    if self.song.equally_split_beat_strength_velocity:
                        self.velocity = random.randint(min(min_vel + vel_split_incr+1, min_vel + 2*vel_split_incr), min_vel + 2*vel_split_incr)
                    else:
                        self.velocity = Util.get_random_value_in_range(self.song.timing_config.medium_beat_velocity)
                else:
                    if self.song.equally_split_beat_strength_velocity:
                        self.velocity = random.randint(min_vel, min_vel + vel_split_incr)
                    else:
                        self.velocity = Util.get_random_value_in_range(self.song.timing_config.weak_beat_velocity)

        # crop the note if it goes past the ending buffer
        if (self.end > self.song.file_length - Song.TIMING_BUFFER):
            self.end = self.song.file_length - Song.TIMING_BUFFER

        # Choose random velocity from velocity range if one hasn't been picked yet
        if self.velocity == None:
            self.velocity = Util.get_random_value_in_range(self.song.note_velocity_range)

        # Make sure velocity never goes outside of the overall range after multipliers
        self.velocity = int(velocity_multiplier * self.velocity)
        if self.velocity > config.velocity.note_velocity[1]:
            self.velocity = config.velocity.note_velocity[1]
        if self.velocity < config.velocity.note_velocity[0]:
            self.velocity = config.velocity.note_velocity[0]

    
    # Return how many beats should be occupied by a note of this duration
    def _get_num_beats_from_duration(self, duration):
        total_beats = self.song.beats_per_measure * self.song.num_measures
        file_length = self.song.file_length

        quantize_interval = (file_length - (2*Song.TIMING_BUFFER)) / total_beats
        return int((duration // quantize_interval) + 1)
    
    def _get_max_possible_jitter(self):
        num_beats = self.song.beats_per_measure * self.song.num_measures
        quantize_interval = (self.song.file_length - (2*Song.TIMING_BUFFER)) / num_beats
        max_jitter_percent = self.song.timing_config.jitter_amount[1]
        return quantize_interval*max_jitter_percent

    def _get_note_start_from_beat(self, beat, file_length):
        num_beats = self.song.beats_per_measure * self.song.num_measures
        quantize_interval = (file_length - (2*Song.TIMING_BUFFER)) / num_beats
        start = ((beat - 1) * quantize_interval) + Song.TIMING_BUFFER
        end = start + self.duration

        # add/subtract jitter if specified
        if self.song.timing_config.jitter:
            jitter_percent = random.uniform(self.song.timing_config.jitter_amount[0], self.song.timing_config.jitter_amount[1])
            jitter_amount = quantize_interval*jitter_percent
            jitters = []
            poss_jitters = [jitter_amount, -jitter_amount, 0]

            timings = self.song.pitch_timings.setdefault(self.pitch, [(self.song.TIMING_BUFFER, self.song.file_length - self.song.TIMING_BUFFER)])
            for timing in timings:
                for jitter in poss_jitters:
                    start_jitter = start + jitter
                    end_jitter = end + jitter
                    if start_jitter >= timing[0] and start_jitter <= timing[1] and end_jitter >= timing[0] and end_jitter <= timing[1]:
                        jitters.append(jitter)
            
            if len(jitters) > 1: jitters.remove(0)
            elif len(jitters) == 0:
                warnings.warn("Generated invalid beat timing for a note.", stacklevel=2)
            random_jitter = random.choice(jitters)
            start += random_jitter

        return start