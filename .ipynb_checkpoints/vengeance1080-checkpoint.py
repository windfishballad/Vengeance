import math
import pygame as py
import numpy as np
from pygame  import gfxdraw
import interface
import sys
np.set_printoptions(threshold=sys.maxsize)
np.set_printoptions(linewidth=999999)

        


class Board():

    def storeState(board):
            l=[]
            for a in board.players:
                p=board.players[a]
                m=[]
                m.append([p.godFather.location,p.godFather.rank,p.godFather.hasMoved,p.godFather.prevLocation])
                for s in p.soldiers:
                    m.append([s.location,s.rank,s.hasMoved,s.prevLocation])
                l.append(m)
            return [l,board.shootToShoot,[board.active[0],board.active[1]]]

    def restoreState(board,boardState):
        l=boardState[0]
        board.shootToShoot=boardState[1]
        board.active=boardState[2]
        for s in board.squares:
            for i in range(-1,3):
                board.squares[s].occupants[i]=None
        for n in range(len(board.players)):
            m=l[n]
            p=board.players[n]
            
            for i in range(9):
                p.base.occupants[i]=None
            for i in range(8):
                p.deadPool.occupants[i]=None
                
            p.godFather.location=m[0][0]
            p.godFather.rank=m[0][1]
            p.godFather.hasMoved=m[0][2]
            p.godFather.prevLocation=m[0][3]
            p.godFather.location.occupants[p.godFather.rank]=p.godFather
            for k in range(len(p.soldiers)):
                     s=p.soldiers[k]
                     s.location=m[k+1][0]
                     s.rank=m[k+1][1]
                     s.hasMoved=m[k+1][2]
                     s.prevLocation=m[k+1][3]
                     s.location.occupants[s.rank]=s
            board.legalMoves=board.players[board.playerToPlay].legalMoves(board,board.effectiveDice())
            


    def representState(board):
        V=np.zeros((28,60),dtype=np.bool)
        currentPlayer=board.players[board.playerToPlay]
        for a in board.squares:
            s=board.squares[a]
            n=s.nOccupants()
            if n>0:
                
                p=s.occupyingPlayer()[0]
                
                squareNumber=(s.number-currentPlayer.baseLocation.number)%28
                occupant=(p.number-currentPlayer.number)%4
                if s.occupyingGodfather() is not None:
                    V[squareNumber,15*occupant]=True
                    if n>1:
                        V[squareNumber,15*occupant+1:15*occupant+n]=True
                else:
                    V[squareNumber,15*occupant+1:15*occupant+n+1]=True
                if s.hasHostage():
                    h=s.occupants[-1]
                    hostage=(h.player.number-currentPlayer.number)%4
                    if h.isGodfather:
                        V[squareNumber,15*hostage+4]=True
                    else:
                        V[squareNumber,15*hostage+5]=True
        for a in board.players:
            p=board.players[a]
            player=(p.number-currentPlayer.number)%4
            n=p.base.nSoldiers()
            if(n>0):
                V[:,15*player+7:15*player+7+n]=True
            if p.base.occupants[0] is not None:
                V[:,15*player+6]=True

        extraVector=np.zeros(10,dtype=np.bool)
        extraVector[0]=currentPlayer.number%2
        nextPlayer=(board.whoPlaysNext().number-currentPlayer.number)%4
        extraVector[nextPlayer]=True
        playerAfter=(board.whoPlaysAfter().number-currentPlayer.number)%4
        extraVector[3+playerAfter]=True
        if board.shootToShoot>0:
            extraVector[7]=True
        if board.shootToShoot>1:
            extraVector[8]=True
        if board.diceToThrow==1:
            extraVector[9]=True

        return gl.fullInfo.create(gl.VBoard(V),extraVector)
    
    class indicatorSprite(py.sprite.Sprite):
        def __init__(self,square,isGodfather,fromBase,board):
            self.square=square
            self.isGodfather=isGodfather
            self.fromBase=fromBase
            board.indicators.add(self)
            


    class pointSprite(py.sprite.Sprite):
        def __init__(self,pos):
            super().__init__()
            self.radius=1
            self.rect=py.Rect(pos,(1,1))

    white=(255,255,255)
    black=(0,0,0)
    rotation=2*math.pi/28
    green=(100,255,0)
    lightgreen=(150,255,0)
    green2=(0,150,0)
    yellow=(255,255,0)
    lightyellow=(255,255,100)
    yellow2=(255,255,200)
    blue=(0,0,255)
    lightblue=(50,50,255)
    blue2=(50,200,255)
    grey=(200,200,200)
    orange=(255,165,0)
    lightorange=(255,200,0)
    red=(255,0,0)
    
    colorMap={0:blue,1:yellow,2:orange,3:green}
    colorBox={False: white, True: blue2}
    
    baseDistribution=np.full(14,1/14)
    caseDict={0:'danger',1:'grey',2:'shoot',3:'base',4:'safe',5:'shoot',6:'grey'}

    class selectableButton(py.sprite.Sprite):

        def __init__(self,pos,selected):
            self.pos=pos
            self.selected=selected

        def onClick(self):
            self.selected=not self.selected

        def draw(self,display,board):
            py.draw.rect(display,board.black,self.pos+(5,5))
            if self.selected:
                py.draw.line(display,board.black,self.pos,(self.pos[0]+5,self.pos[0]+5))

    class button(py.sprite.Sprite):

        def __init__(self,text,pos,dim,font,color,isClickable,board):
            super().__init__()
            self.Surface=py.Surface(dim)
            self.isClickable=isClickable
            self.Surface.fill(color)
            py.draw.rect(self.Surface,board.black,(0,0)+dim,1)
            self.pos=pos
            self.rect=py.Rect(pos,dim)
            if isClickable:
                board.activeButtons.add(self)
                self.Surface.set_alpha(255)
            else:
                board.passiveButtons.add(self)
                self.Surface.set_alpha(127)
            txt_surface=font.render(text,True,board.black)
            height=txt_surface.get_height()
            width=txt_surface.get_width()
            self.Surface.blit(txt_surface,(int((dim[0]-width)/2),int((dim[1]-height)/2)))
            

        def activate(self,board):
            board.activeButtons.add(self)
            board.passiveButtons.remove(self)
            self.isClickable=True
            self.Surface.set_alpha(255)

        def deactivate(self,board):
            board.passiveButtons.add(self)
            board.activeButtons.remove(self)
            self.isClickable=False
            self.Surface.set_alpha(127)
            
        def update(self,board):
            board.gameDisplay.blit(self.Surface,self.pos)
            
    class textBox(py.sprite.Sprite):

               
        def __init__(self,text,pos,board,font,number):
            super().__init__()
            self.text=text
            self.pos=pos
            self.isActive=False
            self.font=font
            self.number=number

        def activate(self,board):
            self.isActive=True
            self.text=''
            board.activeTextBox.add(self)
            board.textBoxes.remove(self)
            
        def deactivate(self,board):
            self.isActive=False
            board.activeTextBox.remove(self)
            board.textBoxes.add(self)
            if len(self.text)==0:
                self.text='0'

        def update(self,board):
            self.rect=py.draw.rect(board.gameDisplay,board.colorBox[self.isActive],self.pos+(20,16))
            py.draw.rect(board.gameDisplay,board.black,self.pos+(20,15),1)
            txt_surface=self.font.render(self.text,True,board.black)
            width=(txt_surface.get_width())
            if self.isActive:
                txt_surface=self.font.render(self.text+board.tick,True,board.black)
            board.gameDisplay.blit(txt_surface,(self.rect.x+int((20-width)/2),self.rect.y+3))

        def reset(board):
            for box in board.textBoxes.sprites():
                box.text='1'
            for box in board.activeTextBox.sprites():
                box.text='1'
                box.deactivate()
    

            
    class Location():

        def hasHostage(self):
            if -1 in self.occupants.keys():
                return self.occupants[-1] is not None
            return False
    
        def remove(self,i):
            self.occupants[i]=None    
        
        def add(self,man):
            i=self.firstEmptyLocation()
            self.occupants[i]=man
            man.location=self
            man.rank=i
        
        def pos(self,rank):
            return self.posDict[rank]

        
    class deadPool(Location):
    
        baseMap=np.zeros(8)
        baseMap=[[int(33+26.425*i),150] for i in range(8)]
        
        modularity={0:[1,1],1:[0,1],2:[0,0],3:[1,0]}
      
        def __init__(self,player,board):
            self.player=player
            self.occupants={}
            for i in range(8):
                self.occupants[i]=None
            mod=self.modularity[player.number]
            self.posDict={}
            for i in range(8):
                myPosX=self.baseMap[i][0]-32*mod[0]+mod[0]*(board.res[0]-217)
                myPosY=(1-mod[1])*self.baseMap[i][1]+mod[1]*(board.res[1]-25)
                self.posDict[i]=(myPosX,myPosY)
                
        def add(self,man):
            i=self.firstEmptyLocation()
            self.occupants[i]=man
            man.location=self
            man.rank=i
        
        def firstEmptyLocation(self):
            for i in range(8):
                if self.occupants[i] is None:
                    return i
            return None
        
        def reVive(self):  
            for i in range(8):
                if self.occupants[7-i] is not None:
                    self.player.base.add(self.occupants[7-i])
                    self.occupants[7-i]=None
                    return

    class pseudoPlayer():
           def __init__(self,number,welcomeScreen):
               self.number=number
               self.base=welcomeScreen
               self.color=Board.colorMap[number]
               self.pawns=py.sprite.Group()
                
    class Player():
        def __init__(self,number,board):
            
            self.pawns=py.sprite.Group()
            self.number=number
            self.baseLocation=board.squares[7*number+3]
            self.deadPool=board.deadPool(self,board)
            self.base=board.Base(self,board)
            self.color=board.colorMap[number]
            self.soldiers=[]
            self.base.occupants[0]=board.godFather(self,board)
            for i in range(1,9):
                self.base.occupants[i]=board.soldier(self,board,i)
            

        def legalMoves(self,board,dice):
            moveDict={}
            has=False
            moveDict[self.godFather]=[None,None]
            godFatherCanMove=(self.godFather.location is self.base) or (self.godFather.location.nOccupants()>1)
            if godFatherCanMove and (not self.godFather.hasMoved):
                for d in range(len(dice)):
                    s=self.godFather.location.squareAt(board,dice[d])
                    if (s is self.baseLocation) and (self.godFather.location is not self.base):
                        moveDict[self.godFather][d]=s
                        has=True
                    else:
                        if s.isAccessible(self):
                            moveDict[self.godFather][d]=s
                            has=True
            for sold in self.soldiers:
                moveDict[sold]=[None,None,None]
                if (sold.location != self.deadPool) and (sold.rank != -1):
                    for d in range(len(dice)):
                        s=sold.location.squareAt(board,dice[d])
                        if s.isAccessible(self):
                            moveDict[sold][d]=s
                            has=True
                    if len(dice)==2:
                        s=sold.location.squareAt(board,dice[0]+dice[1])
                        if s.isAccessible(self):
                             moveDict[sold][2]=s
                             has=True
            return [has,moveDict]
                            

        def canHaveLegalMoves(self):
           
            if (self.godFather.location is self.base) or (self.godFather.location.nOccupants()>1):
                return True

            for sold in self.soldiers:
                if (sold.location != self.deadPool) and (sold.rank != -1):
                    return True

            return False
            
        
        def killGodfather(self):
            self.godFather.location.remove(self.godFather.rank)
            self.godFather.location=self.base
            self.godFather.rank=0
            self.base.occupants[0]=self.godFather
            
            for s in self.soldiers:
                        s.kill()
            for i in range(3):
                self.deadPool.reVive()
                

        
                
                

    class Square(Location):
        displacement=2*math.pi/(3*28)

        def killOneMan(self):
            if self.nOccupants()>1:
                for i in range(3):
                    if (self.occupants[i] is not None) and (not(self.occupants[i].isGodfather)):
                        self.occupants[i].kill()
                        return
            for i in range(3):
                if self.occupants[i] is not None:
                    self.occupants[i].kill()
                    return

        def squareAt(self,board,n):
            return board.squares[(self.number+n)%28]

        def origin(self):
            return self.number
        
        def mySquare(pos,board):
            x=pos[0]-board.center[0]
            y=pos[1]-board.center[1]
            rho=x*x+y*y
            if (rho>board.large*board.large) or (rho<board.small*board.small):
                return None
            angle=0
            if(abs(x)>0):
                angle=(x>0)*math.atan(y/x)+(x<0)*(math.pi+math.atan(y/x))
            else:
                angle=np.sign(y)*math.pi/2
            if angle<0:
                angle=angle+2*math.pi
            return board.squares[int(28*angle/(2*math.pi))]
            
        def __init__(self,number,board):
            self.number=number
            self.occupants={-1: None, 0: None, 1:None, 2:None};
            self.angle=board.prisonerAngles[number]
            self.posDict={}
            self.posDict[-1]=board.prisonerLocations[number]
            self.posDict[0]=(int(board.center[0]+(board.small+55)*math.cos(self.angle)),int(board.center[1]+(board.small+55)*math.sin(self.angle)))
            self.posDict[1]=(int(board.center[0]+(board.small+75)*math.cos(self.angle-self.displacement)),int(board.center[1]+(board.small+75)*math.sin(self.angle-self.displacement)))
            self.posDict[2]=(int(board.center[0]+(board.small+75)*math.cos(self.angle+self.displacement)),int(board.center[1]+(board.small+75)*math.sin(self.angle+self.displacement)))
            self.type=board.caseDict[number%7]

            
        def firstEmptyLocation(self):
            for i in range(3):
                if(self.occupants[i] is None):
                    return i
            return None

        def firstOccupyingSoldier(self):
            for i in range(3):
                if(not self.occupants[i].isGodfather):
                    return self.occupants[i]
                return None

        def occupyingGodfather(self):
            for i in range(3):
                if (self.occupants[i] is not None) and (self.occupants[i].isGodfather):
                    return self.occupants[i]
            return None
        
        def occupyingPlayer(self):
            for i in range(3):
                if(self.occupants[i] is not None):
                    return [self.occupants[i].player,self.occupants[i]]
            return [None,None]
        
        def nOccupants(self):
            res=0
            for i in range(3):
                res=res+(self.occupants[i] is not None)
            return res

        def isAccessible(self,player):
            if(self.nOccupants()==3) and (self.occupyingPlayer()[0] is player):
                return False
            if(self.hasHostage()) and ((self.occupants[-1].player is not player) and (self.occupyingPlayer()[0] is not player)):
                return False
            return True
        
                         
        def add(self,man):
            #if man.location==self and man.rank>-1:
                #return False
            [p,pawn]=self.occupyingPlayer()
            n=self.nOccupants()
            if p is None:
                super().add(man)
                return True
            if man.player==p:
                if n==3:
                    return False
                if n==1:
                    h=self.occupants[-1]
                    if h is not None:
                        h.kill()
                super().add(man)
                return True
            if n>1:
                man.kill()
                return True
            h=self.occupants[-1]
            if h is None:
                pawn.takeHostage()
                super().add(man)
                return True
            if man.player==h.player:
                super().remove(-1)
                pawn.kill()
                super().add(h)
                super().add(man)
                return True
            return False

        def remove(self,i):
            super().remove(i)
            if self.occupants[-1] is not None:
                if self.nOccupants()==0:
                    h=self.occupants[-1]
                    self.occupants[0]=h
                    self.occupants[-1]=None
                    self.occupants[0].rank=0
            
            
    class shootingWheel(py.sprite.Sprite):
        def __init__(self,board):
            super().__init__()
            self.angle=np.random.uniform()
            self.targetAngle=self.angle
            self.smallAngle=np.array([-math.asin(1/10),-math.asin(10/450),-math.asin(15/450),math.asin(15/450),math.asin(10/450),math.asin(1/10)])
            self.updatePoints(board)
            self.minVelocity=2*math.pi/7200
            
        def reset(self,i,board):
            u=int(2*np.random.uniform())
            v=np.random.uniform()
            self.targetAngle=board.squares[i+14*u].angle+(v-0.5)*2*math.pi/28
            
        def updatePoints(self,board):
            
            self.points=[]
            self.points2=[]
            hyp=math.sqrt(225*225+5*5)
            hyp2=math.sqrt(225*225+7.5*7.5)
            self.points.append((int(board.center[0]+50*math.cos(self.angle+self.smallAngle[0])),int(board.center[1]+50*math.sin(self.angle+self.smallAngle[0]))))
            self.points.append((int(board.center[0]+hyp*math.cos(self.angle+self.smallAngle[1])),int(board.center[1]+hyp*math.sin(self.angle+self.smallAngle[1]))))
            self.points.append((int(board.center[0]+hyp2*math.cos(self.angle+self.smallAngle[2])),int(board.center[1]+hyp2*math.sin(self.angle+self.smallAngle[2]))))
            self.points.append((int(board.center[0]+250*math.cos(self.angle)),int(board.center[1]+250*math.sin(self.angle))))
            self.points.append((int(board.center[0]+hyp2*math.cos(self.angle+self.smallAngle[3])),int(board.center[1]+hyp2*math.sin(self.angle+self.smallAngle[3]))))
            self.points.append((int(board.center[0]+hyp*math.cos(self.angle+self.smallAngle[4])),int(board.center[1]+hyp*math.sin(self.angle+self.smallAngle[4]))))
            self.points.append((int(board.center[0]+50*math.cos(self.angle+self.smallAngle[5])),int(board.center[1]+50*math.sin(self.angle+self.smallAngle[5]))))
            self.points2.append((int(board.center[0]+50*math.cos(math.pi+self.angle+self.smallAngle[0])),int(board.center[1]+50*math.sin(math.pi+self.angle+self.smallAngle[0]))))
            self.points2.append((int(board.center[0]+hyp*math.cos(math.pi+self.angle+self.smallAngle[1])),int(board.center[1]+hyp*math.sin(math.pi+self.angle+self.smallAngle[1]))))
            self.points2.append((int(board.center[0]+hyp2*math.cos(math.pi+self.angle+self.smallAngle[2])),int(math.pi+board.center[1]+hyp2*math.sin(math.pi+self.angle+self.smallAngle[2]))))
            self.points2.append((int(board.center[0]+250*math.cos(math.pi+self.angle)),int(board.center[1]+250*math.sin(math.pi+self.angle))))
            self.points2.append((int(board.center[0]+hyp2*math.cos(math.pi+self.angle+self.smallAngle[3])),int(board.center[1]+hyp2*math.sin(math.pi+self.angle+self.smallAngle[3]))))
            self.points2.append((int(board.center[0]+hyp*math.cos(math.pi+self.angle+self.smallAngle[4])),int(board.center[1]+hyp*math.sin(math.pi+self.angle+self.smallAngle[4]))))
            self.points2.append((int(board.center[0]+50*math.cos(math.pi+self.angle+self.smallAngle[5])),int(board.center[1]+50*math.sin(math.pi+self.angle+self.smallAngle[5]))))
            
        def shoot(self,board):
            nTurns=1+int(np.random.uniform()*5)
            angleToComplete=(self.targetAngle-self.angle)%(2*math.pi)+2*math.pi*nTurns
            v=angleToComplete/100+0.99*self.minVelocity
            n=int(math.log(self.minVelocity/v)/math.log(0.99))
            for i in range(0,n+1):
                self.angle=(self.angle+v) % (2*math.pi)
                v=0.99*v
                self.updatePoints(board)
                board.generateBackground(board.gameDisplay)
                self.update(board)
                board.pawns.update(board)
                board.passiveButtons.update(board)
                board.activeButtons.update(board)
                board.displayDice()
                board.selectedPawn.update(board)
                board.printText()
                board.displayWhoToPlay()
                py.display.update()
                board.clock.tick(60)
            self.angle=self.targetAngle


        def shootR(self,board):
            nTurns=1+int(np.random.uniform()*5)
            angleToComplete=(self.angle-self.targetAngle)%(2*math.pi)+2*math.pi*nTurns
            v=angleToComplete/100+0.99*self.minVelocity
            n=int(math.log(self.minVelocity/v)/math.log(0.99))
            for i in range(0,n+1):
                self.angle=(self.angle-v) % (2*math.pi)
                v=0.99*v
                self.updatePoints(board)
                board.generateBackground(board.gameDisplay)
                self.update(board)
                board.pawns.update(board)
                board.passiveButtons.update(board)
                board.activeButtons.update(board)
                board.displayDice()
                board.printText()
                board.displayWhoToPlay()
                py.display.update()
                board.clock.tick(60)
            self.angle=self.targetAngle
            py.event.clear()

        def quickShoot(self,board):
            self.angle=self.targetAngle
            self.updatePoints(board)

        def update(self,board):
            py.draw.circle(board.gameDisplay,board.black,board.center,50)
            py.draw.polygon(board.gameDisplay,board.black,self.points)
            gfxdraw.aapolygon(board.gameDisplay,self.points,board.black)
            py.draw.polygon(board.gameDisplay,board.black,self.points2)
            gfxdraw.aapolygon(board.gameDisplay,self.points2,board.black)

       


            
    class welcomeScreen(Location):

        def __init__(self,board):
            self.posDict={}
            self.posDict[0]=(25,50)
            self.posDict[1]=(50,50)
            self.posDict[2]=(75,50)
            self.posDict[3]=(100,50)
            self.posDict[-1]=(25,100)
            self.posDict[-2]=(50,100)
            self.posDict[-3]=(75,100)
            self.posDict[-4]=(100,100)

            self.occupants={}
            self.players={}
            
            for i in range(4):
                self.players[i]=board.pseudoPlayer(i,self)
                self.occupants[i]=board.godFather(self.players[i],board)
                self.occupants[i].pos=self.posDict[i]
                self.occupants[i].rank=i
            for i in range(1,5):
                self.occupants[-i]=None

            
                    

        def firstEmptyPlayable(self):
            for i in range(1,5):
                if self.occupants[-i] is None:
                    return -i
            else:
                return None

        def addPlayer(self,godFather):
            i=self.firstEmptyPlayable()
            self.occupants[godFather.rank]=None
            self.occupants[i]=godFather
            godFather.rank=i

        def switchPlayers(self,godFather1,godFather2):
            r=godFather2.rank
            if (godFather1.rank<0):
                godFather2.rank=godFather1.rank
                godFather1.rank=r
                self.occupants[r]=godFather1
                self.occupants[godFather2.rank]=godFather2
            else:
                r1=godFather1.rank
                godFather1.rank=r
                godFather2.rank=godFather2.player.number
                self.occupants[r1]=None
                self.occupants[godFather2.rank]=godFather2
                self.occupants[r]=godFather1

        
        def startGame(self,board):
            board.whoPlays={}
            for box in board.activeTextBox.sprites():
                box.deactivate()
            for i in range(1,5):
                if self.occupants[-i] is not None:
                    board.whoPlays[i-1]=self.occupants[-i].player.number
            board.distribution=np.zeros(14,dtype='float32')
            for box in board.textBoxes.sprites():
                board.distribution[box.number]=int(box.text)
            if(np.sum(board.distribution)<1e-12):
                board.distribution=np.full(14,1.0/14.0,dtype='float32')
            else:
                board.distribution=np.cumsum(board.distribution/np.sum(board.distribution))
            board.pawns.empty()
            board.activeButtons.empty()
            board.passiveButtons.empty()
            board.activeTextBox.empty()
            board.textBoxes.empty()
            
   
        def removePlayer(self,man):
            for i in range(-man.rank+1,5):
               count=0
               if self.occupants[-i] is not None:
                    self.occupants[-i+1]=self.occupants[-i]
                    self.occupants[-i]=None
                    self.occupants[-i+1].rank=-i+1
                    count=count+1
               self.occupants[man.rank-count]=None

                
               self.occupants[man.player.number]=man
               man.rank=man.player.number
        
        def randomizeOrder(self):
            
            myMen=[]
            for i in range(1,5):
                if self.occupants[-i] is not None:
                    myMen.append(self.occupants[-i])
            n=len(myMen)
            for i in range(1,n+1):
                u=np.random.uniform(0,(n-i+1))
                choice=int(u)
                man=myMen.pop(choice)
                self.occupants[-i]=man
                man.rank=-i
        
            
                    
        
    class Base(Location):
    
        baseMap={}
        baseMap[0]=[125,50]
        baseMap[1]=[50,75]
        baseMap[2]=[100,75]
        baseMap[3]=[150,75]
        baseMap[4]=[200,75]
        baseMap[5]=[50,100]
        baseMap[6]=[100,100]
        baseMap[7]=[150,100]
        baseMap[8]=[200,100]
        
        modularity={0:[1,1],1:[0,1],2:[0,0],3:[1,0]}
    
        def __init__(self,player,board):
            self.player=player
            self.occupants={}
            self.posDict={}
            mod=self.modularity[player.number]
            for i in range(9):
                myPosX=self.baseMap[i][0]+mod[0]*(board.res[0]-250)
                myPosY=self.baseMap[i][1]+mod[1]*(board.res[1]-175)
                self.posDict[i]=(myPosX,myPosY)
            
        def firstEmptyLocation(self):
            for i in range(1,9):
                if(self.occupants[i] is None):
                    return i
            return None

        def squareAt(self,board,n):
            return board.squares[(self.player.baseLocation.number-1+n)%28]

        def origin(self):
            return (self.player.baseLocation.number-1)%28

        def nSoldiers(self):
            res=0
            for i in range(1,9):
                if self.occupants[i] is not None:
                    res=res+1
            return res
                
    class man(py.sprite.Sprite):
        
        velocity=15

        def update(self,board):
            if not self.isSelected:
                self.target_pos=self.location.pos(self.rank)
                if self.pos==self.target_pos:
                    self.draw(board)
                    return
                xDiff=self.target_pos[0]-self.pos[0]
                yDiff=self.target_pos[1]-self.pos[1]
                modulus=1/math.sqrt(xDiff*xDiff+yDiff*yDiff)
                xVel=xDiff*self.velocity*modulus
                yVel=yDiff*self.velocity*modulus
                posX=int(self.pos[0]+np.sign(xDiff)*min(abs(xDiff),abs(xVel)))
                posY=int(self.pos[1]+np.sign(yDiff)*min(abs(yDiff),abs(yVel)))
                self.pos=(posX,posY)
                
                self.draw(board)
                return

            self.pos=py.mouse.get_pos()
            self.draw(board)
        
        def __init__(self,player,board):
            super().__init__()
            self.player=player
            board.pawns.add(self)
            player.pawns.add(self)
            self.isSelected=False
            self.hasMoved=False
            self.prevLocation=None
            
        def takeHostage(self):
            self.location.remove(self.rank)
            self.rank=-1
            self.location.occupants[-1]=self
    
    class soldier(man):
        def __init__(self,player,board,i):
            super().__init__(player,board)
            self.radius=8
            self.location=player.base
            self.rank=i
            player.soldiers.append(self)
            self.pos=player.base.pos(i)
            self.isGodfather=False
        
        def kill(self):
            self.location.remove(self.rank)
            self.player.deadPool.add(self)
        
        def draw(self,b):
            self.rect=py.draw.circle(b.gameDisplay,b.black,self.pos,self.radius)
            py.draw.circle(b.gameDisplay,self.player.color,self.pos,self.radius-1)

        def update(self,board):
            super().update(board)
            
    class godFather(man):
        def __init__(self,player,board):
            super().__init__(player,board)
            player.godFather=self
            self.location=player.base
            self.rank=0
            self.radius=10
            self.pos=player.base.pos(0)
            self.isGodfather=True
        
        def kill(self):
            self.player.killGodfather()
        
        def draw(self,b):
            self.rect=py.draw.circle(b.gameDisplay,b.black,self.pos,self.radius)
            py.draw.circle(b.gameDisplay,self.player.color,self.pos,self.radius-2)
            
    def effectiveDice(self):
        l=[]
        for d in range(len(self.dice)):
            if self.active[d]:
                l.append(self.dice[d])
        return l
        
    
    def drawPie(center,small,large,start,stop,mesh):
        p=[]
        px=int(center[0]+small*math.cos(start))
        py=int(center[1]+small*math.sin(start))
        p.append((px,py))
        for i in range(int((stop-start)/mesh+1)):
            px=int(center[0]+large*math.cos(start+i*mesh))
            py=int(center[1]+large*math.sin(start+i*mesh))
            p.append((px,py))
        for i in range(int((stop-start)/mesh+1)):
            px=int(center[0]+small*math.cos(stop-i*mesh))
            py=int(center[1]+small*math.sin(stop-i*mesh))
            p.append((px,py))
        return p

    def printVictoryScreen(self):
        self.gameDisplay.fill(self.players[self.playerToPlay].color)
        py.display.update()        
        
        
    def generateBackground(self,gameDisplay):
        gameDisplay.fill(self.white)
        
        for i in range(28):
            py.draw.polygon(gameDisplay,self.colors[i],self.polygons[i])
            py.draw.circle(gameDisplay,self.black,self.prisonerLocations[i],13)
        for i in range(28):
            gfxdraw.aapolygon(gameDisplay,self.polygons[i],self.black)

        py.draw.rect(gameDisplay,self.lightorange,(25,25,200,100))
        py.draw.rect(gameDisplay,self.black,(25,25,200,100),3)
        py.draw.rect(gameDisplay,self.lightyellow,(25,self.res[1]-150,200,100))
        py.draw.rect(gameDisplay,self.black,(25,self.res[1]-150,200,100),3)
        py.draw.rect(gameDisplay,self.lightblue,(self.res[0]-225,self.res[1]-150,200,100))
        py.draw.rect(gameDisplay,self.black,(self.res[0]-225,self.res[1]-150,200,100),2)
        py.draw.rect(gameDisplay,self.lightgreen,(self.res[0]-225,25,200,100))
        py.draw.rect(gameDisplay,self.black,(self.res[0]-225,25,200,100),3)
        py.draw.line(gameDisplay,self.black,(self.center[0]-self.small,self.center[1]),(self.center[0]+self.small,self.center[1]))

        #py.draw.line(gameDisplay,self.red,(int(self.center[0]+self.small*math.cos(self.squares[self.shootLoc].angle)),int(self.center[1]+self.small*math.sin(self.squares[self.shootLoc].angle))),(int(self.center[0]-self.small*math.cos(self.squares[self.shootLoc].angle)),int(self.center[1]-self.small*math.sin(self.squares[self.shootLoc].angle))))

    def configScreen(self):
        self.res=(200,200)
        py.init()
        self.clock=py.time.Clock()
        font=py.font.Font(None,12)
        self.font=py.font.Font(None,9)
        self.pawns=py.sprite.Group()
        self.selectedPawn=py.sprite.Group()
        self.activeButtons=py.sprite.Group()
        self.passiveButtons=py.sprite.Group()
        self.welcScreen=self.welcomeScreen(self)
        self.textBoxes=py.sprite.Group()
        self.activeTextBox=py.sprite.Group()
        self.hasMoved=[]
        
        for i in range(7):
            self.textBoxes.add(self.textBox('1',(int(12.5+25.76*i),138),self,font,i))
        
        for i in range(7,14):
            self.textBoxes.add(self.textBox('1',(int(12.5+25.76*(i-7)),160),self,font,i))
        
        
        self.gameDisplay=py.display.set_mode(self.res)
        py.display.set_caption("Vengeance a Chicago: configuration")
        
        rect=py.draw.rect(self.gameDisplay,self.black,(13,75,175,50),1)
        self.gameDisplay.fill(self.white)

        startButton=self.button('Start Game',(150,185),(38,13),self.font,self.blue2,False,self)
        randomButton=self.button('Random',(13,185),(38,13),self.font,self.blue2,False,self)
        reInitButton=self.button('Uniform',(81,185),(38,13),self.font,self.blue2,True,self)
        #startRect=py.draw.rect(self.gameDisplay,self.lightblue,(300,350,75,25))
        #py.draw.rect(self.gameDisplay,self.black,(300,300,75,25),1)
        #randomRect=py.draw.rect(self.gameDisplay,self.lightblue,(25,350,75,25))
        #py.draw.rect(self.gameDisplay,self.black,(25,300,75,25),1)
        #reInitRect=py.draw.rect(self.gameDisplay,self.lightblue,(162,350,75,25))
        #py.draw.rect(self.gameDisplay,self.black,(162,350,75,25),1)
        
        hasStarted=False
        count=0
        
        while not hasStarted:

             for event in py.event.get():

                if event.type == py.QUIT:
                    py.quit()
                if event.type== py.MOUSEBUTTONUP and event.button==1:
                    click=self.pointSprite(event.pos)
                    isInZone=rect.collidepoint(event.pos)
                    for man in self.selectedPawn.sprites():
                        self.selectedPawn.remove(man)
                        man.isSelected=False

                        if (isInZone):
                            collisions=py.sprite.spritecollide(click,self.pawns,False,py.sprite.collide_circle)

                            if not collisions:
                                if man.rank>-1:
                                    self.welcScreen.addPlayer(man)
                            
                            for man2 in collisions:
                                self.welcScreen.switchPlayers(man,man2)

                        else:
                            if man.rank<0:
                                self.welcScreen.removePlayer(man)
                        if (not startButton.isClickable) and (self.welcScreen.occupants[-2] is not None):
                            startButton.activate(self)
                            randomButton.activate(self)
                        if (startButton.isClickable) and (self.welcScreen.occupants[-2] is None):
                            startButton.deactivate(self)
                            randomButton.deactivate(self)
                        self.pawns.add(man)
              
                        
                if event.type== py.MOUSEBUTTONDOWN and event.button==1:
                    click=self.pointSprite(event.pos)
                    
                    if not self.activeTextBox.sprites():
                        boxCollisions=py.sprite.spritecollide(click,self.textBoxes,False)
                        for box in boxCollisions:
                            box.activate(self)
                    else:
                        activeBox=self.activeTextBox.sprites()[0]
                        boxCollisions=py.sprite.spritecollide(click,self.textBoxes,False)
                        if not activeBox.rect.collidepoint(event.pos):
                            activeBox.deactivate(self)
                        for box in boxCollisions:
                            box.activate(self)
                
                    
                    collisions=py.sprite.spritecollide(click,self.pawns,False,py.sprite.collide_circle)
                    for man in collisions:
                       man.isSelected=True
                       self.pawns.remove(man)
                       self.selectedPawn.add(man)

                    buttonCollide=py.sprite.spritecollide(click,self.activeButtons,False)
                    for b in buttonCollide:
                        if b is startButton:
                            self.welcScreen.startGame(self)
                            hasStarted=True
                        if b is randomButton:
                            self.welcScreen.randomizeOrder()
                        if b is reInitButton:
                            self.textBox.reset(self)
                            

                if event.type== py.KEYDOWN:
                    if self.activeTextBox.sprites():
                        activeBox=self.activeTextBox.sprites()[0]
                        if event.key == py.K_RETURN:
                            activeBox.deactivate(self)
                        if event.key == py.K_BACKSPACE:
                            activeBox.text=activeBox.text[:-1]
                        if (event.key in range(48,58)) or (event.key in range(256,266)) :
                            activeBox.text=activeBox.text+event.unicode
                     
             self.gameDisplay.fill(self.white)
             py.draw.rect(self.gameDisplay,self.black,(13,75,175,50),1)
             self.pawns.update(self)
             self.selectedPawn.update(self)
             self.textBoxes.update(self)
             self.activeTextBox.update(self)
             self.passiveButtons.update(self)
             self.activeButtons.update(self)
             py.display.update()
             count=(count+1)%60
             if count>30:
                 self.tick=' '
             else:
                self.tick='|'
             self.clock.tick(60)
            
        

    def initializeGame(self):
        self.res=(1100,800)
        self.extraRes=(1400,800)
        
        rotation=2*math.pi/28

        self.large=350
        self.small=250
        mesh=2*math.pi/7200
        self.center=(550,400)

        self.colors=[self.yellow2,self.grey,self.blue2,self.lightblue,self.green2,self.blue2,self.grey,self.yellow2,self.grey,self.blue2,self.lightyellow,self.green2,self.blue2,self.grey,self.yellow2,self.grey,self.blue2,self.lightorange,self.green2,self.blue2,self.grey,self.yellow2,self.grey,self.blue2,self.lightgreen,self.green2,self.blue2,self.grey]
        self.angles=2*math.pi/28*np.array([i for i in range(29)])
        self.prisonerAngles=0.5*(self.angles[0:28]+self.angles[1:29])
        prisonerMagnitude=self.small+30
        self.prisonerLocations=[(int(self.center[0]+prisonerMagnitude*math.cos(self.prisonerAngles[i])),int(self.center[1]+prisonerMagnitude*math.sin(self.prisonerAngles[i]))) for i in range(28)]
        
        self.polygons=[Board.drawPie(self.center,self.small,self.large,self.angles[i],self.angles[i+1],mesh) for i in range(28)]
        
        
        
        
        
        
        self.squares={}
        self.players={}
        for i in range(28):
            self.squares[i]=self.Square(i,self)
        for n in range(len(self.whoPlays)):
            self.players[n]=self.Player(self.whoPlays[n],self)
        

    class die(py.Surface):

              def __init__(self,number,color,color2,active,board):
                  super().__init__((38,38))
                  self.active=active
                  self.number=number
                  self.color=color
                  self.color2=color2
                  self.fill(self.color)
                  py.draw.rect(self,board.black,(0,0,38,38),1)
                  if(self.active):
                     self.set_alpha(255)
                  else:
                     self.set_alpha(63)

                  if(self.number==1):
                     py.draw.circle(self,self.color2,(19,19),3)
                     py.gfxdraw.aacircle(self,19,19,3,board.black)
                  if(self.number==2):
                     py.draw.circle(self,self.color2,(5,5),3)
                     py.gfxdraw.aacircle(self,5,5,3,board.black)
                     py.draw.circle(self,self.color2,(33,33),3)
                     py.gfxdraw.aacircle(self,33,33,3,board.black)
                  if(self.number==3):
                     py.draw.circle(self,self.color2,(19,19),3)
                     py.gfxdraw.aacircle(self,19,19,3,board.black)
                     py.draw.circle(self,self.color2,(5,5),3)
                     py.gfxdraw.aacircle(self,5,5,3,board.black)
                     py.draw.circle(self,self.color2,(33,33),3)
                     py.gfxdraw.aacircle(self,33,33,3,board.black)
                  if(self.number==4):
                     py.draw.circle(self,self.color2,(5,5),3)
                     py.gfxdraw.aacircle(self,5,5,3,board.black)
                     py.draw.circle(self,self.color2,(33,33),3)
                     py.gfxdraw.aacircle(self,33,33,3,board.black)
                     py.draw.circle(self,self.color2,(5,33),3)
                     py.gfxdraw.aacircle(self,5,33,3,board.black)
                     py.draw.circle(self,self.color2,(33,5),3)
                     py.gfxdraw.aacircle(self,33,5,3,board.black)
                  if(self.number==5):
                     py.draw.circle(self,self.color2,(19,19),3)
                     py.gfxdraw.aacircle(self,19,19,3,board.black)
                     py.draw.circle(self,self.color2,(5,5),3)
                     py.gfxdraw.aacircle(self,5,5,3,board.black)
                     py.draw.circle(self,self.color2,(33,33),3)
                     py.gfxdraw.aacircle(self,33,33,3,board.black)
                     py.draw.circle(self,self.color2,(5,33),3)
                     py.gfxdraw.aacircle(self,5,33,3,board.black)
                     py.draw.circle(self,self.color2,(33,5),3)
                     py.gfxdraw.aacircle(self,33,5,3,board.black)
                  if(self.number==6):
                     py.draw.circle(self,self.color2,(5,5),3)
                     py.gfxdraw.aacircle(self,5,5,3,board.black)
                     py.draw.circle(self,self.color2,(33,33),3)
                     py.gfxdraw.aacircle(self,33,33,3,board.black)
                     py.draw.circle(self,self.color2,(5,33),3)
                     py.gfxdraw.aacircle(self,5,33,3,board.black)
                     py.draw.circle(self,self.color2,(33,5),3)
                     py.gfxdraw.aacircle(self,33,5,3,board.black)
                     py.draw.circle(self,self.color2,(33,19),3)
                     py.gfxdraw.aacircle(self,33,19,3,board.black)
                     py.draw.circle(self,self.color2,(5,19),3)
                     py.gfxdraw.aacircle(self,5,19,3,board.black)
                
                     
    def moveLoop(self):
        for event in py.event.get():

                if event.type == py.QUIT:
                    py.quit()
                    
                if event.type== py.MOUSEBUTTONUP and event.button==1:
                    for man in self.selectedPawn.sprites():
                        s=self.Square.mySquare(event.pos,self)
                        if (s is not None) and (s in self.legalMoves[1][man]):
                            if(s==self.players[self.playerToPlay].baseLocation) and (man.isGodfather) and (man.location != self.players[self.playerToPlay].base):
                                self.gameExit=True
                                self.printVictoryScreen()
                                
                            if not self.previousGameStates:
                                self.undoButton.activate(self)
                            if man.hasMoved:
                                state=self.previousGameStates.pop()
                                self.restoreState(state)
                                self.hasMoved.pop()
                            self.previousGameStates.append(self.storeState())
                            a=interface.representation()
                            a.mapFromBoard(self)

                            
                            move=(s.number-man.location.origin()) % 28
                            

                            origin=0
                            if(man.location != self.players[self.playerToPlay].base):
                                origin=man.location.origin()+1
                            if(man.location != self.players[self.playerToPlay].base) and (((s.number-self.players[self.playerToPlay].baseLocation.number)%28) < move):
                                self.players[self.playerToPlay].deadPool.reVive()
                            if (move==self.dice[0]) and self.active[0]:
                                self.active[0]=False
                            else:
                                if move==self.dice[1]:
                                    self.active[1]=False
                                else:
                                    self.active=[False,False]
                            man.location.remove(man.rank)
                            self.hasMoved.append(man)
                            man.hasMoved=True
                            s.add(man)
                            if man.isGodfather and (man.location == man.player.base):
                                    self.active=[False,False]
                                    self.shootToShoot=0
                            if (s.type=='shoot') and (man.location == s):
                                self.shootToShoot=self.shootToShoot+1
                            
                            self.legalMoves=self.players[self.playerToPlay].legalMoves(self,self.effectiveDice())
                            if not self.legalMoves[0]:
                                self.validateButton.activate(self)
                                
                            b=interface.representation()
                            b.mapFromBoard(self)
                            a.applyMove(64*move+2*origin+man.isGodfather)
                            print(a.equal(b))
                            if not a.equal(b):
                                print(b.b)
                                print(a.b)
                            
                        man.isSelected=False
                        self.selectedPawn.remove(man)
                        self.pawns.add(man)
                        
                if event.type== py.MOUSEBUTTONDOWN and event.button==1:
                    click=self.pointSprite(event.pos)
                    collisions=py.sprite.spritecollide(click,self.players[self.playerToPlay].pawns,False,py.sprite.collide_circle)
                    for man in collisions:
                        if (man.rank>-1) and (man.location is not man.player.deadPool):
                            man.isSelected=True
                            self.selectedPawn.add(man)
                            self.pawns.remove(man)

                    buttonCollide=py.sprite.spritecollide(click,self.activeButtons,False)
                    for b in buttonCollide:
                        if b is self.undoButton:
                            state=self.previousGameStates.pop()
                            self.restoreState(state)
                            self.hasMoved.pop()
                            if not self.previousGameStates:
                                self.undoButton.deactivate(self)
                            self.validateButton.deactivate(self)
                        if b is self.validateButton:
                            self.previousGameStates=[]
                            self.undoButton.deactivate(self)
                            self.validateButton.deactivate(self)
                            while self.hasMoved:
                                man=self.hasMoved.pop()
                                man.hasMoved=False
                            if(self.shootToShoot>0):
                                self.gameState='shoot'
                                self.shootButton.activate(self)
                                self.shootReverseButton.activate(self)
                                
                            else:
                                self.gameState='throw'
                                self.throwButton.activate(self)
                                if(self.diceToThrow==2):
                                    self.nextPlayer()

                                if(self.diceToThrow==1) and (not self.players[self.playerToPlay].canHaveLegalMoves()):
                                    self.diceToThrow==2
                                    self.nextPlayer()
                                    
                        if b is self.setButton:
                            self.validateButton.deactivate(self)
                            self.undoButton.deactivate(self)
                            self.setButton.deactivate(self)
                            self.releaseButton.activate(self)
                            self.gameState='set'
                            
                
    
    def setLoop(self):
        recList=[py.Rect(1150+30*i,50,10,10) for i in range(len(self.players))]
        nextPhase='throw'
        self.shootToShoot=0
        self.diceToThrow=2
        self.nextDice=[]
        self.nextShoot=[]
        self.previousGameStates=[]
        while self.hasMoved:
            man=self.hasMoved.pop()
            man.hasMoved=False  
        
        for event in py.event.get():

                if event.type == py.QUIT:
                    py.quit()
                    
                if event.type== py.MOUSEBUTTONUP and event.button==1:
                    s=self.Square.mySquare(event.pos,self)
                    for man in self.selectedPawn.sprites():
                        man.location.remove(man.rank)
                        if (s is not None) and (s.isAccessible(man.player)):
                            s.add(man)
                        if (s is None): 
                            if (man.isGodfather):
                                man.location=man.player.base
                                man.rank=0
                                man.player.base.occupants[0]=man
                            else:
                                if man.location != man.player.base:
                                    man.player.base.add(man)
                            
                        
                                           
                            
                        man.isSelected=False
                        self.selectedPawn.remove(man)
                        self.pawns.add(man)
                
                if event.type== py.MOUSEBUTTONDOWN and event.button==3:
                    click=self.pointSprite(event.pos)
                    collisions=py.sprite.spritecollide(click,self.pawns,False,py.sprite.collide_circle)
                    for man in collisions:
                        if man.isGodfather:
                            man.player.killGodfather()
                        else:
                            man.kill()
                        
                if event.type== py.MOUSEBUTTONDOWN and event.button==1:
                    click=self.pointSprite(event.pos)
                    collisions=py.sprite.spritecollide(click,self.pawns,False,py.sprite.collide_circle)
                    for man in collisions:
                            man.isSelected=True
                            self.selectedPawn.add(man)
                            self.pawns.remove(man)

                    if not self.activeTextBox.sprites():
                        boxCollisions=py.sprite.spritecollide(click,self.textBoxes,False)
                        for box in boxCollisions:
                            box.activate(self)
                    else:
                        activeBox=self.activeTextBox.sprites()[0]
                        boxCollisions=py.sprite.spritecollide(click,self.textBoxes,False)
                        if not activeBox.rect.collidepoint(event.pos):
                            activeBox.deactivate(self)
                        for box in boxCollisions:
                            box.activate(self)

                    for i in range(len(recList)):
                        if recList[i].collidepoint(event.pos):
                            self.playerToPlay=i
                    
                    buttonCollide=py.sprite.spritecollide(click,self.activeButtons,False)
                    for b in buttonCollide:
                        if b is self.releaseButton:
                            
                            #b=interface.representation()
                            #b.mapFromBoard(self)
                            #print(b.b)
                            
                            
                            for box in self.activeTextBox.sprites():
                                box.deactivate()
 

                            for box in self.textBoxes.sprites():
                                if(int(box.text)>0):
                                    if(box.number<=1):
                                        self.nextDice.append(int(box.text))
                                    if(box.number>=2):
                                        self.shootToShoot+=1
                                        self.nextShoot.append(int(box.text))

                            if self.nextDice and self.nextShoot:
                                nextPhase='throw'
                            else:
                                if self.nextShoot:
                                    nextPhase='shoot'
                                else:
                                    nextPhase='throw'
                                        
                
                            self.releaseButton.deactivate(self)
                            self.setButton.activate(self)
                            
                            
                            if nextPhase == 'throw':
                                self.gameState='throw'
                                if(len(self.nextDice)==1):
                                    self.diceToThrow=1
                                self.throwButton.activate(self)
                            if nextPhase == 'shoot':
                                self.shootButton.activate(self)
                                self.shootReverseButton.activate(self)
                                self.gameState='shoot'
                                
                if event.type== py.KEYDOWN:
                        if self.activeTextBox.sprites():
                            activeBox=self.activeTextBox.sprites()[0]
                            if event.key == py.K_RETURN:
                                activeBox.deactivate(self)
                            if event.key == py.K_BACKSPACE:
                                activeBox.text=activeBox.text[:-1]
                            if (event.key in range(48,58)) or (event.key in range(256,266)) :
                                activeBox.text=activeBox.text+event.unicode
                            if (event.key == py.K_x):
                                activeBox.text='x'
                                

                                    
    def throwDice(self):
            if self.diceToThrow==2:
                if not self.nextDice:
                    self.dice=[int(np.random.uniform(1,7)),int(np.random.uniform(1,7))]
                else:
                    self.dice=self.nextDice
                    self.nextDice=[]
                self.active=[True,True]
                b=interface.representation()
                b.mapFromBoard(self)
                if(b.isWon(np.array(self.dice).astype(np.uint32))):
                    print('Victory !')
            else:
                if not self.nextDice:
                    self.dice=[int(np.random.uniform(1,7))]
                else:
                    self.dice=self.nextDice
                    self.nextDice=[]
                self.active=[True,True]
                b=interface.representation()
                b.mapFromBoard(self)
                if(b.isWonOneDice(self.dice[0])):
                    print('Victory !')

            a=interface.representation()
            a.mapFromBoard(self)
            a.testLegalMoves(np.array(self.dice).astype(np.uint32),self.diceToThrow)
            
            self.legalMoves=self.players[self.playerToPlay].legalMoves(self,self.dice)
            
            if(self.diceToThrow==2) and (self.dice[0]==self.dice[1]):
                    self.diceToThrow=1
            else:
                    self.diceToThrow=2
            
            
            if not(self.legalMoves[0]):
                self.validateButton.activate(self)
        
            self.throwButton.deactivate(self)
            
            
    def shoot(self):

        u=np.random.uniform()
        i=np.searchsorted(self.distribution,u)
        if self.nextShoot:
            i=self.nextShoot.pop()-1
        self.wheel.reset(i,self)
        self.wheel.quickShoot(self)
        self.txtSurface=self.font.render('Shooting case: '+str((i+1)),True,self.black)
        a=interface.representation()
        a.mapFromBoard(self)
        self.applyShoot(i,self.players[self.playerToPlay])
        a.resolveShoot(i+1)
        b=interface.representation()
        b.mapFromBoard(self)
        print(a.equal(b))
        if not a.equal(b):
            print(b.b)
            print(a.b)
        self.shootLoc=i

    def shootR(self):
        u=np.random.uniform()
        i=(-np.searchsorted(self.distribution,u)-1)%14
        if self.nextShoot:
            i=self.nextShoot.pop()-1
        self.wheel.reset(i,self)
        #self.wheel.shootR(self)
        self.wheel.quickShoot(self)
        self.txtSurface=self.font.render('Shooting case: '+str((i+1)),True,self.black)
 
        self.applyShoot(i,self.players[self.playerToPlay])
        self.shootLoc=i
        
    def applyShoot(self,i,player):
        
        if self.squares[i].type=='safe':
            return
        if self.squares[i].type=='danger':
            for man in self.squares[i].occupants:
                if (self.squares[i].occupants[man] is not None) and self.squares[i].occupants[man].player != player:
                    self.squares[i].occupants[man].kill()
            for man in self.squares[14+i].occupants:
                if (self.squares[14+i].occupants[man] is not None) and self.squares[14+i].occupants[man].player != player:
                    self.squares[14+i].occupants[man].kill()
            return
        menToKill={}
        if (self.squares[i].occupants[-1] is not None) and (self.squares[i].occupants[-1].player !=player):
            menToKill[i]=self.squares[i].occupants[-1]
        if (self.squares[14+i].occupants[-1] is not None) and (self.squares[14+i].occupants[-1].player !=player):
            self.menToKill[14+i]=self.squares[14+i].occupants[-1]
        
        if i not in menToKill:
            if self.squares[i].occupyingPlayer()[0] != player:
                self.squares[i].killOneMan()
            if 14+i not in menToKill:
                if self.squares[14+i].occupyingPlayer()[0] != player:
                    self.squares[14+i].killOneMan()
        
        for i in menToKill:
            menToKill[i].kill()


    def printText(self):
        self.gameDisplay.blit(self.txtSurface,(2000,500))
        
                           
    def throwLoop(self):
        for event in py.event.get():

                if event.type == py.QUIT:
                    py.quit()
                    
                if event.type== py.MOUSEBUTTONDOWN and event.button==1:
                   click=self.pointSprite(event.pos)
                   buttonCollide=py.sprite.spritecollide(click,self.activeButtons,False)
                   for b in buttonCollide:
                        if b is self.throwButton:
                            self.throwDice()
                            self.gameState='move'
                        if b is self.setButton:
                            self.throwButton.deactivate(self)
                            self.setButton.deactivate(self)
                            self.releaseButton.activate(self)
                            self.gameState='set'
                            
   
    
                         
    def shootLoop(self):
        for event in py.event.get():

                if event.type == py.QUIT:
                    py.quit()
                    
                if event.type== py.MOUSEBUTTONDOWN and event.button==1:
                   click=self.pointSprite(event.pos)
                   buttonCollide=py.sprite.spritecollide(click,self.activeButtons,False)
                   for b in buttonCollide:
                        if b is self.shootButton:
                            self.shoot()
                            self.shootToShoot=self.shootToShoot-1

                            if(self.shootToShoot==0):
                                self.shootButton.deactivate(self)
                                self.shootReverseButton.deactivate(self)
                                self.throwButton.activate(self)
                                self.gameState='throw'
                                if(self.diceToThrow==2):
                                    self.nextPlayer()

                        if b is self.shootReverseButton:
                            self.shootR()
                            self.shootToShoot=self.shootToShoot-1
                            if(self.shootToShoot==0):
                                self.shootButton.deactivate(self)
                                self.shootReverseButton.deactivate(self)
                                self.throwButton.activate(self)
                                self.gameState='throw'
                                if(self.diceToThrow==2):
                                    self.nextPlayer()
                                    
                        if b is self.setButton:
                            self.shootButton.deactivate(self)
                            self.shootReverseButton.deactivate(self)
                            self.setButton.deactivate(self)
                            self.releaseButton.activate(self)
                            self.gameState='set'



    def nextPlayer(self):
        a=interface.representation(self)
        self.followingPlayer()
        b=interface.representation(self)
        a.nextPlayer()
        if not self.players[self.playerToPlay].canHaveLegalMoves():
            self.nextPlayer()

    def whoPlaysNext(self):
        if self.playerToPlay<len(self.players)-1:
            return self.players[self.playerToPlay+1]
        return self.players[0]

    def whoPlaysAfter(self):
        if self.playerToPlay<len(self.players)-2:
            return self.players[self.playerToPlay+2]
        if self.playerToPlay==len(self.players)-2:
            return self.players[0]
        return self.players[1]

    def followingPlayer(self):
        if self.playerToPlay<len(self.players)-1:
            self.playerToPlay=self.playerToPlay+1
        else:
            self.playerToPlay=0

    def displayWhoToPlay(self):
        for i in range(len(self.players)):
            if i==self.playerToPlay:
                py.draw.rect(self.gameDisplay,self.players[i].color,(1145+30*i,45,20,20))
                py.draw.rect(self.gameDisplay,self.black,(1145+30*i,45,20,20),1)
            else:
                py.draw.rect(self.gameDisplay,self.players[i].color,(1150+30*i,50,10,10))
                py.draw.rect(self.gameDisplay,self.black,(1150+30*i,50,10,10),1)

    def displayDice(self):
        for d in range(len(self.dice)):
            if self.active[d]:
                self.gameDisplay.blit(self.activeDie[self.dice[d]],(1225+75*d,88))
            else:
                self.gameDisplay.blit(self.passiveDie[self.dice[d]],(1225+75*d,88))

    def run(self):


        self.configScreen()
        self.txtSurface=self.font.render('',True,self.black)
        font=py.font.Font(None,12)
        
        
        self.initializeGame()
        self.font=py.font.Font(None,9)
        self.wheel=self.shootingWheel(self)
        self.throwButton=self.button('Throw',(1150,100),(38,13),self.font,self.blue2,True,self)
        self.undoButton=self.button('Undo',(1150,150),(38,13),self.font,self.blue2,False,self)
        self.validateButton=self.button('Ultime Bafouille',(1200,150),(75,13),self.font,self.blue2,False,self)
        self.shootButton=self.button('Shoot',(1288,150),(38,13),self.font,self.blue2,False,self)
        self.shootReverseButton=self.button('Reverse',(1338,150),(38,13),self.font,self.blue2,False,self)
        self.setButton=self.button('Edit',(1288,700),(38,13),self.font,self.blue2,True,self)
        self.releaseButton=self.button('Release',(1338,700),(38,13),self.font,self.blue2,False,self)
        
        self.gameExit=False
        self.gameDisplay=py.display.set_mode(self.extraRes)
        py.display.set_caption("Vengeance a Chicago")
        
        for i in range(4):
            self.textBoxes.add(self.textBox('0',(1288+25*i,650),self,font,i))
        
        
        self.previousGameStates=[]
        self.gameState='throw'
        self.playerToPlay=0
        self.diceToThrow=2
        self.shootToShoot=0
        self.dice=[]
        self.active=[True,True]
        self.activeDie={}
        self.passiveDie={}
        self.legalMoves=[]
        self.shootLoc=0
        self.generateBackground(self.gameDisplay)

        self.columns=np.zeros((1,70))
        self.columns[0,:]=np.arange(70)
        self.rows=np.zeros((29,1))
        self.rows[:,0]=np.arange(29)
        self.nextShoot=[]
        self.nextDice=[]
        
        #self.info=Board.representState(self)
        for i in range(1,7):
            self.activeDie[i]=self.die(i,self.red,self.white,True,self)
            self.passiveDie[i]=self.die(i,self.red,self.white,False,self)
        
        count=0
        self.tick=' '
        while not self.gameExit:
        
            self.generateBackground(self.gameDisplay)
            self.wheel.update(self)
            self.pawns.update(self)
            self.passiveButtons.update(self)
            self.activeButtons.update(self)
            self.displayDice()
            self.selectedPawn.update(self)
            self.printText()
            self.displayWhoToPlay()
            self.activeTextBox.update(self)
            self.textBoxes.update(self)
            py.display.update()
            self.clock.tick(60)

        
        
            if self.gameState == 'throw':
                self.throwLoop()
            if self.gameState == 'move':
                self.moveLoop()
            if self.gameState == 'shoot':
                self.shootLoop()
            if self.gameState == 'set':
                self.setLoop()
            
            count=(count+1)%60
            if count>30:
                 self.tick=' '
            else:
                self.tick='|'
            self.clock.tick(60)

            for event in py.event.get():

                if event.type == py.QUIT:
                    py.quit()
        

    def startFast(self):
        self.whoPlays={}
        self.clock=py.time.Clock()
        self.pawns=py.sprite.Group()
        self.selectedPawn=py.sprite.Group()
        self.activeButtons=py.sprite.Group()
        self.passiveButtons=py.sprite.Group()
        self.textBoxes=py.sprite.Group()
        self.activeTextBox=py.sprite.Group()
        self.hasMoved=[]
        
        for i in range(4):
                self.whoPlays[i]=i
        self.distribution=np.cumsum(np.full((14),1.0/14.0,dtype='float32'))

            
    def runFast(self):
        
        py.init()
        self.font=py.font.Font(None,9)
        self.txtSurface=self.font.render('',True,self.black)
        font=py.font.Font(None,12)
        
        self.startFast()
        self.initializeGame()
        
        self.wheel=self.shootingWheel(self)
        self.throwButton=self.button('Throw',(1150,100),(38,13),self.font,self.blue2,True,self)
        self.undoButton=self.button('Undo',(1150,150),(38,13),self.font,self.blue2,False,self)
        self.validateButton=self.button('Ultime Bafouille',(1200,150),(75,13),self.font,self.blue2,False,self)
        self.shootButton=self.button('Shoot',(1288,150),(38,13),self.font,self.blue2,False,self)
        self.shootReverseButton=self.button('Reverse',(1338,150),(38,13),self.font,self.blue2,False,self)
        self.setButton=self.button('Edit',(1288,700),(38,13),self.font,self.blue2,True,self)
        self.releaseButton=self.button('Release',(1338,700),(38,13),self.font,self.blue2,False,self)
        
        self.gameExit=False
        self.gameDisplay=py.display.set_mode(self.extraRes)
        py.display.set_caption("Vengeance a Chicago")
        
        for i in range(4):
            self.textBoxes.add(self.textBox('0',(1288+25*i,650),self,font,i))
        
        
        self.previousGameStates=[]
        self.gameState='throw'
        self.playerToPlay=0
        self.diceToThrow=2
        self.shootToShoot=0
        self.dice=[]
        self.active=[True,True]
        self.activeDie={}
        self.passiveDie={}
        self.legalMoves=[]
        self.shootLoc=0
        self.generateBackground(self.gameDisplay)

        self.columns=np.zeros((1,70))
        self.columns[0,:]=np.arange(70)
        self.rows=np.zeros((29,1))
        self.rows[:,0]=np.arange(29)
        self.nextShoot=[]
        self.nextDice=[]
        
        #self.info=Board.representState(self)
        for i in range(1,7):
            self.activeDie[i]=self.die(i,self.red,self.white,True,self)
            self.passiveDie[i]=self.die(i,self.red,self.white,False,self)
        
        count = 0
        self.tick=' '
        while not self.gameExit:
        
            self.generateBackground(self.gameDisplay)
            self.wheel.update(self)
            self.pawns.update(self)
            self.passiveButtons.update(self)
            self.activeButtons.update(self)
            self.displayDice()
            self.selectedPawn.update(self)
            self.printText()
            self.displayWhoToPlay()
            self.activeTextBox.update(self)
            self.textBoxes.update(self)
            py.display.update()
            self.clock.tick(60)

        
        
            if self.gameState == 'throw':
                self.throwLoop()
            if self.gameState == 'move':
                self.moveLoop()
            if self.gameState == 'shoot':
                self.shootLoop()
            if self.gameState == 'set':
                self.setLoop()
            
            count=(count+1)%60
            if count>30:
                 self.tick=' '
            else:
                self.tick='|'
            self.clock.tick(60)

        for event in py.event.get():

                if event.type == py.QUIT:
                    py.quit()