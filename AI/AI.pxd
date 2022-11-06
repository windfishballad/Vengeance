cdef struct evalParams:
    
    int godfatherSquare[28][4]
    #Value of the godfather being on a square from 0 to 27 away from its base; 0 alone, 1 with 1 man, 2 with 2 men, 3 hostage
    
    int manValue[29][4][29]
    #Index by godfather location (first), and godfather status
    
    int hostageManValue[29][28]
    #Index by godfather location (first), and its status, value of a man being hostage on each square
            
    int moverBonus[4]
    #Bonus to move first, second, third or fourth (4th is  not forced to 0 so it embeds the constant)
    
    int manNumberBonus[29][8]
    #Indexed by godfather location, bonus for the number of men
    
    int menInDangerMalus[29][8]
    #Indexed by godfather location, malus for incremental men on danger squares (not counted) 
    

    
    
