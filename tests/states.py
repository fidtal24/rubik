import numpy as np

# hand-made cube states (moved from the old test.py). Each one is set up just before the solver
# stage it is named after; fault_test is an impossible cube (one edge piece appears twice).

final_run_test = np.array([[[0, 0, 0], [0, 0, 0], [3, 0, 5]], # orange
						   [[1, 1, 1], [1, 1, 1], [5, 1, 3]], # red
						   [[2, 2, 2], [2, 2, 2], [2, 2, 2]], # white
						   [[4, 3, 0], [3, 3, 3], [4, 3, 1]], # yellow
						   [[4, 4, 4], [4, 4, 4], [1, 4, 0]], # blue
						   [[5, 5, 5], [5, 5, 5], [3, 5, 3]]]) # green

twisted_corners_test = np.array([[[0, 0, 0], [0, 0, 0], [4, 0, 3]], # orange
								 [[1, 1, 1], [1, 1, 1], [5, 1, 3]], # red
								 [[2, 2, 2], [2, 2, 2], [2, 2, 2]], # white
								 [[3, 3, 0], [3, 3, 3], [5, 3, 1]], # yellow
								 [[4, 4, 4], [4, 4, 4], [0, 4, 1]], # blue
								 [[5, 5, 5], [5, 5, 5], [4, 5, 3]]]) # green

thick_plus_test = np.array([[[0, 0, 0], [0, 0, 0], [1, 0, 5]], # orange
							[[1, 1, 1], [1, 1, 1], [0, 5, 5]], # red
							[[2, 2, 2], [2, 2, 2], [2, 2, 2]], # white
							[[4, 3, 3], [3, 3, 3], [0, 3, 3]], # yellow
							[[4, 4, 4], [4, 4, 4], [3, 4, 3]], # blue
							[[5, 5, 5], [5, 5, 5], [1, 1, 4]]]) # green

up_x_test = np.array([[[0, 0, 0], [0, 0, 0], [3, 3, 5]], # orange
					  [[1, 1, 1], [1, 1, 1], [5, 3, 3]], # red
					  [[2, 2, 2], [2, 2, 2], [2, 2, 2]], # white
					  [[1, 4, 0], [1, 3, 0], [0, 5, 1]], # yellow
					  [[4, 4, 4], [4, 4, 4], [4, 3, 4]], # blue
					  [[5, 5, 5], [5, 5, 5], [3, 3, 3]]]) # green

down_rectangle_test = np.array([[[0, 0, 0], [0, 0, 3], [4, 0, 5]], # orange
								[[1, 1, 1], [1, 1, 4], [3, 5, 1]], # red
								[[2, 2, 2], [2, 2, 2], [2, 2, 2]], # white
								[[3, 4, 0], [4, 3, 0], [5, 3, 4]], # yellow
								[[4, 4, 4], [3, 4, 3], [3, 1, 1]], # blue
								[[5, 5, 5], [1, 5, 5], [3, 5, 0]]]) # green

down_plus_test = np.array([[[5, 0, 1], [5, 0, 1], [2, 4, 1]], # orange
						   [[3, 1, 5], [4, 1, 0], [0, 4, 5]], # red
						   [[2, 2, 0], [2, 2, 2], [2, 2, 3]], # white
						   [[4, 0, 3], [5, 3, 5], [0, 1, 4]], # yellow
						   [[1, 4, 0], [3, 4, 0], [3, 1, 1]], # blue
						   [[5, 5, 4], [3, 5, 3], [4, 3, 2]]]) # green

bottom_x_test = np.array([[[2, 4, 2], [3, 0, 4], [1, 5, 1]], # orange
						  [[2, 4, 5], [3, 1, 5], [0, 0, 3]], # red
						  [[2, 3, 0], [3, 2, 0], [1, 0, 0]], # white
						  [[3, 2, 3], [2, 3, 2], [0, 2, 5]], # yellow
						  [[1, 1, 4], [1, 4, 5], [4, 4, 5]], # blue
						  [[4, 5, 5], [1, 5, 0], [4, 1, 3]]]) # green

narkis_test = np.array([[[0, 4, 1], [3, 0, 1], [0, 2, 0]], # orange
						[[1, 3, 2], [5, 1, 2], [1, 1, 5]], # red
						[[5, 5, 4], [4, 2, 2], [4, 0, 5]], # white
						[[5, 4, 2], [1, 3, 0], [3, 3, 4]], # yellow
						[[0, 1, 3], [0, 4, 4], [1, 5, 3]], # blue
						[[2, 5, 2], [2, 5, 0], [4, 3, 3]]]) # green

fault_test = np.array([[[4, 4, 4], [0, 0, 0], [0, 0, 0]], # orange
					   [[5, 1, 1], [5, 1, 1], [5, 1, 1]], # red
					   [[0, 5, 5], [2, 2, 2], [2, 2, 2]], # white
					   [[3, 3, 3], [3, 3, 3], [1, 4, 4]], # yellow
					   [[2, 1, 1], [2, 4, 4], [2, 4, 4]], # blue
					   [[0, 0, 3], [5, 5, 3], [5, 5, 3]]]) # green

STAGE_STATES = {
	"narkis": narkis_test,
	"bottom_x": bottom_x_test,
	"down_plus": down_plus_test,
	"down_rectangle": down_rectangle_test,
	"up_x": up_x_test,
	"thick_plus": thick_plus_test,
	"twisted_corners": twisted_corners_test,
	"final_run": final_run_test,
}
