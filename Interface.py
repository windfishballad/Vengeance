import numpy as np
import math
import gameLogic


def Representation:
    
    
        
    
            def __init__(self):
            def __init__(self,board):
        
        self.squares_view[:,:]=0
        self.hostage_view[:]=4
        self.godfatherLocation_view[:]=0
        self.occupants_view[:]=4
        self.nSoldiers_view[:]=0
        for p in board.players:
            self.squares[0][player]=(p.base.occupants[0] is not None)+(np.sum(np.array([(base.occupants[i] is not None) for i in range(8)]))<<1)
            self.nSoldiers[player]+=self.squares[0][player]>>1

        for s in board.squares:
            if (s.occupyingPlayer()[0] is not None):
                for man in s.occupants[0:2]:
                    if man is not None:
                        if man.isGodfather:
                            self.squares[s.number+1][man.player.number]+=1
                            self.godfatherLocation[man.player.number]=s.number+1
                        else:
                            self.squares[s.number+1][man.player.number]+=2
                            self.nSoldiers[man.player.number]+=1
                if s.occupants[-1] is not None:
                    if s.occupants[-1].isGodfather:
                        self.squares[s.number+1][s.occupants[-1].player.number]+=8
                        self.godfatherLocation[s.occupants[-1].player.number]=s.number+1
                    else:
                        self.squares[s.number+1][s.occupants[-1].player.number]+=16
                        self.nSoldiers[s.occupants[-1].player.number]+=1
            
        self.shootToShoot=board.shootToShoot
        self.diceToThrow=board.diceToThrow
        self.playerToPlay=board.playerToPlay
        
        for p in len(board.players):
            self.nextToPlay[board.players[p].number]=board.players[(p+1)%len(p)].number
        



















