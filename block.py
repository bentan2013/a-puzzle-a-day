import numpy as np
from numpy.core.defchararray import _multiply_dispatcher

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


    @staticmethod
    def get_change(mat, order=0):
        if order >= 0 and order < 4:
            return np.rot90(mat, order)
        elif order >= 4 and order < 9:
            order -= 4
            mat = np.fliplr(mat)
            return np.rot90(mat, order)
        else:
            raise "incorrect order"

    @staticmethod
    def get_max_move_step_id(mat, w=6, h=9):
        row_mat, col_mat = mat.shape
        return (w - col_mat), (h - row_mat)

    @staticmethod
    def get_move_mat(mat, x_step, y_step, w=6, h=9):
        # step start from 0
        x_step_max, y_step_max = BlockUtils.get_max_move_step_id(mat, w, h)
        row_max, col_max = mat.shape
        if x_step > x_step_max:
            raise "out"
        if y_step > y_step_max:
            raise "out"
        full = np.zeros((h, w), dtype=np.int)
        for col_idx in range(col_max):
            full[x_step:x_step+col_max+1, y_step+col_idx] = mat[:,col_idx] 
        return full

    def convert_to_1d(self, mat_idx, order, x_step, y_step):
        org_mat = self.mat_array[mat_idx]
        mat = BlockUtils.get_change(org_mat, order)
        full_mat = BlockUtils.get_move_mat(mat, x_step, y_step, self.w, self.h)
        flat_mat = full_mat.reshape(-1)
        order_mat = [0 for i in range(len(self.mat_array))]
        order_mat[mat_idx] = 1
        order_mat.extend(flat_mat)
        return order_mat


if __name__ == "__main__":
    print(BlockUtils.get_change(BlockUtils.block_array[0], 4))
    print(BlockUtils.get_move_mat(BlockUtils.block_array[0], 0, 0))
    bu = BlockUtils()
    print(bu.convert_to_1d(0, 0, 0, 0))
