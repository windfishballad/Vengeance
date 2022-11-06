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
        

        cdef void killGodfather(BoardState *b, size_t *player) nogil:
    cdef size_t i,j
    cdef unsigned char state
    cdef size_t otherplayer

    b.godfatherLocation[player]=32
    b.base[player]=7
    b.nSoldiers[player]=3

    for i in range(1,29):
            if (b.occupants[i]==player):
                for j in range(3):
                    otherplayer=(player + j)&3
                    if(b.hostage[i]==otherPlayer):
                        b.squares[i][otherplayer]=squares[i][otherplayer]>>3
                        b.occupant[i]=otherPlayer
                        b.hostage[i]=4
                    b.squares[i][player]=0
            if(b.hostage[i]==player):
                b.hostage[i]=4
                b.squares[i][player]=0














cdef void applyMove(BoardState *b, size_t player, short m) nogil:
    cdef const short origin=(62 & m)>>1 
    cdef const short destination=customMod(((960&m)>>6)+origin) 
    cdef size_t i
    cdef const char gF=(1&m)
    b.squares[origin][player]-=2-gF
    if (not (b.nSoldiers[player]>>3)) and (customMod(destination-origin)>customMod(destination-baseLocation[player])):
        b.nSoldiers[player]+=1
        b.squares[player][0]+=2

    if not b.squares[origin][player]:
        if (b.squares[hostage]&4):
            b.occupant[origin]=4
        else:
            b.occupant[origin]=b.hostage[origin]
            b.hostage[origin]=0
            b.squares[origin][b.occupant[origin]]=b.squares[origin][b.occupant[origin]]>>3


    if (b.occupant[destination]&4):
        b.occupant[destination]=player
        b.squares[destination][player]=2-gF
        if gF:
            b.godfatherLocation[player]=destination
        b.shootToShoot+=b.squareType[destination]&1
        return



    if(b.hostage[destination]==player):
        b.hostage[destination]==4
        b.squares[destination][player]=(b.squares[destination][player]>>3)+2-gF
        b.shootToShoot+=b.squareType[destination]&1
        if(b.squares[destination][b.occupant[destination]]&1):
            killGodfather(*b,b.ocuppant[destination])
        else:
            b.nSoldiers[b.occupant[destination]]-=1
        if gF:
            b.godfatherLocation[player]=destination
        b.occupant[destination]=player
        return

    if(b.hostage[destination]&3):
        b.hostage[destination]=4
        b.squares[destination][player]=(b.squares[destination][player]>>3)+2-gF
        b.shootToShoot+=b.squareType[destination]&1
        if b.squares[destination][b.hostage[destination]]&8:
            killGodfather(*b,b.hostage[destination])
        else:
            b.nSoldiers[b.hostage[destination]]-=1
        if gF:
            b.godfatherLocation[player]=destination
        return

    if (b.occupant[destination]==player):
        b.squares[destination][player]+=2-gF
        if gF:
            b.godfatherLocation[player]=destination
        b.shootToShoot+=b.squareType[destination]&1
        return     

    if(b.squares[b.occupant[destination]]<=2):
        b.squares[b.occupant][destination]=b.squares[b.occupant][destination]<<3
        b.hostage[destination]=b.occupant[destination]
        b.occupant[destination]=player
        b.squares[destination][player]=2-gF
        if gF:
            b.godfatherLocation[player]=destination
        b.shootToShoot+=b.squareType[destination]&1
        return

    if gF:
        killGodfather(*b,player)
    else:
        b.nSoldiers[player]-=1




cdef void resolveShoot(BoardState *b, size_t player, size_t s) nogil:

    if b.squareType[s]==2:
        return


    cdef const size_t s2=s+14
    cdef char killGodfather1=4

    if (b.squareType[s]==3):
        if not (b.occupant[s]&4) and (b.occupant[s] != player) :
            if b.squares[s][b.occupant[s]]&1:
                killGodfather(*b,b.occupant[s])
            else:
                b.nSoldiers[b.occupant[s]]-=b.squares[s][b.occupant[s]]>>1
                b.squares[s][b.occupant[s]]=0

        if not (b.hostage[s]&4):
            if (b.hostage[s]==player):
                b.occupant[s]=player
                b.occupant[s][player]=b.occupant[s][player]>>3
                b.hostage[s]=4
            else:
                if(b.squares[s][b.hostage[s]]&8):
                    killGodfather(*b,b.hostage[s])
                else:
                    b.nSoldiers[s]-=1
                b.squares[s][b.hostage[s]]=0
                b.occupant[s]=4
                b.hostage[s]=4

        else:
            if not(b.occupant[s]==player):
                b.occupant[s]=4


        if not (b.occupant[s2]&4) and (b.occupant[s2] != player) :
            if b.squares[s2][b.occupant[s2]]&1:
                killGodfather(*b,b.occupant[s2])
            else:
                b.nSoldiers[b.occupant[s2]]-=b.squares[s2][b.occupant[s2]]>>1
                b.squares[s2][b.occupant[s2]]=0

        if not (b.hostage[s2]&4):
            if (b.hostage[s2]==player):
                b.occupant[s2]=player
                b.occupant[s2][player]=b.occupant[s2][player]>>3
                b.hostage[s2]=4
            else:
                if(b.squares[s2][b.hostage[s2]]&8):
                    killGodfather(*b,b.hostage[s2])
                else:
                    b.nSoldiers[s2]-=1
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
                    if(b.squares[b.occupant[s]]&1):
                        killGodfather1=b.occupant[s]
                    else:
                        b.squares[b.occupant[s]]=0
                        b.nSoldiers[b.occupant[s]]-=1
                    b.occupant[s]=player
                else:
                    if b.squares[s][b.hostage[s]]&8:
                        killGodfather1=b.hostage[s]
                    else:
                        b.squares[s][b.hostage[s]]=0
                        b.nSoldiers[b.hostage[s]]-=1
            else:
                if(b.occupant[s]!=player):
                    if(b.squares[s][b.occupant[s]&1]):
                        killGodftaher1=b.occupant[s]
                    else:
                        b.squares[s][b.occupant[s]]-=2
                        b.nSoldiers[b.occupant[s]]-=1
                        if not (b.squares[s][b.occupant[s]]):
                            b.occupant[s]=4

            if not (b.occupant[s2]&4):
                if not(b.hostage[s2]&4):
                    if(b.hostage[s2]==player):
                        b.hostage[s2]=4
                        if(b.squares[b.occupant[s2]]&1):
                            killGodfather(*b,b.occupant[s2])
                        else:
                            b.squares[b.occupant[s2]]=0
                            b.nSoldiers[b.occupant[s2]]-=1
                        b.occupant[s]=player
                    else:
                        if b.squares[s][b.hostage[s]]&8:
                            killGodfather(*b,b.occupant[s2])
                        else:
                            b.squares[s][b.hostage[s]]=0
                            b.nSoldiers[b.hostage[s]]-=1
            else:
                if(b.occupant[s]!=player):
                    if(b.squares[s][b.occupant[s]&1]):
                        killGodfather(*b,b.occupant[s2])
                    else:
                        b.squares[s][b.occupant[s]]-=2
                        b.nSoldiers[b.occupant[s]]-=1
                        if not (b.squares[s][b.occupant[s]]):
                            b.occupant[s]=4


        if not (killGodfather1&4):
            killGodfather(*b,killGodfather1)

