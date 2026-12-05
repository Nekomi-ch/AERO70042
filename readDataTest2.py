import sys
import xarray as xr
import numpy as np

from cubeSpherePlot import plot_sfc_cs

# Getting input path
inputPath = sys.argv[1]

#grid for coords
grid_data = xr.open_dataset(inputPath + "GC_Output/c48_grid.nc4")
#print(grid)

#npz file
with np.load(inputPath + "GC_Output/atlantic_data_v2.npz") as data:
    print(data.files)
    atlanticArray = data["mean_sfc_O3"]
    print(np.size(atlanticArray))
    print(np.size(atlanticArray,0))
    print(np.size(atlanticArray,1))
    print(np.size(atlanticArray,2))

with np.load(inputPath + "GC_Output/base_data_v2.npz") as data1:
    print(data1.files)
    baseArray = data1["mean_sfc_O3"]
    print(np.size(baseArray))
    print(np.size(baseArray,0))
    print(np.size(baseArray,1))
    print(np.size(baseArray,2))

factor = 383605 / (28.1 * 1000000)
feedArray = (atlanticArray - baseArray) * factor


#plot_sfc_cs(grid_data, array[1,:,:,:])
plot_sfc_cs(grid_data, feedArray)

