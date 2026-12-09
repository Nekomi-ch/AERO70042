import numpy as np

def ppSatLiquid(temperature):
    e_sLiquid = 611.2 * np.exp((17.62*temperature - 4812.9)/(temperature - 30.03))
    return e_sLiquid

def ppSatIce(temperature):
    e_sIce = 611.2 * np.exp((22.46*temperature - 6134.9)/(temperature - 0.53))
    return e_sIce

def netCooling(inputPath):
    months = ['01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12']
    cool = 0 #init
    heat = 0
    count = 0


    for i in months:
        filepath = inputPath + "QAEI_Contrails/ATLANTIC_" + i + ".npz"
     
        with np.load(filepath) as data:
            efArray = data["ef"]
            
            for j in efArray:
                count += 1

                if j < 0 :
                    cool += 1
                elif j > 0 :
                    heat += 1
                else:
                    cool = cool

    coolPercent = (cool / count) * 100
    heatPercent = (heat / count) * 100
    
    return coolPercent, heatPercent

def totEF(inputPath):
    months = ['01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12']
    totalEF = 0

    for i in months:
        filepath = inputPath + "QAEI_Contrails/ATLANTIC_" + i + ".npz"

        with np.load(filepath) as data:
            efArray = data["ef"]
            totalEF += np.sum(efArray)

    return totalEF
    
