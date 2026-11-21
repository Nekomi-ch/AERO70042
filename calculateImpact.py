#import 
import numpy as np

#Function that calculates Landing and Takeoff
def calcLTO(eiVec,fuelFlowVec):
    #The order for vector inputs are:
    #Approach, Taxi, Takeoff, Landing

    #ICAO Standards in minutes
    deltaT_LTO = np.array([4, 26, 0.7, 2.2])

#Function for distances 
def cruiseMission(origin,destination,mach)
