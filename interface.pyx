#cython: language_level=3


import numpy as np
cimport cython
import zlib
import time

cimport gameLogic

cdef class representation:
    
    cdef public gameLogic.BoardState b
    
    
    def newGame(self,playingOrder,playerToPlay):
        cdef unsigned int[:] playingOrder_view
        playingOrder_view=playingOrder
        cdef unsigned int myPlayingOrder[4]
        cdef unsigned int[:] myPlayingOrder_view=myPlayingOrder
        myPlayingOrder_view[:]=playingOrder_view
        gameLogic.newGame(&self.b, myPlayingOrder, playerToPlay)
    
    def mapFromBoard(self, B):
        
        cdef unsigned int myPlayingOrder[4]
        cdef unsigned int[:] myPlayingOrder_view=myPlayingOrder
        playOrder=np.array([0,1,2,3],dtype=np.uint32)
        cdef unsigned int[:] playOrder_view=playOrder
        myPlayingOrder_view[:]=playOrder_view
        
        gameLogic.newGame(&self.b,myPlayingOrder,0)
        self.b.shootToShoot=B.shootToShoot
        self.b.diceToThrow=B.diceToThrow
        self.b.playerToPlay=B.players[B.playerToPlay].number
        
        for a in range(len(B.players)):
            if(a<len(B.players)-1):
                self.b.playingOrder[B.players[a].number]=B.players[a+1].number
            else:
                self.b.playingOrder[B.players[a].number]=B.players[0].number
        
        for i in B.squares:
            s=B.squares[i]
            if (s.occupyingPlayer()[0] is not None):
                for j in s.occupants:
                    man=s.occupants[j]
                    if man is not None:
                        if(man.rank !=-1):
                            if man is not None:
                                if man.isGodfather:
                                    self.b.squares[s.number+1][man.player.number]+=1
                                else:
                                    self.b.squares[s.number+1][man.player.number]+=2
                        if (man.rank==-1):
                            if man.isGodfather:
                                self.b.squares[s.number+1][s.occupants[-1].player.number]+=8
                            else:
                                self.b.squares[s.number+1][s.occupants[-1].player.number]+=16
        
        for a in B.players:
            p=B.players[a]
            self.b.squares[0][p.number]=(p.base.occupants[0] is not None)+(np.sum(np.array([(p.base.occupants[i] is not None) for i in range(1,9)]))<<1)
            
        gameLogic.buildInfoFromSquares(&self.b)

    def mapToBoard(self, B):

        currentSoldier=[0,0,0,0]

        for s in B.squares:
            for i in range(-1, 3):
                B.squares[s].occupants[i] = None



        for q in B.players:

            p=B.players[q]

            for i in range(9):
                p.base.occupants[i] = None
            for i in range(8):
                p.deadPool.occupants[i] = None

            if self.b.godfatherLocation[p.number] != 32:
                s=B.squares[self.b.godfatherLocation[p.number]-1]
                s.add(p.godFather)
            else:
                p.base.add(p.godFather)



            for s in range(self.b.nHostageSquares[p.number]):
                if(self.b.hostageSquares[p.number][s]>0):
                    B.squares[self.b.hostageSquares[p.number][s]-1].add(p.soldiers[currentSoldier[p.number]])
                    currentSoldier[p.number]+=1


        for q in B.players:

            p=B.players[q]

            for s in range(self.b.nOccupiedSquares[p.number]):
                if self.b.occupiedSquares[p.number][s]>0:
                    for i in range((self.b.squares[self.b.occupiedSquares[p.number][s]][p.number]&6)>>1):
                        B.squares[self.b.occupiedSquares[p.number][s]-1].add(p.soldiers[currentSoldier[p.number]])
                        currentSoldier[p.number]+=1

            for n in range(self.b.nSoldiers[p.number]-currentSoldier[p.number]):
                p.base.add(p.soldiers[currentSoldier[p.number]])
                currentSoldier[p.number]+=1

            while currentSoldier[p.number]<8:
                p.soldiers[currentSoldier[p.number]].kill()
                currentSoldier[p.number]+=1









       
    def boardStateToNumpyArray(self,dice):
           dump=np.zeros(296,dtype=np.uint32)
           t=0
           for s in range(29):
               for p in range(4):
                   dump[t]=self.b.squares[s][p]
                   t+=1
           
           for p in range(4):
               dump[t]=self.b.godfatherLocation[p]
               t+=1
           
           for p in range(4):
               dump[t]=self.b.nOccupiedSquares[p]
               t+=1
           
           for p in range(4):
               for s in range(8):
                   dump[t]=self.b.occupiedSquares[p][s]
                   t+=1
           
           for p in range(4):
               dump[t]=self.b.nHostageSquares[p]
               t+=1
           
           for p in range(4):
               for s in range(8):
                   dump[t]=self.b.hostageSquares[p][s]
                   t+=1
           
           for p in range(4):
               dump[t]=self.b.nSoldiers[p]
               t+=1
           
           dump[t]=self.b.shootToShoot
           t+=1
           dump[t]=self.b.diceToThrow
           t+=1
           dump[t]=self.b.playerToPlay
           t+=1
           
           for p in range(4):
               dump[t]=self.b.playingOrder[p]
               t=t+1
           
           for s in range(29):
               dump[t]=self.b.occupant[s]
               t=t+1
           
           for s in range(29):
               dump[t]=self.b.hostage[s]
               t=t+1
           
           for s in range(29):
               dump[t]=self.b.squareType[s]
               t=t+1
           
           for p in range(4):
               dump[t]=self.b.baseLocation[p]
               t=t+1

           if(len(dice)>=1):
               dump[t]=dice[0]
               t+=1
           if(len(dice)>=2):
               dump[t]=dice[1]



           return dump
       
    def playerToPlay(self):
        return self.b.playerToPlay

    def playingOrder(self):
        return self.b.playingOrder

    def numpyArrayToBoardState(self,dump):



           t=0
           for s in range(29):
               for p in range(4):
                   self.b.squares[s][p]=dump[t]
                   t+=1
           
           for p in range(4):
               self.b.godfatherLocation[p]=dump[t]
               t+=1
           
           for p in range(4):
               self.b.nOccupiedSquares[p]=dump[t]
               t+=1
           
           for p in range(4):
               for s in range(8):
                   self.b.occupiedSquares[p][s]=dump[t]
                   t+=1
           
           for p in range(4):
               self.b.nHostageSquares[p]=dump[t]
               t+=1
           
           for p in range(4):
               for s in range(8):
                   self.b.hostageSquares[p][s]=dump[t]
                   t+=1
           
           for p in range(4):
               self.b.nSoldiers[p]=dump[t]
               t+=1
           
           self.b.shootToShoot=dump[t]
           t+=1
           self.b.diceToThrow=dump[t]
           t+=1
           self.b.playerToPlay=dump[t]
           t+=1
           
           for p in range(4):
               self.b.playingOrder[p]=dump[t]
               t=t+1
           
           for s in range(29):
               self.b.occupant[s]=dump[t]
               t=t+1
           
           for s in range(29):
               self.b.hostage[s]=dump[t]
               t=t+1
           
           for s in range(29):
               self.b.squareType[s]=dump[t]
               t=t+1
           
           for p in range(4):
               self.b.baseLocation[p]=dump[t]
               t=t+1

           if not gameLogic.checkConsistency(&self.b):
               print("Warning: loading inconsistent data")
               c = self.copy()

               gameLogic.buildInfoFromSquares(&self.b)
               if not gameLogic.checkConsistency(&self.b):
                   print('Something is off')

               print(self.b)
               print(c.b)
               c.b.squares[0][0]=29
               print(self.truEqual(c))


           return [dump[t],dump[t+1]]            
        
    def dumpBoardState(self,dice=[0,0],path='./dumps/GUI/'):
            dump=self.boardStateToNumpyArray(dice)
            name=str(zlib.adler32(bytes(dump)))
            np.savetxt(path+name+".csv",dump)
            return name+'.csv'
        
    def loadBoardState(self,fileName,path='./dumps/GUI/'):

        dump=np.loadtxt(fileName,dtype=np.uint32)

        return self.numpyArrayToBoardState(dump)

            
    
    
    def __eq__(self,other):
        return self.equal(other)
    
    def equal(self,representation other):
        return gameLogic.isAlmostSame(&self.b,&other.b)

    def truEqual(self, representation other):
        return gameLogic.isSame(&self.b,&other.b)
    
    def __hash__(self):
        return zlib.adler32(bytes(np.array([self.b.squares]))+bytes(self.b.playerToPlay)+bytes(self.b.shootToShoot)+bytes(self.b.diceToThrow))

    def resolveShoot(self, shoot):
        gameLogic.resolveShoot(&self.b,self.b.playerToPlay,shoot)
        
    def applyMove(self,move):
        gameLogic.applyMove(&self.b,self.b.playerToPlay,move)
    
    def nextPlayer(self):
        self.b.playerToPlay=self.b.playingOrder[self.b.playerToPlay]
    
    def printLegalMoves(self, dice, nDice):
        cdef unsigned int moves[200][2]
        cdef unsigned int myDice[2]
        cdef unsigned int[:] myDice_view=myDice
        cdef unsigned int[:] dice_view=dice
        myDice_view[:]=dice_view
        nMoves=gameLogic.legalMoveList(&self.b,moves,myDice,nDice,self.b.playerToPlay)
        res=str(nMoves)+'\n'
        for i in range(nMoves):
            res=res+str(moves[i][0]&1)+' from '+str((moves[i][0]&62)>>1) + ' by '+str((moves[i][0]&960)>>6)
            if moves[i][1]:
                res=res+' ; '+str(moves[i][1]&1)+' from '+str((moves[i][1]&62)>>1) + ' by '+str((moves[i][1]&960)>>6)
            res=res+'\n'
        print(res)
    
    def printLegalMovesDumb(self, dice, nDice):
        cdef unsigned int moves[200][2]
        cdef unsigned int myDice[2]
        cdef unsigned int[:] myDice_view=myDice
        cdef unsigned int[:] dice_view=dice
        myDice_view[:]=dice_view
        nMoves=gameLogic.legalMoveListDumb(&self.b,moves,myDice,nDice,self.b.playerToPlay)
        res=str(nMoves)+'\n'
        for i in range(nMoves):
            res=res+str(moves[i][0]&1)+' from '+str((moves[i][0]&62)>>1) + ' by '+str((moves[i][0]&960)>>6)
            if moves[i][1]:
                res=res+' ; '+str(moves[i][1]&1)+' from '+str((moves[i][1]&62)>>1) + ' by '+str((moves[i][1]&960)>>6)
            res=res+'\n'
        print(res)
    
    def testLegalMoves(self,dice,nDice):
        movable=self.copy()
        cdef unsigned int moves[200][2]
        cdef unsigned int moves2[200][2]
        cdef unsigned int myDice[2]
        cdef unsigned int[:] myDice_view=myDice
        cdef unsigned int[:] dice_view=dice
        myDice_view[:]=dice_view
        boardDic={}
        boardDic2={}
        allGood=True

        a=time.time()
        self.printLegalMoves(dice,nDice)
        b=time.time()
        print(b-a)
        a=time.time()
        self.printLegalMovesDumb(dice,nDice)
        b=time.time()
        print(b-a)
        
        nMoves=gameLogic.legalMoveList(&self.b,moves,myDice,nDice,self.b.playerToPlay)
        nMoves2=gameLogic.legalMoveListDumb(&self.b,moves2,myDice,nDice,self.b.playerToPlay)
        #nMoves=0
        #nMoves2=0
        
        for i in range(nMoves):
            #print(i)
            myMove=str(moves[i][0]&1)+' from '+str((moves[i][0]&62)>>1) + ' by '+str((moves[i][0]&960)>>6)
            #print(myMove)
            movable.applyMove(moves[i][0])
            #print('Passed')
            if(moves[i][1]):
                #print('Trying 2')
                myMove=myMove+ ';' +str(moves[i][1]&1)+' from '+str((moves[i][1]&62)>>1) + ' by '+str((moves[i][1]&960)>>6)
                movable.applyMove(moves[i][1])
                #print('2 passed')
            if(movable in boardDic):
                allGood=False
                print('Duplicate entries :'+boardDic[movable]+'||'+myMove)
            else:
                boardDic[movable]=myMove
            movable=self.copy()
        
        for i in range(nMoves2):
            #print(i)
            myMove=str(moves2[i][0]&1)+' from '+str((moves2[i][0]&62)>>1) + ' by '+str((moves2[i][0]&960)>>6)
            movable.applyMove(moves2[i][0])
            if(moves2[i][1]):
                #print('Trying 2')
                myMove=myMove+ ';'+str(moves2[i][1]&1)+' from '+str((moves2[i][1]&62)>>1) + ' by '+str((moves2[i][1]&960)>>6)
                movable.applyMove(moves2[i][1])
                #print('2 passed')
            boardDic2[movable]=myMove
            if(movable not in boardDic):
                allGood=False
                print('Missing entry :'+myMove)
                print(movable.b)
        
            movable=self.copy()
        
        for i in range(nMoves):
            #print(i)
            myMove=str(moves[i][0]&1)+' from '+str((moves[i][0]&62)>>1) + ' by '+str((moves[i][0]&960)>>6)
            movable.applyMove(moves[i][0])
            if(moves[i][1]):
                #print('Trying 2')
                myMove=myMove+ ';' +str(moves[i][1]&1)+' from '+str((moves[i][1]&62)>>1) + ' by '+str((moves[i][1]&960)>>6)
                movable.applyMove(moves[i][1])
                #print('2 passed')
            if(movable not in boardDic2):
                allGood=False
                print('Illegal move :'+myMove)
            movable=self.copy()
        
        if(allGood):
            print("All good at this move")
        else:
            self.dumpBoardState(dice,'./dumps/movegen/')
        
        
    def customMod(self,m):
        return gameLogic.customMod(m)
    
    def isWon(self, dice):
        cdef unsigned  int myDice[2]
        cdef unsigned int[:] myDice_view=myDice
        cdef unsigned int[:] dice_view=dice
        myDice_view[:]=dice_view
        return gameLogic.isWon(&self.b,myDice,self.b.playerToPlay)
    
    def isWonOneDice(self,dice):
        return gameLogic.isWon1Dice(&self.b,dice,self.b.playerToPlay)
    
    def legalMoves(self, dice, nDice):
        cdef unsigned int moves[200][2]
        cdef unsigned int myDice[2]
        cdef unsigned int[:] myDice_view=myDice
        cdef unsigned int[:] dice_view=dice
        myDice_view[:]=dice_view
        cdef unsigned int i
        #print(gameLogic.legalMoveList(&self.b,moves,myDice,nDice,self.b.playerToPlay))
        for i in range(1000000):
            nMoves=gameLogic.legalMoveList(&self.b,moves,myDice,nDice,self.b.playerToPlay)

    
    def legalMovesDumb(self, dice, nDice):
        cdef unsigned int moves[200][2]
        cdef unsigned int myDice[2]
        cdef unsigned int[:] myDice_view=myDice
        cdef unsigned int[:] dice_view=dice
        myDice_view[:]=dice_view
        cdef unsigned int i
        for i in range(1000000):
            nMoves=gameLogic.legalMoveListDumb(&self.b,moves,myDice,nDice,self.b.playerToPlay)

    
    def copy(self):
        cdef gameLogic.BoardState c
        c=self.b
        res=representation()
        res.b=c
        return res
