from gen.dataset_maker import MidiMaker

def create_effect_subsets():
    mm = MidiMaker()
    mm._create_effect_subsets()

if __name__ == "__main__":
    create_effect_subsets()
