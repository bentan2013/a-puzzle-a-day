import numpy as np
from block import BlockUtils


class Play:

    def __init__(self, init_array, block) -> None:
        self.init_array = init_array
        self.bu = block
    
    @staticmethod
    def less_than_2(mat_array):
        return (np.array(mat_array)<2).all()
    
    def run(self):
        judge_array = init_array
        for i in range(len(bu.mat_array)):
            roate_cnt = 8
            for ri in range(roate_cnt):
                move_steps = bu.get_max_move_steps_after_rotation(mat_idx=i, rotate_order=ri)
                for mi in range(move_steps):
                    change_array = bu.get_change_array(i, ri, mi)




if __name__ == "__main__":

    init_array = [0 for x in range(63)]
    init_array[9:12] = [1,1,1]
    bu = BlockUtils()
    p = Play(init_array, bu)
    p.run()

