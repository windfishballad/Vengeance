# distutils: define_macros=NPY_NO_DEPRECATED_API=NPY_1_7_API_VERSION
# cython: language_level=3
# cython: nonecheck=False
# cython: boundscheck=False
# cython: wraparound=False

cimport cython
cimport gameLogic
cimport libc.math as math

cdef unsigned int myMin(unsigned int a, unsigned int b) nogil:
    if(a>b):
        return b
    return a

cdef unsigned int playingTurn(gameLogic.BoardState *b, unsigned int player) nogil:
    cdef unsigned int nextPlayer=b.playerToPlay
    cdef int count=0
    
    for count in range(3):
        if player==nextPlayer:
            return count
        nextPlayer=b.playingOrder[nextPlayer]
        count+=1
        
    return count
    

cdef int evaluatePlayer(gameLogic.BoardState *b, unsigned int player, evalParams *params) nogil:

    cdef int company, s, effSquare, effSquare2, accompanied, penaltyMen
    cdef intresult
    penaltyMen=0
    result=params.moverBonus[playingTurn(b,player)]
    if not (b.godfatherLocation[player]&32):
        s=b.godfatherLocation[player]
        company=b.squares[s][player]>>1
        accompanied=(company >= 0)
        if(b.squares[s][player]==8):
            company=3
        if(company==3):
            accompanied=2
        effSquare=gameLogic.regularMod(s-b.baseLocation[player])
        effSquare2=gameLogic.customMod(s-b.baseLocation[player])
        result+=params.godfatherSquare[effSquare][company]
    else:
        effSquare2=0
        
    for s in range(b.nOccupiedSquares[player]):
        if(b.occupiedSquares[player][s]!=b.godfatherLocation[player]):
            effSquare=gameLogic.customMod(b.occupiedSquares[player][s]-b.baseLocation[player])
            result+=params.manValue[effSquare2][accompanied][effSquare]
            if(b.squareType[b.occupiedSquares[player][s]]==3):
                penaltyMen+=(b.squares[b.occupiedSquares[player][s]][player]>>1)-1
    
    for s in range(b.nHostageSquares[player]):
        effSquare=gameLogic.regularMod(b.hostageSquares[player][s]-b.baseLocation[player])
        result+=params.hostageManValue[effSquare2][effSquare]
    
    if(b.squares[0][player]>>1):
        result+=params.manValue[effSquare2][accompanied][0]
    
    result+=params.manNumberBonus[effSquare2][b.nSoldiers[player]]
    result+=params.menInDangerMalus[29][penaltyMen]
    
    return result

cdef void evaluateBoard(gameLogic.BoardState *b, evalParams *params, float alpha, float results[]) nogil:
    cdef float constant=0
    cdef int i
    
    for i in range(3):
        results[i]=math.exp(alpha*evaluatePlayer(b,i,params))
        constant+=results[i]
    
    for i in range(3):
        results[i]=results[i]/constant

cdef int simpleMoveChoser(gameLogic.BoardState *b, gameLogic.BoardState *c, evalParams *params, int[][2] moves, int nMoves) nogil:
    
    cdef int i, bestMove
    cdef int myEval, bestEval
    c[0]=b[0]
    gameLogic.applyMove(c,b.playerToPlay,moves[0][0])
    if(moves[0][1]):
        gameLogic.applyMove(c,b.playerToPlay,moves[0][1])
    bestMove=0
    bestEval=evaluatePlayer(c,b.playerToPlay,params)+0.0001*c.shootToShoot
    for i in range(1,nMoves):
        c[0]=b[0]
        gameLogic.applyMove(c,b.playerToPlay,moves[i][0])
        if(moves[0][1]):
            gameLogic.applyMove(c,b.playerToPlay,moves[i][1])
        myEval=evaluatePlayer(c,b.playerToPlay,params)+0.0001*c.shootToShoot
        if(myEval>bestEval):
            bestEval=myEval
            bestMove=i
    
    return bestMove
    
cdef int complexMoveChoser(gameLogic.BoardState *b, gameLogic.BoardState *c, evalParams *params, float alpha, float results[], int[][2] moves, int nMoves) nogil:
    
    cdef int i, bestMove
    cdef int myEval, bestEval
    c[0]=b[0]
    gameLogic.applyMove(c,b.playerToPlay,moves[0][0])
    if(moves[0][1]):
        gameLogic.applyMove(c,b.playerToPlay,moves[0][1])
    bestMove=0
    evaluateBoard(c,params,alpha,results)
    bestEval=results[b.playerToPlay]
    for i in range(1,nMoves):
        c[0]=b[0]
        gameLogic.applyMove(c,b.playerToPlay,moves[i][0])
        if(moves[0][1]):
            gameLogic.applyMove(c,b.playerToPlay,moves[i][1])
        evaluateBoard(c,params,alpha,results)
        myEval=results[b.playerToPlay]
        if(myEval>bestEval):
            bestEval=myEval
            bestMove=i
    
    return bestMove

cdef void buildBasicEvalParams(evalParams *params) nogil:
    cdef int i,j,k
    
    for i in range(22):
        params.godfatherSquare[i][1]=i*100
        params.godfatherSquare[i][0]=-100+i
        params.godfatherSquare[i][3]=-10000+i
        if(((i%7) != 1) and ((i%7) != 4)):
            params.godfatherSquare[i][2]=params.godfatherSquare[i][1]+50
        if((i%7)==1):
            params.godfatherSquare[i][1]=params.godfatherSquare[i][1]+150
            params.godfatherSquare[i][0]=params.godfatherSquare[i][0]+100
            params.godfatherSquare[i][2]=params.godfatherSquare[i][1]-50
        if((i%7) == 4):
            params.godfatherSquare[i][1]=params.godfatherSquare[i][1]-250
            params.godfatherSquare[i][0]=params.godfatherSquare[i][0]-550
            params.godfatherSquare[i][2]=params.godfatherSquare[i][1]-250

    params.godfatherSquare[22][1]=3000
    params.godfatherSquare[23][1]=2500
    params.godfatherSquare[24][1]=2500
    params.godfatherSquare[25][1]=2200    
    params.godfatherSquare[26][1]=2500    
    params.godfatherSquare[27][1]=2500 
    params.godfatherSquare[22][0]=1500
    params.godfatherSquare[23][0]=0
    params.godfatherSquare[24][0]=0
    params.godfatherSquare[25][0]=0    
    params.godfatherSquare[26][0]=0    
    params.godfatherSquare[27][0]=0
    params.godfatherSquare[22][2]=3100
    params.godfatherSquare[23][2]=2900
    params.godfatherSquare[24][2]=2900
    params.godfatherSquare[25][2]=2200    
    params.godfatherSquare[26][2]=2900    
    params.godfatherSquare[27][2]=2900
    params.godfatherSquare[22][3]=-2500
    params.godfatherSquare[23][3]=-5000
    params.godfatherSquare[24][3]=-5000
    params.godfatherSquare[25][3]=-10000    
    params.godfatherSquare[26][3]=-5000    
    params.godfatherSquare[27][3]=-5000
    
    for i in range(29):
        params.manNumberBonus[i][0]=-100000
        params.manNumberBonus[i][1]=-50000
        params.manNumberBonus[i][2]=-1000
        params.manNumberBonus[i][3]=0
        params.manNumberBonus[i][4]=2000
        params.manNumberBonus[i][5]=2500
        params.manNumberBonus[i][6]=2750
        params.manNumberBonus[i][7]=2850
        params.manNumberBonus[i][8]=2900
                
    

    
