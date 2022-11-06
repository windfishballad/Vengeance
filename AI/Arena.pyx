from libc.stdlib cimport rand, RAND_MAX

cimport cython
cimport gameLogic
cimport AI
cimport libc.math as math

cdef unsigned int diceRoll() nogil:
    return 1+int(6.0*rand()/RAND_MAX)

cdef unsigned int carRoll(unsigned float[] distribution):
    

#0: winner (0,1,2,3)
#1: number of turns

