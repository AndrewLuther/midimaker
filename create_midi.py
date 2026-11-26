from gen.dataset_maker import MidiMaker

def generate_dataset_midi():
    mm = MidiMaker()
    mm.create_dataset(random_seed=8207315251559384665)

if __name__ == "__main__":
    generate_dataset_midi()