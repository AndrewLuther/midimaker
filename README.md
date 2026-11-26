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

There are several configuration files with parameters that may be customized:

- [Main dataset configuration file](data/settings/dataset/dataset.json): This file defines all parameters related to the overall structure of the dataset.

| Parameter           | Type       | Description                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        |
| ------------------- | ---------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `songs_per_subset`  | `int`      | The number of MIDI files to be created for each MIDI subset.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| `effect_basic_only` | `bool`     | Whether or not reverb and noise audio subsets will be created for only the basic MIDI subsets                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
| `structure_subsets` | `list`     | A list of objects which correspond to each of the harmonic/rhythmic structure-related subsets (e.g. Atonal\Non-Quantized, Tonal\Quantized, etc). Each object has that structure subset's `id` (which is used to name the directories associated with the subset) and `short_id` (which is used to name the midi files in the subset). Remove structure subsets from this list if you do not want them included in your dataset. Each object in this list must have a corresponding configuration file whose filename is the id of that subset (e.g. atonal_non-quantized.yaml) to define that subset's MIDI generation parameters. |
| `param_subsets`     | `list`     | A list of objects which correspond to each of the note-level feature parameter variation subsets (e.g. note density, note length, etc). Each object has that parameter subset's `id` (which is used to name the directories associated with the subset) and `short_id` (which is used to name the midi files in the subset). Remove parameter subsets from this list if you do not want them included in your dataset. Each object in this list must have a corresponding configuration file whose filename is the id of that subset (e.g. note_density.json) to define how parameters are varied across the subset.               |
| `effects`           | `obj/dict` | An object which specifies which reverb and noise subsets will be created when the audio effect subsets are created (see section 3). Each reverb subset has an `id` parameter which defines the name of the subset directory, and a `room_size` parameter which defines how much reverb is applied to that subset. Each noise subset also has an `id` parameter, and a `snr_db` parameter which defines how much noise is added to that subset (the signal-to-noise ratio in dB). Noise and reverb subsets may be added/removed as desired.                                                                                         |

### 2. Create the MIDI portion of the dataset

Assuming you are using uv for package management, simply run the command:

```bash
uv run create_midi.py
```

to generate the MIDI portion of the dataset. The output will be in [data/output/dataset](data/output/dataset).
