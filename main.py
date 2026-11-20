# Import 
import sys
import numpy as np

# Getting input path
inputPath = sys.argv[1]
print(inputPath)

# Choose one of 3 options, Make sure it is capital letters
option = "ATLANTIC"
#ATLANTIC will use Airbus A321neo, Pratt and Whitney PW1100G Engines 
maxTakeoffWeight = 97.0 #tons
fuelCapacity = 26.3 #tons
cruiseM = 0.78 #Mach Number
flightRange = 7400 #km
cruiseCeiling = 40000 #ft 
passengers = 206
cruiseLD = 20 #L/D ratio
wingspan = 35.80 #m

fuelFlow_LTO = np.array([0.279, 0.099, 1.023, 0.839])
