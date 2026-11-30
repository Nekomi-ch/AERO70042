import sys
import xarray as xr 
import numpy as np

# Getting input path
inputPath = sys.argv[1]

#NC FILES
ds = xr.open_dataset(inputPath + "Emissions/ATLANTIC2.nc")
print(ds)
#temp = ds["lev"]
#print(temp)
ds.close()


#NPZ FILES
#data = np.load(inputPath + "GC_Output/atlantic_data_v2.npz")
#lst = data.files
#for item in lst:
#    print(item)
#    print(data[item])
