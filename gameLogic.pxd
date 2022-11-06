cdef:
    struct BoardState:
        unsigned int squares[29][4]
        unsigned int godfatherLocation[4]
        unsigned int nOccupiedSquares[4]
        unsigned int occupiedSquares[4][8]
        unsigned int nHostageSquares[4]
        unsigned int hostageSquares[4][8]
        unsigned int nSoldiers[4]
        unsigned int shootToShoot
        unsigned int diceToThrow
        unsigned int playerToPlay
        unsigned int playingOrder[4]
        unsigned int occupant[29]
        unsigned int hostage[29]
        unsigned int squareType[29]
        unsigned int baseLocation[4]
        
cdef unsigned int customMod(int m) nogil

cdef unsigned int regularMod(int m) nogil

cdef void killGodfather(BoardState *b, unsigned int player) nogil

cdef void applyMove(BoardState *b, unsigned int player, unsigned int m) nogil

cdef void resolveShoot(BoardState *b, unsigned int player, unsigned int s) nogil

cdef unsigned int godfatherMobile(BoardState *b, unsigned int player) nogil

cdef unsigned int isLegal(BoardState *b, unsigned int player, unsigned int destination, unsigned int killedGodfather, unsigned int blockedSquare) nogil

cdef unsigned int isWon(BoardState *b, unsigned int[] dice, unsigned int player) nogil

cdef unsigned int isWon1Dice(BoardState *b,unsigned int dice, unsigned int player) nogil

cdef unsigned int legalMoveList(BoardState *b, unsigned int[][2] moves, unsigned int[] dice, unsigned int nDice, unsigned int player) nogil

cdef unsigned int legalMoveListDumb(BoardState *b, unsigned int[][2] moves, unsigned int[] dice, unsigned int nDice, unsigned int player) nogil

cdef unsigned int isSame(BoardState *b, BoardState *c) nogil

cdef unsigned int isAlmostSame(BoardState *b, BoardState *c) nogil

cdef void buildInfoFromSquares(BoardState *b) nogil

cdef int checkConsistency(BoardState *b) nogil

cdef void newGame(BoardState *b, unsigned int[] playingOrder, unsigned int playerToStart) nogil

cdef void nextPlayer(BoardState *b) nogil
