(() => {
 'use strict';
 const nativeFetch=window.fetch.bind(window);
 window.fetch=async function(input,init){
  const url=String(input&&input.url||input);
  if(/model_quantized\.onnx(\?|$)/.test(url)){
   const parts=await Promise.all([1,2].map(i=>nativeFetch(url.replace('model_quantized.onnx','model_quantized.onnx.part'+i),init)));
   if(parts.every(r=>r.ok)){const blob=new Blob(await Promise.all(parts.map(r=>r.arrayBuffer())));
    return new Response(blob,{status:200,headers:{'Content-Type':'application/octet-stream','Content-Length':String(blob.size)}});}
  }
  return nativeFetch(input,init);
 };
 const base=new URL('.',document.currentScript.src);
 const data=window.AssiJudgeData;
 const lower={great:'good',good:'plain',plain:'plain',bad:'bad'};
 const empty=mode=>({intent:null,score:0,tier:'unknown',banned:false,mode});
 const fetchJSON=async path=>{
  const response=await fetch(new URL(path,base));
  if(!response.ok)throw new Error('파일을 읽지 못했어요.');
  return response.json();
 };
 const normalize=text=>text.normalize('NFKC').toLowerCase().trim();
 const compact=text=>normalize(text).replace(/[\s\p{P}]/gu,'');
 const cleanEnglish=text=>' '+normalize(text).replace(/[^\p{L}\p{N}]+/gu,' ').trim()+' ';
 const hasTerm=(text,term)=>/[가-힣]/.test(term)?compact(text).includes(compact(term)):cleanEnglish(text).includes(cleanEnglish(term));
 let setup, active=null, modelName='', lastProgress=0, notice='';
 const listeners=new Set();
 const signal=value=>{
  lastProgress=Math.max(lastProgress,Math.min(1,value));
  for(const fn of listeners)try{fn(lastProgress);}catch{}
 };
 async function load(){
  if(location.protocol==='file:')throw new Error('파일로 연 화면은 낱말 판정으로 실행돼요.');
  let pref=null;try{pref=localStorage.getItem('yh_ai_judge');}catch{}
  if(pref==='0'||(pref==null&&matchMedia('(pointer:coarse)').matches))throw new Error('설정에 따라 낱말 판정으로 실행해요.');
  const [{env,pipeline},config,bank]=await Promise.all([
    import(new URL('lib/transformers.min.js',base)),
    fetchJSON('config.json'),
    fetchJSON('scenes.vec.json')
  ]);
  if(bank.model!==config.model||!bank.scenes)throw new Error('문장 벡터가 모델과 맞지 않아요.');
  modelName=config.model;
  env.allowRemoteModels=false;
  env.allowLocalModels=true;
  env.localModelPath=new URL('models/',base).href;
  env.useBrowserCache=true;
  env.backends.onnx.wasm.wasmPaths=new URL('lib/',base).href;
  env.backends.onnx.wasm.numThreads=1;
  if('proxy' in env.backends.onnx.wasm)env.backends.onnx.wasm.proxy=false;
  signal(.12);
  const pipe=await pipeline('feature-extraction',config.model,{
    quantized:true,
    progress_callback:event=>{
      if(event.status==='progress'&&event.file?.endsWith('.onnx')){
        signal(.15+Math.min(100,event.progress||0)*.0075);
      }
    }
  });
  active={pipe,bank:bank.scenes,prefix:config.model.includes('e5-')?'query: ':''};
  signal(1);
  return true;
 }
 function init(onProgress){
  const callback=typeof onProgress==='function'?onProgress:null;
  if(callback){listeners.add(callback);try{callback(lastProgress);}catch{}}
  setup??=load().catch(error=>{
   notice=error?.message||'낱말 판정으로 전환했어요.';
   return false;
  });
  return callback?setup.finally(()=>listeners.delete(callback)):setup;
 }
 function keyword(scene,text){
  let best=null,bestPoints=0;
  for(const intent of scene.intents){
   const points=intent.keywords.reduce((sum,word)=>sum+(hasTerm(text,word)?Math.min(12,4+compact(word).length):0),0);
   if(points>bestPoints){best=intent;bestPoints=points;}
  }
  if(!best)return empty('keyword');
  return {intent:best.name,score:Math.min(.98,.62+bestPoints*.015),tier:best.tier,banned:false,mode:'keyword'};
 }
 function bestVector(scene,vectors,input){
  let score=-1,best=null;
  for(let i=0;i<vectors.length;i++)for(const sample of vectors[i]){
   let dot=0;
   for(let j=0;j<input.length;j++)dot+=input[j]*sample[j];
   if(dot>score){score=dot;best=scene.intents[i];}
  }
  score=Math.max(0,Math.min(score,1));
  if(!best||score<.45)return {...empty('ai'),score};
  return {intent:best.name,score,tier:score<=.6?lower[best.tier]:best.tier,banned:false,mode:'ai'};
 }
 async function judge(sceneId,input,options={}){
  const scene=data.scenes[sceneId];
  const text=normalize(String(input??'')).slice(0,600);
  if(!scene||!text||scene.adult&&Number.isFinite(options.age)&&options.age<18)return empty(active?'ai':'keyword');
  if([...data.banned.ko,...data.banned.en].some(word=>hasTerm(text,word))){
   return {intent:null,score:0,tier:'bad',banned:true,mode:!options.keyword&&active?'ai':'keyword'};
  }
  if(options.keyword)return keyword(scene,text);
  if(!active){
   let timeout;
   try{await Promise.race([init(),new Promise(resolve=>{timeout=setTimeout(resolve,4500);})]);}
   finally{clearTimeout(timeout);}
  }
  if(active?.bank[sceneId]){
   try{
    const extractor=active;
    const [vector]=(await extractor.pipe(extractor.prefix+text,{pooling:'mean',normalize:true})).tolist();
    return bestVector(scene,extractor.bank[sceneId],vector);
   }catch{active=null;notice='이 환경에서 문장 모델을 실행하지 못했어요.';}
  }
  return keyword(scene,text);
 }
 window.AssiJudge=Object.freeze({init,judge,status:()=>({mode:active?'ai':'keyword',model:modelName,progress:lastProgress,notice})});
})();
