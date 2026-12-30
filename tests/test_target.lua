function include() end
local function control()
  return {
    hidden=true,
    IsHidden=function(self) return self.hidden end,
    ChangeParent=function(self,parent) self.parent=parent end,
    GetParent=function(self) return self end,
    SetIcon=function(self,icon) self.icon=icon end,
    CalculateSize=function() end,ReprocessAnchoring=function() end,
    SetHide=function(self,v) self.hidden=v end,
    SetDisabled=function(self,v) self.disabled=v end,
    SetToolTipString=function(self,v) self.tip=v end,
    SetText=function(self,v) self.text=v end,
    RegisterCallback=function(self,_,fn) self.click=fn end,
    SetInputHandler=function(self,fn) self.input=fn end,
    SetWorldPositionVal=function(self,x,y,z) self.world={x,y,z} end,
    SetOffsetVal=function() end, SetSizeVal=function() end, SetAlpha=function() end,
    SetUpdate=function(self,fn) self.frame=fn end,
    ClearUpdate=function(self) self.frame=nil end
  }
end
Controls={Cast=control(),CastIcon=control()}
ContextPtr=control()
local portrait=control()
function portrait:TrySetIcon(name) self.icon=name end
local actions=control()
local manaLabel=control()
function manaLabel:GetToolTipString() return self.tip end
local stack={GetChildren=function() return {{GetChildren=function() return {manaLabel} end}} end}
function ContextPtr:LookUpControl(path)
  if path=='/InGame/UnitPanel/UnitIcon' then return portrait end
  if path=='/InGame/TopPanel/ResourceStack' then return stack end
  assert(path=='/InGame/CityPanel/ActionStack')
  return actions
end
Mouse={eLClick=1}
UILens={CreateLensLayerHash=function() return 1 end}
Locale={Lookup=function(key,n) return key..(n or '') end}
Events=setmetatable({}, {__index=function(t,k)
  local event={Add=function(fn) t[k]=fn end}
  return event
end})
local id,leader,chosen=-1,'LEADER_MEGUMIN',nil
Game={GetLocalPlayer=function() return id end}
UI={GetHeadSelectedCity=function() return chosen end,SelectCity=function(c) chosen=c end,LookAtPlot=function() end}
GameInfo={Resources={RESOURCE_KS_MANA={Index=9,Name='Mana'}},Buildings={BUILDING_EXPLOSION_CIRCLE={Index=7}}}
PlayerConfigurations={[0]={
  GetCivilizationTypeName=function() return 'CIVILIZATION_AXEL' end,
  GetLeaderTypeName=function() return leader end
}}
local city={
  GetOwner=function() return 0 end,
  GetBuildings=function(self) return self end,
  HasBuilding=function(self,i) return i==7 and self.built end,
  IsPillaged=function(self) return self.pillaged end,
  GetProperty=function(self,k) return self[k] end,
  GetX=function() return 1 end,GetY=function() return 1 end
}
local player={
  GetResources=function(self) return self end,
  GetResourceAmount=function(self,i) assert(i==9);return self.stock or 1 end,
  GetCities=function(self) return self end,
  Members=function() return ipairs({city}) end,
  GetProperty=city.GetProperty
}
Players={[0]=player}
function addSprite(name) Controls[name]=control() end
local function testEffect()
  local requests=0
  local tile={GetX=function() return 3 end,GetY=function() return 5 end,GetIndex=function() return 17 end}
  function tile:GetOwner() return self.owner or -1 end
  function player:GetID() return 0 end
  function player:GetDiplomacy() return self end
  function player:IsAtWarWith() return false end
  function player:CanDeclareWarOn() return not self.blocked end
  function player:HasMet() return true end
  WarTypes={SURPRISE_WAR=5}
  Units={GetUnitsInPlot=function() return {} end}
  Players[1]={GetID=function() return 1 end}
  PlayerManager={GetAlive=function() return {} end,GetAliveMajors=function() return {player,Players[1]} end,GetAliveMinors=function() return {} end}
  PlayerConfigurations[1]={GetCivilizationDescription=function() return 'France' end}
  function city:GetID() return 9 end
  local cat={GetX=function() return 60 end,GetY=function() return 1 end}
  local distant={GetX=cat.GetX,GetY=cat.GetY,GetIndex=function() return 72 end}
  KS.chomusuke=function() return cat end
  GameInfo.Units={UNIT_CHOMUSUKE={BaseSightRange=3}}
  GameInfo.UnitPromotions={}
  PlayersVisibility={[0]={IsVisible=function() return true end}}
  KS.each=function(x,_,r,fn)
    if x==60 then assert(r==3); fn(distant)
    elseif x==1 then assert(r==12); fn(tile)
    else assert(r==2); fn(tile) end
  end

  PlayerOperations={EXECUTE_SCRIPT=4}
  MouseEvents={LButtonUp=1,RButtonUp=2}
  KeyEvents={KeyUp=3}
  Map={GetPlotByIndex=function() return tile end,GetPlotDistance=function(x,_,a) return math.abs(x-a) end}
  UI.GetCursorPlotID=function() return 17 end
  UI.GridToWorld=function(x,y) return x*10,y*10,0 end
  UI.GetColorValue=function() return 0 end
  UI.RequestPlayerOperation=function(owner,op,args)
    assert(owner==0 and op==4 and args.CityID==9 and args.Radius==2 and args.TargetX==3 and args.TargetY==5)
    requests=requests+1
  end
  UILens.ToggleLayerOn=function() end
  UILens.ToggleLayerOff=function() end
  UILens.ClearLayerHexes=function() end
  UILens.SetLayerHexesColoredArea=function(_,_,tiles) assert(#tiles==2 and tiles[1]==17 and tiles[2]==72) end
  local popup
  PopupDialogInGame={new=function()
    return {
      AddText=function(self,text) self.text=text end,
      AddCancelButton=function(self,_,fn) self.cancel=fn end,
      AddConfirmButton=function(self,label,fn) self.confirm=fn; self.label=label end,
      Open=function(self) popup=self end,
    }
  end}
  local function launch()
    Controls.Cast.click()
    local click={GetMessageType=function() return 1 end}
    local over=true
    UIManager={GetMousePos=function() return over and 10 or 100,10 end}
    function Controls.Cast:GetScreenOffset() return 0,0 end
    function Controls.Cast:GetSizeX() return 44 end
    function Controls.Cast:GetSizeY() return 53 end
    assert(ContextPtr.input({GetMessageType=function() return MouseEvents.RButtonUp end}))
    assert(not ContextPtr.input(click))
    Controls.Cast.click()
    over=false
    assert(not ContextPtr.input(click))
    Controls.Cast.click()
    local before=requests
    assert(ContextPtr.input(click))
    assert(popup and not ContextPtr.frame and requests==before)
    assert(popup.label=='LOC_KS_FIRE' and popup.text=='LOC_KS_CONFIRM_TARGET2')
    popup.cancel()
    popup.confirm()
    tile.owner=1
    assert(ContextPtr.input(click))
    assert(popup.label=='LOC_KS_WAR_FIRE' and popup.text:find('France'))
    popup.cancel()
    player.blocked=true
    assert(ContextPtr.input(click))
    assert(not popup.confirm and popup.text=='LOC_KS_WAR_BLOCKED')
    popup.cancel()
    tile.owner=nil
    player.blocked=false
    assert(not ContextPtr.frame and requests==before)
    assert(ContextPtr.input(click))
    popup.confirm()
    popup.confirm()
  end
  launch()
  assert(Controls.Cast.disabled and Controls.Explosion.world[1]==30)
  Events.GameCoreEventPublishComplete()
  ContextPtr.frame(1.5)
  assert(requests==0 and not Controls.Column.hidden and Controls.Cast.disabled)
  ContextPtr.frame(0.2)
  assert(requests==1 and not Controls.Shock.hidden)
  ContextPtr.frame(1.3)
  assert(requests==1 and not ContextPtr.frame and Controls.Explosion.hidden)
  launch()
  Events.LocalPlayerTurnEnd()
  assert(requests==1 and not ContextPtr.frame and Controls.Explosion.hidden)
end
function testTarget()
  GameInfo.GreatPersonIndividuals={GREAT_PERSON_INDIVIDUAL_CECILY={Index=17}}
  local individual=18
  UI.GetHeadSelectedUnit=function() return {GetGreatPerson=function() return {GetIndividual=function() return individual end} end} end
  Events.UnitSelectionChanged()
  assert(not portrait.icon)
  individual=17
  Events.UnitSelectionChanged()
  assert(portrait.icon=='ICON_KS_CECILY_PORTRAIT')
  UI.GetHeadSelectedUnit=nil
  local cast=Controls.Cast
  assert(ContextPtr.hidden)
  id=0
  manaLabel.tip='Uranium[NEWLINE]51/55 stock[NEWLINE]Mana[NEWLINE]1/30 stock[NEWLINE]Oil[NEWLINE]4/55 stock'
  Events.LoadScreenClose()
  assert(manaLabel.tip=='Uranium[NEWLINE]51/55 stock[NEWLINE]Mana[NEWLINE]1/1 stock[NEWLINE]Oil[NEWLINE]4/55 stock')
  manaLabel.tip='Mana[NEWLINE]1/90 stock'
  Events.PlayerResourceChanged()
  assert(manaLabel.tip=='Mana[NEWLINE]1/1 stock')
  assert(not ContextPtr.hidden and cast.hidden)
  chosen=city
  Events.CitySelectionChanged()
  assert(not cast.hidden and cast.disabled and cast.tip:find('LOC_KS_CAST_BUILD'))
  city.built=true
  Events.CityProductionCompleted(0)
  assert(not cast.disabled)
  city.pillaged=true
  Events.GameCoreEventPublishComplete()
  assert(cast.disabled and cast.tip:find('LOC_KS_CAST_REPAIR'))
  city.pillaged=false
  assert(cast.parent==actions and Controls.CastIcon.icon=='ICON_BUILDING_EXPLOSION_CIRCLE')
  chosen=nil
  Events.CitySelectionChanged()
  assert(cast.hidden)
  chosen=city
  player.stock=0
  Events.GameCoreEventPublishComplete()
  assert(cast.disabled and cast.tip:find('LOC_KS_CAST0'))
  player.stock=1
  Events.GameCoreEventPublishComplete()
  testEffect()
  leader='LEADER_AQUA'
  Events.LocalPlayerChanged()
  assert(ContextPtr.hidden and cast.hidden)
end
