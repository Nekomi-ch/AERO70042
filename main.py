# Import 
import sys
import numpy as np
import cartopy.crs as ccrs
import cartopy.feature as cfeature
import matplotlib.pyplot as plt
import pandas as pd

from calculateImpact import calcLTO
from calculateImpact import cruiseMission
from calculateImpact import cruiseFuel
from calculateImpact import avgFuelFlow

from dividingEmissions import calcWaypoints


# Getting input path
inputPath = sys.argv[1]
#print(inputPath)

#Output path 
outputBasic = "Results_Basic/"
outputAdvanced = "Results_Advanced/"
outputNumerical = "numerical.dat"

#------------------------
# Plane Data
#------------------------

# Choose one of 3 options, Make sure it is capital letters
option = "ATLANTIC"
#ATLANTIC will use Airbus A321neo, Pratt and Whitney PW1100G Engines 
maxTakeoffWeight = 97.0 #tons
fuelCapacity = 26.3 #tons
emptyWeight = 46.5 #tons
cruiseM = 0.78 #Mach Number
flightRange = 7400 #km
cruiseCeiling = 40000 #ft 
cruiseLD = 20 #L/D ratio
wingspan = 35.80 #m
passengers = 206
passengerLoadFact = 0.8 #passenger load factor
passengerWeight = 84 #kg
cruiseAlt = 34000 #ft Assumed from old flight data

totalPassengerWeight = passengerWeight * passengerLoadFact * passengers / 1000 #tons
emptyOperatingWeight = emptyWeight + totalPassengerWeight

#Locations, LHR to BOS, Latitude then Longitude (N, W)
LHR = np.array([51 + 28/60 + 39/3600, -(0 + 27/60 + 41/3600)])
BOS = np.array([42 + 21/60 + 47/4600, -(71 + 0/60 + 23/3600)])

#Approach, Taxi, Takeoff, Landing (AKA LTO cycle)
deltaT_LTO = np.array([4, 26, 0.7, 2.2]) #minutes
deltaT_LTO = [60*deltaT_LTO] #Time in seconds

fuelFlow_LTO = np.array([0.279, 0.099, 1.023, 0.839]) #kg/s
EI_NOx_LTO = np.array([10.79, 5.74, 28.88, 22.01]) #g/kg
EI_nvPM_LTO = np.array([0.4, 2.7, 37.7, 31.4]) #mg/kg
EI_nnvPM_LTO = np.array([0.407, 3.25, 3.12, 4.01]) #number of particles * 10^14/kg

#------------------------
# Calculations
#------------------------

fuelBurn_LTO = fuelFlow_LTO * deltaT_LTO #kg
NOx_LTO = calcLTO(EI_NOx_LTO, fuelFlow_LTO, deltaT_LTO) #g 
nvPM_LTO = calcLTO(EI_nvPM_LTO, fuelFlow_LTO, deltaT_LTO) #mg
nnvPM_LTO = calcLTO(EI_nnvPM_LTO, fuelFlow_LTO, deltaT_LTO) #num * 10^14

landingFuelWeight = (fuelBurn_LTO[0] + fuelBurn_LTO[1])/1000
takeoffFuelWeight = (fuelBurn_LTO[2] + fuelBurn_LTO[3])/1000

distance, time = cruiseMission(LHR,BOS,cruiseM) #distance in km, time in seconds

cruieFuelBurned = cruiseFuel(cruiseLD, distance, emptyOperatingWeight, takeoffFuelWeight, landingFuelWeight) #Fuel Burned in Tons (Gg)
avgFuelFlow = avgFuelFlow(time,cruiseFuelBurned) #Rate of Fuel burn in kg/s

#points = calcWaypoints(LHR,BOS,100)

#fig = plt.figure(figsize=(12, 6))
#ax = plt.axes(projection=ccrs.PlateCarree())
#ax.set_global() 

#ax.add_feature(cfeature.COASTLINE, linewidth=0.5)

#for i in range(100):
#    ax.plot(points[i,1], points[i,0], marker="x", color="red", markersize=3, transform=ccrs.PlateCarree())

#plt.savefig("world_map_coords.png", dpi=200)


#------------------------
# .dat file
#------------------------
with open(outputNumerical, "w") as outputFile:
    #LTO 
    outputFile.write("LTO Emissions Type, Approach, Taxi, Takeoff, Landing\n")
    outputFile.write("Fuel Burned (kg), " + np.array2string(fuelBurn_LTO, separator=",") + "\n")
    outputFile.write("NOx (g), " + np.array2string(NOx_LTO, separator=",") + "\n")
    outputFile.write("nvPM (mg), " + np.array2string(nvPM_LTO, separator=",") + "\n")
    outputFile.write("nvPM (no * 10^14), " + np.array2string(nnvPM_LTO, separator=",") + "\n")
    outputFile.write("\n")

    #Total Fuel Burned
    outputFile.write("Total Fuel Burned (Tons), " + str(totalFuelBurned) + "\n")
