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

    def run(self, first_only: bool = False):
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
                    if first_only:
                        return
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

    def run_multi_cpu_optimized(self, first_only: bool = False):
        from joblib import Parallel, delayed
        import multiprocessing
        # numpy 已在文件顶部导入
        
        num_cores = multiprocessing.cpu_count()
        rotation_count = 8
        block_utils = self.bu
        initial_board = np.array(self.init_array[9:])  # 只取棋盘部分，忽略前9个标识位
        
        # 预计算所有可能的块配置
        all_blocks = {}
        for depth in range(9):
            all_blocks[depth] = {}
            for rotation in range(rotation_count):
                move_steps = block_utils.get_max_move_steps_after_rotation(mat_idx=depth, rotate_order=rotation)
                all_blocks[depth][rotation] = []
                for move in range(move_steps):
                    block_array = block_utils.get_change_array(depth, rotation, move)
                    block_board = np.array(block_array[9:])  # 只取棋盘部分
                    all_blocks[depth][rotation].append((move, block_board))

        def task(first_rotation, first_move):
            first_block = all_blocks[0][first_rotation][first_move][1]
            
            # 早期冲突检测
            if np.any((initial_board + first_block) > 1):
                return []
                
            stack = [(1, [first_rotation], [first_move], initial_board + first_block)]
            local_results = []
            
            while stack:
                depth, rotation_list, move_list, board_state = stack.pop()
                
                if depth == 9:
                    if np.all(board_state <= 1):
                        local_results.append({"r": rotation_list[:], "m": move_list[:]})
                        if first_only:
                            return local_results
                    continue
                
                # 剪枝：检查剩余空间是否足够
                remaining_spaces = np.sum(board_state == 0)
                remaining_blocks = 9 - depth
                if remaining_spaces < remaining_blocks * 3:  # 每个块至少需要3个空间（最小块大小）
                    continue
                
                # 按旋转顺序尝试（某些旋转可能更容易成功）
                for rotation in range(rotation_count):
                    valid_moves = []
                    
                    # 预筛选有效移动
                    for move, block_board in all_blocks[depth][rotation]:
                        new_board_state = board_state + block_board
                        if not np.any(new_board_state > 1):
                            valid_moves.append((move, block_board, new_board_state))
                    
                    # 如果没有有效移动，跳过这个旋转
                    if not valid_moves:
                        continue
                    
                    # 按某种启发式排序（优先选择占用边角的配置）
                    valid_moves.sort(key=lambda x: self._heuristic_score(x[2]), reverse=True)
                    
                    for move, block_board, new_board_state in valid_moves:
                        stack.append((depth+1, rotation_list+[rotation], move_list+[move], new_board_state))
                        if first_only and local_results:
                            return local_results
            
            return local_results

        # 生成任务，优先处理可能成功的配置
        tasks = []
        for first_rotation in range(rotation_count):
            valid_first_moves = []
            for move, block_board in all_blocks[0][first_rotation]:
                if not np.any((initial_board + block_board) > 1):
                    valid_first_moves.append(move)
            
            # 按启发式排序第一步
            valid_first_moves.sort(key=lambda m: self._heuristic_score(initial_board + all_blocks[0][first_rotation][m][1]), reverse=True)
            
            for first_move in valid_first_moves:
                tasks.append((first_rotation, first_move))
        
        print(f"Processing {len(tasks)} valid first moves with {num_cores} cores...")
        
        if first_only:
            # 顺序处理任务，找到第一解后返回，避免并行开销和无法即时终止的问题
            self.result = []
            for first_rotation, first_move in tasks:
                res = task(first_rotation, first_move)
                if res:
                    self.result.extend(res)
                    break
        else:
            results = Parallel(n_jobs=num_cores)(delayed(task)(first_rotation, first_move) for first_rotation, first_move in tasks)
            self.result = []
            for res in results:
                self.result.extend(res)
    
    def _heuristic_score(self, board_state):
        """启发式评分：优先选择占用边角、形成连通区域的配置"""
        score = 0
        h, w = 9, 6
        board_2d = board_state.reshape(h, w)
        
        # 边角奖励
        corners = [(0,0), (0,w-1), (h-1,0), (h-1,w-1)]
        for r, c in corners:
            if board_2d[r, c] == 1:
                score += 10
        
        # 边缘奖励
        for r in range(h):
            if board_2d[r, 0] == 1 or board_2d[r, w-1] == 1:
                score += 3
        for c in range(w):
            if board_2d[0, c] == 1 or board_2d[h-1, c] == 1:
                score += 3
        
        # 连通性奖励（相邻的占用格子）
        for r in range(h-1):
            for c in range(w-1):
                if board_2d[r, c] == 1:
                    neighbors = 0
                    if r > 0 and board_2d[r-1, c] == 1:
                        neighbors += 1
                    if r < h-1 and board_2d[r+1, c] == 1:
                        neighbors += 1
                    if c > 0 and board_2d[r, c-1] == 1:
                        neighbors += 1
                    if c < w-1 and board_2d[r, c+1] == 1:
                        neighbors += 1
                    score += neighbors
        
        return score

    def run_first(self, optimized: bool = True):
        """只求第一组解。
        optimized=True 时使用多核启发式搜索（任务顺序执行以便早停），否则使用单线程回溯。
        返回: 如果找到返回解(dict)，否则 None
        """
        self.result = []
        if optimized:
            self.run_multi_cpu_optimized(first_only=True)
        else:
            self.run(first_only=True)
        return self.result[0] if self.result else None
    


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

def get_today_puzzle(optimized: bool = True):
    """获取当天日期对应的拼图第一组解。
    参数:
        optimized: 是否使用优化搜索（默认 True）。
    返回:
        (play_instance, first_solution_dict or None)
    用法:
        p, sol = get_today_puzzle()
        if sol: p.save_result()
    """
    from datetime import date
    today = date.today()
    month = today.month
    day_of_month = today.day
    # 1(周一)~7(周日) 对应 isoweekday，保持与之前 Play 初始化 day 的使用方式一致
    weekday = today.isoweekday()  # 1..7
    bu = BlockUtils()
    p = Play(bu, month, day_of_month, weekday)
    p.run_first(optimized=optimized)
    p.save_result()
    return p, (p.result[0] if p.result else None)

    
if __name__ == "__main__":

    #test_create_init_array()
    #test_save_result()

    bu = BlockUtils()
    #p = Play(bu, 3, 1, 0)
    #p.result = [
    #    {"r": [3, 7, 5, 2, 7, 6, 4, 6, 7], "m": [16, 1, 12, 6, 15, 20, 4, 24, 0]}
    #]

    p = Play(bu, 9, 19, 5)
    #profile.run("p.run()")
    #p.run()
    #p.tmp_test()
    #p.run_multi_cpu_optimized(first_only=True)
    #p.save_result()
    get_today_puzzle(optimized=True)
