cdef struct evalParams:
    
    float godfatherSquare[28][3]
    #Value of the godfather being on a square from 0 to 27 away from its base; 0 alone, 1 with 1 man, 2 with 2 men
    
    float manValue[29][29][3]
    #Index by godfather location (first), value of a man being on each square (number of man in there)
    
    float hostageManValue[29][28]
    #Index by godfather location (first), value of a man being hostage on each square
    
    float moverBonus[3]
    #Bonus to move first, second or third
    
    