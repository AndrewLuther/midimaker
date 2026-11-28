# _MidiMaker_ - A Piano AMT Dataset Generator

_MidiMaker_ is a highly customizable piano AMT (automatic music transcription) dataset generator. For more information about the capabilities of MidiMaker, please consult my Master's Thesis: ["Evaluating Robustness in State-of-the-Art Automatic Piano Music Transcription"](https://bil.eecs.yorku.ca/publications/).

## Setup

We managed project dependencies for _MidiMaker_ using [uv](https://docs.astral.sh/uv/). After [installing uv](https://docs.astral.sh/uv/getting-started/installation/), quickly setup a virtual envrionment with:

```bash
uv sync
```

This will automatically create a virtual environment using the `pyproject.toml` and `uv.lock` files included in the project's main directory. Alternatively, set up your environment with your preferred package managemer by installing the dependencies listed in the `pyproject.toml` file.

Additionally, if you would like to synthesize audio files for your dataset, you will need access to the [Reaper digital audio workstation](https://www.reaper.fm/) and a digital instrument (or multiple instruments). The [Salamander Grand Piano](https://github.com/sfzinstruments/SalamanderGrandPiano) SFZ instrument is a freely availible option. Keep in mind that this SFZ will require the use of the [Plogue sforzando sampler](https://www.plogue.com/products/sforzando.html).

## Dataset Creation Steps

### 1. Configure the MIDI/dataset generation parameters according to your desired dataset specifications.

There are several configuration files with parameters that may be customized. The following section outlines all of the configuration files, and what all the parameters are for. This section may be used as a reference when changing any parameter values for a custom AMT dataset. If you don't have any parameter preferences in mind, feel free to keep all these values at their defaults to generate a dataset which is similar in structure to the [_SMART_ dataset](https://bil.eecs.yorku.ca/datasets/) and skip to step 2!

### [Main dataset configuration file (data/settings/dataset.json)](data/settings/dataset/dataset.json)
This file defines all parameters related to the overall structure of the dataset.

| Parameter | Type | Description |
| ------------------- | ---------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `songs_per_subset`  | `int` | The number of MIDI files to be created for each MIDI subset. |
| `effect_basic_only` | `bool` | Whether or not reverb and noise audio subsets will be created for only the basic MIDI subsets |
| `structure_subsets` | `list[obj/dict]` | A list of objects which correspond to each of the harmonic/rhythmic structure-related subsets (e.g. Atonal\Non-Quantized, Tonal\Quantized, etc). Each object has that structure subset's `id` (which is used to name the directories associated with the subset) and `short_id` (which is used to name the midi files in the subset). Remove structure subsets from this list if you do not want them included in your dataset. Each object in this list must have a corresponding configuration file whose filename is the id of that subset (e.g. atonal_non-quantized.yaml) to define that subset's MIDI generation parameters. |
| `param_subsets` | `list[obj/dict]` | A list of objects which correspond to each of the note-level feature parameter variation subsets (e.g. note density, note length, etc). Each object has that parameter subset's `id` (which is used to name the directories associated with the subset) and `short_id` (which is used to name the midi files in the subset). Remove parameter subsets from this list if you do not want them included in your dataset. Each object in this list must have a corresponding configuration file whose filename is the id of that subset (e.g. note_density.json) to define how parameters are varied across the subset.  |
| `effects` | `obj/dict` | An object which specifies which reverb and noise subsets will be created when the audio effect subsets are created (see section 3). Each reverb subset has an `id` parameter which defines the name of the subset directory, and a `room_size` parameter which defines how much reverb is applied to that subset. Each noise subset also has an `id` parameter, and a `snr_db` parameter which defines how much noise is added to that subset (the signal-to-noise ratio in dB). Noise and reverb subsets may be added/removed as desired. |
| `vst_subsets` | `list[obj/dict]` | A list of objects which correspond to each of the VSTs used to synthesize the MIDI into audio files. These correspond to the VST instruments configured in the Reaper DAW. `vst_name` is the exact name of the VST3 instrument, as it appears in Reaper, `preset_name` is the exact name of the preset as it appears in Reaper. `dry` indicates whether or not the instrument should be used to create the dry (primary) audio subset (this should be set to true for exactly one instrument). `id` is a unique identifier for the instrument. `basic_only` indicates whether this instrument should be used to render only the basic note-level feature variation subset. If set to `false`, the instrument will automatically synthesis all MIDI files in the dataset, not just those from the basic subsets.| 

<br>

### [Structure Subset Configuration Files (data/settings/dataset/configs/)](data/settings/dataset/configs/)

These files define the MIDI parameters for each structure subset (for example, `tonal_quantized.yaml`). There is one file for each structure subset defined in the main dataset configuration file. If additional structure subsets are defined, additional configuration files must be added here.

Note that these are all MIDI parameter settings that have lower priority over the deliberate parameters set for the note-level feature parameter subset configuration files (see below). For example, while there is a `note_duration` range parameter, it is only used if it is not either a locked parameter or an explore parameter in the subset's deliberate parameter file (in the case of `note_duration`, our default deliberate parameter files all define it as either a locked or explore parameter, so the value in this configuration is ignored by default). Regardless, the parameters will all be explained here, and will not be duplicated in the **Note-level Feature Parameter Subset Configuration Files (data/settings/dataset/deliberate_params/)** section.

Additionally, the config file is categorized according to parameters for each possible `pitch_mode` and `timing_mode`. For example, the `pitch_melody_harmony` parameters are only relevant if the `pitch_mode` is set to `melody_harmony` (which is the case for tonal_quantized.yaml only). 

Any parameter that is described as a "range parameter" is a parameter that is a list of two values. MidiMaker chooses a random value in the defined range (with the first value in the range being the minimum, and the second value being the maximum) unless the value is set as a deliberate parameter in the relevant note-level feature parameter subset configuration file (see next parameter category). The value is chosen from the range either per song or per note.

**General parameters**:

| Parameter | Type | Description |
| ------------------- | ---------- | ------------------------------------- |
|`num_notes`|`[int, int]`| A range parameter that defines the number of notes generated in the MIDI file. One value is chosen from the range per song.|
|`note_duration`|`[float, float]`| A range parameter that defines how long the notes are (in seconds). One value is chosen from the range per note.|
|`pitch_mode`|`random \| subset \| melody_harmony`| Defines which harmonic generation mode will be used. `random` is completely random pitch generation. `subset` chooses pitches according to the `note_subset` parameter, which defines which pitch classes may be randomly selected from. `melody_harmony` is a complex pitch generation mode that creates tonal music with a rhythmic pulse and divides pitches into melody and harmony pitches (`timing_mode` must be set to `measure` for this mode to function).|
|`timing_mode`|`random \| measure`|Defines which rhythmic generation mode will be used. `random` uses completely random timings (except notes will not be placed within the first and last 500 ms). `measure` uses quantization to put each note on a rhythmic grid (there is also an option to add jitter, so notes are not perfectly placed at beat start times).|

<br>

**Velocity (`velocity`) parameters**:

| Parameter | Type | Description |
| ------------------- | ---------- | ------------------------------------- |
|`note_velocity`|`[int, int]`| A range parameter that defines the velocity of the generated notes (how loud they are). One value is chosen from the range per note. |
|`melody_velocity_multiplier`|`int`| A velocity multiplier for making melody notes louder/quieter, which is only relevant if the `melody_harmony` `pitch_mode` is chosen. The multiplier is applied to all note velocities after being randomly selected from the range, but will not allow velocities to fall outside of the specified range.|
|`harmony_velocity_multiplier`|`int`| A velocity multiplier for making harmony notes louder/quieter, which is only relevant if the `melody_harmony` `pitch_mode` is chosen. The multiplier is applied to all note velocities after being randomly selected from the range, but will not allow velocities to fall outside of the specified range.|

<br>

**Random Pitch (`pitch_random`) parameters**:

| Parameter | Type | Description |
| ------------------- | ---------- | ------------------------------------- |
|`pitch_range`|`[int, int]`| A range parameter that defines the min/max pitch of the generated notes. One value is chosen from the range per note. |

<br>

**Subset Pitch (`pitch_subset`) parameters**:

| Parameter | Type | Description |
| ------------------- | ---------- | ------------------------------------- |
|`note_subset`|`list[int]`| The subset of pitch classes to randomly select from when determining the pitch of each generated note. Each pitch class is represented using an integer between 0 and 11, with 0 being C and 11 being B (assuming key is not randomized). |
|`pitch_range`|`[int, int]`| A range parameter that defines the min/max pitch of the generated notes. One value is chosen from the range per note. |
|`randomize_key`|`bool`| Whether or not the key should be randomly selected for each MIDI file, such that the `note_subset` is randomly shifted by a random integer between 0 and 11 (mod 12) for each song. If this value is `true`, one can think of the `note_subset` such that 0 is the tonic note, not C (for example, if the key of G is randomly selected for a song, 0 would correspond to G and 11 would correspond to F#).|

<br>

**Melody/Harmony Pitch (`pitch_melody_harmony`) parameters**:

| Parameter | Type | Description |
| ------------------- | ---------- | ------------------------------------- |
|`percent_melody`|`float`| Which percentage of the generated notes will be melody notes (has implications for pitch/timing selection).|
|`equally_split_melody_harmony`|`bool`| Whether or not the harmony and melody ranges should be equal. If set to `true`, the `pitch_range` parameter will be used for pitch range, and melody notes will exclusively be in the top half of the overall pitch range and harmony notes will exclusively be in the bottom half of the overall pitch range. If set to `false`, the `melody_range` and `harmony_range` parameters will determine the pitch ranges for the melody and harmony notes.|
|`pitch_range`|`[int, int]`| A range parameter that defines the min/max pitch of the generated notes. One value is chosen from the range per note. |
|`melody_range`|`[int, int]`| The pitch range for melody notes if `equally_split_melody_harmony` is set to `false`.|
|`harmony_range`|`[int, int]`| The pitch range for harmony notes if `equally_split_melody_harmony` is set to `false`.|
|`melody_range_subset`|`int`| If `equally_split_melody_harmony` is set to `false`, defines the size (in semitones) of the range that each song randomly chooses from the `melody_range` for each song. Allows the system to have different melody ranges for each song, within the overall melody range.|
|`harmony_range_subset`|`int`| If `equally_split_melody_harmony` is set to `false`, defines the size (in semitones) of the range that each song randomly chooses from the `harmony_range` for each song. Allows the system to have different harmony ranges for each song, within the overall harmony range.|
|`chords_in_melody`|`bool`| Whether or not there may be multiple melody notes sounding simultaneously. Setting this to `false` will make the system generate a more prominant melody line.|
|`change_harmonies`|`bool`| Whether or not harmonies should change each measure.|
|`harmony_measure_interval`|`int`| The number of measures that harmonies (defined in the harmony configuration file) will change after, which will deteremine which pitches are allowed. For example, if set to 2, harmony will be changed every 2 measures.|
|`change_harmony_every_measure`|`bool`| Whether or not the previous harmony generated should be excluded when determining the next harmony in the harmonic structure (setting to `true` avoids the same harmony being selected twice in a row).|
|`start_and_end_on_tonic`|`bool`| Whether or not the harmonic structure should start and end on the first harmony defined in the harmony configuration file (which is assumed to be the tonic harmony). |
|`randomize_key`|`bool`| Whether or not the key should be randomly selected for each MIDI file, such that harmonies in the harmony configuration file are shifted by a random integer between 0 and 11 (mod 12) for each song. If this value is `true`, one can think of the note subsets in the harmonic configuration file such that 0 is the tonic note, not C (for example, if the key of G is randomly selected for a song, 0 would correspond to G and 11 would correspond to F#).|

<br>

**Random Timing (`timing_random`) parameters**:

| Parameter | Type | Description |
| ------------------- | ---------- | ------------------------------------- |
|`file_length`|`[float, float]`| A range parameter, which defines the length of each MIDI file, in seconds. A random value is chosen from the range per song.|

<br>

**Random Timing (`timing_measure`) parameters**:

| Parameter | Type | Description |
| ------------------- | ---------- | ------------------------------------- |
|`file_length`|`[float, float]`| A range parameter, which defines the length of each MIDI file, in seconds. A random value is chosen from the range per song.|
|`jitter`|`bool`| Whether or not random jitter is added to the timing of each note, such that notes do not fall exactly at beat start timings. Setting this to `true` will make the note timings a little less perfect, so notes sound more like they were played by a real human musician.|
|`jitter_amount`|`[float, float]`| A range parameter which determines how much each note will be jittered by, measured as a percentage of the beat length (which is calculated using the `file_length`, `num_measures`, and `beats_per_measure` parameters). The values should be positive (it will be randomly decided if the jitter makes the notes earlier or later). A random value is selected from the range per note.|
|`num_measures`|`[int, int]`| A range parameter which determines the number of measures in the song. A random value is selected from the range per song. |
|`beats_per_measure`|`list[int]`| A list of possible beats per measure values that is randomly chosen from per song. For example, a value of 4 would represent a 4/4 time signature. |
|`equally_split_beat_strength_velocity`|`bool`| Whether or not the velocity range should be equally divided between the strong, medium, and weak beats, such that the ranges for each beat time takes up a third of the overall range. For example, if this value is set to `true`, the strong beat velocity will be the top third of the `note_velocity` range parameter, etc. If `false`, the strong_beat_velocity, medium_beat_velocity, and weak_beat_velocity values are used to determine which ranges strong, medium, and weak beat velocities are chosen from (randomly per note).|
|`strong_beat_velocity`|`[int, int]`| A range parameter which determines the velocity of the generated notes which fall on strong beats. One value is chosen from the range per note. Only used if `equally_split_beat_strength_velocity` is set to `false`.|
|`medium_beat_velocity`|`[int, int]`| A range parameter which determines the velocity of the generated notes which fall on medium beats. One value is chosen from the range per note. Only used if `equally_split_beat_strength_velocity` is set to `false`.||
|`weak_beat_velocity`|`[int, int]`|A range parameter which determines the velocity of the generated notes which fall on weak beats. One value is chosen from the range per note. Only used if `equally_split_beat_strength_velocity` is set to `false`.|

<br>

### [Note-level Feature Parameter Subset Configuration Files (data/settings/dataset/deliberate_params/)](data/settings/dataset/deliberate_params/)

| Parameter | Type | Description |
| ------------------- | ---------- | ------------------------------------- |
|`locked_params`| `obj/dict` | |
|`explore_params`| `obj/dict` | |

### [Harmony Configuration File (data/settings/harmonies.json)](data/settings/harmonies.json)


<br>

### 2. Create the MIDI portion of the dataset

Assuming you are using uv for package management, simply run the command:

```bash
uv run create_midi.py
```

to generate the MIDI portion of the dataset. The output will be in [data/output/dataset](data/output/dataset).
