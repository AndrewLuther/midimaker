import random
from typing import Tuple
import json
import warnings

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

        self._set_song_specific_parmeters()
        
        self._generate_song()

    def _determine_song_specific_parameter_value(self, param, param_name):
        locked_params = self.deliberate_params.get("locked_params")
        explore_params = self.deliberate_params.get("explore_params")

        if locked_params is not None and explore_params is not None:
            if param_name in locked_params.keys():
                return locked_params[param_name]
            elif param_name in explore_params.keys():
                explore_vals = explore_params[param_name]
                if self.total_files == 1: incr = 0
                else: incr = (explore_vals[1] - explore_vals[0]) / (self.total_files - 1)
                return round(explore_vals[0] + (self.song_index*incr))
                
                # explore_vals = explore_params[param_name]
                # list_index = self.song_index % len(explore_vals)
                # return explore_vals[list_index]
            
        if len(param) > 2: return Util.get_random_value_from_list(param)
        else: return Util.get_random_value_in_range(param)

    def _determine_song_specific_range_parameter_value(self, param, param_name):
        locked_params = self.deliberate_params.get("locked_params")
        explore_params = self.deliberate_params.get("explore_params")

        if locked_params is not None and explore_params is not None:
            if param_name in locked_params.keys():
                return locked_params[param_name]
            elif param_name in explore_params.keys():
                explore_vals = explore_params[param_name]
                if self.total_files == 0: incr = 0
                else: incr =  2 * (explore_vals[1] - explore_vals[0]) / ((self.total_files) - 2) # 2 files for the initial range
                
                if self.song_index % 2 == 0:
                    range_min = explore_vals[0] + self.song_index//2*incr
                    range_max = explore_vals[1]
                else:
                    range_min = explore_vals[0] 
                    range_max = explore_vals[1] - self.song_index//2*incr

                if range_max < explore_vals[0]: range_max = explore_vals[0]
                if range_min > explore_vals[1]: range_min = explore_vals[1]
                return [range_min, range_max]
            
        return param


    def _set_song_specific_parmeters(self):

        self.file_length = self._determine_song_specific_parameter_value(self.timing_config.file_length, "timing_config.file_length")
        self.num_notes = self._determine_song_specific_parameter_value(self.config.num_notes, "config.num_notes")
        self.note_duration_range = self._determine_song_specific_range_parameter_value(self.config.note_duration, "config.note_duration")
        print(self.note_duration_range)

        # Timing song specific parameters
        if self.config.timing_mode == TimingMode.QUANTIZE:
            self.num_beats = self._determine_song_specific_parameter_value(self.timing_config.num_beats, "timing_config.num_beats")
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
            self.melody_range = self._choose_pitch_range(self.pitch_config.melody_range, self.pitch_config.melody_range_subset)
            self.harmony_range = self._choose_pitch_range(self.pitch_config.harmony_range, self.pitch_config.harmony_range_subset)

            # Tracking for beats that have already been used in the melody
            if not self.pitch_config.chords_in_melody:
                self.occupied_melody_beats = []

            if self.pitch_config.change_harmonies:
                if self.config.timing_mode != TimingMode.MEASURE: raise Exception("Timing mode must be set to 'measure' for harmonies to change.")
                self.harmonic_structure = self._create_harmonic_structure()

    def _create_harmonic_structure(self):
        # load harmonies from harmonies.json
        with open(Directories.HARMONY_SETTINGS) as file:
            harmonies = json.load(file)

        note_subsets = harmonies["note_subsets"]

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
                #print(f"Harmony {measure_number}: {harmony_index}")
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

            note_creation_attempts = 50
            attempt_number = 1
            while (not note.velocity or not note.start or not note.end or not note.pitch) and attempt_number < note_creation_attempts:
                note = Note(self, i)
                attempt_number += 1
                

            if note.velocity and note.start and note.end and note.pitch:
                #print(f"Note Created! Attempts: {attempt_number} | Pitch: {note.pitch} | Beat: {note.beat} | Start: {note.start} | End: {note.end}")
                self.notes.append(note)
            else:
                print(f"Couldn't Create Note! Attempted Pitch: {note.pitch} | Beat: {note.beat}")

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
        self.harmonic_measure_number = None # this gets set during pitch creation if the harmonies change with the measures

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

    def _get_beat(self, config, num_beats):
        beat_range = self._get_beat_range(num_beats)

        # if not in this pitchmode, just random beat in range
        if config.pitch_mode != PitchMode.MELODY_HARMONY:
            return self._get_random_unoccupied_beat(beat_range)
            
        # otherwise, if this is a melody pitch, only return an unoccupied beat
        is_melody_pitch = self.note_number / self.song.num_notes < self.song.pitch_config.percent_melody

        if is_melody_pitch:
            excluded_beats = self.song.occupied_melody_beats

            beats = []
            for beat in range(beat_range[0], beat_range[1]):
                if beat not in excluded_beats:
                    beats.append(beat)

            beat = self._get_unoccupied_beat_from_list(beats)
            if beat == None: return beat
            self.song.occupied_melody_beats.append(beat)
            return beat
        
        else:
            return self._get_random_unoccupied_beat(beat_range) 
        
    # return list of range of beats to consider
    def _get_beat_range(self, num_beats) -> Tuple:
        if self.harmonic_measure_number != None:
            first_beat = ((self.harmonic_measure_number-1)*self.song.beats_per_measure) + 1
            last_beat = first_beat + (self.song.beats_per_measure - 1)
            return (first_beat, last_beat+1)
        else:
            return (1, num_beats+1)

    # get a random beat that is not already occupied with this specific pitch
    def _get_random_unoccupied_beat(self, beat_range):
        beats = [beat for beat in range(beat_range[0], beat_range[1])]
        return self._get_unoccupied_beat_from_list(beats)
    
    def _get_unoccupied_beat_from_list(self, beats:list):
        # if the pitch hasn't been generated yet, set the value in the dictionary to an empty list
        occupied_beats = self.song.pitch_beats.setdefault(self.pitch, [])
        for beat in occupied_beats:
            if beat in beats: beats.remove(beat)
        if len(beats) == 0:
            return None
        else:
            random_beat = random.choice(beats)
            return random_beat
        
    def _get_random_valid_onset(self, precision:int):
        timings = self.song.pitch_timings.setdefault(self.pitch, [(self.song.TIMING_BUFFER, self.song.file_length - self.song.TIMING_BUFFER)])
        # possible timings are the ones that have room for this note give its duration
        possible_timings = [timing for timing in timings if ((timing[1] - timing[0]) >= self.duration)]
        if len(possible_timings) == 0:
            return None
        else:
            timing = random.choice(possible_timings)
            onset = round(random.uniform(timing[0], timing[1]-self.duration), precision)
            return onset

        
    def _update_pitch_beats(self, start_beat, num_beats, timing_buffer):
        end_beat = self._find_end_beat(start_beat, num_beats, timing_buffer)
        for beat in range(start_beat, end_beat+1):
            self.song.pitch_beats[self.pitch].append(beat)

    def _update_pitch_timings(self):
        timings = self.song.pitch_timings.setdefault(self.pitch, [(self.song.TIMING_BUFFER, self.song.file_length - self.song.TIMING_BUFFER)])

        removed_timing = None
        for timing in timings[:]:
            if self.start > timing[0] and self.start < timing[1]:
                timings.remove(timing)
                removed_timing = timing

        if removed_timing == None:
            warnings.warn("Attempted to add note at an invalid onset timing", stacklevel=2)
            return
        
        buffer = 0.05
        timings.append((removed_timing[0], self.start-buffer))
        timings.append((self.end+buffer, removed_timing[1]))

    def _create_note(self):
        config = self.song.get_config()

        # Choose random duration from duration range rounded to a precision
        
        self.duration = round(random.uniform(self.song.note_duration_range[0], self.song.note_duration_range[1]), config.note_length_precision)

        velocity_multiplier = 1

        # Decide which pitch to use
        match config.pitch_mode:
            case PitchMode.RANDOM:
                self.pitch = Util.get_random_value_in_range(self.song.pitch_config.pitch_range)
            case PitchMode.SUBSET:
                note_subset = self.song.pitch_config.note_subset
                pitch_class = note_subset[random.randint(0, len(note_subset)-1)]
                pitch_class += self.song.key_shift
                pitch_class = pitch_class % 12
                # for simplicity for now, we don't include the half octaves (0 and 8)
                octave = random.randint(1, 7)
                # (24 is C1, lowest possible pitch)
                self.pitch = 24 + (octave-1)*12 + pitch_class
            case PitchMode.MELODY_HARMONY:
                if self.note_number / self.song.num_notes < self.song.pitch_config.percent_melody:
                    # create a melody note
                    if self.song.pitch_config.change_harmonies:
                        # need to decide on a measure number now to decide which pitches are possible
                        self.harmonic_measure_number = random.randint(1, self.song.num_measures)
                        possible_pitches = self._get_pitches_in_range(self.song.harmonic_structure[self.harmonic_measure_number-1]["melody"], self.song.melody_range)
                    else:
                        possible_pitches = self._get_pitches_in_range(self.song.pitch_config.melody_note_subset, self.song.melody_range)
                    self.pitch = random.choice(possible_pitches)
                    self.possible_pitches = possible_pitches # save the possible pitches that were chosen from
                    velocity_multiplier *= config.velocity.melody_velocity_multiplier
                else:
                    # create a harmony note
                    if self.song.pitch_config.change_harmonies:
                        # need to decide on a measure number now to decide which pitches are possible
                        self.harmonic_measure_number = random.randint(1, self.song.num_measures)
                        possible_pitches = self._get_pitches_in_range(self.song.harmonic_structure[self.harmonic_measure_number-1]["harmony"], self.song.harmony_range)
                    else:
                        possible_pitches = self._get_pitches_in_range(self.song.pitch_config.harmony_note_subset, self.song.harmony_range)
                    self.pitch = random.choice(possible_pitches)
                    self.possible_pitches = possible_pitches # save the possible pitches that were chosen from
                    velocity_multiplier *= config.velocity.harmony_velocity_multiplier

        timing_buffer = 0.5 # amount of time at start/end where there are no notes
        # Decide where the note goes
        match config.timing_mode:
            case TimingMode.RANDOM:
                self.start = self._get_random_valid_onset(config.note_length_precision)
                if self.start == None: return
                #self.start = round(random.uniform(timing_buffer, self.song.file_length-self.duration-timing_buffer), config.note_length_precision)
                self.end = self.start + self.duration
                self._update_pitch_timings()
            case TimingMode.QUANTIZE:
                beat = self._get_beat(config, self.song.num_beats)
                if beat == None: return
                self.start = self._get_note_start_from_beat(beat, self.song.num_beats, self.song.file_length, timing_buffer)
                self.beat = beat
            case TimingMode.MEASURE:
                num_beats = self.song.beats_per_measure * self.song.num_measures
                beat = self._get_beat(config, num_beats)
                if beat == None: return
                self.beat = beat
                self.start = self._get_note_start_from_beat(beat, num_beats, self.song.file_length, timing_buffer)
                self._update_pitch_beats(beat, num_beats, timing_buffer)

                beat_in_measure = ((beat-1)%self.song.beats_per_measure) + 1
                # this is the fraction of the measure that this beat is on (halfway through measure, at the start)
                measure_progress = (beat_in_measure-1)/self.song.beats_per_measure
                if measure_progress == 0.0:
                    self.velocity = Util.get_random_value_in_range(self.song.timing_config.strong_beat_velocity)
                elif measure_progress == 0.5:
                    self.velocity = Util.get_random_value_in_range(self.song.timing_config.medium_beat_velocity)
                else:
                    self.velocity = Util.get_random_value_in_range(self.song.timing_config.weak_beat_velocity)

        # crop the note if it goes past the ending buffer
        if (self.start + self.duration > self.song.file_length - timing_buffer): # type: ignore
            self.duration = self.song.file_length - timing_buffer - self.start # type: ignore

        self.end = self.start + self.duration # type: ignore

        # Choose random velocity from velocity range if one hasn't been picked yet
        if self.velocity == None:
            self.velocity = Util.get_random_value_in_range(config.velocity.note_velocity)

        # Make sure velocity never goes outside of the overall range after multipliers
        self.velocity = int(velocity_multiplier * self.velocity)
        if self.velocity > config.velocity.note_velocity[1]:
            self.velocity = config.velocity.note_velocity[1]
        if self.velocity < config.velocity.note_velocity[0]:
            self.velocity = config.velocity.note_velocity[0]

        #print(f"Note: {self.note_number}, Pitch: {self.pitch}, Start: {self.start}, End: {self.end}, Beat: {self.beat}, Velocity: {self.velocity}")

    def _find_end_beat(self, start_beat, num_beats, timing_buffer):
        quantize_interval = (self.song.file_length - (2*timing_buffer)) / num_beats

        next_occupied_beat = self._get_next_occupied_beat(start_beat)
        current_end_beat = self._get_beat_from_time(self.start + self.duration, num_beats, self.song.file_length, timing_buffer) # type: ignore

        end_beat = None

        if next_occupied_beat == None: 
            end_beat = current_end_beat

        # if the end beat is after the next occupied beat, we need to shorten the note to end before that next occupied beat
        elif current_end_beat >= next_occupied_beat:
            end_beat = next_occupied_beat - 1

        # otherwise, do nothing and return the current end beat
        else: end_beat = current_end_beat

        # update the duration of note to cut off before the note's ending beat if the duration is that long (amount is based on the amount the next note can jitter)
        end_time = self._get_time_from_beat(end_beat+1, num_beats, self.song.file_length, timing_buffer) - quantize_interval*self.song.timing_config.jitter_amount[1]
        if self.start + self.duration > end_time: self.duration = end_time - self.start # type: ignore

        return end_beat

    def _get_next_occupied_beat(self, start_beat):
        beats_for_pitch = self.song.pitch_beats[self.pitch]
        sorted_beats = sorted(beats_for_pitch)

        next_beat = None
        for beat in sorted_beats:
            if beat > start_beat: 
                next_beat = beat
                break
        
        return next_beat

    def _get_time_from_beat(self, beat, num_beats, file_length, timing_buffer):
        quantize_interval = (file_length - (2*timing_buffer)) / num_beats
        time = ((beat - 1) * quantize_interval) + timing_buffer
        return time

    def _get_beat_from_time(self, time, num_beats, file_length, timing_buffer):
        quantize_interval = (file_length - (2*timing_buffer)) / num_beats
        return int(((time - timing_buffer) // quantize_interval) + 1)

    def _get_note_start_from_beat(self, beat, num_beats, file_length, timing_buffer):
        quantize_interval = (file_length - (2*timing_buffer)) / num_beats
        start = ((beat - 1) * quantize_interval) + timing_buffer

        # add/subtract jitter if specified
        if self.song.timing_config.jitter:
            jitter_percent = random.uniform(self.song.timing_config.jitter_amount[0], self.song.timing_config.jitter_amount[1])
            jitter_amount = quantize_interval*jitter_percent
            # half the time add the jitter, the other half of the time subtract it
            if bool(random.randint(0,1)): start += jitter_amount
            else: start -= jitter_amount
            # if jitter moved the note before the 0.5 second mark, don't move it past there
            if start < timing_buffer: start = timing_buffer

        return start