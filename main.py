# Import 
import sys
import numpy as np
import cartopy.crs as ccrs
import cartopy.feature as cfeature
import matplotlib.pyplot as plt

from calculateImpact import calcLTO
from calculateImpact import cruiseMission
from calculateImpact import cruiseFuel
from calculateImpact import avgFuelFlow

from dividingEmissions import calcWaypoints


# Getting input path
inputPath = sys.argv[1]
#print(inputPath)

#------------------------
# Plane Data
#------------------------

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

cruiseAlt = 34000 #ft Assumed from old flight data

#Locations, LHR to BOS, Latitude then Longitude (N, W)
LHR = np.array([51 + 28/60 + 39/3600, -(0 + 27/60 + 41/3600)])
BOS = np.array([42 + 21/60 + 47/4600, -(71 + 0/60 + 23/3600)])

#Approach, Taxi, Takeoff, Landing
fuelFlow_LTO = np.array([0.279, 0.099, 1.023, 0.839])
EI_NOx_LTO = np.array([10.79, 5.74, 28.88, 22.01]) #g/kg
EI_nvPM_LTO = np.array([0.4, 2.7, 37.7, 31.4]) #mg/kg
EI_nnvPM_LTO = np.array([0.407, 3.25, 3.12, 4.01]) #number of particles * 10^14/kg

#------------------------
# Calculations
#------------------------

#testVal = calcLTO(EI_NOx_LTO, fuelFlow_LTO)
#distance, time = cruiseMission(LHR,BOS,cruiseM)

#print("Distance : " + str(distance) + " km")
#print("Time : " + str(time) + " s")

#totalFuelBurned = cruiseFuel(cruiseLD, distance, maxTakeoffWeight)
#print("Total Fuel Burned : " + str(totalFuelBurned) + " tons")

#avgFuelFlow = avgFuelFlow(time,totalFuelBurned)
#print("Rate of Fuel Burned : " + str(avgFuelFlow) + " kg/s")

points = calcWaypoints(LHR,BOS,100)

fig = plt.figure(figsize=(12, 6))
ax = plt.axes(projection=ccrs.PlateCarree())
ax.set_global() 

ax.add_feature(cfeature.COASTLINE, linewidth=0.5)

for i in range(100):
    ax.plot(points[i,1], points[i,0], marker="x", color="red", markersize=3, transform=ccrs.PlateCarree())

plt.savefig("world_map_coords.png", dpi=200)


#------------------------
# .dat file
#------------------------


