(() => {
'use strict';
const canvas=document.getElementById('canvas'),out=document.getElementById('cad-status');
const element=id=>document.getElementById(id);
const buttons=['new','open','save','example','example-kind','fullscreen'];
const status=(text)=>{out.textContent=text;};
let ready=false, serial=0;
canvas.addEventListener('contextmenu',e=>e.preventDefault());
canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();status('Контекст WebGL потерян. Перезагрузите страницу редактора.');});
function native(name,types=[],args=[]){if(!ready)throw Error('Редактор ещё загружается.');return appModule.ccall(name,'number',types,args);}
function focusCanvas(){canvas.focus({preventScroll:true});}
const appModule = window.Module = {
 canvas, locateFile:(path,prefix)=>path==='ourpaint_imgui.wasm' ? prefix+'ourpaint_imgui-v030.wasm' : prefix+path, print: (...s)=>console.log(...s), printErr: (...s)=>console.error(...s),
 onCadReady:()=>{ready=true;buttons.forEach(id=>element(id).disabled=false);out.dataset.ready='true';status('');},
 onCadError:text=>{console.error(text);status(text);},
 onAbort:()=>{ready=false;delete out.dataset.ready;buttons.forEach(id=>element(id).disabled=true);status('Редактор не запустился. Проверьте поддержку WebGL 2 и перезагрузите страницу.');}
};
function guard(fn){return async ()=>{try{await fn();}catch(e){status(e.message||'Не удалось выполнить действие.');console.error(e);}};}
function openBytes(bytes,label,frame=null){
 if(bytes.byteLength>16*1024*1024)throw Error('Файл превышает лимит 16 МБ.');
 const path='/cad-import-'+(++serial)+'.ourp';
 appModule.FS.writeFile(path,bytes);
 const result=native('cad_open',['string'],[path]);
 try{appModule.FS.unlink(path);}catch{}
 if(!result)throw Error('Не удалось открыть этот файл .ourp. Проверьте формат и версию.');
 if(frame)native('cad_frame',['number','number','number','number'],frame);
 status('Открыт '+label+'.');focusCanvas();
}
element('open').addEventListener('click',()=>element('file').click());
element('file').addEventListener('change',guard(async()=>{const f=element('file').files[0];element('file').value='';if(!f)return;if(f.size>16*1024*1024)throw Error('Файл превышает лимит 16 МБ.');openBytes(new Uint8Array(await f.arrayBuffer()),f.name);}));
const samples={
 bracket:{file:'pololu-2266-constrained.ourp',label:'кронштейн Pololu 2266',frame:[-25,-4,25,57]},
 cam:{file:'smooth-cam.ourp',label:'кулачок',frame:[-32,-30,32,33]}
};
element('example').addEventListener('click',guard(async()=>{
 const sample=samples[element('example-kind').value];
 if(!sample)return;
 const r=await fetch('./lab-assets/'+sample.file);
 if(!r.ok)throw Error('Эскиз-пример недоступен.');
 openBytes(new Uint8Array(await r.arrayBuffer()),'пример: '+sample.label,sample.frame);
 element('lab-editor').scrollIntoView({block:'nearest'});
}));
element('new').addEventListener('click',guard(()=>{if(!confirm('Создать новый эскиз? Нескачанные изменения в текущем эскизе будут потеряны.'))return;if(!native('cad_new'))throw Error('Не удалось создать эскиз.');status('Новый эскиз.');focusCanvas();}));
element('save').addEventListener('click',guard(()=>{const path='/cad-export-'+(++serial)+'.ourp';if(!native('cad_save',['string'],[path]))throw Error('Не удалось сохранить эскиз.');const blob=new Blob([appModule.FS.readFile(path)],{type:'application/octet-stream'});try{appModule.FS.unlink(path);}catch{}const u=URL.createObjectURL(blob);const a=document.createElement('a');a.href=u;a.download='ourpaint.ourp';a.click();setTimeout(()=>URL.revokeObjectURL(u),15000);status('Эскиз скачан: ourpaint.ourp.');focusCanvas();}));
element('fullscreen').addEventListener('click',guard(async()=>{if(document.fullscreenElement){await document.exitFullscreen();return;}await element('lab-editor').requestFullscreen();focusCanvas();}));
addEventListener('error',e=>{if(!ready&&e.target?.src?.endsWith('/ourpaint_imgui-v030.js'))status('Файл приложения не загрузился. Перезагрузите страницу.');},true);
})();
