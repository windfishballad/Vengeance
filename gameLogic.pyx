#cython: language_level=3
#cython: nonecheck=False
#cython: boundscheck=False
#cython: wraparound=False
# distutils: define_macros=NPY_NO_DEPRECATED_API=NPY_1_7_API_VERSION


cimport numpy as np
cimport cython
from numpy import ndarray
from libc.string cimport memset
from libc.stdio cimport printf

from cpython cimport array
from cython.view cimport array as carray
from libc.stdlib cimport malloc, free


#Squares:
#0 = nothing
#1 = shoot
#2 = safe
#3 = danger



#Moves:
#1 bit: godfather
#5 bits: first square
#4 bits: number moves
#if 0 no move

#player goftaher+2*number of men+8*hostageGodfather+16*hostageMan
#godfatherocation is 32 if godfather is in base

#occupiedSquares:
# s (if occupied by 1 man)




        

cdef unsigned int customMod(int m) nogil:

    if m>28:
        return m-28
    if m<1:
        return m+28
    return m

cdef unsigned int regularMod(int m) nogil:

    if m>27:
        return m-28
    if m<0:
        return m+28
    return m

cdef void newGame(BoardState *b, unsigned int playingOrder[], unsigned int playerToStart) nogil:
 
                #memset(b,0,sizeof(BoardState))
                cdef unsigned int x,y

                cdef unsigned int i
                
                

                for i in range(4):
                    b.baseLocation[i]=4+7*i
                    b.squareType[7*i+1]=3
                    b.squareType[7*i+2]=0
                    b.squareType[7*i+3]=1
                    b.squareType[7*i+4]=0
                    b.squareType[7*i+5]=2
                    b.squareType[7*i+6]=1
                    b.squareType[7*i+7]=0
                    b.nOccupiedSquares[i]=0
                    b.nHostageSquares[i]=0
                    
                for i in range(4):
                    b.playingOrder[i]=playingOrder[i]
                
                b.playerToPlay=playerToStart
                    
                for x in range(4):
                    b.squares[0][x]=17
                    for y in range(1,29):
                        b.squares[y][x]=0

                for y in range(1,29):
                    b.occupant[y]=4
                    b.hostage[y]=4

                for x in range(4):
                    b.godfatherLocation[x]=32
                    b.nSoldiers[x]=8

                b.shootToShoot=0
                b.diceToThrow=2


        
    
    
cdef unsigned int isWon(BoardState *b,unsigned int dice[], unsigned int player) nogil:
        return ((regularMod(b.baseLocation[player]-b.godfatherLocation[player]) == dice[0]) and godfatherMobile(b,player)) or  ((regularMod(b.baseLocation[player]-b.godfatherLocation[player]) == dice[1]) and godfatherMobile(b,player))

cdef unsigned int isWon1Dice(BoardState *b,unsigned int dice, unsigned int player) nogil:
    return ((regularMod(b.baseLocation[player]-b.godfatherLocation[player]) == dice) and godfatherMobile(b,player))
    
cdef unsigned int godfatherMobile(BoardState *b, unsigned int player) nogil:
    if b.godfatherLocation[player]==32:
        return 1
    else:
        return b.squares[b.godfatherLocation[player]][player]&6

cdef unsigned int find(unsigned int array[], unsigned int square, unsigned int n) nogil:
    cdef unsigned int i
    for i in range(n):
        if array[i]==square:
            return i
    return 32

cdef unsigned int findRankToInsert(unsigned int array[], unsigned int square, unsigned int n) nogil:
    cdef unsigned int i
    for i in range(n):
        if array[i]>square:
            return i
    return n

cdef unsigned int insert(unsigned int array[], unsigned int square, unsigned int n) nogil:
    cdef unsigned int i, j
    
    i=findRankToInsert(array,square,n)
    for j in range(n-i):
        array[n-j]=array[n-j-1]
    array[i]=square

cdef unsigned int remove(unsigned int array[], unsigned int square, unsigned int n) nogil:
    cdef unsigned int i,j
    
    i=find(array,square,n)
    for j in range(n-1):
        array[i+j]=array[i+j+1]

cdef unsigned int isLegal(BoardState *b, unsigned int player, unsigned int destination, unsigned int killedGodfather, unsigned int blockedSquare) nogil:
    
    if (b.squares[destination][player]&7)>4:
        return 0
        
    if not(b.hostage[destination]&4) and (not (b.occupant[destination]==killedGodfather)) and (not (b.hostage[destination] == killedGodfather)):
        return not ((b.occupant[destination] != player) and (b.hostage[destination] != player))
    
    if destination==blockedSquare:
        return 0
    
    return 1




cdef void hasSideEffect(BoardState *b, unsigned int sideEffect[], unsigned int player, unsigned int destination, unsigned int nSquares) nogil:

    
    sideEffect[0]=0
    sideEffect[1]=4
    sideEffect[2]=0
    
    
    if (b.squares[destination][player]==3) or (b.squares[destination][player]==4):
        sideEffect[0]=7
        sideEffect[2]=destination
    	
        return

    if(b.godfatherLocation[player]==destination)&(not godfatherMobile(b,player)):
        sideEffect[0]=3
        if(b.occupant[destination]== player) & (not b.hostage[destination]&4):
            if(b.godfatherLocation[b.hostage[destination]]==destination):
                sideEffect[1]=b.hostage[destination]
            return
        if(b.hostage[destination]==player):
            if b.godfatherLocation[b.occupant[destination]]==destination:
                sideEffect[1]=b.occupant[destination]
            return
            
            
            
    if(b.squareType[destination]==1)&(b.occupant[destination] == player):
        if (b.hostage[destination]&4):
            sideEffect[0]=1
            return
        sideEffect[0]=5
        if (b.godfatherLocation[b.hostage[destination]] == destination):
            sideEffect[1]=b.hostage[destination]
        return
    
        
    if(b.occupant[destination]==player)&(not (b.hostage[destination]&4)):
        sideEffect[0]=4
        if (b.godfatherLocation[b.hostage[destination]] == destination):
            sideEffect[1]=b.hostage[destination]
    
    if(b.hostage[destination]==player):
        sideEffect[0]=2
        if(b.godfatherLocation[b.occupant[destination]]==destination):
            sideEffect[1]=b.occupant[destination]
        return

        
    
    if (not(b.occupant[destination]&4)) and (b.occupant[destination]!=player) and (b.squares[destination][b.occupant[destination]]>2):
        sideEffect[0]=6
        return
          

#(0,4,n): no side effect
#(1,4,n): gains a shoot
#(2,4,n): frees up a man hostage from a man ((2,x): frees up a man hostage from  godfather x)
#(3,4,n): enables godfather to move ((3,x): does so while killing godfather x)
#(4,4,n): kills held hostage ((4,x): this hostage was godfather x)
#(5,4,n): kills held hostage + gains a shoot ((5,x): this hostage is godfather x)
#(6,4,n): commits suicide
#n: if move blocks square n, 0 if not




cdef int godfatherSuicides(BoardState *b, unsigned int player, unsigned int destination) nogil:
    if not (b.occupant[destination]&4):
        if (b.occupant[destination] != player) and (b.squares[destination][b.occupant[destination]] >=3):
            return 1
    
    return 0
    
cdef unsigned int createMoveFromBase(BoardState *b, unsigned int player, unsigned int origin, unsigned int destination) nogil:
    if((b.nSoldiers[player]<8) and (not (b.squares[0][player]>>1)) and (regularMod(destination-b.baseLocation[player])<=5 and regularMod(origin-b.baseLocation[player])>=22)):
        return 1
    else:
        return 0
    
    

cdef unsigned int isSame(BoardState *b, BoardState *c) nogil:
    cdef unsigned int square
    cdef unsigned int player, i
    
    if b.playerToPlay != c.playerToPlay:
        return 0
    
    if b.shootToShoot!=c.shootToShoot:
        return 0
    if b.diceToThrow!=c.diceToThrow:
        return 0
    
    for player in range(4):
        if b.playingOrder[player] != c.playingOrder[player]:
            return 0
        if b.nSoldiers[player]!=c.nSoldiers[player]:
            return 0
        if b.godfatherLocation[player]!=c.godfatherLocation[player]:
            return 0
        if b.nOccupiedSquares[player]!=c.nOccupiedSquares[player]:
            return 0
        if b.nHostageSquares[player]!=c.nHostageSquares[player]:
            return 0
        
        for s in range(29):
            if b.squares[s][player] !=c.squares[s][player]:
                return 0
        
        if b.nSoldiers[player]!=c.nSoldiers[player]:
            return 0
        
        for s in range(b.nOccupiedSquares[player]):
            if b.occupiedSquares[player][s] != c.occupiedSquares[player][s]:
                return 0
        
        for s in range(b.nHostageSquares[player]):
            if b.hostageSquares[player][s] != c.hostageSquares[player][s]:
                return 0
        
        if b.baseLocation[player]!=c.baseLocation[player]:
            return 0
        
    
    for s in range(29):
        if b.occupant[s] != c.occupant[s]:
            return 0
        
        if b.hostage[s] != c.hostage[s]:
            return 0
        
        if b.squareType[s] != c.squareType[s]:
            return 0
        
          
    return 1

cdef unsigned int isAlmostSame(BoardState *b, BoardState *c) nogil:
    cdef unsigned int square
    cdef unsigned int player, i


    if b.shootToShoot != c.shootToShoot:
        return 0
    if b.diceToThrow != c.diceToThrow:
        return 0

    for player in range(4):
        if b.playingOrder[player] != c.playingOrder[player]:
            return 0
        if b.nSoldiers[player] != c.nSoldiers[player]:
            return 0
        if b.godfatherLocation[player] != c.godfatherLocation[player]:
            return 0
        if b.nOccupiedSquares[player] != c.nOccupiedSquares[player]:
            return 0
        if b.nHostageSquares[player] != c.nHostageSquares[player]:
            return 0

        for s in range(29):
            if b.squares[s][player] != c.squares[s][player]:
                return 0

        if b.nSoldiers[player] != c.nSoldiers[player]:
            return 0

        for s in range(b.nOccupiedSquares[player]):
            if b.occupiedSquares[player][s] != c.occupiedSquares[player][s]:
                return 0

        for s in range(b.nHostageSquares[player]):
            if b.hostageSquares[player][s] != c.hostageSquares[player][s]:
                return 0

        if b.baseLocation[player] != c.baseLocation[player]:
            return 0

    for s in range(29):
        if b.occupant[s] != c.occupant[s]:
            return 0

        if b.hostage[s] != c.hostage[s]:
            return 0

        if b.squareType[s] != c.squareType[s]:
            return 0

    return 1

cdef void buildInfoFromSquares(BoardState *b) nogil:
    cdef unsigned int player, s
    
    for player in range(4):
        b.nSoldiers[player]=0
        b.nOccupiedSquares[player]=0
        b.nHostageSquares[player]=0
        if b.squares[0][player]&1:
            b.godfatherLocation[player]=32
        b.nSoldiers[player]+=b.squares[0][player]>>1
    
    for s in range(1,29):
        b.hostage[s]=4
        b.occupant[s]=4
        for player in range(4):
            if b.squares[s][player]&6:
                b.occupiedSquares[player][b.nOccupiedSquares[player]]=s
                b.nOccupiedSquares[player]+=1
                b.occupant[s]=player
                b.nSoldiers[player]+=(b.squares[s][player]&6)>>1
            if b.squares[s][player]&1:
                b.godfatherLocation[player]=s
                b.occupant[s]=player
            if b.squares[s][player]&24:
                b.hostage[s]=player
                if b.squares[s][player]&16:
                    b.hostageSquares[player][b.nHostageSquares[player]]=s
                    b.nHostageSquares[player]+=1
                    b.nSoldiers[player]+=1
                else:
                    b.godfatherLocation[player]=s
    return

cdef int checkConsistency(BoardState *b) nogil:
    cdef BoardState c
    cdef int s,player
	
    for s in range(29):
        c.squareType[s]=b.squareType[s]
        for player in range(4):
            c.squares[s][player]=b.squares[s][player]
    
    for player in range(4):
        c.playingOrder[player]=b.playingOrder[player]
    
    c.playerToPlay=b.playerToPlay
    c.shootToShoot=b.shootToShoot
    c.diceToThrow=b.diceToThrow


    
    buildInfoFromSquares(&c)
    
    return isSame(b,&c)

                    
cdef unsigned int addMovestoList(BoardState *b, unsigned int[][2] moves, unsigned int dice0, unsigned int dice1, unsigned int shift, unsigned int startingMove, unsigned int player) nogil:
    cdef unsigned int nMoves=startingMove
    cdef unsigned int temp
    cdef unsigned int s , origin, destination
    cdef unsigned int move1
    cdef unsigned int sideEffect[3]

#process godfather moves first (function at move 2 will handle the case where inversed moves need be considered)

    if(b.godfatherLocation[player]==32):
        destination=customMod(b.baseLocation[player]+dice0-1)
        if isLegal(b,player,destination,4,0):
            move1=1+64*dice0
            hasSideEffect(b,sideEffect,player,destination,dice0)
            temp=nMoves
            if(sideEffect[0]==6):
                nMoves=processMove2afterSuicide(b, player, dice1, moves, move1, nMoves, 32, destination)
                moves[nMoves][0]=move1
                moves[nMoves][1]=0
                nMoves+=1
            else:
                nMoves=processMove2AfterGF(b, player, dice1, moves, move1, 32, destination, sideEffect, 0, nMoves)
                if(nMoves==temp):
                    moves[nMoves][0]=move1
                    moves[nMoves][1]=0
                    nMoves+=1
                    
                    
                    
                    
    else:
        if(godfatherMobile(b,player)):
            origin=b.godfatherLocation[player]
            destination=customMod(origin+dice0)
            if isLegal(b, player, destination, 4,0):
                move1=1+2*origin+64*dice0
                hasSideEffect(b,sideEffect,player,destination,dice0)
                addsToBase=createMoveFromBase(b,player,origin,destination)
                temp=nMoves
                if(sideEffect[0]==6):
                    nMoves=processMove2afterSuicide(b, player, dice1, moves, move1, nMoves, origin, destination)
                    moves[nMoves][0]=move1
                    moves[nMoves][1]=0
                    nMoves+=1
                else:
                    nMoves=processMove2AfterGF(b, player, dice1, moves, move1, origin, destination, sideEffect, addsToBase, nMoves)
                    if(nMoves==temp):
                        moves[nMoves][0]=move1
                        moves[nMoves][1]=0
                        nMoves+=1
    
    if(b.squares[0][player]>=2):
        destination=customMod(b.baseLocation[player]+dice0-1)
        if isLegal(b,player,destination,4,0):
            move1=64*dice0
            hasSideEffect(b,sideEffect,player,destination,dice0)
            temp=nMoves
            nMoves=processMove2(b, player, dice1, moves, move1, 32, destination, shift-1, sideEffect, 0, nMoves)
            
            #Here we need to ask ourselves if there is really no other legal move after playing move 1 first 
            
            if(nMoves==temp):
                if not hasLegalMoveAfter(b, player, dice1, moves, move1, 32, destination, shift-1):
                    moves[nMoves][0]=move1
                    moves[nMoves][1]=0
                    nMoves+=1
                    
    for s in range(b.nOccupiedSquares[player]):
        origin=b.occupiedSquares[player][s]
        destination=customMod(origin+dice0)
        if isLegal(b,player,destination,4,0):
            move1=2*origin+64*dice0
            hasSideEffect(b,sideEffect,player,destination,dice0)
            addsToBase=createMoveFromBase(b,player,origin,destination)
            temp=nMoves
            nMoves=processMove2(b, player, dice1, moves, move1, origin, destination, s+shift, sideEffect, addsToBase, nMoves)
            
                #Here we need to ask ourselves if there is really no other legal move after playing move 1 first 
                
            if(nMoves==temp):
                if not hasLegalMoveAfter(b, player, dice1, moves, move1, origin, destination, shift-1):
                    moves[nMoves][0]=move1
                    moves[nMoves][1]=0
                    nMoves+=1
   
    return nMoves

cdef unsigned int hasLegalMoveAfter(BoardState* b, unsigned int player, unsigned int dice, unsigned int[][2] moves, unsigned int move1, unsigned int origin1, unsigned int destination1, unsigned int index1) nogil:

    cdef unsigned int origin2, destination2, i
    cdef unsigned int move2
    cdef unsigned int myIndex
    if(index1<0):
        myIndex=0
    else:
        if(index1>b.nOccupiedSquares[player]):
            myIndex=b.nOccupiedSquares[player]
        else:
            myIndex=index1
    
    if (origin1 !=32) or ((b.squares[0][player]>>1)>=2):
            destination2=customMod(b.baseLocation[player]+dice-1)
            if isLegal(b,player,destination2,4,0):
                if(destination2!= destination1) or (b.squares[player][destination2]<=3):
                    return 1
    
    for i in range(0,myIndex):
        origin2=b.occupiedSquares[player][i]
        destination2=customMod(origin2+dice)
        if isLegal(b,player,destination2,4,0):
            if(origin1!=origin2) or b.squares[origin2][player]>=4:
                if(destination2 != destination1) or (b.squares[destination2][player]<=3):
                    return 1
    
    destination2=customMod(destination1+dice)
    if isLegal(b,player,destination2,4,0):
        if (b.occupant[destination1]&4) or (b.occupant[destination1]==player) or (b.squares[destination1][b.occupant[destination1]]<=2):
            return 1
    
    return 0
    
    
    

cdef unsigned int legalMoveListDumb(BoardState *b, unsigned int[][2] moves, unsigned int[] dice, unsigned int nDice, unsigned int player) nogil:
    cdef unsigned int nMoves=0
    cdef unsigned int s, destination, origin
    cdef unsigned int move1
    

    if(nDice==1):
        if godfatherMobile(b,player):
            origin=b.godfatherLocation[player]
            if(origin&32):
                destination=customMod(b.baseLocation[player]+dice[0]-1)
            else:
                destination=customMod(origin+dice[0])
            if isLegal(b,player,  destination,4,0):
                move1=1+2*(b.godfatherLocation[player]&(~32))+64*dice[0]
                moves[nMoves][0]=move1
                moves[nMoves][1]=0
                nMoves+=1

        for s in range(b.nOccupiedSquares[player]):
            destination=customMod(b.occupiedSquares[player][s]+dice[0])
            if isLegal(b,player, destination,4,0):
                move1=2*b.occupiedSquares[player][s]+64*dice[0]
                moves[nMoves][0]=move1
                moves[nMoves][1]=0
                nMoves+=1
        if(b.squares[0][player]&30):
            destination=customMod(b.baseLocation[player]+dice[0]-1)
            if isLegal(b,player,destination,4,0):
                move1=64*dice[0]
                moves[nMoves][0]=move1
                moves[nMoves][1]=0
                nMoves+=1      

        return nMoves
    
    for s in range(b.nOccupiedSquares[player]):
        origin=b.occupiedSquares[player][s]
        destination=customMod(origin+dice[0]+dice[1])
        if isLegal(b,player,destination,4,0):
            move1=origin*2+64*(dice[0]+dice[1])
            move2=0
            moves[nMoves][0]=move1
            moves[nMoves][1]=0
            nMoves+=1

        
    if(b.squares[0][player]&30):
        destination=customMod(b.baseLocation[player]+dice[0]+dice[1]-1)
        if(isLegal(b,player,destination,4,0)):
            move1=64*(dice[0]+dice[1])
            moves[nMoves][0]=move1
            moves[nMoves][1]=0
                       
            nMoves+=1
    
    nMoves=addMovesToListDumb(b, moves, dice[0], dice[1], nMoves, player)
    
    if(dice[0]!=dice[1]):
        nMoves=addMovesToListDumb(b, moves, dice[1], dice[0], nMoves, player)
    
    return nMoves
    

cdef unsigned int secondMoveDumb(BoardState *c, unsigned int player, unsigned int[][2] moves, unsigned int dice, int canGFmove, unsigned int squareCannotMove, unsigned int move1, unsigned int start) nogil:
    cdef unsigned int nMoves=start
    cdef unsigned int origin, destination, s
    cdef unsigned int move2
    
    if canGFmove and godfatherMobile(c,player):
        origin=c.godfatherLocation[player]
        if(origin&32):
            destination=customMod(c.baseLocation[player]+dice-1)
        else:
            destination=customMod(origin+dice)
        if isLegal(c,player,  destination,4,0):
            move2=1+2*(c.godfatherLocation[player]&(~32))+64*dice
            moves[nMoves][0]=move1
            moves[nMoves][1]=move2
            nMoves+=1
        
    if(c.squares[0][player]&30):
            destination=customMod(c.baseLocation[player]+dice-1)
            if isLegal(c,player,destination,4,0):
                move2=64*dice
                moves[nMoves][0]=move1
                moves[nMoves][1]=move2
                nMoves+=1
    
    for s in range(c.nOccupiedSquares[player]):
            if(c.occupiedSquares[player][s]!=squareCannotMove):
                destination=customMod(c.occupiedSquares[player][s]+dice)
                if isLegal(c,player, destination,4,0):
                    move2=2*c.occupiedSquares[player][s]+64*dice
                    moves[nMoves][0]=move1
                    moves[nMoves][1]=move2
                    nMoves+=1
    
    return nMoves
    
    
cdef unsigned int addMovesToListDumb(BoardState *b, unsigned int[][2] moves, unsigned int dice0, unsigned int dice1, unsigned int startingMove,unsigned int player) nogil:
    cdef unsigned int nMoves=startingMove
    cdef unsigned int temp
    cdef unsigned int s , origin, destination, canMoveFromDest
    cdef unsigned int move1
    cdef BoardState c = b[0]
    
    
    if(b.godfatherLocation[player]==32):
        destination=customMod(b.baseLocation[player]+dice0-1)
        if isLegal(b,player,destination,4,0):
            move1=1+64*dice0
            if godfatherSuicides(b,player,destination):
                moves[nMoves][0]=move1
                moves[nMoves][1]=0
                nMoves+=1
            else:
                applyMove(&c, player, move1)
                temp=nMoves
                nMoves=secondMoveDumb(&c, player, moves, dice1, 0, 32, move1, nMoves)
                c=b[0]
                if(nMoves==temp):
                    moves[nMoves][0]=move1
                    moves[nMoves][1]=0
                    nMoves+=1
    else:
        if(godfatherMobile(b,player)):
            origin=b.godfatherLocation[player]
            destination=customMod(origin+dice0)
            if isLegal(b,player,destination,4,0):
                move1=1+2*origin+64*dice0
                if godfatherSuicides(b,player,destination):
                    moves[nMoves][0]=move1
                    moves[nMoves][1]=0
                    nMoves+=1
                else:
                    applyMove(&c, player, move1)
                    temp=nMoves
                    nMoves=secondMoveDumb(&c, player, moves, dice1, 0, 32, move1, nMoves)
                    c=b[0]
                    if(nMoves==temp):
                        moves[nMoves][0]=move1
                        moves[nMoves][1]=0
                        nMoves+=1
    
    if(b.squares[0][player]>=2):
        destination=customMod(b.baseLocation[player]+dice0-1)
        if isLegal(b,player,destination,4,0):
            move1=64*dice0
            temp=nMoves
            applyMove(&c, player, move1)
            canMoveFromDest=(c.squares[destination][player]>=4)
            canMoveFromDest=32*canMoveFromDest+destination*(1-canMoveFromDest)
            nMoves=secondMoveDumb(&c, player, moves, dice1, 1, canMoveFromDest, move1, nMoves)
            if(nMoves==temp):
                temp=secondMoveDumb(&c, player, moves, dice1, 1, 32, move1, nMoves)
                if(nMoves==temp):
                    moves[nMoves][0]=move1
                    moves[nMoves][1]=0
                    nMoves+=1
            c=b[0]
                    
    for s in range(b.nOccupiedSquares[player]):
        origin=b.occupiedSquares[player][s]
        destination=customMod(origin+dice0)
        if isLegal(b,player,destination,4,0):
            move1=2*origin+64*dice0
            temp=nMoves
            applyMove(&c, player, move1)
            canMoveFromDest=(c.squares[destination][player]>=4)
            canMoveFromDest=32*canMoveFromDest+destination*(1-canMoveFromDest)
            nMoves=secondMoveDumb(&c, player, moves, dice1, 1, canMoveFromDest, move1, nMoves)
            if(nMoves==temp):
                temp=secondMoveDumb(&c, player, moves, dice1, 1, 32, move1, nMoves)
                if(nMoves==temp):
                    moves[nMoves][0]=move1
                    moves[nMoves][1]=0
                    nMoves+=1
            c=b[0]
   
    return nMoves
    

cdef unsigned int legalMoveList(BoardState *b, unsigned int[][2] moves, unsigned int[] dice, unsigned int nDice, unsigned int player) nogil:
    cdef unsigned int nMoves=0
    cdef unsigned int s, destination, origin
    cdef unsigned int move1

    
    if(nDice==1):
        if godfatherMobile(b,player):
            origin=b.godfatherLocation[player]
            if(origin&32):
                destination=customMod(b.baseLocation[player]+dice[0]-1)
            else:
                destination=customMod(origin+dice[0])
            if isLegal(b,player,  destination,4,0):
                move1=1+2*(b.godfatherLocation[player]&(~32))+64*dice[0]
                moves[nMoves][0]=move1
                moves[nMoves][1]=0
                nMoves+=1

        for s in range(b.nOccupiedSquares[player]):
            destination=customMod(b.occupiedSquares[player][s]+dice[0])
            if isLegal(b,player, destination,4,0):
                move1=2*b.occupiedSquares[player][s]+64*dice[0]
                moves[nMoves][0]=move1
                moves[nMoves][1]=0
                nMoves+=1
        if(b.squares[0][player]&30):
            destination=customMod(b.baseLocation[player]+dice[0]-1)
            if isLegal(b,player,destination,4,0):
                move1=64*dice[0]
                moves[nMoves][0]=move1
                moves[nMoves][1]=0
                nMoves+=1
                

        return nMoves

    for s in range(b.nOccupiedSquares[player]):
        origin=b.occupiedSquares[player][s]
        destination=customMod(origin+dice[0]+dice[1])
        if isLegal(b,player,destination,4,0):
            move1=origin*2+64*(dice[0]+dice[1])
            move2=0
            moves[nMoves][0]=move1
            moves[nMoves][1]=0
            nMoves+=1
    if(b.squares[0][player]&30):
        destination=customMod(b.baseLocation[player]+dice[0]+dice[1]-1)
        if(isLegal(b,player,destination,4,0)):
            move1=64*(dice[0]+dice[1])
            moves[nMoves][0]=move1
            moves[nMoves][1]=0
            nMoves+=1
        
       
    nMoves=addMovestoList(b, moves, dice[0], dice[1], 0, nMoves, player)
    
    if(dice[0]!=dice[1]):
        nMoves=addMovestoList(b, moves, dice[1], dice[0], 1, nMoves, player)
        
    return nMoves

cdef unsigned int processMove2(BoardState* b, unsigned int player, unsigned int dice, unsigned int[][2] moves, unsigned int move1, unsigned int origin1, unsigned int destination1, int index1, unsigned int[] sideEffect, unsigned int addsToBase, unsigned int start) nogil:
 
    cdef unsigned int nMoves=start
    cdef unsigned int origin2, destination2, i
    cdef unsigned int move2
    cdef unsigned int sideEffect2[2]
    cdef unsigned int myIndex
    if(index1<0):
        myIndex=0
    else:
        myIndex=index1
    
    
    if((index1)==-1):
        if(b.squares[0][player]>>1)>=2:
            destination2=customMod(b.baseLocation[player]+dice-1)
            if isLegal(b,player,destination2,sideEffect[1],sideEffect[2]):
                if(destination2!= destination1) or (((b.squares[destination2][player]&7)+(b.squares[destination2][player]>>3))<=4):
                    move2=64*dice
                    moves[nMoves][0]=move1
                    moves[nMoves][1]=move2
                    nMoves+=1
    
    for i in range(myIndex,b.nOccupiedSquares[player]):
        origin2=b.occupiedSquares[player][i]
        destination2=customMod(origin2+dice)
        if(destination2!=origin1) and (origin2 != destination1) and isLegal(b,player,destination2,sideEffect[1],sideEffect[2]):
            if(origin1!=origin2) or b.squares[origin2][player]>=4:
                if(destination2 != destination1) or (((b.squares[destination2][player]&7)+(b.squares[destination2][player]>>3))<=4):
                    move2=2*origin2+64*dice
                    moves[nMoves][0]=move1
                    moves[nMoves][1]=move2
                    nMoves+=1


    #The below will only trigger if move 1 killed a godfather
    
    
    
    if not(sideEffect[1]&4):
        
        if godfatherMobile(b,player):
            origin2=b.godfatherLocation[player]
            if(origin2&32):
                destination2=customMod(b.baseLocation[player]+dice-1)
            else:
                destination2=customMod(origin2+dice)
            if (isLegal(b,player,  destination2,sideEffect[1],sideEffect[2]) and not isLegal(b,player,destination2,4,sideEffect[2])) and ((origin1 != origin2) or (origin2&32) or (b.squares[origin1][player]==5)):
                move2=1+2*(b.godfatherLocation[player]&(~32))+64*dice
                moves[nMoves][0]=move1
                moves[nMoves][1]=move2
                nMoves+=1
    
        if (index1>=0) and (((not (origin1&32)) and (b.squares[0][player]>>1)) or (b.squares[0][player]>=4)):
            destination2=customMod(b.baseLocation[player]+dice-1)
            if isLegal(b,player,destination2,sideEffect[1],sideEffect[2]) and not isLegal(b,player,destination2,4,sideEffect[2]):
                move2=64*dice
                moves[nMoves][0]=move1
                moves[nMoves][1]=move2
                nMoves+=1
                
     

        for i in range(myIndex):
            origin2=b.occupiedSquares[player][i]
            destination2=customMod(origin2+dice)
            if (isLegal(b,player,destination2,sideEffect[1],sideEffect[2]) and not isLegal(b,player,destination2,4,sideEffect[2])) and ((origin1 != origin2) or (b.squares[origin1][player] >=4 )):
                    move2=2*origin2+64*dice
                    moves[nMoves][0]=move1
                    moves[nMoves][1]=move2
                    nMoves+=1
         
        for i in range(b.nHostageSquares[player]):
            origin2=b.hostageSquares[player][i]
            destination2=customMod(origin2+dice)
            if (b.occupant[origin2]==sideEffect[1]) and (isLegal(b,player,destination2,sideEffect[1],sideEffect[2]) or (destination2==origin1)):
                    move2=2*origin2+64*dice
                    moves[nMoves][0]=move1
                    moves[nMoves][1]=move2
                    nMoves+=1
    
        #If move 1 killing a godfather makes move 2 not a suicide, we need to consider both moves orders:
        
        if godfatherMobile(b,player):
            origin2=b.godfatherLocation[player]
            if(origin2&32):
                destination2=customMod(b.baseLocation[player]+dice-1)
            else:
                destination2=customMod(origin2+dice)
            if (b.occupant[destination2]==sideEffect[1]) and (b.squares[destination2][sideEffect[1]]&4) and ((origin1 != origin2) or (origin2&32) or (b.squares[origin1][player]==5)):
                move2=1+2*(b.godfatherLocation[player]&(~32))+64*dice
                moves[nMoves][0]=move1
                moves[nMoves][1]=move2
                nMoves+=1
        
        if (index1>=0) and ((b.squares[0][player]>>1)>=2):
            destination2=customMod(b.baseLocation[player]+dice-1)
            if (b.occupant[destination2]==sideEffect[1]) and (b.squares[destination2][sideEffect[1]]&4):
                move2=64*dice
                moves[nMoves][0]=move1
                moves[nMoves][1]=move2
                nMoves+=1
            
        for i in range(myIndex):
            origin2=b.occupiedSquares[player][i]
            destination2=customMod(origin2+dice)
            if (b.occupant[destination2]==sideEffect[1]) and (b.squares[destination2][sideEffect[1]]&4) and ((origin1 != origin2) or (b.squares[origin1][player] >=4 )):
                    move2=2*origin2+64*dice
                    moves[nMoves][0]=move1
                    moves[nMoves][1]=move2
                    nMoves+=1
            
        if((index1)==-1):
            if((b.squares[0][player]>>1)>=2):
                destination2=customMod(b.baseLocation[player]+dice-1)
                if (b.occupant[destination2]==sideEffect[1]) and (b.squares[destination2][sideEffect[1]]&4):
                        move2=64*dice
                        moves[nMoves][0]=move2
                        moves[nMoves][1]=move1
                        nMoves+=1
                        pass
    
        for i in range(myIndex,b.nOccupiedSquares[player]):
            origin2=b.occupiedSquares[player][i]
            destination2=customMod(origin2+dice)
            if (b.occupant[destination2]==sideEffect[1]) and (b.squares[destination2][sideEffect[1]]&4) and (b.squares[destination2][sideEffect[1]]&4) and ((origin1 != origin2) or (b.squares[origin1][player] >=4 )):
                    move2=2*origin2+64*dice
                    moves[nMoves][0]=move2
                    moves[nMoves][1]=move1
                    nMoves+=1

            
        
        
                    
    
    #The below will process if the first move has added a player to the base (which was empty)
    if(addsToBase):
        destination2=customMod(b.baseLocation[player]+dice-1)
        if isLegal(b,player,destination2,sideEffect[1],sideEffect[2]):
                if(destination2!= destination1) or (((b.squares[destination2][player]&7)+(b.squares[destination2][player]>>3))<=4):
                    move2=64*dice
                    moves[nMoves][0]=move1
                    moves[nMoves][1]=move2
                    nMoves+=1
   
    
    #If move 1 enabled godfather to move
    if(sideEffect[0])==3:
        origin2=b.godfatherLocation[player]
        destination2=customMod(origin2+dice)
        if isLegal(b,player,destination2,sideEffect[1],sideEffect[2]):
            move2=1+2*b.godfatherLocation[player]+64*dice
            moves[nMoves][0]=move1
            moves[nMoves][1]=move2
            nMoves+=1
   
   

                
    #If move 1 is a shoot case and freed a 3-man square we need to consider move 2 to go occupy it
    if(b.squareType[origin1]==1) and (b.squares[origin1][player]>=5) :
        origin2=customMod(origin1-dice)
        if (b.squares[origin2][player]&6):
            move2=2*origin2+64*dice
            moves[nMoves][0]=move1
            moves[nMoves][1]=move2
            nMoves+=1
        if (b.baseLocation[player]==customMod(origin1-dice+1)) and (b.baseLocation[player]&30):
            move2=64*dice
            moves[nMoves][0]=move1
            moves[nMoves][1]=move2
            nMoves+=1
            
    
            
    #If move 1 freed a 3 man-square which is reachable by the godfather at move 2, we need to consider it:
    if (b.squares[origin1][player]>=5):
        origin2=customMod(origin1-dice)
        if(b.godfatherLocation[player]==origin2) and godfatherMobile(b,player):
            move2=1+2*origin2+64*dice
            moves[nMoves][0]=move1
            moves[nMoves][1]=move2
            nMoves+=1
        if(b.baseLocation[player]==customMod(origin1-dice+1)) and (b.squares[0][player]&1):
            move2=1+64*dice
            moves[nMoves][0]=move1
            moves[nMoves][1]=move2
            nMoves+=1
    
    #If move 1 frees a hostage, gains a shoot, or kills a hostage, we need to consider move 1 -> move 2
    if(sideEffect[0]==1) or ((sideEffect[0]==2) and (sideEffect[1]&4)) or (sideEffect[0]==4):
        destination2=customMod(destination1+dice)
        if isLegal(b,player,destination2,4,sideEffect[2]):
            move2=2*destination1+64*dice
            moves[nMoves][0]=move1
            moves[nMoves][1]=move2
            nMoves+=1
    
     
    # If move 1 kills a hostage + gains a shoot we need to consider both move 1 -> move 2 and the reverse 
    if(sideEffect[0]==5):
        destination2=customMod(destination1+dice)
        if isLegal(b,player,destination2,4,0):
            move2=2*destination1+64*dice
            moves[nMoves][0]=move1
            moves[nMoves][1]=move2
            nMoves+=1
            moves[nMoves][0]=move2
            moves[nMoves][1]=move1
            nMoves+=1
    
    
    return nMoves

cdef unsigned int processMove2AfterGF(BoardState* b, unsigned int player, unsigned int dice, unsigned int[][2] moves, unsigned int move1, unsigned int origin1, unsigned int destination1, unsigned int[] sideEffect, unsigned int addsToBase, unsigned int start) nogil:
 
    cdef unsigned int nMoves=start
    cdef unsigned int origin2, destination2, i
    cdef unsigned int move2
    cdef unsigned int sideEffect2[3]
    cdef unsigned int myIndex
    cdef char* s
    

    if(b.squares[0][player]>>1):
        destination2=customMod(b.baseLocation[player]+dice-1)
        if isLegal(b,player,destination2,sideEffect[1],sideEffect[2]):
            if(destination2!= destination1) or (((b.squares[destination2][player]&7)+(b.squares[destination2][player]>>3))<=4):
                move2=64*dice
                moves[nMoves][0]=move1
                moves[nMoves][1]=move2
                nMoves+=1
    
    for i in range(b.nOccupiedSquares[player]):
        origin2=b.occupiedSquares[player][i]
        destination2=customMod(origin2+dice)
        if isLegal(b,player,destination2,sideEffect[1],sideEffect[2]):
            if(destination2 != destination1) or (((b.squares[destination2][player]&7)+(b.squares[destination2][player]>>3))<=4):
                move2=2*origin2+64*dice
                moves[nMoves][0]=move1
                moves[nMoves][1]=move2
                nMoves+=1


    #The below will only trigger if move 1 killed a godfather
    if not(sideEffect[1]&4):

         
        for i in range(b.nHostageSquares[player]):
            origin2=b.hostageSquares[player][i]
            destination2=customMod(origin2+dice)
            if (b.occupant[origin2]==sideEffect[1]) and (isLegal(b,player,destination2,sideEffect[1],sideEffect[2]) or (destination2==origin1)):
                    move2=2*origin2+64*dice
                    moves[nMoves][0]=move1
                    moves[nMoves][1]=move2
                    nMoves+=1
    
    
                    
        #If move1 kills a godfather, and move 2 would have been a suicide if played before, we need to consider both move orders:
        if (b.squares[0][player]>>1):
            destination2=customMod(b.baseLocation[player]+dice-1)
            if (b.occupant[destination2]==sideEffect[1]) and (b.squares[destination2][sideEffect[1]]&4):
                move2=64*dice
                moves[nMoves][0]=move2
                moves[nMoves][1]=move1
                nMoves+=1
                
     

        for i in range(b.nOccupiedSquares[player]):
            origin2=b.occupiedSquares[player][i]
            destination2=customMod(origin2+dice)
            if (b.occupant[destination2]==sideEffect[1]) and (b.squares[destination2][sideEffect[1]]&4) and ((origin2 != origin1) or (b.squares[origin1][player]==5)):
                    move2=2*origin2+64*dice
                    moves[nMoves][0]=move2
                    moves[nMoves][1]=move1
                    nMoves+=1
        
    
    #The below will process if the first move has added a player to the base (which was empty)
    if(addsToBase):
        destination2=customMod(b.baseLocation[player]+dice-1)                                     
        if isLegal(b,player,destination2,sideEffect[1],sideEffect[2]):
                if(destination2!= destination1) or (((b.squares[destination2][player]&7)+(b.squares[destination2][player]>>3))<=4):
                    move2=64*dice
                    moves[nMoves][0]=move1
                    moves[nMoves][1]=move2
                    nMoves+=1
                    
    #If move 1 frees a hostage, we need to consider move1 -> move2
    if (sideEffect[0]==2) and (sideEffect[1]&4):
        destination2=customMod(destination1+dice)
        if isLegal(b,player,destination2,4,sideEffect[2]):
            move2=2*destination1+64*dice
            moves[nMoves][0]=move1
            moves[nMoves][1]=move2
            nMoves+=1

    
    
    #If move 1 freed a 3 man-square by moving the godfather, we need to consider reaching it with a man
    if (b.squares[origin1][player]==5):
        origin2=customMod(origin1-dice)
        if (b.squares[origin2][player]&6):
            move2=2*origin2+64*dice
            moves[nMoves][0]=move1
            moves[nMoves][1]=move2
            nMoves+=1
        if (b.baseLocation[player]==customMod(origin1-dice+1)) and (b.baseLocation[player]&30):
            move2=64*dice
            moves[nMoves][0]=move1
            moves[nMoves][1]=move2
            nMoves+=1
                                                                
    # If move 1 kills a hostage, we need to consider the reverse 
    if(sideEffect[0]==5) or (sideEffect[0]==4):
        destination2=customMod(destination1+dice)
        if isLegal(b,player,destination2,4,0):
            move2=2*destination1+64*dice
            moves[nMoves][0]=move2
            moves[nMoves][1]=move1
            nMoves+=1
           
      
    
    
    return nMoves
        
                                                         
                                                         
            
cdef unsigned int processMove2afterSuicide(BoardState* b, unsigned int player, unsigned int dice, unsigned int[][2] moves, unsigned int move1, unsigned int start, unsigned int origin1, unsigned int destination1) nogil:
 
    cdef unsigned int origin2, destination2, i
    cdef unsigned int move2
    cdef unsigned int sideEffect2[3]
    cdef unsigned int nMoves=start
    
     #If move 1 suicided godfather then we also need to consider the moves2 who kill somebody:
    
    if(b.squares[0][player]>>1):
        destination2=customMod(b.baseLocation[player]+dice-1)
        hasSideEffect(b,sideEffect2,player,destination2,dice)
        if((sideEffect2[0]==2) or (sideEffect2[0]==4) or (sideEffect2[0]==5)) and (sideEffect2[1]!=b.occupant[destination1]):
            move2=64*dice
            moves[nMoves][0]=move2
            moves[nMoves][1]=move1
            nMoves+=1
    for i in range(b.nOccupiedSquares[player]):
        origin2=b.occupiedSquares[player][i]
        destination2=customMod(origin2+dice)
        hasSideEffect(b,sideEffect2,player,destination2,dice)
        if ((origin1 !=origin2) or (b.squares[origin1][player]==5)) and (((sideEffect2[0]==2) or (sideEffect2[0]==4) or (sideEffect2[0]==5)) and (sideEffect2[1]!=b.occupant[destination1])):
            move2=2*origin2+64*dice
            moves[nMoves][0]=move2
            moves[nMoves][1]=move1
            nMoves+=1

    return nMoves


      

    
        
    
   
                          

cdef void killGodfather(BoardState *b, unsigned int player) nogil:
    cdef unsigned int i,j
    cdef unsigned int state
    cdef unsigned int otherPlayer, s
    
    '''
    if not (b.hostage[b.godfatherLocation[player]]&4):
        otherPlayer=b.hostage[b.godfatherLocation[player]]
        s=b.godfatherLocation[player]
        b.occupant[s]=otherPlayer
        b.hostage[s]=4
        b.squares[s][otherPlayer]=b.squares[s][otherPlayer]>>3
        if not (b.squares[s][otherPlayer] & 1):
            insert(b.occupiedSquares[otherPlayer],s,b.nOccupiedSquares[otherPlayer])
            b.nOccupiedSquares[otherPlayer]+=1
            remove(b.hostageSquares[otherPlayer],s,b.nHostageSquares[otherPlayer])
            b.nHostageSquares[otherPlayer]-=1
      '''    
                                                          
    if(b.godfatherLocation[player]!=32):
        b.squares[b.godfatherLocation[player]][player]=0
    b.godfatherLocation[player]=32
    b.squares[0][player]=7
    b.nSoldiers[player]=3

    for i in range(b.nOccupiedSquares[player]):
        s=b.occupiedSquares[player][i]
        if not(b.hostage[s]&4):
            otherPlayer=b.hostage[s]
            b.squares[s][otherPlayer]=b.squares[s][otherPlayer]>>3
            b.occupant[s]=otherPlayer
            if(b.godfatherLocation[otherPlayer] != s):
                insert(b.occupiedSquares[otherPlayer],s,b.nOccupiedSquares[otherPlayer])
                b.nOccupiedSquares[otherPlayer]+=1
                remove(b.hostageSquares[otherPlayer],s,b.nHostageSquares[otherPlayer])
                b.nHostageSquares[otherPlayer]-=1
            
        b.squares[s][player]=0
        b.occupant[s]=b.hostage[s]
        b.hostage[s]=4
    b.nOccupiedSquares[player]=0
    for i in range(b.nHostageSquares[player]):
        s=b.hostageSquares[player][i]
        b.hostage[s]=4
        b.squares[s][player]=0
    
    b.nHostageSquares[player]=0


cdef void applyMove(BoardState *b, unsigned int player, unsigned int m) nogil:
    
    cdef unsigned int nMoves=(960&m)>>6
    cdef unsigned int origin=(62 & m)>>1
    cdef unsigned int destination
    if(origin):
        destination=customMod(nMoves+origin) 
    else:
        destination=customMod(nMoves+b.baseLocation[player]-1) 
    cdef unsigned int i, otherPlayer
    cdef unsigned int gF=(1&m)
    b.squares[origin][player]-=2-gF
    if origin and (not (b.nSoldiers[player]>>3)) and (nMoves>regularMod(destination-b.baseLocation[player])):
        b.nSoldiers[player]+=1
        b.squares[0][player]+=2

    if origin and (b.squares[origin][player]<=1):
        remove(b.occupiedSquares[player],origin,b.nOccupiedSquares[player])
        b.nOccupiedSquares[player]-=1
            
    if origin and (not b.squares[origin][player]):
        if (b.hostage[origin]&4):
            b.occupant[origin]=4
        else:
            otherPlayer=b.hostage[origin]
            b.occupant[origin]=otherPlayer
            if(b.godfatherLocation[otherPlayer] != origin):
                remove(b.hostageSquares[otherPlayer],origin,b.nHostageSquares[otherPlayer])
                insert(b.occupiedSquares[otherPlayer],origin,b.nOccupiedSquares[otherPlayer])
                b.nHostageSquares[otherPlayer]-=1
                b.nOccupiedSquares[otherPlayer]+=1
            b.hostage[origin]=4
            b.squares[origin][b.occupant[origin]]=b.squares[origin][b.occupant[origin]]>>3


    if (b.occupant[destination]&4):
        b.occupant[destination]=player
        b.squares[destination][player]=2-gF
        if gF:
            b.godfatherLocation[player]=destination
        else:
            insert(b.occupiedSquares[player],destination,b.nOccupiedSquares[player])
            b.nOccupiedSquares[player]+=1
        b.shootToShoot+=(b.squareType[destination]==1)
        return



    if(b.hostage[destination]==player):
        b.hostage[destination]=4
        if(b.godfatherLocation[player]!=destination):
            remove(b.hostageSquares[player],destination,b.nHostageSquares[player])
            b.nHostageSquares[player]-=1
        insert(b.occupiedSquares[player],destination,b.nOccupiedSquares[player])
        b.nOccupiedSquares[player]+=1
        b.squares[destination][player]=(b.squares[destination][player]>>3)+2-gF
        b.shootToShoot+=(b.squareType[destination]==1)
        if(b.squares[destination][b.occupant[destination]]&1):
            killGodfather(b,b.occupant[destination])
        else:
            b.nSoldiers[b.occupant[destination]]-=1
            otherPlayer=b.occupant[destination]
            remove(b.occupiedSquares[otherPlayer],destination,b.nOccupiedSquares[otherPlayer])
            b.nOccupiedSquares[otherPlayer]-=1
            b.squares[destination][otherPlayer]=0
            
        if gF:
            b.godfatherLocation[player]=destination
        b.occupant[destination]=player
        return

    if not (b.hostage[destination]&4):
        otherPlayer=b.hostage[destination]
        b.hostage[destination]=4
        if(b.squares[destination][player]==1):
            insert(b.occupiedSquares[player],destination,b.nOccupiedSquares[player])
            b.nOccupiedSquares[player]+=1
        b.squares[destination][player]=b.squares[destination][player]+2-gF
        b.shootToShoot+=(b.squareType[destination]==1)
        if b.squares[destination][otherPlayer]&8:
            killGodfather(b,otherPlayer)
        else:
            b.nSoldiers[otherPlayer]-=1
            b.squares[destination][otherPlayer]=0
            remove(b.hostageSquares[otherPlayer],destination,b.nHostageSquares[otherPlayer])
            b.nHostageSquares[otherPlayer]-=1
        if gF:
            b.godfatherLocation[player]=destination
        return

    if (b.occupant[destination]==player):
        if(b.squares[destination][player]==1):
            insert(b.occupiedSquares[player],destination,b.nOccupiedSquares[player])
            b.nOccupiedSquares[player]+=1
        b.squares[destination][player]+=2-gF
        if gF:
            b.godfatherLocation[player]=destination
        b.shootToShoot+=(b.squareType[destination]==1)
        return     

    if(b.squares[destination][b.occupant[destination]]<=2):
        otherPlayer=b.occupant[destination]
        if(b.godfatherLocation[otherPlayer]!=destination):
            remove(b.occupiedSquares[otherPlayer],destination,b.nOccupiedSquares[otherPlayer])
            b.nOccupiedSquares[otherPlayer]-=1
            insert(b.hostageSquares[otherPlayer],destination,b.nHostageSquares[otherPlayer])
            b.nHostageSquares[otherPlayer]+=1
        b.squares[destination][otherPlayer]=b.squares[destination][otherPlayer]<<3
        b.hostage[destination]=b.occupant[destination]
        b.occupant[destination]=player
        b.squares[destination][player]=2-gF
        if gF:
            b.godfatherLocation[player]=destination
        else:
            insert(b.occupiedSquares[player],destination,b.nOccupiedSquares[player])
            b.nOccupiedSquares[player]+=1
        b.shootToShoot+=(b.squareType[destination]==1)
        return

    if gF:
        killGodfather(b,player)
        b.shootToShoot=0
        b.diceToThrow=2
        b.playerToPlay=b.playingOrder[b.playerToPlay]
    else:
        b.nSoldiers[player]-=1

cdef void nextPlayer(BoardState *b) nogil:
    b.playerToPlay=b.playingOrder[b.playerToPlay]

cdef void resolveShoot(BoardState *b, unsigned int player, unsigned int s) nogil:
    
    if b.squareType[s]==2:
        return


    cdef unsigned int s2=s+14
    cdef unsigned int killGodfather1=4

    if (b.squareType[s]==3):
        if not (b.occupant[s]&4) and (b.occupant[s] != player) :
            if b.squares[s][b.occupant[s]]&1:
                killGodfather(b,b.occupant[s])
            else:
                b.nSoldiers[b.occupant[s]]-=b.squares[s][b.occupant[s]]>>1
                b.squares[s][b.occupant[s]]=0
                remove(b.occupiedSquares[b.occupant[s]],s,b.nOccupiedSquares[b.occupant[s]])
                b.nOccupiedSquares[b.occupant[s]]-=1
        if not (b.hostage[s]&4):
            if (b.hostage[s]==player):
                b.occupant[s]=player
                if(b.godfatherLocation[player]!=s):
                    insert(b.occupiedSquares[player],s,b.nOccupiedSquares[player])
                    b.nOccupiedSquares[player]+=1
                    remove(b.hostageSquares[player],s,b.nHostageSquares[player])
                    b.nHostageSquares[player]-=1
                b.squares[s][player]=b.squares[s][player]>>3
                b.hostage[s]=4
            else:
                if(b.squares[s][b.hostage[s]]&8):
                    killGodfather(b,b.hostage[s])
                else:
                    b.nSoldiers[b.hostage[s]]-=1
                    remove(b.hostageSquares[b.hostage[s]],s,b.nHostageSquares[b.hostage[s]])
                    b.nHostageSquares[b.hostage[s]]-=1
                b.squares[s][b.hostage[s]]=0
                b.occupant[s]=4
                b.hostage[s]=4

        else:
            if not(b.occupant[s]==player):
                b.occupant[s]=4

        if not (b.occupant[s2]&4) and (b.occupant[s2] != player) :
            if b.squares[s2][b.occupant[s2]]&1:
                killGodfather(b,b.occupant[s2])
            else:
                b.nSoldiers[b.occupant[s2]]-=b.squares[s2][b.occupant[s2]]>>1
                b.squares[s2][b.occupant[s2]]=0
                remove(b.occupiedSquares[b.occupant[s2]],s2,b.nOccupiedSquares[b.occupant[s2]])
                b.nOccupiedSquares[b.occupant[s2]]-=1
        if not (b.hostage[s2]&4):
            if (b.hostage[s2]==player):
                b.occupant[s2]=player
                if(b.godfatherLocation[player]!=s2):
                    insert(b.occupiedSquares[player],s2,b.nOccupiedSquares[player])
                    b.nOccupiedSquares[player]+=1
                    remove(b.hostageSquares[player],s2,b.nHostageSquares[player])
                    b.nHostageSquares[player]-=1
                b.squares[s2][player]=b.squares[s2][player]>>3
                b.hostage[s2]=4
            else:
                if(b.squares[s2][b.hostage[s2]]&8):
                    killGodfather(b,b.hostage[s2])
                else:
                    b.nSoldiers[b.hostage[s2]]-=1
                    remove(b.hostageSquares[b.hostage[s2]],s2,b.nHostageSquares[b.hostage[s2]])
                    b.nHostageSquares[b.hostage[s2]]-=1
                b.squares[s2][b.hostage[s2]]=0
                b.occupant[s2]=4
                b.hostage[s2]=4

        else:
            if not(b.occupant[s2]==player):
                b.occupant[s2]=4 

        return



    if not (b.occupant[s]&4):
        if not(b.hostage[s]&4):
            if(b.hostage[s]==player):
                b.hostage[s]=4
                b.squares[s][player]=b.squares[s][player]>>3
                if(b.godfatherLocation[player] != s):
                    remove(b.hostageSquares[player],s,b.nHostageSquares[player])
                    b.nHostageSquares[player]-=1
                    insert(b.occupiedSquares[player],s,b.nOccupiedSquares[player])
                    b.nOccupiedSquares[player]+=1
                if(b.squares[s][b.occupant[s]]==1):
                    killGodfather1=b.occupant[s]
                else:
                    b.squares[s][b.occupant[s]]=0
                    b.nSoldiers[b.occupant[s]]-=1
                    remove(b.occupiedSquares[b.occupant[s]],s,b.nOccupiedSquares[b.occupant[s]])
                    b.nOccupiedSquares[b.occupant[s]]-=1
                b.occupant[s]=player
            else:
                if b.squares[s][b.hostage[s]]&8:
                    killGodfather1=b.hostage[s]
                else:
                    b.squares[s][b.hostage[s]]=0
                    b.nSoldiers[b.hostage[s]]-=1
                    remove(b.hostageSquares[b.hostage[s]],s,b.nHostageSquares[b.hostage[s]])
                    b.nHostageSquares[b.hostage[s]]-=1
                    b.hostage[s]=4
        else:
            if(b.occupant[s]!=player):
                if(b.squares[s][b.occupant[s]]==1):
                    killGodftaher1=b.occupant[s]
                else:
                    b.squares[s][b.occupant[s]]-=2
                    b.nSoldiers[b.occupant[s]]-=1
                    if not(b.squares[s][b.occupant[s]]&6):
                        remove(b.occupiedSquares[b.occupant[s]],s,b.nOccupiedSquares[b.occupant[s]])
                        b.nOccupiedSquares[b.occupant[s]]-=1
                    if not (b.squares[s][b.occupant[s]]):
                        b.occupant[s]=4

    if not (b.occupant[s2]&4):
        if not(b.hostage[s2]&4):
            if(b.hostage[s2]==player):
                b.hostage[s2]=4
                b.squares[s2][player]=b.squares[s2][player]>>3
                if(b.godfatherLocation[player] != s2):
                    remove(b.hostageSquares[player],s2,b.nHostageSquares[player])
                    b.nHostageSquares[player]-=1
                    insert(b.occupiedSquares[player],s2,b.nOccupiedSquares[player])
                    b.nOccupiedSquares[player]+=1
                if(b.squares[s2][b.occupant[s2]]&1):
                    killGodfather(b,b.occupant[s2])
                else:
                    b.squares[s2][b.occupant[s2]]=0
                    b.nSoldiers[b.occupant[s2]]-=1
                    remove(b.occupiedSquares[b.occupant[s2]],s2,b.nOccupiedSquares[b.occupant[s2]])
                    b.nOccupiedSquares[b.occupant[s2]]-=1
                b.occupant[s2]=player
            else:
                if b.squares[s2][b.hostage[s2]]&8:
                    killGodfather(b,b.hostage[s2])
                else:
                    b.squares[s2][b.hostage[s2]]=0
                    b.nSoldiers[b.hostage[s2]]-=1
                    remove(b.hostageSquares[b.hostage[s2]],s2,b.nHostageSquares[b.hostage[s2]])
                    b.nHostageSquares[b.hostage[s2]]-=1
                    b.hostage[s2]=4
        else:
            if(b.occupant[s2]!=player):
                if(b.squares[s2][b.occupant[s2]]==1):
                    killGodfather(b,b.occupant[s2])
                else:
                    b.squares[s2][b.occupant[s2]]-=2
                    b.nSoldiers[b.occupant[s2]]-=1
                    if not(b.squares[s2][b.occupant[s2]]&6):
                        remove(b.occupiedSquares[b.occupant[s2]],s2,b.nOccupiedSquares[b.occupant[s2]])
                        b.nOccupiedSquares[b.occupant[s2]]-=1
                    if not (b.squares[s2][b.occupant[s2]]):
                        b.occupant[s2]=4

   

    

    if not (killGodfather1&4):
        killGodfather(b,killGodfather1)



    
