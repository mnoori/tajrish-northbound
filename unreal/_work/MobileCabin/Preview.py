"""Headless native GLES3 replay. No browser, game, editor or project build."""
import ctypes as c,os,json,gzip,struct,zlib
from pathlib import Path
from io import BytesIO
from PIL import Image
BASE=Path(__file__).resolve().parent
OUT=BASE/'preview'
capture=json.loads((OUT/'calls.json').read_text(encoding='utf8'))
libs=Path(os.environ['LOCALAPPDATA'])/'Programs'/'cursor'
if not (libs/'libGLESv2.dll').exists():raise RuntimeError('Set libs to an installed ANGLE directory.')
dllPath=os.add_dll_directory(str(libs))
E=c.WinDLL(str(libs/'libEGL.dll'))
G=c.WinDLL(str(libs/'libGLESv2.dll'))
i=c.c_int
u=c.c_uint
p=c.c_void_p
f=c.c_float
s=c.c_char_p
b=c.c_ubyte
def api(lib,name,out,*args):
    fn=getattr(lib,name)
    fn.restype=out
    fn.argtypes=list(args)
    return fn
def egl(name,out,*args):return api(E,'egl'+name,out,*args)
def gl(name,out,*args):return api(G,'gl'+name,out,*args)
def v(*values):return (i*len(values))(*values)
def fv(values):return (f*len(values))(*values)
def one(fn):
    obj=u()
    fn(1,c.byref(obj))
    return obj.value
display=egl('GetDisplay',p,p)(None)
assert display
assert egl('Initialize',u,p,p,p)(display,None,None)
assert egl('BindAPI',u,u)(0x30a0)
conf=p()
n=i()
options=v(0x3033,1,0x3040,64,0x3024,8,0x3023,8,0x3022,8,0x3021,8,0x3025,24,0x3038)
assert egl('ChooseConfig',u,p,p,p,i,p)(display,options,c.byref(conf),1,c.byref(n)) and n.value
surf=egl('CreatePbufferSurface',p,p,p,p)(display,conf,v(0x3057,1600,0x3056,1400,0x3038))
ctx=egl('CreateContext',p,p,p,p,p)(display,conf,None,v(0x3098,3,0x3038))
assert ctx and surf and egl('MakeCurrent',u,p,p,p,p)(display,surf,surf,ctx)
print(gl('GetString',s,u)(0x1f02).decode(),gl('GetString',s,u)(0x1f01).decode(),flush=True)
get_error=gl('GetError',u)
def check():
    err=get_error()
    assert not err,hex(err)
def assert_compiled(kind,id,checkid):
    ok=i()
    gl('Get'+kind+'iv',None,u,u,p)(id,checkid,c.byref(ok))
    if not ok.value:
        msg=c.create_string_buffer(4096)
        gl('Get'+kind+'InfoLog',None,u,i,p,p)(id,4095,None,msg)
        raise RuntimeError(msg.value.decode())
def link(vertex,fragment):
    program=gl('CreateProgram',u)()
    for ty,source in [(0x8b31,vertex),(0x8b30,fragment)]:
        shader=gl('CreateShader',u,u)(ty)
        buf=s(source.encode())
        gl('ShaderSource',None,u,i,p,p)(shader,1,c.byref(buf),None)
        gl('CompileShader',None,u)(shader)
        assert_compiled('Shader',shader,0x8b81)
        gl('AttachShader',None,u,u)(program,shader)
        gl('DeleteShader',None,u)(shader)
    gl('LinkProgram',None,u)(program)
    assert_compiled('Program',program,0x8b82)
    check()
    return program
main=link(*capture['shaders'])
quad=link("""#version 300 es
precision highp float;
out vec2 t;
void main(){
 t=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));
 gl_Position=vec4(t*2.-1.,0.,1.);
}
""","""#version 300 es
precision highp float;
uniform sampler2D src;
uniform int mode;
uniform vec4 rec;
in vec2 t;
out vec4 c;
void main(){
 if(mode==0)c=texture(src,rec.xy+rec.zw*t);
 else if(mode==1)c=vec4(.81*(1.-t.x),.8*t.y,.74*t.x,1.);
 else c=vec4(mix(vec3(.28,.32,.34),vec3(.667,.781,.85),smoothstep(.529,.532,t.y)),1.);
}
""")
use=gl('UseProgram',None,u)
bind=gl('BindTexture',None,u,u)
texparam=gl('TexParameteri',None,u,u,i)
teximg=gl('TexImage2D',None,u,i,i,i,i,i,u,u,p)
view=gl('Viewport',None,i,i,i,i)
clear=gl('Clear',None,u)
clearcolor=gl('ClearColor',None,f,f,f,f)
draw=gl('DrawArrays',None,u,i,i)
enable=gl('Enable',None,u)
loc=gl('GetUniformLocation',i,u,s)
int1=gl('Uniform1i',None,i,i)
flt1=gl('Uniform1f',None,i,f)
flt2=gl('Uniform2fv',None,i,i,p)
flt3=gl('Uniform3fv',None,i,i,p)
flt4=gl('Uniform4fv',None,i,i,p)
mat4=gl('UniformMatrix4fv',None,i,i,b,p)
target=0x0de1
def texture():
    key=one(gl('GenTextures',None,i,p))
    bind(target,key)
    for field,value in [(0x2801,0x2601),(0x2800,0x2601),(0x2802,0x812f),(0x2803,0x812f)]:
        texparam(target,field,value)
    return key
def grab(width,height,mips=False):
    check()
    key=texture()
    gl('CopyTexImage2D',None,u,i,u,i,i,i,i,i)(target,0,0x1908,0,0,width,height,0)
    check()
    if mips:
        gl('GenerateMipmap',None,u)(target)
        texparam(target,0x2801,0x2703)
    check()
    return key
use(quad)
int1(loc(quad,b'src'),0)
int1(loc(quad,b'mode'),0)
clearcolor(.078,.098,.094,1.)
clear(0x4000)
data=gzip.decompress((BASE/'data/cedar-fascia.tjz').read_bytes())
at=0
for k in range(3):
    size=struct.unpack_from('<I',data,at)[0];at+=4
    with Image.open(BytesIO(data[at:at+size])) as src:
        assert src.mode=='RGB'
        texture()
        teximg(target,0,0x1907,src.width,src.height,0,0x1907,0x1401,src.tobytes())
        for area in ([capture['copies'][k]] if k<2 else capture['copies'][2:]):
            if len(area)==4:rect=[0,0,1,1]
            else:rect=[area[0]/src.width,area[1]/src.height,area[2]/src.width,area[3]/src.height]
            flt4(loc(quad,b'rec'),1,fv(rect));view(*area[-4:]);draw(4,0,3)
    at+=size
atlas=grab(1024,1024,True)
view(0,0,384,112);int1(loc(quad,b'mode'),1);draw(4,0,3)
rear=grab(384,112)
bindVao=gl('BindVertexArray',None,u)
for model in capture['models']:
    model['vao']=one(gl('GenVertexArrays',None,i,p))
    bindVao(model['vao'])
    for tag,suffix in [(34962,'.vbo'),(34963,'.ibo')]:
        buf=one(gl('GenBuffers',None,i,p))
        gl('BindBuffer',None,u,u)(tag,buf)
        blob=(OUT/(model['label']+suffix)).read_bytes()
        gl('BufferData',None,u,c.c_ssize_t,p,u)(tag,len(blob),blob,0x88e4)
    for a,count,ty,norm,stride,off in model['attrs']:
        gl('EnableVertexAttribArray',None,u)(a)
        gl('VertexAttribPointer',None,u,i,u,b,i,p)(a,count,ty,norm,stride,off)
bindVao(0)
enable(0xb71)
gl('DepthFunc',None,u)(0x0203)
check()
def png(path,width,height,pixels):
    def chunk(name,body):
        return struct.pack('>I',len(body))+name+body+struct.pack('>I',zlib.crc32(name+body))
    stride=width*4
    scanlines=b''.join(b'\0'+pixels[j*stride:(j+1)*stride] for j in range(height-1,-1,-1))
    path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',width,height,8,6,0,0,0))+
                     chunk(b'IDAT',zlib.compress(scanlines,5))+chunk(b'IEND',b''))
for shot in capture['shots']:
    w,h=shot['w'],shot['h']
    view(0,0,w,h);clear(0x4100);use(quad)
    int1(loc(quad,b'mode'),2);draw(4,0,3)
    clear(0x0100);use(main)
    for name,val in shot['uniforms'].items():
        location=loc(main,name.encode())
        assert location>=0,name
        if name=='sheet':int1(location,0)
        elif name in ('mirrorReady','radio'):int1(location,val)
        elif name=='poses[0]':mat4(location,len(val)//16,0,fv(val))
        elif name=='flex[0]':flt4(location,2,fv(val))
        elif name=='wipe':flt4(location,1,fv(val))
        elif name=='lens':flt2(location,1,fv(val))
        elif isinstance(val,list):flt3(location,1,fv(val))
        else:flt1(location,val)
    for model in capture['models']:
        bindVao(model['vao'])
        bind(target,rear if model['label']=='CedarGlass' else atlas)
        if model['label']=='CedarGlass' and shot['uniforms']['wetness']>.004:
            enable(0x0be2)
            gl('BlendFuncSeparate',None,u,u,u,u)(0x0302,0x0303,1,0x0303)
        gl('DrawElements',None,u,i,u,p)(4,model['indices'],0x1403,None)
        gl('Disable',None,u)(0x0be2)
    check()
    buf=c.create_string_buffer(w*h*4)
    gl('ReadPixels',None,i,i,i,i,u,u,p)(0,0,w,h,0x1908,0x1401,buf)
    check()
    png(OUT/(shot['tag']+'.png'),w,h,buf.raw)
    bindVao(0)
    print(shot['tag'],w,h)
egl('MakeCurrent',u,p,p,p,p)(display,None,None,None)
egl('DestroyContext',u,p,p)(display,ctx)
egl('DestroySurface',u,p,p)(display,surf)
egl('Terminate',u,p)(display)
