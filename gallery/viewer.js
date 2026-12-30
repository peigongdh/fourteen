// Geometry and per-frame transforms come from the same Blender library as the stills.
const tour = {
  train:[1.08,0,.37,4.32,-2.04,.46,(k,name)=>[10,11,20,21,30,32,33,34,42,43,45].includes(k)&&!name.startsWith('Wheel f')],
  motor:[-.06,0,.486,.99,-1.86,.14,k=>[10,11,20].includes(k)],
  box:[.409,0,.318,.768,-1.81,.22,k=>[20,21].includes(k)],
  diff:[2.632,0,.30,.428,-.32,.29,k=>[30,32,33].includes(k)],
  frame:[1.245,0,.409,5.25,-2.12,.6,k=>k<=57],
  steer:[1.292,0,.31,4.48,-1.64,1.28,k=>k<52&&k!==45],
  skin:[1.27,0,.68,5.25,-2.29,.13,k=>true],
  parts:[1.205,0,1.32,6.68,-2.04,.24,k=>true]
}
const vs=`#version 300 es
precision highp float;
layout(location=0) in vec3 xyz;
layout(location=1) in vec4 rgba;
uniform mat4 pose;
uniform mat3 camera;
uniform vec3 origin;
uniform vec2 zoom;
out vec4 color;
out vec3 p;
void main(){
 p=(pose*vec4(xyz,1.)).xyz;
 vec3 q=(p-origin)*camera;
 gl_Position=vec4(q.xy*zoom,-.145*q.z,1.);
 color=rgba;
}`
const fs=`#version 300 es
precision highp float;
in vec3 p;
in vec4 color;
uniform mat3 camera;
out vec4 finalColor;
void main(){
 vec3 n=normalize(cross(dFdx(p),dFdy(p)));
 vec3 e=camera[2];
 vec3 l=normalize(vec3(-.52,-.35,.82));
 float h=pow(max(0.,dot(n,normalize(l+e))),29.);
 float dome=clamp(n.z*.45+.54,0.,1.);
 float rim=pow(1.-clamp(dot(n,e),0.,1.),3.);
 vec3 r=reflect(-e,n);
 float strip=smoothstep(.76,.8,r.z)*(1.-smoothstep(.81,.83,r.z));
 vec3 lit=color.rgb*(.54+.31*dome+.37*max(0.,dot(n,l)))+
 vec3(.86,.93,.98)*(.25*h+.06*rim+strip*.12);
 finalColor=vec4(lit,color.a);
}`
let enginePromise
function viewer(canvas){
 if(enginePromise)return enginePromise
 return enginePromise=(async()=>{
   const gl=canvas.getContext('webgl2',{antialias:true,alpha:true,preserveDrawingBuffer:true})
   if(!gl||!window.DecompressionStream)throw Error('浏览器未启用 WebGL 2 或 gzip 解压。请在新版 Chrome 打开，也可直接观看影片。')
   await new Promise((ok,no)=>{const tag=document.createElement('script');tag.src='model.js';tag.onload=ok;tag.onerror=no;document.head.append(tag)})
   const a=window.assembly,raw=atob(window.zipped),bytes=new Uint8Array(raw.length)
   for(let i=0;i<raw.length;i++)bytes[i]=raw.charCodeAt(i)
   window.zipped=''
   const bin=await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()
   const ib=a.vertices*16,mb=ib+a.indices*4
   if(bin.byteLength!==mb+a.frames*a.nodes.length*64)throw Error('数据长度不符。请检查解压后的 model.js。')
   const program=gl.createProgram()
   for(const [kind,source] of [[gl.VERTEX_SHADER,vs],[gl.FRAGMENT_SHADER,fs]]){
     const h=gl.createShader(kind)
     gl.shaderSource(h,source);gl.compileShader(h)
     if(!gl.getShaderParameter(h,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(h))
     gl.attachShader(program,h)
   }
   gl.linkProgram(program)
   if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(program))
   gl.useProgram(program)
   const uni=n=>gl.getUniformLocation(program,n)
   const pose=uni('pose'),camera=uni('camera'),origin=uni('origin'),zoom=uni('zoom')
   gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer())
   gl.bufferData(gl.ARRAY_BUFFER,new Uint8Array(bin,0,ib),gl.STATIC_DRAW)
   gl.enableVertexAttribArray(0);gl.enableVertexAttribArray(1)
   gl.vertexAttribPointer(0,3,gl.FLOAT,false,16,0)
   gl.vertexAttribPointer(1,4,gl.UNSIGNED_BYTE,true,16,12)
   gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,gl.createBuffer())
   gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,new Uint32Array(bin,ib,a.indices),gl.STATIC_DRAW)
   gl.enable(gl.DEPTH_TEST)
   gl.blendFuncSeparate(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA,gl.ONE,gl.ONE_MINUS_SRC_ALPHA)
   let x,y,z,w,az,alt,test,at=0,drag,orientation
   function draw(t=at){
     if(!test||canvas.hidden)return
     at=t
     const rad=Math.min(devicePixelRatio,1950/canvas.clientWidth)
     const width=Math.round(canvas.clientWidth*rad),height=Math.round(canvas.clientHeight*rad)
     if(width<2||height<2)return
     if(canvas.width!==width||canvas.height!==height){canvas.width=width;canvas.height=height}
     gl.viewport(0,0,width,height)
     gl.depthMask(true);gl.disable(gl.BLEND)
     gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT)
     const c=Math.cos(az),s=Math.sin(az),k=Math.cos(alt),h=Math.sin(alt)
     orientation=[-s,c,0,-h*c,-h*s,k,k*c,k*s,h]
     gl.uniformMatrix3fv(camera,false,orientation)
     gl.uniform3f(origin,x,y,z)
     gl.uniform2f(zoom,2/w,2*width/height/w)
     for(const [key,node,first,count,tinted] of a.groups){
       if(!test(key,a.nodes[node]))continue
       if(tinted){gl.enable(gl.BLEND);gl.depthMask(false)}
       const m=new Float32Array(bin,mb+(at*a.nodes.length+node)*64,16)
       gl.uniformMatrix4fv(pose,false,m)
       gl.drawElements(gl.TRIANGLES,count,gl.UNSIGNED_INT,4*first)
     }
     canvas.dataset.rendered=at
   }
   function reset(id,t){[x,y,z,w,az,alt,test]=tour[id];draw(t)}
   canvas.onpointerdown=e=>{canvas.setPointerCapture(e.pointerId);drag=[e.clientX,e.clientY]}
   canvas.onlostpointercapture=()=>{drag=null}
   canvas.onpointermove=e=>{
     if(!drag||!test)return
     let dx=e.clientX-drag[0],dy=e.clientY-drag[1]
     if(e.shiftKey||e.buttons===2){
       const offset=i=>w*(dy*orientation[3+i]-dx*orientation[i])/canvas.clientWidth
       x+=offset(0);y+=offset(1);z+=offset(2)
     }else{az-=dx*.008;alt=Math.min(1.57,Math.max(-1.57,alt+dy*.008))}
     drag=[e.clientX,e.clientY];draw()
   }
   canvas.oncontextmenu=e=>e.preventDefault()
   canvas.addEventListener('wheel',e=>{e.preventDefault();w=Math.min(16,Math.max(.076,w*Math.exp(e.deltaY*.001)));draw()},{passive:false})
   new ResizeObserver(()=>draw()).observe(canvas)
   return {reset,draw}
 })()
}
