'use strict'
const $=s=>document.getElementById(s)
const plates={
 Front:['墨绿四门轿车','轻微向前俯冲的腰线从方灯接到车尾。看两扇门上沿的长反光，检查车身曲面怎样接在一起。','skin'],
 Rear:['行李厢与尾灯','高位后翼子板包住尾灯，排气管在后保险杠下方收尾。','skin'],
 Flank:['侧面比例','从侧面检查前后悬、窗柱和轮拱。前轴到后轴相距 2,640 毫米。','skin'],
 Detail:['前灯总成','主灯、转向灯和格栅各有独立框架。看灯罩上的竖纹和金属亮边。','skin'],
 Wheel:['轮辋与胎面','五颗螺栓、气门嘴和胎肩分块。黄色小标让转角在慢放时也容易辨认。','skin'],
 Interior:['驾驶位','暖色座舱、指针式仪表、三踏板和四挡排挡杆。此镜头移去了座椅，给相机留空间。','box'],
 Open:['机舱','移去机盖后，沿着空气滤清器、进气管和缸盖找四根高压线。散热器在车头一侧。','frame'],
 Structure:['承载结构','拿掉上车体和座椅，保留前舱、地板、传动通道和两端轮拱。','frame'],
 Base:['底部走线','从车底向上观察传动轴、排气管和后桥的相对位置。','frame'],
 Plan:['底盘俯视','沿车辆中心线，从纵置发动机向后找到变速箱、传动轴和后桥。','frame'],
 Knuckle:['悬架近景','移去近侧车轮后，可以看到制动盘、转向拉杆和弹簧支柱。','steer'],
 Prop:['十四圈','一挡把 14 圈变为 4 圈，主减速器再把 4 圈变为 1 圈。进入可动剖面，拖到第 224 帧验算。','train'],
 Engine:['四缸与配气','1、4 缸同步升降，2、3 缸反向。两根活塞同时到顶，只有一缸进入做功行程。','motor'],
 Belt:['正时传动','曲轴转两圈，凸轮轴转一圈。金色标记便于比对相位，带面做了简化。','motor'],
 Gear:['四挡手动变速箱','齿轮一直相互啮合。红色拨叉带动接合套，决定哪一组齿轮与输出轴连在一起。','box'],
 Diff:['开放式差速器','外侧大齿圈跟差速器壳一起转。壳内锥齿轮允许左右半轴以不同速度转动。','diff'],
 Driveway:['弯道试车','沿着护栏进入左弯。内侧前轮比外侧前轮多转了将近三度，内侧后轮也走得更慢。','steer'],
 Rolling:['出弯','从右后方观察车尾经过路面标线。道路在世界坐标中保持静止。','skin'],
 Parts:['分层拆解','车身、发动机、变速箱、传动轴和后桥分开。位移为观察结构而设计，不表达实际拆装顺序。','parts']
}
const grays='Front Parts Driveway Structure Interior Open Rear Prop Engine Gear Diff'.split(' ')
const live={
 train:['从曲轴到车轮',0,224,'一挡直行。数到曲轴第十四圈，传动轴正好转四圈，两个后轮各转一圈。'],
 motor:['四冲程',0,64,'一缸先做功，然后是三、四、二缸。每隔半圈轮到下一缸。色块表示行程，不代表燃烧压力。'],
 box:['从一挡升入二挡',218,337,'先分离离合器，拨叉退回空挡。输入轴降速后接入二挡，再让发动机接上。留意车轮一直在转。'],
 diff:['左右分速',400,484,'从后方看这次左转。左轮离弯心近、右轮离弯心远，两轮平均转速始终等于差速器壳的转速。'],
 steer:['两只前轮的角度',368,542,'俯看前轮的转向。指向同一个弯心时，内侧前轮需要转得更多。停车前方向逐渐回正。'],
 frame:['轮架与悬架',650,735,'本段先把前轮顶起 43 毫米，再顶起后轮 37 毫米。拖到车底，看后桥跳动时传动轴如何补偿长度。'],
 skin:['倒车',560,644,'静止挂入倒挡，离合器逐渐接合。发动机依旧正转，经过惰轮后，输出轴反转。镜头跟随车身。'],
 parts:['分开，再合上',736,864,'机盖翻起，车壳升高，前后轮向外让开。此段只展示各模块的位置关系。']
}
const films={
 Chain:['十四圈到一圈',0,225,'train','Prop'],
 Firing:['四缸的节拍',0,64,'motor','Engine'],
 Shift:['换挡与降转',218,120,'box','Gear'],
 Split:['差速器里的运动',440,72,'diff','Diff'],
 Bend:['入弯至停车',368,171,'steer','Driveway'],
 Back:['挂倒挡',569,75,'skin','Rolling'],
 Ride:['举升试验',650,84,'frame','Knuckle'],
 Explode:['拆解与复位',736,128,'parts','Parts']
}
const kv=rows=>'<dl>'+rows.map(([k,v])=>'<dt>'+k+'</dt><dd>'+v+'</dd>').join('')+'</dl>'
const link=(text,path,prime=false)=>'<a class="action'+(prime?' solid':'')+'" href="'+path+'">'+text+'</a>'
const scene=(id,t)=>'#live/'+id+(t===undefined?'':'/'+t)
const photo=$('photo'),video=$('clip'),canvas=$('space'),info=$('info'),notes=$('notes'),actions=$('actions')
let mode,key,run=false,app,head=0,first=0,last=864,rate=1,stamp,serial=0
function meters(id,f){
 const q=readings[f],gear=['R','N','1','2','3','4'][q[3]+1],rpm=n=>q[n].toFixed(1),angle=n=>q[n].toFixed(2)+'°'
 const dim=n=>q[n].toFixed(1)+' mm',turn=n=>q[n].toFixed(2)+' 圈'
 const speed=(q[2]*Math.PI*.6*.06).toFixed(1)+' km/h'
 const engine=['发动机',Math.round(q[0])+' rpm'],left=['左后轮',rpm(5)+' rpm'],right=['右后轮',rpm(6)+' rpm']
 const labels={
  train:[['曲轴',turn(9)],['传动轴',turn(10)],['左后轮',turn(11)],['右后轮',turn(12)]],
  motor:[engine,['凸轮轴',Math.round(q[0]/2)+' rpm'],['曲轴',turn(9)]],
  box:[engine,['输入轴',Math.round(q[1])+' rpm'],['离合行程',Math.round(q[4]*100)+' %'],['输出轴',Math.round(q[2]*4)+' rpm']],
  diff:[left,right,['差速器壳',rpm(2)+' rpm']],
  steer:[['左前轮',angle(7)],['右前轮',angle(8)],left,right,['车身转角',angle(15)]],
  skin:[engine,['传动轴',Math.round(q[2]*4)+' rpm'],left,right],
  frame:[['前轮抬升',dim(13)],['后轮抬升',dim(14)]],
  parts:[['分离行程',Math.round(q[17]*100)+' %']]
 }
 const phases=q.slice(18).map((v,i)=>'<span class="chip '+(v===0?'hot':'')+'">'+(i+1)+' 缸　'+['做功','排气','进气','压缩'][v]+'</span>').join('')
 return '<h3>'+live[id][0]+'</h3><p>'+live[id][3]+'</p>'+kv([['挡位',gear],...labels[id],['后轴中心',speed]])+(id==='motor'?phases:'')+'<div class="line">母版第 '+f+' 帧　/　共 865 帧<br>'+ (f<368?'机械慢放　约 1 / 23.3 倍速':f<648?'道路慢放　1 / 2 倍速':f<736?'举升演示　位移预设':'拆解演示　非维修顺序')+'</div>'
}
function pause(){run=false;$('play').textContent='播放'}
function go(f){
 head=Math.min(864,Math.max(0,Math.round(f)))
 $('frame').textContent=String(head).padStart(3,'0')
 $('cursor').value=head
 if(mode!=='live')return
 info.innerHTML=meters(key,head)
 if(app)app.draw(head)
}
function advance(t){
 if(!run||mode!=='live')return
 const f=stamp.f+Math.floor((t-stamp.t)*.024*rate)
 if(f!==head)go(Math.min(stamp.last,f))
 if(f>=stamp.last){pause();return}
 requestAnimationFrame(advance)
}
$('play').onclick=()=>{
 if(run)return pause()
 if(head===last||head===864)go(first)
 run=true;stamp={f:head,t:performance.now(),last:head<last?last:864}
 $('play').textContent='暂停';requestAnimationFrame(advance)
}
$('previous').onclick=()=>{pause();go(head-1)}
$('next').onclick=()=>{pause();go(head+1)}
$('cursor').oninput=e=>{pause();go(+e.target.value)}
$('speed').onclick=()=>{
 rate=rate===1?.5:rate===.5?.25:1
 $('speed').textContent=rate+' ×'
 if(run)stamp={f:head,t:performance.now(),last:stamp.last}
}
function updateFilm(t){
 if(mode!=='film')return
 const [,start,n,id]=films[key]
 const i=Math.min(n-1,Math.max(0,Math.floor(t*24+.0001)))
 const f=Math.round(start+i/(key==='Split'?6:1))
 if(info.dataset.f===String(f))return
 info.innerHTML=meters(id,f);info.dataset.f=f
 $('same').href=scene(id,f)
}
function tick(videoID){
 if(!video.requestVideoFrameCallback)return
 video.requestVideoFrameCallback((_,m)=>{
   if(videoID!==serial||mode!=='film')return
   updateFilm(m.mediaTime);tick(videoID)
 })
}
video.ontimeupdate=()=>updateFilm(video.currentTime)
function entries(data,thumb){
 $('list').innerHTML=Object.entries(data).map(([k,d],i)=>'<a class="'+(key===k?'selected':'')+'" href="#'+mode+'/'+k+'">'+(thumb?'<img src="../proof/'+thumb(k,d)+'.png" alt="">':'<span>'+String(i+1).padStart(2,'0')+'</span>')+d[0]+'</a>').join('')
}
function album(){
 const [title,description,id]=plates[key],gray=grays.includes(key)
 $('title').textContent=title
 const idx=Object.keys(plates),n=idx.indexOf(key)
 let clay=false
 actions.innerHTML=(gray?'<button id="gray" aria-pressed="false">灰模对照</button>':'')+'<a class="action" id="full" href="../stills/'+key+'.png" target="_blank">查看 4K</a>'+link('可动剖面 ↗',scene(id),true)
 photo.alt=title
 photo.src='../stills/'+key+'.png'
 if(gray)$('gray').onclick=()=>{
  clay=!clay
  photo.src='../'+(clay?'clay/':'stills/')+key+'.png'
  $('full').href=photo.src
  $('gray').textContent=clay?'返回彩色':'灰模对照'
  $('gray').setAttribute('aria-pressed',clay)
 }
 info.innerHTML='<h3>'+String(n+1).padStart(2,'0')+'　/　19</h3><p>'+description+'</p>'+kv([['发动机','1,998 cm³'],['缸径 × 行程','86 × 86 mm'],['轴距','2,640 mm'],['轮距','1,450 mm'],['主减速比','4.00 ∶ 1']])+'<div class="controls">'+link('上一张','#plate/'+idx[(n+idx.length-1)%idx.length])+link('下一张','#plate/'+idx[(n+1)%idx.length])+'</div>'
 notes.innerHTML='<div id="grid">'+idx.map(k=>'<a href="#plate/'+k+'" class="'+(key===k?'selected':'')+'"><img src="../proof/'+k+'.png" alt="">'+plates[k][0]+'</a>').join('')+'</div>'
 const picks=Object.fromEntries(['Front','Open','Interior','Structure','Prop','Driveway','Parts'].map(k=>[k,plates[k]]))
 entries(picks,k=>k)
}

async function render(){
 const serialNow=++serial
 pause();video.pause()
 const routes={plate:plates,film:films,live:live,files:{files:[]}}
 let [m,k,f]=location.hash.slice(1).split('/')
 if(!Object.hasOwn(routes,m))m='plate'
 if(!Object.hasOwn(routes[m],k))k=Object.keys(routes[m])[0]
 mode=m;key=k
 window.scrollTo(0,0)
 for(const a of document.querySelectorAll('nav a'))a.classList.toggle('selected',a.hash.slice(1).split('/')[0]===m)
 $('eyebrow').textContent={plate:'整车图册　/　3840 × 2160',film:'机械与路试　/　24 fps',live:'三维剖面　/　随车坐标',files:'工程与验证　/　运动学与装配'}[mode]
 $('title').textContent=routes[m][k][0]||'拆开这辆车'
 info.dataset.f=''
 for(const el of [info,actions,notes,$('list')])el.replaceChildren()
 photo.hidden=m!=='plate';video.hidden=m!=='film';canvas.hidden=m!=='live'
 $('notice').hidden=true;$('timeline').hidden=m!=='live'
 $('body').hidden=m==='files';$('files').hidden=m!=='files'
 if(m==='plate'){album();return}
 if(m==='film'){
   entries(films,(k,d)=>d[4])
   video.src='../motion/'+key+'.mp4'
   video.poster='../proof/'+films[key][4]+'.png'
   actions.innerHTML=link('打开影片 ↗','../motion/'+key+'.mp4')+'<a class="action solid" id="same">转到这一帧的剖面</a>'
   notes.textContent=key==='Ride'?'为看清悬架，影片移去了近侧车轮。可动剖面里保留了轮胎。':key==='Split'?'特写额外放慢六倍，右侧显示最近的整帧。':'右侧读数跟随影片。齿轮看似倒转时，可进剖面逐帧核对。'
   updateFilm(0);tick(serialNow);video.play().catch(()=>{})
   return
 }
 if(m==='live'){
   entries(live)
   first=live[k][1];last=live[k][2]
   actions.innerHTML='<button id="reset">重置视角</button><button id="start">本段开头</button><button id="end">本段结尾</button>'
   $('reset').onclick=()=>app?.reset(k,head)
   $('start').onclick=()=>{pause();go(first)}
   $('end').onclick=()=>{pause();go(last)}
   notes.innerHTML='拖动旋转　·　滚轮缩放　·　Shift + 拖动平移　·　左右键逐帧<br>时间轴覆盖整部母版。播放会停在本段末帧，读数使用设定的机械时间。'
   const t=/^[0-9]+$/.test(f)?Math.min(+f,864):first
   $('notice').hidden=!!app
   go(t)
   try{
     app=await viewer(canvas)
     if(serialNow!==serial)return
     $('notice').hidden=true;app.reset(k,head)
   }catch(e){$('notice').textContent=e.message||'无法加载模型，请检查解压后的文件。';$('notice').hidden=false}
   return
 }
 actions.innerHTML=link('带读数短片 ↗','../Fourteen.mp4')+link('使用说明 ↗','../README.md')+link('整车母版 ↓','../world/Fourteen.blend',true)
 const resources=[
 ['Fourteen','装配母版','第 0 至 864 帧。棚拍、升挡、转向、倒车、悬架和拆解共用一条时间线。'],
 ['Road','道路场景','第 368 至 644 帧。布景固定，镜头随车。'],
 ['Drive','动力总成','去掉壳体，从曲轴顺着传动轴找到后轮。'],
 ['GearLab','六组台架','每 80 帧换一组独立试验，依次为一至四挡、空挡、倒挡。组间有重置。'],
 ['Vehicle','可追加的车辆集合','在新场景里追加 Collection 下的 14 / Touring • complete vehicle。没有摄影棚和灯具。']]
 $('files').innerHTML='<div><h3>Blender 5.2.2</h3><p>所有关键帧已保存，播放无需执行 Python。改变齿数或工况时，需要从源码重新求解。</p>'+resources.map(([k,n,p])=>'<div class="row"><a href="../world/'+k+'.blend">'+n+'　'+k+'.blend</a><p>'+p+'</p></div>').join('')+'</div><div><h3>如何核对</h3>'+
 '<h4>01　数圈</h4><p>打开<a href="#live/train/224">第 224 帧</a>。一挡减速 3.5 倍，再减速 4 倍。曲轴转了 14 圈，两个后轮各转 1 圈。</p>'+
 '<h4>02　看两个后轮</h4><p><a href="#live/diff/440">左弯中段</a>，左后轮约 137 rpm，右后轮约 163 rpm。两者的平均数仍是 150 rpm。</p>'+
 '<h4>03　从母版回读</h4><p>逐帧读取保存后的物体位置和转角，检查转速比、半轴、连杆、轮迹与接地。另在空文件里追加整车复验。</p>'+
 '<p class="warning">这是运动学演示。转速和路程按设定工况给出。没有计算燃烧、轮胎打滑、扭矩或负载，也没有做全车连续碰撞检查。</p>'+
 '<div class="controls">'+[['整车','complete'],['追加','appended'],['挡位','ratios'],['间隙抽查','clearance']].map(([s,p])=>link(s,'../checks/'+p+'.json')).join('')+link('复建源码','../source/README.md')+link('使用许可','../source/LICENSING.md')+'</div></div>'
}
addEventListener('hashchange',render)
addEventListener('keydown',e=>{
 if(!['ArrowRight','ArrowLeft'].includes(e.key)||e.target===$('cursor')||mode==='film')return
 const sign=e.key==='ArrowRight'?1:-1
 if(mode==='live'){pause();go(head+sign)}
 if(mode==='plate'){const keys=Object.keys(plates);location.hash='#plate/'+keys[(keys.indexOf(key)+keys.length+sign)%keys.length]}
})
render()
