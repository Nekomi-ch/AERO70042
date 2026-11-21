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

#Locations, LHR to BOS, Longitude then Latitude
LHR = np.array([51, 28, 39, 0, 27, 41])
BOS = np.array([42, 21, 47, 71, 00, 23])

fuelFlow_LTO = np.array([0.279, 0.099, 1.023, 0.839])
