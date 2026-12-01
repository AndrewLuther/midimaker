# _MidiMaker_ - A Piano AMT Dataset Generator

_MidiMaker_ is a highly customizable piano AMT (automatic music transcription) dataset generator. For more information about the capabilities of MidiMaker, please consult my Master's Thesis: "Evaluating Robustness in State-of-the-Art Automatic Piano Music Transcription", which was completed at York University under the supervision of [Dr. Vassilios Tzerpos](https://bil.eecs.yorku.ca/vtzerpos/). 

## Setup

We managed project dependencies for _MidiMaker_ using [uv](https://docs.astral.sh/uv/). After [installing uv](https://docs.astral.sh/uv/getting-started/installation/), quickly setup a virtual envrionment with:

```bash
uv sync
```

This will automatically create a virtual environment using the `pyproject.toml` and `uv.lock` files included in the project's main directory. Alternatively, set up your environment with your preferred package managemer by installing the dependencies listed in the `pyproject.toml` file.

Additionally, if you would like to synthesize audio files for your dataset, you will need access to the [Reaper digital audio workstation](https://www.reaper.fm/) (DAW) and a digital instrument (or multiple instruments). The [Salamander Grand Piano](https://github.com/sfzinstruments/SalamanderGrandPiano) SFZ instrument is a freely availible option. Keep in mind that this SFZ will require the use of the [Plogue sforzando sampler](https://www.plogue.com/products/sforzando.html).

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

The properties of each note-level feature parameter subset is controlled by that subset's deliberate parameter file. Each of these configuration files has a `locked_params` and `explore_params` object parameter, which control how parameters are varied throughout the subset. Additionally, these files have a `sub_ranges` parameter, which determines how many subranges are used to explore range parameters that are assigned per-note (instead of per-song).

| Parameter | Type | Description |
| ------------------- | ---------- | ------------------------------------- |
|`locked_params`| `obj/dict` | An object that sets values for parameters that would normally be range parameters, but should be intentionally set to a single value for the entire dataset. For example, as described above, `num_notes` is a range parameter that determines how many notes are in each song by randomly sampling from the given range. Putting `num_notes` in the `locked_params` object will mean all songs generated for the corresponding subset will instead use the singl value provided for `num_notes`, so all songs will have the same number of notes. |
|`explore_params`| `obj/dict` | An object that defines which parameters should be explicitly explored throughout the subset, such that value for that parameter are equally distributed throughout the subset. How the parameter is explored depends on if that parameter is associated with a single value per song, or if that parameter is associated with a single value per note. For example, since `num_notes` is associated with a single value per song, including `num_notes` in the `explore_params` will mean that each song in the subset gets assigned a single value from the provided range, and the distance between the values will be equally spaced such that the first file will get the smallest value, the last file will get the largest file, and all other files will be given values in between with an equal distribution across the range. Since `note_duration` has a range of values for each song (the values are assigned per-note), MidiMaker will automatically create a subrange from the provided range, and assign subranges to each song such that the representation of each possible subrange is equally distributed. The number of subranges is controlled by the `sub_ranges` parameter. |
|`sub_ranges`| `int` | The number of subranges for exploring range parameters that are assigned per-note. Note that this value must be a [triangular number](https://en.wikipedia.org/wiki/Triangular_number) (an output of n(n + 1) / 2, for integers n >= 1). Otherwise, the program will throw an exception.|

### [Harmony Configuration File (data/settings/harmonies.json)](data/settings/harmonies.json)

The harmony configuration file contains a single `note_subsets` parameter, which is a list of objects with 2 list values: one for melody notes (labelled `melody`) and one for harmony notes (labelled `harmony`). This configuration file specifies which pitches may be used when any structure subset configuration file (see above) has it's `pitch_mode` parameter set to `melody_harmony`. All melody notes in a given measure will be restricted to the pitch classes defined by the `melody` parameter for that measure's generated harmony object, and all harmony notes in a given measure will be restricted to the pitch classes defined by the `harmony` parameter for that measure's generated harmony object. 

The first harmony defined is considered to be the tonic harmony for the purposes of the `start_and_end_on_tonic` parameter. Lists should include values between 0 and 11, where 0 may be thought of as the root of the song's key. All other number represent some number of semitones above the root. If the `randomize_key` parameter from any structure subset configuration file is set to false, 0 will always be C for songs in that subset, and all other integers will represent the corresponding number of semitones above C.

### 2. Create the MIDI portion of the dataset

Assuming you are using uv for package management, simply run the command:

```bash
uv run create_midi.py
```

to generate the MIDI portion of the dataset. The output will be in [data/output/dataset](data/output/dataset), and will be directly influenced by the parameters/configuration files defined in step 1. 

If you run this python script after already generating a dataset, the dataset currently stored in [data/output/dataset](data/output/dataset) will be automatically moved to the [dataset_backups](data/output/dataset_backups/) folder, inside of a folder with the date/time is was created. Then, your new dataset will replace the existing one in [data/output/dataset](data/output/dataset). This functionality exists to ensure you do not lose a dataset you have previously created by creating a new one.

The output dataset will also have a file called `dataset_creation_data.json`, which was is generated for reproducibility. It includes the parameters used in the main dataset settings file, as well as the date that the dataset was created. Furthermore, this file includes a `random_seed` value, which is the random seed that was used to generate the dataset. If you would like to create a dataset with a particular seed, the random seed may be explictly set in the [`create_midi.py`](create_midi.py) file. Otherwise, MidiMaker, will choose it's own seed, which will be logged in the creation data file for reproducibility. This file also logs the git commit id, since future updates to MidiMaker code may affect dataset generation.

For the _SMART_ dataset (created for the research in my Master's thesis), the random seed is `8207315251559384665`. Using this seed will generate the MIDI portion of the _SMART_ dataset, assuming you have left all dataset parameters at their default values. _SMART_ was generated using code from a very early version of MidiMaker, which was not yet optimized for ease of use (however, the core functionality has not changed). If you would like to recreate the _SMART_ dataset yourself instead of downloading it ([_SMART_ dataset](https://bil.eecs.yorku.ca/datasets/)), we recommend using the code from [Commit 4794870](https://github.com/AndrewLuther/midimaker/commit/47948707520cc27500d8360750f32ed689569d31) instead of the commit listed in _SMART_'s `dataset_creation_data.json` file. The MIDI creation code has remained the same since the older commit, but many updates have been made since then for ease-of-use.

### 3. Synthesize the initial Audio portion of the dataset (the Dry and VST subsets)

Open the Reaper DAW and ensure that all of your instruments are properly configured. On an empty track, you should be able to click the "FX" button to view your VST3i plugins. The installation process for plugins is dependent on the instruments being used for your dataset. For each plugin being used for dataset creation, ensure that the presets for each plugin are present and named as they are listed in the `vst_subsets` parameter of the [main dataset configuration file](data/settings/dataset/dataset.json).

Additionally, ensure that your rendering settings are properly configured according to the rendering settings you would like your audio files to have. For example, you may wish to set a specific Sample rate. The output directory and filenames will be handled by _MidiMaker_, and all audio files will be in mono thanks to the following line of code in the [`midi2audio_dataset.py`](reascript/midi2audio_dataset.py) file (you can comment this out if you want the audio to be in stereo):

```
RPR_GetSetProjectInfo(0, "RENDER_CHANNELS", 1, True)
```

Once you have confirmed that all plugins and presets are properly configured, remove any tracks present from the workspace, and, in the menu bar, navigate to:

Actions -> Show action list...

Find the action called "ReaScript: Run ReaScript (EEL2, Lua, or python)..." and select the [`midi2audio_dataset.py`](reascript/midi2audio_dataset.py) file included in this repository. This script will start automatically rendering each MIDI file in your dataset into the appropriate audio files according to your dataset configuration files. Additionally, a `metadata.csv` file will automatically be created in your dataset directory, which includes filepaths for every audio file in the dataset. Each entry also includes the corresponding MIDI files used to synthesize that audio file, and the names of the structure and note-level feature parameter subset that the MIDI file belongs to. This file may be useful for automated evaluation/experiment pipelines.

### 4. Create the Audio effects portion of the dataset (Reverb and Noise subsets)

Finally, create the audio effects subsets by running the following command (assuming you are using uv for package management):

```bash
uv run effect_subsets.py
```

After running this command, you should have a completed AMT dataset which may have multiple audio files for each generated MIDI file. These audio files may be different according to the instruments used to synthesize them, the amount of added reverb, or the amount of added noise.

## Contact

If you have any further questions about _MidiMaker_, you may consult my Master's thesis, "Evaluating Robustness in State-of-the-Art Automatic Piano Music Transcription" (specifically, Chapter 4), which provides context about my research and the development of this project.

If you notice any problems with _MidiMaker_, or would like to contribute, feel free to contact me at andrewgluther (at) gmail.com and/or create a github issue.

Thanks for checking out _MidiMaker_!
