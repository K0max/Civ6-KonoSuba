local callbacks={}
local function register(_,name)
  return {Add=function(fn) callbacks[name]=fn end}
end
LuaEvents=setmetatable({},{__index=register})
Events=LuaEvents
local image,anchor,fallback={hidden=true},{},{alpha=1}
Controls={KSLeader=image}
function anchor:GetScreenOffset() return 1440,540 end
function image:ChangeParent(a) assert(a==anchor) end
function image:SetTexture(n) self.name=n end
function image:HasTexture() return self.name~=nil end
function image:UnloadTexture() self.name=nil end
function image:SetHide(v) self.hidden=v end
function image:SetSizeVal(w,h) assert(w==h and h<=1080) end
function image:ReprocessAnchoring() end
function fallback:SetAlpha(v) self.alpha=v end
ContextPtr={LookUpControl=function(_,path)
  if path:find('LeaderAnchor') then return anchor end
  if path:find('FallbackLeaderImage') then return fallback end
end}
UIManager={GetScreenSizeVal=function() return 1920,1080 end}
local position=1440
UI={SetLeaderPosition=function(x,y) assert(y==540);position=x end}
GameInfo={LoadingInfo={}}
PlayerConfigurations={}
for id,code in pairs({[0]='AQUA','MEGUMIN','DARKNESS','KAZUMA','TRAJAN'}) do
  PlayerConfigurations[id]={GetLeaderTypeName=function() return 'LEADER_'..code end,
      GetCivilizationTypeName=function() return code=='TRAJAN' and 'CIVILIZATION_ROME' or 'CIVILIZATION_AXEL' end}
  GameInfo.LoadingInfo['LEADER_'..code]={ForegroundImage='FALLBACK_NEUTRAL_'..code..'.dds'}
end
function testScenes()
  callbacks.DiploScene_SceneOpened(0)
  callbacks.LeaderScreenFinishedLoading()
  assert(image.name=='FALLBACK_NEUTRAL_AQUA.dds' and not image.hidden and fallback.alpha==0 and position>1920)
  callbacks.DiploScene_LeaderSelect(1)
  assert(image.name=='FALLBACK_NEUTRAL_MEGUMIN.dds')
  callbacks.DiploScene_LeaderSelect(4)
  assert(image.hidden and not image.name and fallback.alpha==1 and position==1440)
  callbacks.DiploScene_CinemaSequence(0)
  assert(image.name=='FALLBACK_NEUTRAL_AQUA.dds')
  callbacks.DiploScene_SceneClosed()
  callbacks.LeaderScreenFinishedLoading()
  assert(image.hidden and not image.name and fallback.alpha==1 and position==1440)
end
