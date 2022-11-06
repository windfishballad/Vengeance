import numpy as np
import zlib


class shootProba:
    def __init(self,proba):
        self.proba=proba
        self.cumProba=np.cumsum(self.proba)
        self.mProba=np.flip(proba)
        self.mCumProba=np.cumsum(self.mProba)

    def realisation(self,uniformVector,player,isReverse):
        if not isReverse:
            return np.searchsorted(self.cumProba,uniformVector)
        else:
            return np.searhsorted(self.mCumProba,uniformVector)
        


class VBoard:

    baseState=np.concatenate((np.zeros((28,6),dtype=np.bool),np.full((28,4),True),np.zeros((28,5),dtype=np.bool)),axis=1)
    otherPlayers={0:np.array([15,30,45]),1:np.array([0,30,45]),2:np.array([0,30,45]),3:np.array([0,15,30])}

    i={0:0,1:15,2:30,3:45}
    j={0:0,15:1,30:2,45:3}
    squareTypes=np.zeros((28,3))
    for k in range(4):
        squareTypes[7*k+1,0]=True
        squareTypes[7*k+2,1]=True
        squareTypes[7*k+4,2]=True
        squareTypes[7*k+6,1]=True
        
    #[0] True for safe
    #[1] True for shoot
    #[2] True for Danger
    def __hash__(self):
        return zlib.adler32(self.state.tostring())
    
    def __eq__(self,other):
        #return np.logical_and.reduce(np.logical_not(np.logical_xor(self.state,other.state)),axis=None)
        return np.logical_and.reduce(np.equal(self.state,other.state),axis=(0,1))
    
    
    def newGame():
        player=np.concatenate((np.zeros((28,6),dtype=np.bool),np.full((28,9),True)),axis=1)
        return VBoard(np.concatenate((player,player,player,player),axis=1))
    

#[i,15*player+0]: 0 if non-hostage gofather on case i, 0 otherwise
#[i, 15*player + 1]: 1 if at least one normal non-hostage man on i, 0 otherwise
#[i, 15*player + 2]: 1 if at least two normal non-hostage man on i, 0 otherwise
#[i, 15*player + 3]: 1 if at least three normal non-hostage man on i, 0 otherwise
#[i, 15*player + 4]: 1 if godfather hostage on i
#[i, 15*player + 5]: 1 if normal man hostage on i
#[i, 15*player + 6]: 1 if godfather in base
#[i, 15*player+7:15*player+15]: 1 if at least i men in the base



    def __init__(self,state):
        self.state=state

    def copy(self):
        return VBoard(np.copy(self.state))

    
    def nextPlayer(self,extraInfoVector):
        if extraInfoVector[1]:
            rowState=np.concatenate((self.state[7:28,:],self.state[0:7,:]),axis=0)
            return VBoard(np.concatenate((rowState[:,15:60],rowState[:,0:15]),axis=1))
        if extraInfoVector[2]:
            rowState=np.concatenate((self.state[14:28,:],self.state[0:14,:]),axis=0)
            return VBoard(np.concatenate((rowState[:,30:60],rowState[:,0:30]),axis=1))
        rowState=np.concatenate((self.state[21:28,:],self.state[0:21,:]),axis=0)
        return VBoard(np.concatenate((rowState[:,45:60],rowState[:,0:45]),axis=1))
    
    
    def isGodfatherProtected(self,player):
        return np.logical_and.reduce(np.logical_and(self.state[:,VBoard.i[player]],self.state[:,VBoard.i[player]+1]))
    
    def isWon(self,dice):
        won=False
        for a in dice:
            won=np.logical_or(won,np.logical_and(self.state[28-a,0],self.state[28-a,1]))
        return won
    
    def presence(self,player):
        return np.logical_or(self.state[:,self.i[player]+0],self.state[:,self.i[player]+1]).reshape((28,1))
    
    
    def undoHostages(self,player):
        isHere=self.presence(player)
        l=self.otherPlayers[player]
        self.state[:,l]=np.logical_or(self.state[:,l],np.logical_and(isHere,self.state[:,l+4]))
        self.state[:,l+4]=np.logical_and(self.state[:,l+4],np.logical_not(isHere))
        self.state[:,l+1]=np.logical_or(self.state[:,l+1],np.logical_and(isHere,self.state[:,l+5]))
        self.state[:,l+5]=np.logical_and(self.state[:,l+5],np.logical_not(isHere))

    def unHostage(self,player,square):
        if (self.state[square,self.i[player]+4] or self.state[square,self.i[player]+5]):
            self.state[square,self.i[player]:self.i[player]+2]=self.state[square,self.i[player]+4:self.i[player]+6]
            self.state[square,self.i[player]+4:self.i[player]+6]=False
        

    def killGodfather(self,player):
        self.undoHostages(player)
        self.state[:,self.i[player]:self.i[player]+15]=self.baseState
        
    def applyShoot(self,shoot):
        self.resolveShoot(shoot)
        self.resolveShoot(14+shoot)

    
    def resolveShoot(self,shoot):
        if self.squareTypes[shoot,0]:
            return
        if self.squareTypes[shoot,2]:
            self.unHostage(0,shoot)
            for l in VBoard.otherPlayers[0]:
                if(self.state[shoot,l] or self.state[shoot,l+4]):
                    self.killGodfather(self.j[l])
                else:
                    self.state[shoot,l+1:l+6]=False
            return
        
        self.state[shoot,4]=False
        self.state[shoot,5]=False
        for l in self.otherPlayers[0]:
            if(self.state[shoot,l+4]):
                self.killGodfather(self.j[l])
                return
            if(self.state[shoot,l+5]):
                self.state[shoot,l+5]=False
                return
        for l in self.otherPlayers[0]:
            for j in range(3,0,-1):
                if(self.state[shoot,l+j]):
                    self.state[shoot,l+j]=False
                    return
            if self.state[shoot,l]:
                self.killGodfather(self.j[l])
                return
    
    def removeMan(self,square):
        self.state[square,3]=False
        self.state[square,1:3]=self.state[square,2:4]
        if not (self.state[square,0] or self.state[square,1]):
            for l in range(1,4):
                self.unHostage(l,square)

    def removeGodfather(self,square):
        self.state[square,0]=False
        if not (self.state[square,1]):
              for l in range(1,4):
                self.unHostage(l,square)

    def addMan(self,square):
        self.unHostage(0,square)
        
        for p in range(1,4):
            if(self.state[square,self.i[p]+2] or (self.state[square,self.i[p]] and self.state[square,self.i[p]+1])):
               return
        
            if(self.state[square,self.i[p]+4]):
                self.killGodfather(p)
            if(self.state[square,self.i[p]+5]):
               self.state[square,self.i[p]+5]=False
            if(self.state[square,self.i[p]]):
               self.state[square,self.i[p]]=False
               self.state[square,self.i[p]+4]=not (self.state[square,0] or self.state[square,1])
               if(self.state[square,0] or self.state[square,1]):
                   self.killGodfather(p)
            if(self.state[square,self.i[p]+1]):
               self.state[square,self.i[p]+1]=False
               self.state[square,self.i[p]+5]=not (self.state[square,0] or self.state[square,1])
        self.state[square,2:4]=self.state[square,1:3]
        self.state[square,1]=True

    def addGodfather(self,square):

        for p in range(1,4):
            if(self.state[square,self.i[p]+2] or (self.state[square,self.i[p]] and self.state[square,self.i[p]+1])):
               self.killGodfather(0)
               return
            if(self.state[square,self.i[p]+4]):
                self.killGodfather(p)
            if(self.state[square,self.i[p]+5]):
               self.state[square,self.i[p]+5]=False
            if(self.state[square,self.i[p]]):
               self.state[square,self.i[p]]=False
               self.state[square,self.i[p]+4]=True
            if(self.state[square,self.i[p]+1]):
               self.state[square,self.i[p]+1]=False
               self.state[square,self.i[p]+5]=True
        self.state[square,0]=True

    def nSoldiers(self,player):
        return np.count_nonzero(self.state[:,self.i[player]+1:self.i[player]+4])+np.count_nonzero(self.state[:,self.i[player]+5])+np.count_nonzero(self.state[0,self.i[player]+7:self.i[player]+15])

    def godfatherPosition(self,player):
        if self.state[self.i[player],6]:
            return -1
        return np.sum(np.arange(28)*self.state[:,self.i[player]])

    def nHostages(self,player):
        return np.count_nonzero(self.state[:,self.i[player]+5])
    
    def isLegal(self,move,accessible):
        if self.fromBase:
            if move.godfather:
                return np.logical_and(self.state[7],accessible[move.end])
            else:
                return np.logical_and(self.state[8],accessible[move.end])
        
        if move.godfather:
            return np.logical_and(accessible[move.end],np.logical_and(self.state[move.start,1],self.state[move.start,2]))
        else:
            return np.logical_and(self.accessible(end),self.state[start,1])

    def applyMove(self,move):
        if move.fromBase:
            if move.godfather:
                self.addGodfather(move.moves-1)
                self.state[:,6]=False
            else:
                self.addMan(move.moves-1)
                self.state[:,7:14]=self.state[:,8:15]
                self.state[:,14]=False
        else:
            end=(move.start+move.moves)%28
            if move.godfather:
                self.removeGodfather(move.start)
                self.addGodfather(end)
            else:
                self.removeMan(move.start)
                self.addMan(end)
            if(move.start+move.moves)>27:
                if self.nSoldiers(0)<8:
                    self.state[:,8:15]=self.state[:,7:14]
                    self.state[:,7]=True


    def squaresWithTwoOthers(self):
        res=np.zeros(28,dtype=np.bool)
        for l in self.otherPlayers[0]:
            new=np.logical_or(self.state[:,l+4],self.state[:,l+5])
            new=np.logical_and(new,np.logical_not(np.logical_or(self.state[:,0],self.state[:,1])))
            res=np.logical_or(res,new)

        return res

    def accessibleSquares(self):
        res=np.logical_not(np.logical_or(self.state[:,3],np.logical_and(self.state[:,2],self.state[:,0])))
        otherRes=self.squaresWithTwoOthers()
        return np.logical_and(res,np.logical_not(otherRes))
        
        
            
        
    def legalMoves(self,moves,isOneDie):

        #legal moves with one move; k godfather moves, l men moves
        k=[]
        l=[]
        access=self.accessibleSquares()
        if self.state[0,6] and access[moves-1] and isOneDie:
            k.append(Move(-1,moves,True,True))
        if self.state[0,7] and access[moves-1]:
            l.append(Move(-1,moves,False,True))
        for s in range(28):
            if (self.state[s,0] and self.state[s,1] and access[(s+moves)%28] and isOneDie):
                k.append(Move(s,moves,True,False))
            if (self.state[s,1] and access[(s+moves)%28]):
                l.append(Move(s,moves,False,False))
        
        return [k,l]

    def buildLegalMoves(self,dice):
        myMoves=[]
        dic={}
        if(len(dice)==1):
            [k,l]=self.legalMoves(dice[0],True)
            for m in k:
                myMoves.append([m])
            for m in l:
                myMoves.append([m])
            return myMoves

        [k,l]=self.legalMoves(dice[0],True)
        for m in k:
            V=self.copy()
            V.applyMove(m)
            [newk,newl]=V.legalMoves(dice[1],True)
            for m2 in newl:
                
                myMoves.append([m,m2])
            if not newl:
                myMoves.append([m])
        for m in l:
            V=self.copy()
            V.applyMove(m)
            [newk,newl]=V.legalMoves(dice[1],True)
            for m2 in newk:
                myMoves.append([m,m2])
            for m2 in newl:
                if(self.state[m2.start,1] or self.state[m2.start,5] or m2.fromBase):
                    myMoves.append([m,m2])
            if (not newk) and (not newl):
                myMoves.append([m])

        if(dice[1]!=dice[0]):
            [k,l]=self.legalMoves(dice[1],True)
            for m in k:
                V=self.copy()
                V.applyMove(m)
                [newk,newl]=V.legalMoves(dice[0],True)
                for m2 in newl:
                    myMoves.append([m,m2])
                if not newl:
                    myMoves.append([m])
            for m in l:
                V=self.copy()
                V.applyMove(m)
                [newk,newl]=V.legalMoves(dice[0],True)
                for m2 in newk:
                    myMoves.append([m,m2])
                for m2 in newl:
                    if(self.state[m2.start,1] or self.state[m2.start,5]):
                        myMoves.append([m,m2])
                if (not newk) and (not newl):
                    myMoves.append([m,m2])

        [k,l]=self.legalMoves(dice[0]+dice[1],False)
        for m in l:
            myMoves.append([m])

        return myMoves

        
                     
            
        
        
    
class Move:
    
    def __init__(self,start,moves,godfather,fromBase):
        self.start=start
        self.moves=moves
        self.godfather=godfather
        self.fromBase=fromBase
    
    def display(self):
        print(self.__dict__)


class fullInfo:
    
    def __init__(self,state):
        self.state=state
    
    def create(V,extraInfoVector):
        return fullInfo(np.concatenate((V.state,np.array([extraInfoVector]*28,dtype=bool)),axis=1))

    def returnVBoard(self):
        return VBoard(self.state[:,0:60])

    def extraInfoVector(self):
        return self.state[0,60:70]
    
#ExtraInfoVector:
#[0]: 0 if blue/orange, 1 if yellow/green (due to anisotropy of shoots)
#[1]: 1 if next player to play is 1
#[2]: 1 if next player to play is 2
#[3]: 1 if next player to play is 3
#[4]: 1 if second player to play is 1
#[5]: 1 if second player to play is 2
#[6]: 1 if second player to play is 3
#[7]: 1 if one shoot to shoot
#[8]: 1 if another shoot to shoot
#[9]: 1 if one dice to throw
# If 7-8-9 are all 0 it is assumes that two dice are to be thrown
    


    def nextPlayer(self):
         extraVector=self.extraInfoVector()
         V=self.returnVBoard().copy()
         newV=V.nextPlayer(extraVector)
         newVector=np.zeros(10)
         newVector[0]=(extraVector[0] and extraVector[2]) or ((not extraVector[0]) and (extraVector[1] or extraVector[3]))
         newVector[1]=(extraVector[1] and extraVector[5]) or (extraVector[2] and extraVector[6])
         newVector[2]=(extraVector[1] and extraVector[6]) or (extraVector[3] and extraVector[4])
         newVector[3]=not (newVector[1] or newVector[2])
         newVector[4]=(extraVector[1] and newVector[2]) or (extraVector[2] and newVector[3])
         newVector[5]=(extraVector[1] and newVector[1]) or (extraVector[3] and newVector[3])
         newVector[6]=not (newVector[4] or newVector[5])
         return fullInfo.create(newV,newVector)

    def copy(self):
        V=self.returnVBoard()
        extra=self.extaInfoVector()
        return fullInfo.create(V.copy(),np.copy(extra))

    def applyShoot(self,i):
        newV=self.returnVBoard().copy()
        extra=np.copy(self.extraInfoVector())
        newV.applyShoot(i)
        if extra[8]:
            extra[8]=False
        else:
            extra[7]=False
        return fullInfo.create(newV,extra)

    def applyMove(self,moveList,wasDouble):
        V=self.returnVBoard().copy()
        extra=np.copy(self.extraInfoVector())
        for move in moveList:
            V.applyMove(move)
            if(V.squareTypes[(move.start+move.moves)%28,1]):
                extra[8]=extra[7]
                extra[7]=True
        if wasDouble:
            extra[9]=True
        return fullInfo.create(V,extra)
        
        

# Player 0 shoots on square i

        
 
