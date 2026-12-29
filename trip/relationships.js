(() => {
 const profile=window.PaldoBonds[document.documentElement.dataset.route];
 if(!profile)return;
 const key='bond_'+profile.id, image=key+'.webp';
 let panelBusy=false;

 const enabled=()=>age>=18;
 const playable=()=>enabled()&&!record.completed&&!record.lost&&!(typeof lockMessage==='string'&&lockMessage);
 const affinity=()=>record.relationship.affinity;
 const chance=value=>value>=90?.75:value>=80?.55:value>=70?.35:0;
 const placeFor=step=>step==='found'?profile.first:profile.second;

 function seed(){
  const raw=params.get('aff_'+profile.id)??params.get('affection');
  return raw!==null&&raw.trim()&&Number.isFinite(Number(raw))?clamp(Math.round(Number(raw)),0,100):0;
 }
 function ensureState(){
  if(record.relationship?.partner!==profile.id||!Number.isFinite(record.relationship.affinity)){
   const starting=seed();
   record.relationship={
    partner:profile.id,starting,affinity:starting,earned:0,stage:'waiting',
    rollDay:0,letterDay:0,firstDay:0,followDay:0,choice:-1,ending:''
   };
  }
  const s=record.relationship;
  s.earned??=s.affinity-s.starting;
  const launch=params.get('bond_launch');
  if(launch&&s.launch!==launch){
   const applied=params.has('bond_earned')?Number(params.get('bond_earned')):
    Number(params.get('bond_last'))-s.starting;
   s.affinity=clamp(seed()+s.earned-applied,0,100);
   s.launch=launch;
   save();
  }
 }
 function setAffinity(delta){
  const s=record.relationship, before=s.affinity;
  s.affinity=clamp(s.affinity+delta,0,100);
  const change=s.affinity-before;
  s.earned+=change;
  return change;
 }
 function visit(){
  if(!playable())return;
  ensureState();
  const s=record.relationship;
  if(record.room!==profile.first[0]||s.stage!=='waiting'||s.rollDay===record.day||!chance(affinity()))return;
  s.rollDay=record.day;
  if(Math.random()<chance(affinity())){
   s.stage='found';
   tell('길가에 낯익은 사람이 보여요.');
  }
  save();
 }
 function objects(){
  if(!playable()||!record.relationship)return [];
  const s=record.relationship;
  const step=s.stage;
  if(step!=='found'&&(step!=='promise'||record.day<s.followDay))return [];
  const [room,x,y]=placeFor(step);
  if(record.room!==room)return [];
  return [{x,y,r:83,h:88,file:image,kind:'story',name:profile.name+'와 이야기하기',short:'✦ '+profile.name,fn:step==='found'?firstScene:followScene}];
 }
 function backdrop(room){
  const view=makeScene(ROOMS[room].file,'linear-gradient(90deg,#10262149,#0c2b2552)');
  view.classList.add('bond-scenery');
  const person=picture(image);
  person.className='bond-portrait';
  view.append(person);
  return view;
 }
 function firstScene(){
  const s=record.relationship;
  if(!playable()||s.stage!=='found')return;
  const story=profile.choices.map(([label,text,delta],index)=>[label,()=>takeFirst(index,text,delta)]);
  showPanel(profile.title,[profile.arrival,profile.opening],{
   voice:image,theme:'wide-panel',media:backdrop(profile.first[0]),
   actions:[...story,['잠시 뒤에',closePanel,{alt:true}]]
  });
 }
 function takeFirst(index,text,delta){
  const s=record.relationship;
  if(!playable()||s.stage!=='found')return;
  s.stage='promise';s.choice=index;s.firstDay=record.day;
  s.followDay=Math.min(TRIP_DAYS,record.day+1);
  record.encounters[key]=true;
  setAffinity(delta);save();refreshNear();
  const when=s.followDay===record.day?'오늘':'내일부터';
  showPanel(profile.name,[text,when+' '+ROOMS[profile.second[0]].name+'에서 다시 만날 수 있어요. 호감도 '+affinity()+'.'],{
   voice:image,actions:[['약속을 기억하기',closePanel],['인연 기록',openMenu,{alt:true}]]
  });
 }
 function followScene(){
  const s=record.relationship;
  if(!playable()||s.stage!=='promise'||record.day<s.followDay)return;
  const [quiet,heart]=profile.endings;
  showPanel(profile.title,[profile.follow[s.choice]||profile.follow[0],profile.question,
    affinity()<90?'호감도가 90이 되면 속마음을 나누는 대사가 열려요.':'서로 깊은 마음을 이야기할 수 있어요.'
  ],{
   voice:image,theme:'wide-panel',media:backdrop(profile.second[0]),
   actions:[
    [quiet[0],()=>finish('promise'),{alt:true}],
    [heart[0],()=>finish('heart'),{disabled:affinity()<90}],
    ['잠시 뒤에',closePanel,{alt:true}]
   ]
  });
 }
 function finish(ending){
  const s=record.relationship;
  if(!playable()||s.stage!=='promise'||record.day<s.followDay||ending==='heart'&&affinity()<90)return;
  const [,text,keepsake,delta]=profile.endings[ending==='heart'?1:0];
  s.stage='finished';s.ending=ending;s.lastDay=record.day;
  setAffinity(delta);
  record.tales[key]=true;
  if(!record.rewards.some(r=>r.id===keepsake))record.rewards.push({kind:'item',id:keepsake,stat:{}});
  save();refreshNear();
  showPanel(ending==='heart'?'둘만의 마음':'둘만의 약속',[text,'기념품 · '+keepsake+' · 호감도 '+affinity()],{
   voice:image,theme:'wide-panel',media:backdrop(profile.second[0]),
   actions:[['유람으로 돌아가기',closePanel],['인연 기록',openMenu,{alt:true}]]
  });
 }
 function openMenu(){
  if(!playable())return;
  ensureState();
  const s=record.relationship;
  const firstPlace=ROOMS[profile.first[0]].name,secondPlace=ROOMS[profile.second[0]].name;
  const note=s.stage==='finished'?'인연 이야기를 마쳤어요. '+(s.ending==='heart'?'서로의 속마음':'둘만의 약속')+'이 기록됐어요.':
   s.stage==='promise'?'다시 만날 곳 · '+secondPlace+' · '+s.followDay+'일째부터':
   s.stage==='found'?firstPlace+'에 '+profile.name+'가 와 있어요.':
   affinity()<70?'호감도 70부터 '+firstPlace+'에서 우연히 만날 수 있어요.':
   s.rollDay===record.day?'오늘은 '+profile.name+'를 마주치지 않았어요. 내일 '+firstPlace+'에서 다시 살펴보세요.':
   firstPlace+' 방문 시 오늘의 만남 확률 '+Math.round(chance(affinity())*100)+'%.';
  const actions=[];
  if(s.stage!=='finished'){
   const area=s.stage==='promise'?profile.second[0]:profile.first[0];
   actions.push([ROOMS[area].name+' 쪽으로 걷기',()=>walkToBond(area),{
    disabled:s.stage==='waiting'&&(affinity()<70||s.rollDay===record.day)||s.stage==='promise'&&record.day<s.followDay
   }]);
  }else actions.push(['마지막 이야기를 다시 읽기',recall,{alt:true}]);
  actions.push(['서찰 쓰기',letter,{alt:true,disabled:s.letterDay===record.day}],['돌아가기',closePanel,{alt:true}]);
  showPanel(profile.name+' · 인연 기록',['호감도 '+affinity()+' / 100',note,s.letterDay===record.day?'오늘 서찰을 보냈어요.':'서찰을 하루 한 번 보내 호감도를 쌓을 수 있어요.'],{
   voice:image,actions
  });
 }
 function recall(){
  const row=profile.endings[record.relationship.ending==='heart'?1:0];
  showPanel(profile.title,[row[1],'기념품 · '+row[2]],{voice:image,media:backdrop(profile.second[0]),actions:[['인연 기록',openMenu,{alt:true}]]});
 }
 function walkToBond(room){
  closePanel();
  if(record.room===room){visit();refreshNear();const npc=objects()[0];if(npc)approach(npc);}
  else{guide=room;continueGuide();}
 }
 function letter(){
  if(!playable()||record.relationship.letterDay===record.day)return;
  const form=node('form'), label=node('label',profile.name+'에게 전할 말'), input=node('textarea'), submit=node('button','서찰 보내기');
  const status=node('p','','error');
  input.id='bond-message';label.htmlFor=input.id;input.required=true;input.maxLength=240;
  input.placeholder='상대에게 들려주고 싶은 이야기를 적어 보세요.';
  status.setAttribute('role','status');
  submit.type='submit';form.append(label,input,submit,status);
  form.onsubmit=async event=>{
   event.preventDefault();const message=input.value.trim();
   if(!message||panelBusy||!playable()||record.relationship.letterDay===record.day)return;
   panelBusy=true;submit.disabled=true;status.textContent='서찰을 읽고 있어요.';
   try{
    const verdict=await window.AssiJudge.judge('letter_'+profile.id,message,{age});
    if(!form.isConnected||!playable())return;
    if(verdict.banned){status.textContent='서로 해치지 않는 말로 다시 써 보세요.';return;}
    if(verdict.tier==='unknown'){status.textContent='상대가 떠올릴 만한 일이나 안부를 한 줄 더 적어 보세요.';return;}
    const change={great:8,good:5,plain:2,bad:-3}[verdict.tier]||0;
    record.relationship.letterDay=record.day;
    const earned=setAffinity(change);save();
    const reaction=change>4?'서찰을 곁에 두고 한 번 더 읽었다는 답장이 왔어요.':change>0?'고맙다는 짧은 답장이 왔어요.':'짧게 안부만 적힌 답장이 왔어요.';
    showPanel(profile.name+'의 답장',[reaction,'호감도 '+(earned>=0?'+':'')+earned+' · 현재 '+affinity()],{voice:image,actions:[['인연 기록',openMenu],['유람 계속하기',closePanel,{alt:true}]]});
   }catch{if(form.isConnected)status.textContent='잠시 뒤에 서찰을 다시 보내 보세요.';}
   finally{panelBusy=false;submit.disabled=false;}
  };
  showPanel(profile.name+'에게 쓰는 서찰','답장은 인연 기록에 반영돼요.',{voice:image,form,actions:[['인연 기록',openMenu,{alt:true}]]});
  input.focus();
 }
 async function start(){
  if(!enabled())return;
  ensureState();
  const button=$('bond-open');
  button.hidden=false;button.onclick=openMenu;
  await asset(image);
 }
 function result(){
  const s=record.relationship;
  if(!enabled()||!s||s.stage==='waiting'&&!s.earned)return {};
  return {relationships:{[profile.id]:{
   schema:2,affinity:s.affinity,starting:s.starting,change:s.earned,met:s.firstDay>0,
   ending:s.ending||null
  }}};
 }
 window.PaldoRelationships=Object.freeze({visit,objects,start,result});
})();
