from enum import Enum
from typing import Tuple
from pydantic import BaseModel
import yaml

class PitchMode(Enum):
    RANDOM = "random"
    SUBSET = "subset"
    MELODY_HARMONY = "melody_harmony"

class TimingMode(Enum):
    RANDOM = "random"
    QUANTIZE = "quantize"
    MEASURE = "measure"

## Velocity Settings ##

class Velocity(BaseModel):
    note_velocity: Tuple[int, int]
    melody_velocity_multiplier: float
    harmony_velocity_multiplier: float

## Pitch Settings ##

class PitchRandom(BaseModel):
    pitch_range: Tuple[int,int]

class PitchSubset(BaseModel):
    note_subset: list[int]
    randomize_key: bool

class PitchMelodyHarmony(BaseModel):
    percent_melody: float
    melody_range: Tuple[int, int]
    harmony_range: Tuple[int, int]
    melody_range_subset: int
    harmony_range_subset: int
    melody_note_subset: list[int]
    harmony_note_subset: list[int]
    chords_in_melody: bool
    change_harmonies: bool
    harmony_measure_interval: int
    change_harmony_every_measure: bool
    start_and_end_on_tonic: bool
    randomize_key: bool

# Timing Settings ##

class TimingRandom(BaseModel):
    file_length: Tuple[float, float]

class TimingQuantize(BaseModel):
    file_length: Tuple[float, float]
    num_beats: Tuple[int, int]
    jitter: bool
    jitter_amount: Tuple[float, float]

class TimingMeasure(BaseModel):
    file_length: Tuple[float, float]
    jitter: bool
    jitter_amount: Tuple[float, float]
    num_measures: Tuple[int, int]
    beats_per_measure: list[int]
    strong_beat_velocity: Tuple[int, int]
    medium_beat_velocity: Tuple[int, int]
    weak_beat_velocity: Tuple[int, int]



class Config(BaseModel):
    num_notes: Tuple[int, int]
    note_length_precision: int
    
    note_duration: Tuple[float, float]

    pitch_mode: PitchMode
    timing_mode: TimingMode

    velocity: Velocity

    pitch_random: PitchRandom
    pitch_subset: PitchSubset
    pitch_melody_harmony: PitchMelodyHarmony

    timing_random: TimingRandom
    timing_quantize: TimingQuantize
    timing_measure: TimingMeasure

    # return a certain pitch config depending on what pitch_mode is selected
    def get_pitch_config(self):
        match self.pitch_mode:
            case PitchMode.RANDOM:
                return self.pitch_random
            case PitchMode.SUBSET:
                return self.pitch_subset
            case PitchMode.MELODY_HARMONY:
                return self.pitch_melody_harmony
            
    def get_timing_config(self):
        match self.timing_mode:
            case TimingMode.RANDOM:
                return self.timing_random
            case TimingMode.QUANTIZE:
                return self.timing_quantize
            case TimingMode.MEASURE:
                return self.timing_measure

def load_config(path="../data/settings/config.yaml"):
    with open(path) as f:
        data = yaml.safe_load(f)
    return Config(**data)

if __name__ == "__main__":
    config = load_config()
    print(config.pitch_mode)
    print(config.pitch_random.pitch_range)