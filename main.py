
import pandas as pd
from gen.dataset_generator import DatasetGenerator
from gen.ruleset_maker import RulesetMaker
from misc.directories import Directories

def generate_dataset():
    print("Creating Dataset...")
    dataset_gen = DatasetGenerator()
    dataset_gen.create_dataset(Directories.DATASET_OUTPUT)


def generate_ruleset():
    rm = RulesetMaker()
    rm.create_ruleset()

def generate_ruleset_audio_subsets():
    rm = RulesetMaker()
    rm._create_effect_subsets()



if __name__ == "__main__":
    #generate_ruleset()
    generate_ruleset_audio_subsets()
    #generate_dataset()
    #generate_ruleset_audio_subsets()
