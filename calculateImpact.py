#import 
import numpy as np

#Function that calculates Landing and Takeoff
def calcLTO(eiVec,fuelFlowVec, deltaT_LTO):
    #The order for vector inputs are:
    #Approach, Taxi, Takeoff, Landing

    #Vector of fuel burned in each stage
    fuelBurnedVec = deltaT_LTO * fuelFlowVec
    
    EmissionsLTO = fuelBurnedVec * eiVec

    return EmissionsLTO


#Function for distances (using great circle distance, it is with radians)
def cruiseMission(origin,destination,mach):
    originR = origin * (2*np.pi / 360) 
    destinationR = destination * (2*np.pi / 360)

    earthR = 6371 #km

    #Great circle distance calc (in km)
    distance = earthR * np.acos( np.sin(originR[0]) * np.sin(destinationR[0]) + np.cos(originR[0]) * np.cos(destinationR[0]) * np.cos(np.absolute(originR[1]-destinationR[1])))

    #Getting speed of sound 
    T = 219.15 #Kelvin
    gamma = 1.4 
    R = 287
    soundSpeed = np.sqrt( gamma * R * T)

    velocity = soundSpeed * mach

    time = distance * 1000 / velocity

    return distance, time


#Function for kg of fuel burned, breguet range equations, Assuming max takeoff weight
#Assume using Jet-A1
def cruiseFuel(LDratio, distance, massInit):
    LHV = 44.1 # lower heating value, MJ/kg, assumed
    eta0 = 0.3 # Engine efficiency assumed
    g = 9.81

    exponent = -(g * distance*1000) / (LDratio * LHV*1000000 * eta0)
    massFin = massInit * np.exp(exponent)

    totalFuelBurned = massInit - massFin
    return totalFuelBurned

#advanced
def cruiseFuelA(LDratio,distance,emptyWeight,takeoffWeight,landingWeight):
    LHV = 44.1 # lower heating value, MJ/kg, assumed
    eta0 = 0.3 # Engine efficiency assumed
    g = 9.81

    tempA = np.exp((g * distance*1000) / (LDratio * LHV*1000000 * eta0)) - 1

    cruiseFuelBurned = (tempA / (1-0.1*tempA)) * (emptyWeight + 0.1*takeoffWeight + 1.1*landingWeight)

    return cruiseFuelBurned

def avgFuelFlow(time, burnedFuel):
    #time is in seconds while burnedFuel is in tons
    avgFuelFlow = burnedFuel * 1000 / time
    return avgFuelFlow

def NOxExtrap(fuelFlowData, EINOxData, inputFuelFlow):
    slope, log_intercept = np.polyfit(np.log(fuelFlowData), np.log(EINOxData),1)

    EINOx = np.exp(log_intercept + slope * np.log(inputFuelFlow))

    return EINOx


#Function using BFFM2 
def NOxEI(eiSea, temperature, pressure, fuelFlowAlt):
    #theta = Temp / Temp.amb 
    #delta = pressure / Pressure_amb in Pascals
    theta = temperature / 288.15 
    delta = pressure / 101325 

    #original fuel flow at cruise down to sea level
    fuelFlowSea = fuelFlowAlt * ((np.power(theta,3.8) / delta) * np.exp(0.2 * np.power(Mach,2)))

    #Emissions Indexes
    q = 0.00053 #From paper example calculation, but could be seen as 0, this is related to kg of H20 per kg of air
    H = -19 * (q - 0.000634)
    A = np.power(delta,1.02) / np.power(theta,3.3)
    eiCruise = eiSea * np.power(A,0.5) * np.exp(H)

    return eiCruise

#Function for nvPM using MEEM
def nvPMEI(eiMassSea, eiNumSea, temperature, pressure):
    #OPR = 38.1 #operating pressure ratio
    EF = 1.1 #Factor I found from literature
    eiMassCruise = eiMassSea * np.power((pressure/101325),1.35) * np.power(EF,2.5)

    eiNumCruise = eiMassCruise * eiNumSea / eiMassSea
    return eiMassCruise, eiNumCruise

#Advanced method
def MEEM(altitude, mach):
    gamma = 1.4 #ratio of specific heats
    OPR = 38.1 #operating pressure ratio (pi_00)
    eta_comp = 0.88 #compressor efficiency
    PI_alt = 0.95 #altitude pressure coeff.

    #altitude in feet
    if altitude < 36089:
        temperatureAmb = 288.15 * (1- altitude/145442)
        pressureAmb = 101325 * np.power((1- h/145442),5.255876)
    else:
        temperatureAmb = 288.15 * 0.751865
        pressureAmb = 101325 * 0.223361 * np.exp(-(altitude - 36089) / 20806)

    temperatureTot = temperatureAmb * (1 + (gamma - 1) * np.power(mach,2)/2)
    pressureTot = pressureAmb * np.power((1 + (gamma - 1) * np.power(mach,2) / 2),gamma / (gamma-1))



