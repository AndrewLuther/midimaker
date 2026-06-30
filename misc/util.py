import os
import shutil
import random
from typing import Tuple
import json
import math

class Util():

    @staticmethod
    def delete_files_in_dir(directory):
        if os.path.exists(directory):
            for file in os.listdir(directory):
                file_path = os.path.join(directory, file)
                try:
                    if os.path.isfile(file_path) or os.path.islink(file_path):
                        os.unlink(file_path)
                    elif os.path.isdir(file_path):
                        shutil.rmtree(file_path)
                    # print('Deleted %s' % file_path)
                except Exception as e:
                    print('Failed to delete %s. Reason: %s' % (file_path, e))

    @staticmethod
    def get_random_value_in_range(range:Tuple[int,int]):
        return random.randint(range[0], range[1])
    
    @staticmethod
    def get_random_value_from_list(list:list[int]):
        ind = random.randint(0, len(list)-1)
        return list[ind]
    
    @staticmethod
    def load_json_into_dict(json_filepath):
        with open(json_filepath) as file:
            data = json.load(file)
        return data
    
    @staticmethod
    def inverse_choose_2(x:int) -> int:
        return (1 + math.isqrt(1 + 8*x)) // 2
    
    @staticmethod
    def is_valid_n_choose_2(x:int) -> bool:
        d = 1 + 8*x
        s = math.isqrt(d)
        return s*s == d