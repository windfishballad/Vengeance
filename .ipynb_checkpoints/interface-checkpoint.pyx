import numpy as np
cimport cython
import zlib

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
    
    
    def __eq__(self,other):
        return self.equal(other)
    
    def equal(self,representation other):
        return gameLogic.isSame(&self.b,&other.b)
    
    def __hash__(self):
        return zlib.adler32(bytes(np.array(self.b.squares)))
    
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
        
        self.printLegalMoves(dice,nDice)
        self.printLegalMovesDumb(dice,nDice)
        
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
                print('Duplicate entries :')+boardDic[movable]+'||'+myMove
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
                print('Missing entry :')+myMove
                print(movable.b)
        
            movable=self.copy()
        
        for i in range(nMoves):
            print(i)
            myMove=str(moves[i][0]&1)+' from '+str((moves[i][0]&62)>>1) + ' by '+str((moves[i][0]&960)>>6)
            movable.applyMove(moves[i][0])
            if(moves[i][1]):
                #print('Trying 2')
                myMove=myMove+ ';' +str(moves[i][1]&1)+' from '+str((moves[i][1]&62)>>1) + ' by '+str((moves[i][1]&960)>>6)
                movable.applyMove(moves[i][1])
                #print('2 passed')
            if(movable not in boardDic2):
                allGood=False
                print('Illegal move :')+myMove
            movable=self.copy()
        
        if(allGood):
            print("All good at this move")
        
        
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