import numpy as np
#from numpy.core.defchararray import _multiply_dispatcher
#from numpy.core.shape_base import _block_slicing
import matplotlib.pyplot as plt
import matplotlib
#matplotlib.use("TkAgg")


class BlockUtils:

    block_1 = [
        [1,0,0],
        [1,1,1],
        [0,1,0],
        [0,1,0]
    ]

    block_2 = [
        [1,1,1,1],
        [0,1,0,0],
        [0,1,0,0]
    ]

    block_3 = [
        [1,0,0],
        [1,1,1],
        [1,0,1]
    ]

    block_4 = [
        [1,1,1],
        [1,0,0],
        [1,0,0],
        [1,0,0]
    ]

    block_5 = [
        [1,1],
        [1,0],
        [1,0],
        [1,0],
        [1,0]
    ]

    block_6 = [
        [1,0],
        [1,1],
        [1,0],
        [1,0],
        [1,0]
    ]

    block_7 = [
        [1,1],
        [1,0],
        [1,0],
        [1,0]
    ]

    block_8 = [
        [1,0],
        [1,1],
        [0,1],
        [0,1]
    ]

    block_9 = [
        [1,0],
        [1,1],
        [1,1]
    ]

    block_array = [
        np.array(block_1),
        np.array(block_2),
        np.array(block_3),
        np.array(block_4),
        np.array(block_5),
        np.array(block_6),
        np.array(block_7),
        np.array(block_8),
        np.array(block_9)
    ]

    def __init__(self, w=6, h=9) -> None:
        self.w = 6
        self.h = 9
        self.mat_array = BlockUtils.block_array
        self.mat_rotate_dict = {}
        self.mat_change_dict = {}
        self.max_move_steps_dict = {}

    def calc_init_array(self, month, date, day):
        month_idx = 9 + month - 1
        data_idx = 9 + 12 + date - 1
        day_idx = 9 + 12 + 31 + 2 - 1 + day
        if day > 3:
            day_idx = 9 + 12 + 31 + 2 + 3 + 2 + day - 3 - 1
        
        init_array = [0 for x in range(63)]
        init_array[month_idx] = 1
        init_array[data_idx] = 1
        init_array[day_idx] = 1
        return init_array

    @staticmethod
    def get_rotate(mat, order=0):
        if order >= 0 and order < 4:
            return np.rot90(mat, order)
        elif order >= 4 and order < 9:
            order -= 4
            mat = np.fliplr(mat)
            return np.rot90(mat, order)
        else:
            raise "incorrect order"

    @staticmethod
    def get_max_col_row_move_steps(mat, w=6, h=9):
        row_mat, col_mat = mat.shape
        return (w - col_mat+1), (h - row_mat+1)

    @staticmethod
    def get_move_mat(mat, x_step, y_step, w=6, h=9):
        # step start from 0

        #x_step_max, y_step_max = BlockUtils.get_max_col_row_move_steps(mat, w, h)
        #x_step_max -= 1
        #y_step_max -= 1
        row_max, col_max = mat.shape
        #if x_step > x_step_max:
        #    raise "out"
        #if y_step > y_step_max:
        #    raise "out"
        full = np.zeros((h, w), dtype=np.int)
        for row_idx in range(row_max):
            full[y_step+row_idx, x_step:x_step+col_max] = mat[row_idx, : ]
        return full
    
    #@staticmethod
    #def get_max_change_steps(mat, w=6, h=9):
    #    rotate_steps = 8
    #    move_steps = BlockUtils.get_max_move_steps(mat, w, h)
    #    return rotate_steps * move_steps
    
    #@staticmethod
    #def get_change(mat, order, w=6, h=9):
    #    if order > BlockUtils.get_max_change_steps(mat, w, 9):
    #        raise "out"
    #    else:
    #        rotate_steps = 8
    #        move_steps = BlockUtils.get_max_move_steps(mat, w, h)
    #        mov_order = int(order / rotate_steps) 
    #        rot_order = order % rotate_steps
    #        mat = BlockUtils.get_rotate(mat, rot_order)
    #        mat = BlockUtils.get_move(mat, mov_order, w, h)
    #        return mat

    def get_mat_change_steps(self, mat_idx):
        return BlockUtils.get_max_change_steps(self.mat_array[mat_idx], self.w, self.h)

    #def get_mat_status(self, mat_idx, change_order):
    #    org_mat = self.mat_array[mat_idx]
    #    full_mat = BlockUtils.get_change(org_mat, change_order, self.w, self.h)
    #    flat_mat = full_mat.reshape(-1)
    #    order_mat = [0 for i in range(len(self.mat_array))]
    #    order_mat[mat_idx] = 1
    #    order_mat.extend(flat_mat)
    #    return order_mat

    @staticmethod
    def get_max_move_steps(mat, w=6, h=9):    
        x_step_max, y_step_max = BlockUtils.get_max_col_row_move_steps(mat, w, h)
        return (x_step_max) * (y_step_max)
    
    def get_max_move_steps_after_rotation(self, mat_idx, rotate_order):
        #key = "{}-{}".format(mat_idx, rotate_order)
        key = mat_idx * 10 + rotate_order
        if key in self.max_move_steps_dict:
            return self.max_move_steps_dict[key]
        else:
            org_mat = self.mat_array[mat_idx]
            rotate_mat = BlockUtils.get_rotate(org_mat, rotate_order)
            steps = BlockUtils.get_max_move_steps(rotate_mat)
            self.max_move_steps_dict[key] = steps
            return steps
    
    @staticmethod
    def get_move(mat, order=0, w=6, h=9):
        if False:
        #if order > BlockUtils.get_max_move_steps(mat, w, h)-1:
             raise "out"
        else:
            x_step_cnt, y_step_cnt = BlockUtils.get_max_col_row_move_steps(mat, w, h)
            y_step = int(order / x_step_cnt)
            x_step = order %  x_step_cnt
            return BlockUtils.get_move_mat(mat, x_step, y_step, w, h)
    
    def get_rotate_quick(self, mat_idx, roate_order):
        #key = "{}-{}".format(mat_idx, roate_order)
        key = mat_idx * 10 + roate_order
        if key in self.mat_rotate_dict:
            return self.mat_rotate_dict[key]
        else:
            org_mat = self.mat_array[mat_idx]
            mat = BlockUtils.get_rotate(org_mat, roate_order)
            self.mat_rotate_dict[key] = mat
            return mat
    
    def __get_draw_matrix(self, mat_idx, rotate_order, move_order):
            value = mat_idx + 1
            mat = self.get_rotate_quick(mat_idx, rotate_order)
            full_mat = BlockUtils.get_move(mat, move_order, self.w, self.h)
            return full_mat * value

    def get_change_array(self, mat_idx, roate_order, move_order):
        key = mat_idx * 1000 + roate_order * 100 + move_order
        if key in self.mat_change_dict:
            return self.mat_change_dict[key]
        else:
            mat = self.get_rotate_quick(mat_idx, roate_order)
            full_mat = BlockUtils.get_move(mat, move_order, self.w, self.h)
            flat_mat = full_mat.reshape(-1)
            order_mat = [0 for i in range(len(self.mat_array))]
            order_mat[mat_idx] = 1
            order_mat.extend(flat_mat)
            self.mat_change_dict[key] = order_mat
            return order_mat
    
    def draw_result(self, r_array, m_array, title="", path=None):
        full = np.zeros((self.h, self.w), dtype=int)
        mat_array = []
        plt.matshow(full)
        for i in range(len(self.block_array)):
            mat_array.append( self.__get_draw_matrix(i, r_array[i], m_array[i]))
        full = full.reshape(-1)
        for i in range(self.w*self.h):
            for mi in range(len(r_array)):
                mat_array[mi] = mat_array[mi].reshape(-1)
                full[i] += mat_array[mi][i]
        
        full = full.reshape((self.h, self.w))

        fig = plt.figure()
        ax = fig.add_subplot(111)
        plt.title(title)
        ax.matshow(full)
        if path is not None:
            plt.savefig(path)
        else:
            plt.show()
            
            




if __name__ == "__main__":
    #print(BlockUtils.get_rotate(BlockUtils.block_array[0], 4))
    #print(BlockUtils.get_move_mat(BlockUtils.block_array[0], 0, 0))

    #bu = BlockUtils()
    #for i in range(len(BlockUtils.block_array)):
    #    roate_cnt = 8
    #    for ri in range(roate_cnt):
    #        move_steps = bu.get_max_move_steps_after_rotation(mat_idx=i, rotate_order=ri)
    #        for mi in range(move_steps):
    #            print(bu.get_change_array(i, ri, mi))

    bu = BlockUtils()
    r_array = [
        3,
        0,
        6,
        6,
        7,
        2,
        0,
        4,
        2
    ]
    m_array = [
        16,
        2,
        13,
        16,
        14,
        19,
        0,
        9,
        6]


    #bu.draw_result(
    #    r_array=[0, 7, 0, 1, 3, 3, 1, 4, 1],
    #    m_array=[7, 15, 0, 18, 1, 15, 16, 10, 13]
    #)
    bu.draw_result(r_array, m_array)

