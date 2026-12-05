# contrails
import sys
import numpy as np

# Getting input path
inputPath = sys.argv[1]

#npz file
with np.load(inputPath + "QAEI_Contrails/ATLANTIC_01.npz") as data:
    print(data.files)
    array = data["ef"]
    print(array)
    #print(np.size(array))
    #print(np.size(array,0))
    #print(np.size(array,1))
    #print(np.size(array,2))


