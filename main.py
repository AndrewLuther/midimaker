
from gen.dataset_maker import MidiMaker

def generate_dataset_midi():
    mm = MidiMaker()
    mm.create_dataset(random_seed=8207315251559384665)

def generate_dataset_audio():
    mm = MidiMaker()
    mm._create_effect_subsets()

if __name__ == "__main__":
    generate_dataset_midi()
    #generate_dataset_audio()
