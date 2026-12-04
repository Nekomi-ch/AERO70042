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
    array = data["mean_sfc_O3"]
    print(np.size(array))
    print(np.size(array,0))
    print(np.size(array,1))
    print(np.size(array,2))
    #print(np.size(array,3))

#plot_sfc_cs(grid_data, array[1,:,:,:])
plot_sfc_cs(grid_data, array)

