#import 
import numpy as np

#Function that calculates Landing and Takeoff
def calcLTO(eiVec,fuelFlowVec):
    #The order for vector inputs are:
    #Approach, Taxi, Takeoff, Landing

    #ICAO Standards in minutes and need to turn them into seconds cuz fuelFlowVec is based on kg/s
    deltaT_LTO = np.array([4, 26, 0.7, 2.2])
    deltaT_LTO = [60*deltaT_LTO]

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
def cruiseFuel(LDratio,distance,massInit):
    LHV = 44.1 # lower heating value, MJ/kg, assumed
    eta0 = 0.3 # Engine efficiency assumed
    g = 9.81

    exponent = -(g * distance*1000) / (LDratio * LHV*1000000 * eta0)
    massFin = massInit * np.exp(exponent)

    totalFuelBurned = massInit - massFin

    return totalFuelBurned

def avgFuelFlow(time, burnedFuel):
    #time is in seconds while burnedFuel is in tons
    avgFuelFlow = burnedFuel * 1000 / time
    return avgFuelFlow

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
