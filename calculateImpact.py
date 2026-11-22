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

def NOxEI(eiVec, Mach, Temperature, P, FF):
    return
