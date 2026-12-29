function include() end
local function control()
  return {
    hidden=true,
    SetHide=function(self,v) self.hidden=v end,
    SetDisabled=function(self,v) self.disabled=v end,
    SetToolTipString=function(self,v) self.tip=v end,
    SetText=function(self,v) self.text=v end,
    RegisterCallback=function(self,_,fn) self.click=fn end,
    SetInputHandler=function() end
  }
end
Controls={Cast=control(),ManaBar=control()}
ContextPtr=control()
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
GameInfo={Buildings={BUILDING_EXPLOSION_CIRCLE={Index=7}}}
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
  GetCities=function(self) return self end,
  Members=function() return ipairs({city}) end,
  GetProperty=city.GetProperty
}
Players={[0]=player}
function testTarget()
  local bar,cast=Controls.ManaBar,Controls.Cast
  assert(ContextPtr.hidden)
  id=0
  Events.LoadScreenClose()
  assert(not ContextPtr.hidden and not bar.hidden and bar.text=='LOC_KS_MANA_BAR1' and cast.hidden)
  chosen=city
  Events.CitySelectionChanged()
  assert(not cast.hidden and cast.disabled and cast.tip=='LOC_KS_CAST_BUILD')
  city.built=true
  Events.CityProductionCompleted(0)
  assert(not cast.disabled)
  city.pillaged=true
  Events.GameCoreEventPublishComplete()
  assert(cast.disabled and cast.tip=='LOC_KS_CAST_REPAIR')
  city.pillaged=false
  chosen=nil
  bar.click()
  assert(chosen==city and not cast.disabled)
  player.KS_MANA=0
  Events.GameCoreEventPublishComplete()
  assert(cast.disabled and bar.text=='LOC_KS_MANA_BAR0')
  leader='LEADER_AQUA'
  Events.LocalPlayerChanged()
  assert(ContextPtr.hidden and bar.hidden and cast.hidden)
end
