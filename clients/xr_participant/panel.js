const multiply=(a,b)=>{const out=new Float32Array(16);for(let c=0;c<4;c++)for(let r=0;r<4;r++)for(let k=0;k<4;k++)out[c*4+r]+=a[k*4+r]*b[c*4+k];return out;};

export function withGlState(gl, action){
  const p=name=>gl.getParameter(gl[name]);
  const saved={program:p('CURRENT_PROGRAM'),vao:p('VERTEX_ARRAY_BINDING'),buffer:p('ARRAY_BUFFER_BINDING'),
    framebuffer:p('FRAMEBUFFER_BINDING'),viewport:p('VIEWPORT'),active:p('ACTIVE_TEXTURE'),flip:p('UNPACK_FLIP_Y_WEBGL'),
    mask:p('COLOR_WRITEMASK'),srcRGB:p('BLEND_SRC_RGB'),dstRGB:p('BLEND_DST_RGB'),srcA:p('BLEND_SRC_ALPHA'),dstA:p('BLEND_DST_ALPHA'),
    equationRGB:p('BLEND_EQUATION_RGB'),equationA:p('BLEND_EQUATION_ALPHA')};
  const enabled=['DEPTH_TEST','CULL_FACE','SCISSOR_TEST','BLEND'].map(name=>[name,gl.isEnabled(gl[name])]);
  gl.activeTexture(gl.TEXTURE0);saved.texture=p('TEXTURE_BINDING_2D');
  try{return action();}finally{
    gl.bindTexture(gl.TEXTURE_2D,saved.texture);gl.activeTexture(saved.active);gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,saved.flip);
    gl.useProgram(saved.program!==null&&gl.isProgram(saved.program)&&gl.getProgramParameter(saved.program,gl.DELETE_STATUS)===false?saved.program:null);gl.bindVertexArray(saved.vao);gl.bindBuffer(gl.ARRAY_BUFFER,saved.buffer);
    gl.bindFramebuffer(gl.FRAMEBUFFER,saved.framebuffer);gl.viewport(...saved.viewport);gl.colorMask(...saved.mask);
    gl.blendFuncSeparate(saved.srcRGB,saved.dstRGB,saved.srcA,saved.dstA);gl.blendEquationSeparate(saved.equationRGB,saved.equationA);
    for(const [name,value] of enabled)gl[value?'enable':'disable'](gl[name]);
  }
}

export class Panel {
  constructor(gl,{canvasFactory=()=>document.createElement('canvas')}={}) {
    this.gl=gl;this.canvas=canvasFactory();this.canvas.width=1024;this.canvas.height=768;
    this.context=this.canvas.getContext('2d');this.model=null;this.buttons=[];this.focus=null;this.width=1;this.height=.75;
    const shader=(type,source)=>{const value=gl.createShader(type);gl.shaderSource(value,source);gl.compileShader(value);if(!gl.getShaderParameter(value,gl.COMPILE_STATUS)){gl.deleteShader(value);throw new Error('unavailable');}return value;};
    try {
    this.vertex=shader(gl.VERTEX_SHADER,'#version 300 es\nin vec2 position;out vec2 uv;uniform mat4 matrix;void main(){uv=position+0.5;gl_Position=matrix*vec4(position,0.,1.);}');
    this.fragment=shader(gl.FRAGMENT_SHADER,'#version 300 es\nprecision mediump float;in vec2 uv;uniform sampler2D image;out vec4 color;void main(){color=texture(image,vec2(uv.x,1.-uv.y));}');
    this.program=gl.createProgram();gl.attachShader(this.program,this.vertex);gl.attachShader(this.program,this.fragment);gl.linkProgram(this.program);
    if(!gl.getProgramParameter(this.program,gl.LINK_STATUS)){this.dispose();throw new Error('unavailable');}
    this.buffer=gl.createBuffer();this.texture=gl.createTexture();this.vao=gl.createVertexArray();
    gl.bindVertexArray(this.vao);gl.bindBuffer(gl.ARRAY_BUFFER,this.buffer);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-.5,-.5,.5,-.5,-.5,.5,.5,.5]),gl.STATIC_DRAW);
    const location=gl.getAttribLocation(this.program,'position');gl.enableVertexAttribArray(location);gl.vertexAttribPointer(location,2,gl.FLOAT,false,0,0);
    gl.bindTexture(gl.TEXTURE_2D,this.texture);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
    } catch(error){this.dispose();throw error;}
  }
  anchor(pose){
    if(this.model)return;
    const m=pose.transform.matrix;const yaw=Math.atan2(m[8],m[10]);const c=Math.cos(yaw),s=Math.sin(yaw);
    this.model=new Float32Array([c,0,-s,0,0,1,0,0,s,0,c,0,m[12]-s*1.2,m[13]-.32,m[14]-c*1.2,1]);
  }
  setContent({title,buttons,footer=[],compact=false,statusOnly=false},focus=null){
    const ctx=this.context;this.focus=focus;ctx.clearRect(0,0,1024,768);
    if(statusOnly){
      this.buttons=[];this.focus=null;
      ctx.fillStyle='rgba(12,24,38,.55)';ctx.fillRect(364,700,296,48);
      ctx.fillStyle='#cbd2d7';ctx.font='24px sans-serif';ctx.fillText(title,382,732);
    }else{
    // Running controls occupy the lower strip; preserve the central HMI view.
    const top=compact?550:0;ctx.fillStyle='rgba(12,24,38,.92)';ctx.fillRect(0,top,1024,768-top);
    ctx.fillStyle='#ffffff';ctx.font='bold 36px sans-serif';ctx.fillText(title,36,top+48);
    this.buttons=buttons.slice(0,10).map((button,index)=>{
      const columns=2,row=Math.floor(index/columns),x=30+(index%columns)*497,y=top+76+row*(compact?80:100);
      return {...button,x,y,w:467,h:compact?70:90};
    });
    for(const b of this.buttons){ctx.fillStyle=b.id===focus?'#3976a7':b.selected?'#296048':b.disabled?'#354452':'#1c536b';ctx.fillRect(b.x,b.y,b.w,b.h);ctx.fillStyle=b.disabled?'#afb8bf':'#ffffff';this.text(b.label,b.x+18,b.y+30,b.w-36,23,3);}
    ctx.fillStyle='#dce8ed';ctx.font='20px sans-serif';footer.slice(0,3).forEach((text,index)=>ctx.fillText(text,30,706+index*24));
    }
    const gl=this.gl;gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,this.texture);gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,false);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,this.canvas);
  }
  text(text,x,y,width,size,rows){
    const ctx=this.context;let lines=[];
    // Preserve every approved character; shrink to fit rather than truncate.
    do{ctx.font=`${size}px sans-serif`;lines=[];let line='';
      for(const char of Array.from(text)){if(ctx.measureText(line+char).width>width&&line){lines.push(line);line='';}line+=char;}
      lines.push(line);if(lines.length<=rows)break;size--;
    }while(size>1);
    lines.forEach((line,row)=>ctx.fillText(line,x,y+row*size));
  }
  hit(pose){
    if(!this.model)return null;
    const m=this.model,v=pose.transform.matrix;const normal=[m[8],m[9],m[10]],direction=[-v[8],-v[9],-v[10]];
    const denominator=direction.reduce((sum,value,i)=>sum+value*normal[i],0);if(Math.abs(denominator)<1e-6)return null;
    const t=normal.reduce((sum,value,i)=>sum+value*(m[12+i]-v[12+i]),0)/denominator;if(t<=0)return null;
    const offset=[0,1,2].map(i=>v[12+i]+t*direction[i]-m[12+i]);
    const x=offset.reduce((sum,value,i)=>sum+value*m[i],0),y=offset.reduce((sum,value,i)=>sum+value*m[4+i],0);
    const px=(x/this.width+.5)*1024,py=(.5-y/this.height)*768;
    return this.buttons.find(b=>!b.disabled&&px>=b.x&&px<=b.x+b.w&&py>=b.y&&py<=b.y+b.h)?.id??null;
  }
  draw(view,viewport,layer){
    if(!this.model)return;const gl=this.gl;const scale=new Float32Array([this.width,0,0,0,0,this.height,0,0,0,0,1,0,0,0,0,1]);
    const matrix=multiply(view.projectionMatrix,multiply(view.transform.inverse.matrix,multiply(this.model,scale)));
    gl.bindFramebuffer(gl.FRAMEBUFFER,layer.framebuffer);gl.viewport(viewport.x,viewport.y,viewport.width,viewport.height);
    gl.disable(gl.DEPTH_TEST);gl.disable(gl.CULL_FACE);gl.disable(gl.SCISSOR_TEST);gl.colorMask(true,true,true,true);gl.enable(gl.BLEND);gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA);
    gl.useProgram(this.program);gl.bindVertexArray(this.vao);gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,this.texture);
    gl.uniform1i(gl.getUniformLocation(this.program,'image'),0);gl.uniformMatrix4fv(gl.getUniformLocation(this.program,'matrix'),false,matrix);gl.drawArrays(gl.TRIANGLE_STRIP,0,4);
  }
  dispose(){const gl=this.gl;for(const [name,method] of [['texture','deleteTexture'],['buffer','deleteBuffer'],['vao','deleteVertexArray'],['program','deleteProgram'],['vertex','deleteShader'],['fragment','deleteShader']])if(this[name]){gl[method](this[name]);this[name]=null;}this.buttons=[];this.model=null;}
}
