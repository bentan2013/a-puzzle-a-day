import numpy as np
from numpy.lib.shape_base import _put_along_axis_dispatcher
from block import BlockUtils
#import profile


class Play:

    def __init__(self, init_array, block) -> None:
        self.init_array = init_array
        self.bu = block
        self.result = []

    @staticmethod
    def less_than_2(mat_array):
        return (np.array(mat_array) < 2).all()

    def run(self):
        pass_count = 0
        need_pass = False
        roate_cnt = 8
        judge_array = init_array.copy()
        midx1 = 0
        for ri1 in range(roate_cnt):
            move_steps1 = bu.get_max_move_steps_after_rotation(
                mat_idx=midx1, rotate_order=ri1)
            for mi1 in range(move_steps1):
                current_array_1 = bu.get_change_array(midx1, ri1, mi1)
                for idx in range(63):
                    judge_array[idx] = init_array[idx] + current_array_1[idx]
                    if judge_array[idx] > 1:
                        need_pass = True
                        break
                if need_pass == True or Play.less_than_2(judge_array) == False:
                    pass_count += 1
                    need_pass = False
                    continue
                midx2 = 1
                for ri2 in range(roate_cnt):
                    move_steps2 = bu.get_max_move_steps_after_rotation(
                        mat_idx=midx2, rotate_order=ri2)
                    for mi2 in range(move_steps2):
                        current_array_2 = bu.get_change_array(midx2, ri2, mi2)
                        for idx in range(63):
                            judge_array[idx] = init_array[idx] + \
                                current_array_1[idx] + current_array_2[idx]
                            if judge_array[idx] > 1:
                                break
                        if Play.less_than_2(judge_array) == False:
                            continue

                        midx3 = 2
                        for ri3 in range(roate_cnt):
                            move_steps3 = bu.get_max_move_steps_after_rotation(
                                mat_idx=midx3, rotate_order=ri3)
                            for mi3 in range(move_steps3):
                                current_array_3 = bu.get_change_array(
                                    midx3, ri3, mi3)
                                for idx in range(63):
                                    judge_array[idx] = init_array[idx] + current_array_1[idx] + current_array_2[idx] + \
                                        current_array_3[idx]
                                    if judge_array[idx] > 1:
                                        need_pass = True
                                        break
                                if need_pass == True or Play.less_than_2(judge_array) == False:
                                    pass_count += 1
                                    need_pass = False
                                    continue

                                midx4 = 3
                                for ri4 in range(roate_cnt):
                                    move_steps4 = bu.get_max_move_steps_after_rotation(
                                        mat_idx=midx4, rotate_order=ri4)
                                    for mi4 in range(move_steps4):
                                        current_array_4 = bu.get_change_array(
                                            midx4, ri4, mi4)
                                        for idx in range(63):
                                            judge_array[idx] = init_array[idx] + current_array_1[idx] + current_array_2[idx] + \
                                                current_array_3[idx] + \
                                                current_array_4[idx]
                                            if (judge_array[idx]) > 2:
                                                need_pass = True
                                                break
                                        if need_pass == True or Play.less_than_2(judge_array) == False:
                                            pass_count += 1
                                            need_pass = False
                                            continue

                                        midx5 = 4
                                        for ri5 in range(roate_cnt):
                                            move_steps5 = bu.get_max_move_steps_after_rotation(
                                                mat_idx=midx5, rotate_order=ri5)
                                            for mi5 in range(move_steps5):
                                                current_array_5 = bu.get_change_array(
                                                    midx5, ri5, mi5)
                                                for idx in range(63):
                                                    judge_array[idx] = init_array[idx] + current_array_1[idx] + current_array_2[idx] + \
                                                        current_array_3[idx] + \
                                                        current_array_4[idx] + \
                                                        current_array_5[idx]
                                                    if judge_array[idx] > 1:
                                                        need_pass = True
                                                        break
                                                if need_pass is True or Play.less_than_2(judge_array) == False:
                                                    pass_count += 1
                                                    need_pass = False 
                                                    continue

                                                midx6 = 5
                                                for ri6 in range(roate_cnt):
                                                    move_steps6 = bu.get_max_move_steps_after_rotation(
                                                        mat_idx=midx6, rotate_order=ri6)
                                                    for mi6 in range(move_steps6):
                                                        current_array_6 = bu.get_change_array(
                                                            midx6, ri6, mi6)
                                                        for idx in range(63):
                                                            judge_array[idx] = init_array[idx] + current_array_1[idx] + current_array_2[idx] + \
                                                                current_array_3[idx] + current_array_4[idx] + \
                                                                current_array_5[idx] + \
                                                                current_array_6[idx]
                                                            if judge_array[idx] > 1:
                                                                need_pass = True 
                                                                break
                                                        if need_pass is True or Play.less_than_2(judge_array) == False:
                                                            pass_count += 1
                                                            need_pass = False
                                                            continue

                                                        midx7 = 6
                                                        for ri7 in range(roate_cnt):
                                                            move_steps7 = bu.get_max_move_steps_after_rotation(
                                                                mat_idx=midx7, rotate_order=ri7)
                                                            for mi7 in range(move_steps7):
                                                                current_array_7 = bu.get_change_array(
                                                                    midx7, ri7, mi7)
                                                                for idx in range(63):
                                                                    judge_array[idx] = init_array[idx] + current_array_1[idx] + current_array_2[idx] + current_array_3[idx] + \
                                                                        current_array_4[idx] + current_array_5[idx] + \
                                                                        current_array_6[idx] + \
                                                                        current_array_7[idx]
                                                                    if judge_array[idx] > 1:
                                                                        need_pass = True
                                                                        break 
                                                                if need_pass is True or Play.less_than_2(judge_array) == False:
                                                                    pass_count += 1
                                                                    need_pass = False
                                                                    continue

                                                                midx8 = 7
                                                                for ri8 in range(roate_cnt):
                                                                    move_steps8 = bu.get_max_move_steps_after_rotation(
                                                                        mat_idx=midx8, rotate_order=ri8)
                                                                    for mi8 in range(move_steps8):
                                                                        current_array_8 = bu.get_change_array(
                                                                            midx8, ri8, mi8)
                                                                        for idx in range(63):
                                                                            judge_array[idx] = init_array[idx] + current_array_1[idx] + current_array_2[idx] + \
                                                                                current_array_3[idx] + current_array_4[idx] + current_array_5[idx] + \
                                                                                current_array_6[idx] + \
                                                                                current_array_7[idx] + \
                                                                                current_array_8[idx]
                                                                            if judge_array[idx] > 1:
                                                                                need_pass = True
                                                                                break
                                                                        if need_pass is True or Play.less_than_2(judge_array) == False:
                                                                            pass_count += 1
                                                                            need_pass = False
                                                                            continue

                                                                        midx9 = 8
                                                                        for ri9 in range(roate_cnt):
                                                                            move_steps9 = bu.get_max_move_steps_after_rotation(
                                                                                mat_idx=midx9, rotate_order=ri9)
                                                                            for mi9 in range(move_steps9):
                                                                                current_array_9 = bu.get_change_array(
                                                                                    midx9, ri9, mi9)
                                                                                for idx in range(63):
                                                                                    judge_array[idx] = init_array[idx] + current_array_1[idx] + current_array_2[idx] + \
                                                                                        current_array_3[idx] + current_array_4[idx] + current_array_5[idx] + \
                                                                                        current_array_6[idx] + current_array_7[idx] + \
                                                                                        current_array_8[idx] + \
                                                                                        current_array_9[idx]
                                                                                    if judge_array[idx] > 1:
                                                                                        need_pass = True
                                                                                        break
                                                                                if need_pass is False or Play.less_than_2(judge_array) == True:
                                                                                    print("sucess:\n{},{},{}\n{},{},{}\n{},{},{}\n{},{},{}\n{},{},{}\n{},{},{}\n{},{},{}\n{},{},{}\n{},{},{}\n".format(
                                                                                        midx1, ri1, mi1,
                                                                                        midx2, ri2, mi2,
                                                                                        midx3, ri3, mi3,
                                                                                        midx4, ri4, mi4,
                                                                                        midx5, ri5, mi5,
                                                                                        midx6, ri6, mi6,
                                                                                        midx7, ri7, mi7,
                                                                                        midx8, ri8, mi8,
                                                                                        midx9, ri9, mi9))
                                                                                    print(pass_count)
                                                                                    r_array = [ri1, ri2, ri3, ri4, ri5, ri6, ri7, ri8, ri9]
                                                                                    m_array = [mi1, mi2, mi3, mi4, mi5, mi6, mi7, mi8, mi9]
                                                                                    rlt_dict = {"r":r_array, "m":m_array}
                                                                                    self.result.append(rlt_dict)
                                                                                else:
                                                                                    pass_count += 1
                                                                                    need_pass = False
                                                                                    #if pass_count > 100000:
                                                                                    #    return

    def draw(self):
        pass

    
if __name__ == "__main__":

    init_array = [0 for x in range(63)]
    #init_array[9:12] = [1,1,1]
    init_array[19] = 1
    init_array[41] = 1
    init_array[62] = 1
    bu = BlockUtils()
    p = Play(init_array, bu)
    #profile.run("p.run()")
    p.run()
