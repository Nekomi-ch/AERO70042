# Import 
import sys
import numpy as np
import cartopy.crs as ccrs
import cartopy.feature as cfeature
import matplotlib.pyplot as plt
import pandas as pd
import os
import xarray as xr
from pycontrails import Flight
from pycontrails.datalib.ecmwf import ERA5
from pycontrails.models.ps_model import PSFlight

from calculateImpact import calcLTO
from calculateImpact import cruiseMission
from calculateImpact import cruiseFuel
from calculateImpact import cruiseFuelA
from calculateImpact import NOxExtrap
from calculateImpact import nvPMExtrap
from calculateImpact import seaLevelFuelFlow
from calculateImpact import NOxEI
from calculateImpact import MEEM

from dividingEmissions import calcWaypoints
from dividingEmissions import plotFuelburn

from cubeSpherePlot import plot_sfc_cs

from contrails import netCooling
from contrails import totEF

# Getting input path
inputPath = sys.argv[1]
#print(inputPath)

#Output path 
outputBasic = "Results_Basic"
outputAdvanced = "Results_Advanced"
outputNumerical = "numerical.dat"

os.makedirs(outputBasic, exist_ok = True)
os.makedirs(outputAdvanced, exist_ok = True)

#Professor if you reading this, there is no need to change every single variable with this setup. 
#This is all you need to change to check output of the code
advancedMethod = True #boolean
sulphurFree = False #boolean

if advancedMethod:
    outputDir = outputAdvanced
else:
    outputDir = outputBasic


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
cruiseAltStart = 33000 #ft Assumed from old flight data
cruiseAltEnd = 35000 #ft Assumed from old flight data
fuelSulphurContent = 600 #ppm

totalPassengerWeight = passengerWeight * passengerLoadFact * passengers / 1000 #tons
emptyOperatingWeight = emptyWeight + totalPassengerWeight

#Locations, LHR to BOS, Latitude then Longitude (N, W)
LHR = np.array([51 + 28/60 + 39/3600, -(0 + 27/60 + 41/3600)])
BOS = np.array([42 + 21/60 + 47/4600, -(71 + 0/60 + 23/3600)])

#Approach, Taxi, Takeoff, Climbout (AKA LTO cycle)
deltaT_LTO = np.array([4, 26, 0.7, 2.2]) #minutes
deltaT_LTO = [60*deltaT_LTO] #Time in seconds

fuelFlow_LTO = np.array([0.279, 0.099, 1.023, 0.839]) #kg/s
EI_NOx_LTO = np.array([10.79, 5.74, 28.88, 22.01]) #g/kg
EI_nvPM_LTO = np.array([0.4, 2.7, 37.7, 31.4]) #mg/kg
EI_nnvPM_LTO = np.array([0.407, 3.25, 3.12, 4.01]) #number of particles * 10^14/kg
maxEI_nnvPM = 4.25

N = 100
lineCoords = calcWaypoints(BOS,LHR,N)

#------------------------
# Calculations (Part 1) (Comment out when needed)
#------------------------

fuelBurn_LTO = np.multiply(fuelFlow_LTO , deltaT_LTO) #kg
NOx_LTO = calcLTO(EI_NOx_LTO, fuelFlow_LTO, deltaT_LTO) #g 
nvPM_LTO = calcLTO(EI_nvPM_LTO, fuelFlow_LTO, deltaT_LTO) #mg
nnvPM_LTO = calcLTO(EI_nnvPM_LTO, fuelFlow_LTO, deltaT_LTO) #num * 10^14

landingFuelWeight = (fuelBurn_LTO[0,0] + fuelBurn_LTO[0,1])/1000 
takeoffFuelWeight = (fuelBurn_LTO[0,2] + fuelBurn_LTO[0,3])/1000

distance, time = cruiseMission(LHR,BOS,cruiseM) #distance in km, time in seconds

# Emissions during cruise of 1 flight
cruiseFuelBurned = cruiseFuelA(cruiseLD, distance, emptyOperatingWeight, takeoffFuelWeight, landingFuelWeight) #Fuel Burned in Tons 
cruiseCO2 = cruiseFuelBurned * 3.16 #ton
cruiseH2O = cruiseFuelBurned * 1.24 #ton
cruiseSO2 = 0.98 * fuelSulphurContent/1000 * cruiseFuelBurned * 2 #ton
cruiseH2SO4 = 0.02 * fuelSulphurContent/1000 * cruiseFuelBurned * 3 #ton

avgFuelFlow = cruiseFuelBurned * 1000 / time
fuelFlowSea = seaLevelFuelFlow(cruiseAlt, avgFuelFlow, cruiseM)
EI_NOx_sea = NOxExtrap(fuelFlow_LTO, EI_NOx_LTO, fuelFlowSea)
EI_NOx_cruise = NOxEI(EI_NOx_sea, cruiseAlt)
cruiseNOx = cruiseFuelBurned * EI_NOx_cruise #kg

EI_nvPM_sea = nvPMExtrap(fuelFlow_LTO, EI_nvPM_LTO, fuelFlowSea)
EI_nnvPM_sea = nvPMExtrap(fuelFlow_LTO, EI_nnvPM_LTO, fuelFlowSea)
EI_nvPM_cruise = NOxEI(EI_nvPM_sea, cruiseAlt)

EI_nnvPM_cruise = NOxEI(EI_nnvPM_sea, cruiseAlt)
cruisenvPM = cruiseFuelBurned * EI_nvPM_cruise #kg
cruisennvPM = cruiseFuelBurned * EI_nnvPM_cruise #kg

#------------------------
# Calculations (Part 1 Advanced)
#------------------------

if advancedMethod:
    # Poll-Schumann
    attrs = {"flight_id": "1", "aircraft_type": "A21N"}
    latArray = lineCoords[:,0]
    lonArray = lineCoords[:,1]
    altArray = np.linspace(cruiseAltStart, cruiseAltEnd, N) #ft
    timeArray = pd.date_range("2019-04-01 09:00:00", "2019-04-01 15:18:00", periods=N)
    
    fl = Flight(longitude=lonArray, latitude=latArray, altitude_ft=altArray, time=timeArray, flight_id="1", attrs=attrs)

    ps_model = PSFlight(
        fill_low_altitude_with_isa_temperature=True,  # Estimate temperature using ISA
        fill_low_altitude_with_zero_wind=True,  # Estimate airspeed by using groundspeed
    ) #method

    psOutput = ps_model.eval(fl)

    dfAircraftMass = psOutput.dataframe.aircraft_mass
    aircraftMassArray = dfAircraftMass.to_numpy()

    dfFuelBurn = psOutput.dataframe.fuel_burn
    fuelBurnArray = dfFuelBurn.to_numpy()
    fuelBurnArray = fuelBurnArray[:-1]

    dfFuelFlow = psOutput.dataframe.fuel_flow
    fuelFlowArray = dfFuelFlow.to_numpy()
    fuelFlowArray = fuelFlowArray[:-1]

    dfAlt = psOutput.dataframe.altitude_ft
    altArray = dfAlt.to_numpy()

    cruiseFuelBurned = np.sum(fuelBurnArray) / 1000
    cruiseCO2 = cruiseFuelBurned * 3.16 #ton
    cruiseH2O = cruiseFuelBurned * 1.24 #ton
    cruiseSO2 = 0.98 * fuelSulphurContent/1000 * cruiseFuelBurned * 2 #ton
    cruiseH2SO4 = 0.02 * fuelSulphurContent/1000 * cruiseFuelBurned * 3 #ton

    #for FuelBurn.png
    avgFuelFlow = np.sum(fuelBurnArray) / (3600 * 6 + 15 * 60)
    fuelDataArray = fuelBurnArray / ( distance/(N-1) * 0.0341)
    yearlyFuelDataArray = fuelDataArray * 365.25 * 2

    #looping through the metrics
    fuelFlowSeaArray = np.zeros(N)
    cruiseNOxArray = np.zeros(N)
    cruisenvPMArray = np.zeros(N)
    cruisennvPMArray = np.zeros(N)

    for i in range(N-1):
        fuelFlowSeaArray[i] = seaLevelFuelFlow(altArray[i], fuelFlowArray[i], cruiseM)
        EI_NOx_sea = NOxExtrap(fuelFlow_LTO, EI_NOx_LTO, fuelFlowSeaArray[i])
        EI_NOx_cruise = NOxEI(EI_NOx_sea, altArray[i])
        EI_nvPM_cruise, EI_nnvPM_cruise = MEEM(altArray[i], cruiseM, EI_nvPM_LTO, EI_nnvPM_LTO, maxEI_nnvPM)
        cruiseNOxArray[i] = fuelBurnArray[i] * EI_NOx_cruise / 1000 #kg
        cruisenvPMArray[i] = fuelBurnArray[i] * EI_nvPM_cruise / 1000#g 
        cruisennvPMArray[i] = fuelBurnArray[i] * EI_nnvPM_cruise / 1000#10^17

    cruiseNOx = np.sum(cruiseNOxArray)
    cruisenvPM = np.sum(cruisenvPMArray)
    cruisennvPM = np.sum(cruisennvPMArray)
     
    # MEEM
    #EI_nvPM_cruise, EI_nnvPM_cruise = MEEM(cruiseAlt, cruiseM, EI_nvPM_LTO, EI_nnvPM_LTO, maxEI_nnvPM)
    #cruisenvPM = cruiseFuelBurned * EI_nvPM_cruise #g 
    #cruisennvPM = cruiseFuelBurned * EI_nnvPM_cruise #10^17

#------------------------
# Calculations (Part 1 sulphurFree)
#------------------------

if sulphurFree:
    cruiseSO2 = 0
    cruiseH2SO4 = 0

    cruiseNOx = cruiseNOx * 0.95
    cruisenvPM = cruisenvPM * 0.5
    cruisennvPM = cruisennvPM * 0.5

#------------------------
# Calculations (Part 2)
#------------------------

#fuelburn
yearlyFuel = cruiseFuelBurned * 365 * 2 * 1000
fuelData = np.full((N-1),yearlyFuel/((N-1) * (distance/(N-1)) * 0.0341)) # in kg/km^2, area = wingspan * distance flown
#fuelData = np.append(0,fuelData)

if advancedMethod:
    plotFuelburn(lineCoords, yearlyFuelDataArray, outputDir + "/Fuelburn.png")
else:
    plotFuelburn(lineCoords, fuelData, outputDir + "/Fuelburn.png")

#Yearly emissions of NOx (Assuming 2 flight daily for whole year)
yearlyNOx = 4 * 365.25 * cruiseNOx
scalingFactor = yearlyNOx / (28.1 * 1000000)

#grid for coords
gridData = xr.open_dataset(inputPath + "GC_Output/c48_grid.nc4")

with np.load(inputPath + "GC_Output/base_data_v2.npz") as data:
    baseArrayO3 = data["mean_sfc_O3"]
    baseArrayPM = data["mean_sfc_PM"]
    baseArrayGlobalO3 = data["mean_global_O3"]


with np.load(inputPath + "GC_Output/atlantic_data_v2.npz") as data:
    atlanticArrayO3 = data["mean_sfc_O3"]
    atlanticArrayPM = data["mean_sfc_PM"]
    atlanticArrayGlobalO3 = data["mean_global_O3"]

diffArrayO3 = (atlanticArrayO3 - baseArrayO3) * scalingFactor
diffArrayPM = (atlanticArrayPM - baseArrayPM) * scalingFactor
diffArrayGlobalO3 = (atlanticArrayGlobalO3 - baseArrayGlobalO3) * scalingFactor

if sulphurFree:
    diffArrayPM = diffArrayPM * 0.5

plot_sfc_cs(gridData, diffArrayO3, outputDir + "/Ozone.png")
plot_sfc_cs(gridData, diffArrayPM, outputDir + "/PM.png")

#Change in ozone
totalOzoneChange = np.sum(diffArrayGlobalO3)
totalOzoneChange = totalOzoneChange / np.power(10,3) #change to tons

#------------------------
# Calculations (Part 3)
#------------------------

coolingPercent, heatingPercent = netCooling(inputPath)
totalEF = totEF(inputPath)

#------------------------
# Calculations (Part 4)
#------------------------

#using GWP100
tCO2eq_CO2 = cruiseCO2 * 365.25 * 2

tCO2eq_NOx = cruiseNOx * 365.25 * 2 * 114 / 1000

eta_contrail = 0.42
#AGWP100_CO2 = 1.43 / np.power(10,13)
#AGWP100_con = totalEF * eta_contrail * 2 / (510 * np.power(10,12) * 365.25 * 24 * 3600)
#tCO2eq_con = AGWP100_con/AGWP100_CO2

tCO2EF = 4.70 * np.power(10,12) / 3.16
tCO2eq_con = totalEF * 2 / tCO2EF

#mortalities
popData = xr.open_dataset(inputPath + "GC_Output/Population_2015_c48.nc")
popGrid = popData["pop"].values[0,:,:,:]
allMortGrid = popGrid * 0.007 * 0.65#over 30, all-cause-mortality
allRespGrid = popGrid * 0.007 * 0.65#over 30, all-cause-mortality

mortGridPM = allMortGrid * (np.power(1.007,diffArrayPM) - 1)
mortGridO3 = allRespGrid * (np.power(1.02,diffArrayO3*100000000) - 1)

totMortPM = np.sum(mortGridPM)
totMortO3 = np.sum(mortGridO3)

#Costs, Use Q3 numbers for 06 and 26
VSL_US06 = 7.4 * np.power(10,6)
VSL_US26 = VSL_US06 * np.power((71909 / 54886), 0.7) * (134.020/84.468)

print(VSL_US26)

SCC = 215 #per ton

cost_CO2 = tCO2eq_CO2 * SCC 
cost_NOx = tCO2eq_NOx * SCC
cost_con = tCO2eq_con * SCC

cost_O3 = totMortO3 * VSL_US26
cost_PM = totMortPM * VSL_US26

costTotal = cost_CO2 + cost_NOx + cost_con + cost_O3 + cost_PM 

#------------------------
# .dat file
#------------------------
with open(outputDir + "/" + outputNumerical, "w") as outputFile:
    outputFile.write("-----------------------------------------------------------\n")
    outputFile.write("--------------------Per Flight Numbers---------------------\n")
    outputFile.write("-----------------------------------------------------------\n")
    outputFile.write("\n")

    #LTO 
    outputFile.write("LTO Emissions Type, Approach, Taxi, Takeoff, Landing, Total\n")
    outputFile.write("Fuel Burned (kg), " + np.array2string(fuelBurn_LTO, separator=",")[2:-2] + "," + str(np.sum(fuelBurn_LTO)) + "\n")
    outputFile.write("NOx (g), " + np.array2string(NOx_LTO, separator=",")[2:-2] + "," + str(np.sum(NOx_LTO)) + "\n")
    outputFile.write("nvPM (mg), " + np.array2string(nvPM_LTO, separator=",")[2:-2] + "," + str(np.sum(nvPM_LTO)) + "\n")
    outputFile.write("nvPM (no * 10^14), " + np.array2string(nnvPM_LTO, separator=",")[2:-2] + "," + str(np.sum(nnvPM_LTO)) + "\n")
    outputFile.write("\n")

    #Cruise Fuel Burned
    outputFile.write("Cruise Fuel Burned (Tons), " + str(cruiseFuelBurned) + "\n")
    outputFile.write("Average Fuel Flow (kg/s), " + str(avgFuelFlow) + "\n")
    outputFile.write("Cruise CO2 (ton), " + str(cruiseCO2) + "\n")
    outputFile.write("Cruise H2O (ton), " + str(cruiseH2O) + "\n")
    outputFile.write("Cruise SO4 (kg), " + str(cruiseSO2) + "\n")
    outputFile.write("Cruise H2SO4 (kg), " + str(cruiseH2SO4) + "\n")
    outputFile.write("Cruise NOx (kg), " + str(cruiseNOx) + "\n")
    outputFile.write("Cruise nvPM (g), " + str(cruisenvPM) + "\n")
    outputFile.write("Cruise nvPM (10^17), " + str(cruisennvPM) + "\n")
    outputFile.write("\n")

    outputFile.write("-----------------------------------------------------------\n")
    outputFile.write("---------------------Per Year Numbers----------------------\n")
    outputFile.write("-----------------------------------------------------------\n")
    outputFile.write("\n")

    #LTO ton 
    outputFile.write("LTO Emissions Type, Approach, Taxi, Takeoff, Landing, Total\n")
    outputFile.write("Fuel Burned (kg), " + np.array2string(fuelBurn_LTO * 365.25 * 4, separator=",")[2:-2] + "," + str(np.sum(fuelBurn_LTO)) + "\n")
    outputFile.write("NOx (g), " + np.array2string(NOx_LTO * 365.25 * 4, separator=",")[2:-2] + "," + str(np.sum(NOx_LTO)) + "\n")
    outputFile.write("nvPM (mg), " + np.array2string(nvPM_LTO * 365.25 * 4, separator=",")[2:-2] + "," + str(np.sum(nvPM_LTO)) + "\n")
    outputFile.write("nvPM (no * 10^14), " + np.array2string(nnvPM_LTO * 365.25 * 4, separator=",")[2:-2] + "," + str(np.sum(nnvPM_LTO)) + "\n")
    outputFile.write("\n")

    #Cruise Fuel Burned
    outputFile.write("Cruise Fuel Burned (tons), " + str(cruiseFuelBurned * 365.25 * 2 ) + "\n")
    outputFile.write("Cruise CO2 (ton), " + str(cruiseCO2 * 365.25 * 2) + "\n")
    outputFile.write("Cruise H2O (ton), " + str(cruiseH2O * 365.25 * 2) + "\n")
    outputFile.write("Cruise SO4 (kg), " + str(cruiseSO2 * 365.25 * 2) + "\n")
    outputFile.write("Cruise H2SO4 (kg), " + str(cruiseH2SO4 * 365.25 * 2) + "\n")
    outputFile.write("Cruise NOx (kg), " + str(cruiseNOx * 365.25 * 2) + "\n")
    outputFile.write("Cruise nvPM (g), " + str(cruisenvPM * 365.25 * 2) + "\n")
    outputFile.write("Cruise nvPM (10^17), " + str(cruisennvPM * 365.25 * 2) + "\n")
    outputFile.write("Total Ozone Change (ton), " + str(totalOzoneChange) + "\n")
    outputFile.write("\n")


    outputFile.write("-----------------------------------------------------------\n")
    outputFile.write("-------------------------Contrails-------------------------\n")
    outputFile.write("-----------------------------------------------------------\n")
    outputFile.write("\n")

    outputFile.write("Net Cooling Contrail (%), " + str(coolingPercent) + "\n")
    outputFile.write("Net Heating Contrail (%), " + str(heatingPercent) + "\n")
    outputFile.write("\n")

    outputFile.write("-----------------------------------------------------------\n")
    outputFile.write("----------------------Climate Impact-----------------------\n")
    outputFile.write("-----------------------------------------------------------\n")
    outputFile.write("\n")

    outputFile.write("CO2 (GWP100 tCO2eq), " + str(tCO2eq_CO2) + "\n")
    outputFile.write("NOx (GWP100 tCO2eq), " + str(tCO2eq_NOx) + "\n")
    outputFile.write("Contrails (GWP100 tCO2eq), " + str(tCO2eq_con) + "\n")
    outputFile.write("\n")

    outputFile.write("-----------------------------------------------------------\n")
    outputFile.write("------------------------Mortalities------------------------\n")
    outputFile.write("-----------------------------------------------------------\n")
    outputFile.write("\n")
    
    outputFile.write("Due to PM2.5, " + str(totMortPM) + "\n")
    outputFile.write("Due to O3, " + str(totMortO3) + "\n")
    outputFile.write("\n")

    outputFile.write("-----------------------------------------------------------\n")
    outputFile.write("----------------------------Cost---------------------------\n")
    outputFile.write("-----------------------------------------------------------\n")
    outputFile.write("\n")

    outputFile.write("CO2 (USD), " + str(cost_CO2) + "\n")
    outputFile.write("NOx (USD), " + str(cost_NOx) + "\n")
    outputFile.write("Contrails (USD), " + str(cost_con) + "\n")
    outputFile.write("PM2.5 (USD), " + str(cost_PM) + "\n")
    outputFile.write("O3 (USD), " + str(cost_O3) + "\n")
    outputFile.write("Total Cost, " + str(costTotal) + "\n")
