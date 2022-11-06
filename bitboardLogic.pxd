cdef:
    struct BoardState:
        unsigned int godfather[4]
        unsigned int soldierSquares[8]
        unsigned int secondSoldierSquares[4]
        unsigned int thirdSoldierSquares[4]
        unsigned int nSoldiers[8]
        unsigned int soldiersAtBase[4]
        unsigned int hostages[4]
        unsigned int shootToShoot
        unsigned int diceToThrow
        unsigned int playerToPlay
        unsigned int playingOrder[4]

    static unsigned int baseLocation[]={0x8,0x400,0x20000,0x1000000}

    static unsigned int dangerSquares=

    static unsigned int safeSquares=

    static unsigned int shootSquares=
