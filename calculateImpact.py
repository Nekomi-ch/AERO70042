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


#Function using BFFM2
def ambientConditions(altitude):
    temperatureAmbGR = 288.15 #ground level
    pressureAmbGR = 101325

    #altitude in feet
    if altitude < 36089:
        temperatureAmb = temperatureAmbGR * (1- altitude/145442)
        pressureAmb = pressureAmbGR * np.power((1- altitude/145442),5.255876)
    else:
        temperatureAmb = temperatureAmbGR * 0.751865
        pressureAmb = pressureAmbGR * 0.223361 * np.exp(-(altitude - 36089) / 20806)

    return temperatureAmb,pressureAmb

def seaLevelFuelFlow(altitude, fuelflow, mach):
    temperatureAmbGR = 288.15 #ground level
    pressureAmbGR = 101325

    temperatureAmb, pressureAmb = ambientConditions(altitude)

    theta = temperatureAmb/temperatureAmbGR
    delta = pressureAmb/pressureAmbGR
    
    fuelflowSea = fuelflow * np.power(theta,3.8) * np.exp(0.2 * np.power(mach,2)) / delta

    return fuelflowSea

#extrap in sea level
def NOxExtrap(fuelFlowData, EINOxData, inputFuelFlow):
    slope, log_intercept = np.polyfit(np.log(fuelFlowData), np.log(EINOxData),1)

    #Note: This is sea level EINOx
    EINOx = np.exp(log_intercept + slope * np.log(inputFuelFlow))

    return EINOx

def NOxEI(eiSea, altitude):
    temperatureAmbGR = 288.15 #ground level
    pressureAmbGR = 101325

    temperatureAmb, pressureAmb = ambientConditions(altitude)

    theta = temperatureAmb/temperatureAmbGR
    delta = pressureAmb/pressureAmbGR

    #Emissions Indexes
    q = 0.00053 #From paper example calculation, but could be seen as 0, this is related to kg of H20 per kg of air
    H = -19 * (q - 0.000634)
    A = np.power(delta,1.02) / np.power(theta,3.3)
    eiCruise = eiSea * np.power(A,0.5) * np.exp(H)

    return eiCruise

def nvPMExtrap(fuelFlowData, nvPMData, inputFuelFlow):
    EI_nvPM = np.interp(inputFuelFlow, fuelFlowData, nvPMData)
    return EI_nvPM


#Advanced method 
def MEEM(altitude, mach, EI_nvPM_LTO, EI_nnvPM_LTO, maxEI_nnvPM):
    gamma = 1.4 #ratio of specific heats
    OPR = 38.1 #operating pressure ratio (pi_00)
    eta_comp = 0.88 #compressor efficiency
    PI_alt = 0.95 #altitude pressure coeff.
    EF = 1.1 #fixed enrichment factor

    temperatureAmb, pressureAmb = ambientConditions(altitude)

    temperatureTot = temperatureAmb * (1 + (gamma - 1) * np.power(mach,2)/2)
    pressureTot = pressureAmb * np.power((1 + (gamma - 1) * np.power(mach,2) / 2),gamma / (gamma-1))
    
    pressure3 = pressureTot * (1 + PI_alt * (OPR - 1))
    temperature3 = temperatureTot * (1 + (1/eta_comp)*( np.power((pressure3/pressureTot), (gamma-1)/gamma) - 1))

    temperature3GR = temperature3 #assumption made by paper
    pressure3GR = pressureAmb * np.power((1 + eta_comp * (temperature3GR/temperatureAmb - 1)) , (gamma/(gamma-1)))
    
    # F_GR / F_00
    refThrustRatio = (pressure3GR / pressureAmb - 1)/(OPR - 1)

    #Thrust GR on LTO cycle (Approach, Idle, Takeoff Climb-out)
    thrustGR = np.array([0.3, 0.07, 1, 0.85])
    thrustGR2 = np.array([0.3, 0.07, 1, 0.85, 0.925])

    #Assuming that thrust proportional to fuel flow and 100% fuelflow for takeoff
    #for interpolation, EI_nvPM is max at takeoff so 4 point method is used
    #However, for EI_nnvPM is at somewhere inbetween, we are taking 92.5% as an assumption used in literature

    #Don't use this cuz testing was based on thrust settings
    #thrustGR = fuelFlow_LTO / np.max(fuelFlow_LTO)
    #thrustGR2 = np.append(thrustGR, 0.925)
    EI_nnvPM_LTO = np.append(EI_nnvPM_LTO, maxEI_nnvPM)

    EI_nvPMGR = np.interp(refThrustRatio, thrustGR, EI_nvPM_LTO)
    EI_nnvPMGR = np.interp(refThrustRatio, thrustGR2, EI_nnvPM_LTO)

    EI_nvPM = EI_nvPMGR * np.power(pressure3/pressure3GR, 1.35) * np.power(EF,2.5)
    EI_nnvPM = EI_nvPM * EI_nnvPMGR / EI_nvPMGR

    return EI_nvPM, EI_nnvPM
