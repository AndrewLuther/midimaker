
import pandas as pd
from gen.midimaker import MidiMaker
from misc.directories import Directories

def generate_dataset():
    print("Creating Dataset...")
    midimaker = MidiMaker()
    midimaker.create_dataset(Directories.DATASET_OUTPUT)


if __name__ == "__main__":
    generate_dataset()
