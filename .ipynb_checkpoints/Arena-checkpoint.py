import basicIA
import numpy as np
import gameLogicData as gl
import multiprocessing as mp

class Arena:

    def __init__(self):
        self.proba=proba
        self.distribution=np.cumsum(self.proba)/np.sum(self.poba)
    
    def playOneGame(self,players,order,isBlue,maxMoves):
        board=gl.VBoard.newGame()
        extraInfoVector=[isBlue,order[0]==1,order[0]==1,order[0]==3,order[1]==1,order[1]==2,order[1]==3,False,False,False]
        info=fullInfo.create(board,extraInfoVector)
        playing=True
        n=0
        gameState='throw2'
        whoPlays=0
        while playing and n<maxMoves:
            if gameState=='throw2':
                dice=self.throwDice(False)
                isDouble=(die[0]==dice[1])
                if V.isWon(dice):
                    return whoPlays
                move=players[whoPlays].selectMove(info,dice,self.proba)
                info=info.applyMove(move,isDouble)
                if info.state[60,7]:
                    gameState='shoot'
                else:
                    if isDouble:
                        gameState='throw1'
                    else:
                        gameState='throw2'
                        info=info.nextPlayer()
                        whoPlays=(whoPlays+1)%4
            if gameState=='shoot':
                isReverse=players[whoPlays].decideShoot(info,self.proba)
                self.createShoot(isReverse)
                
                
                

    def throwDice(self,isOne):
        if isOne:
            return [np.random.randint(7)]
        return [np.random.randint(7),np.random.randint(7)]

    def createShoot(self,isReverse):
        u=np.random.uniform()
        i=np.searchsorted(self.distribution,u)
        if isReverse:
            i=(-i-1)%14
        return i

    

    
