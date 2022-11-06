import numpy as np
import gameLogicData as gl

class basicIA():

    soldiersMappingProtectedGFWinZone={0:-100,1:-5,2:0,3:0.5,4:0.75,5:0.85,6:0.90,7:0.95,8:1.00}
    soldiersMapping={0:-100,1:-10,2:0,3:5,4:8,5:10,6:11,7:11.5,8:12}
    
    
                     
    def selectMoves(self,V,dice,proba,isBlue):
        if V.isWon(dice):
            for s in range(22,28):
                if V.state[s,0]:
                    return [Move(s,28-s,True,False)]


        myMoves=V.buildLegalMoves(dice)
        if not myMoves:
            return []
        m=myMoves.pop()
        select=[[m,self.score(V,m,proba,isBlue)]]
        for m in myMoves:
            score=self.score(V,m,proba)
            if score>select[0][1]:
                select=[[m,score]]
            else:
                if score==select[0][1]:
                    select.append([m,score])

        if len(select)==1:
            return select[0][0]

        u=int(len(select)*np.random.uniform())
        return select[u][0]
    
    def score(self,V,m,proba,isBlue):
        bonus=0
        newV=V.copy()
        shootValue=self.decideShoot(V,proba,isBlue)
        for move in m:
            moveEnd=(move.start+move.moves)%28
            if V.squareTypes[moveEnd,1]:
                bonus=bonus+shoootValue[1]
            for p in V.otherPlayers[0]:
                if newV.state[moveEnd,p+4]:
                    bonus=bonus+6
                if newV.state[moveEnd,p+5]:
                    bonus=bonus+1
            newV=newV.applyMove(move)
        return [self.evaluation(V)+bonus,shootValue[0]]
        

    def evaluation(self,V):
        
        n=V.godfatherPosition(0)
        nSold=V.nSoldiers(0)
        distanceToWin=max(0,22-n)
        myEval=-distanceToWin+(distanceToWin==0)*15
        godFatherProtected=(n==-1) or V.state[n,1]
        if not godFatherProtected:
            myEval=myEval-20
        if (distanceToWin==0) and godFatherProtected:
            myEval=myEval+self.soldiersMappingProtectedGFWinZone[nSold]
        else:
            myEval=myEval+self.soldiersMapping[nSold]
        if n>=0 and V.squareTypes[n,0]:
            myEval=myEval+2
        if n>=0 and V.squareTypes[n,2]:
            myEval=myEval-2
        if n>=0 and V.
        
        return myEval
    
    def decideShoot(self,V,proba,isBlue):

        myProbas=np.zeros((14,2))
        if isBlue:
            for i in range(14):
                myProbas[i,0]=proba[(3+i)%14]
                myProbas[i,1]=proba[(10-i)%14]
        else:
            for i in range(14):
                myProbas[i,0]=proba[(10+i)%14]
                myProbas[i,1]=proba[(3-i)%14]

        shootVal=np.array([self.shootValue(V,s) + self.shootValue(V,s+14) for s in range(14)])
        valNormal=np.dot(myProbas[:,0],shootVal)
        valReverse=np.dot(myProbas[:,1],shootVal)
        indic=(valReverse > valNormal)
        return [indic,(1-indic)*valNormal + indic * valReverse]


    def shootValue(self,V,s):
        if V.squareTypes[s,0]:
            return 0
        if V.squareTypes[s,2]:
            return 6*np.sum(V.state[s,[15,19,30,34,45,49]])+np.sum(V.state[s,[16,17,18,20,31,32,33,35,46,47,48,50]])+12*np.sum(V.state[s,4])+2*np.sum(V.state[s,5])
        return 6*np.sum(np.logical_and(V.state[s,[15,30,45]],np.logical_not(np.logical_or(V.state[s,[16,31,46]],V.state[s,[20,35,50]]))))+6*np.sum(V.state[s,[19,34,49]])+np.sum(np.logicalV.state[s,[16,31,46]])
        
class Player:

    def selectMoves(self,info,dice,proba):
        return

    def decideShoot(self,info,proba):
        return

class BasicPlayer(Player):

    def selectMoves(self,info,dice,proba):
        return basicIA.selectMoves(info.returnVBoard(),dice,proba,not info.state[60,0])

    def decideShoot(self,info,proba):
        return basicIA.decideShoot(info.returnVBoard(),proba, not info.state[60,0])[0]

    
