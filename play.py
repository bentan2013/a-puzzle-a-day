import os
import json
from block import BlockUtils
#from icecream import ic
#import profile
import numpy as np


class Play:

    #def __init__(self, init_array, block) -> None:
    #    self.init_array = init_array
    #    self.bu = block
    #    self.result = []

    def __init__(self, block, month, date, day) -> None:
        self.bu = block
        self.result = []
        self.count = []
        self.id = "{}-{}-{}".format(month, date, day)
        self.calc_init_array(month, date, day)


    def calc_init_array(self, month, date, day):
        self.init_array = self.bu.calc_init_array(month, date, day)


    def save_result(self):
        result_folder = "result"
        png_path_array = []
        folder = os.path.dirname(__file__)
        folder = os.path.join(folder, result_folder)
        json_file_name = os.path.join(folder, "{}.json".format(self.id))
        if not os.path.exists(folder):
            os.mkdir(folder)

        total_cnt = 0
        for cnt in self.count:
            total_cnt += cnt

        for i in range(len(self.result)):
            r_array = self.result[i]["r"]
            m_array = self.result[i]["m"]
            file_name = "{}-{}.png".format(self.id, i) 
            rlt_png_path = os.path.join(folder, file_name)
            rlt_png_rel_path = os.path.join(".", file_name)
            png_path_array.append(rlt_png_rel_path)
            self.bu.draw_result(r_array, m_array, file_name, rlt_png_path)
        
        rlt = {}
        rlt["id"] = self.id
        rlt['calc_cnt'] = total_cnt
        rlt["rlt"] = self.result
        rlt["png"] = png_path_array

        json.dump(rlt, open(json_file_name, 'w'))

    def _try_block(self, init_array, judge_array, current_arrays, new_array):
        for idx in range(63):
            judge_array[idx] = init_array[idx]
            for arr in current_arrays:
                judge_array[idx] += arr[idx]
            judge_array[idx] += new_array[idx]
            if judge_array[idx] > 1:
                return False
        return True

    def _search(self, depth, current_arrays, judge_array, r_list, m_list):
        rotate_cnt = 8
        bu = self.bu
        init_array = self.init_array
        if depth == 9:
            # 检查最终结果
            for idx in range(63):
                judge_array[idx] = init_array[idx]
                for arr in current_arrays:
                    judge_array[idx] += arr[idx]
                if judge_array[idx] > 1:
                    return
            # 合法解，保存
            self.result.append({"r": r_list[:], "m": m_list[:]})
            return
        for ri in range(rotate_cnt):
            move_steps = bu.get_max_move_steps_after_rotation(mat_idx=depth, rotate_order=ri)
            for mi in range(move_steps):
                current_array = bu.get_change_array(depth, ri, mi)
                # 检查是否合法
                valid = True
                for idx in range(63):
                    judge_array[idx] = init_array[idx]
                    for arr in current_arrays:
                        judge_array[idx] += arr[idx]
                    judge_array[idx] += current_array[idx]
                    if judge_array[idx] > 1:
                        valid = False
                        break
                if not valid:
                    continue
                current_arrays.append(current_array)
                r_list.append(ri)
                m_list.append(mi)
                self._search(depth+1, current_arrays, judge_array, r_list, m_list)
                current_arrays.pop()
                r_list.pop()
                m_list.pop()

    def run(self):
        rotate_cnt = 8
        bu = self.bu
        init_array = self.init_array
        judge_array = init_array.copy()
        stack = []
        # 每一层保存: (depth, [ri...], [mi...], [current_array...])
        stack.append((0, [], [], []))
        while stack:
            depth, r_list, m_list, current_arrays = stack.pop()
            if depth == 9:
                # 检查最终结果
                valid = True
                for idx in range(63):
                    judge_array[idx] = init_array[idx]
                    for arr in current_arrays:
                        judge_array[idx] += arr[idx]
                    if judge_array[idx] > 1:
                        valid = False
                        break
                if valid:
                    self.result.append({"r": r_list[:], "m": m_list[:]})
                continue
            for ri in range(rotate_cnt):
                move_steps = bu.get_max_move_steps_after_rotation(mat_idx=depth, rotate_order=ri)
                for mi in range(move_steps):
                    current_array = bu.get_change_array(depth, ri, mi)
                    # 检查是否合法
                    valid = True
                    for idx in range(63):
                        judge_array[idx] = init_array[idx]
                        for arr in current_arrays:
                            judge_array[idx] += arr[idx]
                        judge_array[idx] += current_array[idx]
                        if judge_array[idx] > 1:
                            valid = False
                            break
                    if not valid:
                        continue
                    stack.append((depth+1, r_list+[ri], m_list+[mi], current_arrays+[current_array]))

    def run_multi_cpu(self):
        from joblib import Parallel, delayed
        import multiprocessing
        import numpy as np
        num_cores = multiprocessing.cpu_count()
        rotation_count = 8
        block_utils = self.bu
        initial_board = np.array(self.init_array)

        def task(first_rotation, first_move):
            first_block = np.array(block_utils.get_change_array(0, first_rotation, first_move))
            stack = [(1, [first_rotation], [first_move], initial_board + first_block)]
            local_results = []
            while stack:
                depth, rotation_list, move_list, board_state = stack.pop()
                if depth == 9:
                    if np.all(board_state <= 1):
                        print(f"Success: r={rotation_list}, m={move_list}")
                        local_results.append({"r": rotation_list[:], "m": move_list[:]})
                    continue
                for rotation in range(rotation_count):
                    move_steps = block_utils.get_max_move_steps_after_rotation(mat_idx=depth, rotate_order=rotation)
                    for move in range(move_steps):
                        block = np.array(block_utils.get_change_array(depth, rotation, move))
                        new_board_state = board_state + block
                        if np.any(new_board_state > 1):
                            continue
                        stack.append((depth+1, rotation_list+[rotation], move_list+[move], new_board_state))
            return local_results

        tasks = []
        for first_rotation in range(rotation_count):
            move_steps = block_utils.get_max_move_steps_after_rotation(mat_idx=0, rotate_order=first_rotation)
            for first_move in range(move_steps):
                tasks.append((first_rotation, first_move))
        results = Parallel(n_jobs=num_cores)(delayed(task)(first_rotation, first_move) for first_rotation, first_move in tasks)
        self.result = []
        for res in results:
            self.result.extend(res)


def test_save_result():
    bu = BlockUtils()
    #p = Play(bu, 11, 26, 5)
    #p.result = [
    #    {
    #        'r': [3, 0, 6, 6, 7, 2, 0, 4, 2],
    #        'm':[16, 2, 13, 16, 14, 19, 0, 9, 6]
    #    }
    #]

    p = Play(bu, 11, 28, 7)
    p.result = [
        {
            'r': [7, 0, 0, 6, 1, 2, 1, 4, 0],
            'm':[10, 2, 16, 0, 14, 19, 19, 9, 1]
        },
        {
            'r': [3, 0, 0, 6, 1, 4, 1, 2, 0],
            'm':[10, 2, 16, 0, 14, 9, 19, 24, 1]
        },
        {
            'r': [0, 0, 1, 1, 0, 2, 4, 6, 4],
            'm':[15, 2, 21, 18, 0, 10, 6, 29, 9]
        }
    ]
    p.save_result()


def test_create_init_array():
    init_array = [0 for x in range(63)]
    init_array[19] = 1
    init_array[41] = 1
    init_array[62] = 1

    cmp_array = Play(BlockUtils(), 11,21,7).init_array

    for i in range(63):
        if init_array[i] != cmp_array[i]:
            raise "error"
        

    
if __name__ == "__main__":

    #test_create_init_array()
    #test_save_result()

    bu = BlockUtils()
    #p = Play(bu, 3, 1, 0)
    #p.result = [
    #    {"r": [3, 7, 5, 2, 7, 6, 4, 6, 7], "m": [16, 1, 12, 6, 15, 20, 4, 24, 0]}
    #]

    p = Play(bu, 12, 8, 3)
    #profile.run("p.run()")
    #p.run()
    #p.tmp_test()
    p.run_multi_cpu()
    p.save_result()
