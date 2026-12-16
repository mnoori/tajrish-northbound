// Diagnostic software projection of untextured body geometry. For fit only.
#include <windows.h>
#include <gdiplus.h>
#include <algorithm>
#include <cmath>
#include <vector>
#include <string>
#include <fstream>
#include <iostream>
#pragma comment(lib,"gdiplus.lib")
using std::vector;
using std::string;
using namespace Gdiplus;
constexpr int W=1500,H=900;
struct V {
    float x,y,z;
    V operator-(V b)const{return {x-b.x,y-b.y,z-b.z};}
    V operator+(V b)const{return {x+b.x,y+b.y,z+b.z};}
    V operator*(float a)const{return {x*a,y*a,z*a};}
};
struct P {V p,n;float u,v;unsigned char c[4];};
struct Point3 {float x,y,z;V n,rgb;};
struct Mesh {string mat;vector<P> v;vector<int> t;};
float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
V cross(V a,V b){return {a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
V unit(V a){return a*(1/std::sqrt(std::max(.0000001f,dot(a,a))));}
float edge(Point3 a,Point3 b,float x,float y){return (x-a.x)*(b.y-a.y)-(y-a.y)*(b.x-a.x);}
using Kernel=void (*)(size_t,const V*,const float*,V*);
Kernel kernel=nullptr;
int main(int argc,char**argv){
 GdiplusStartupInput input; ULONG_PTR token;
 GdiplusStartup(&token,&input,nullptr);
 HMODULE lib=LoadLibraryA("PanelProbe.dll");
 if(lib)kernel=(Kernel)GetProcAddress(lib,"PanelMoves");
 auto read=[&](const char* path){
  std::ifstream f(path,std::ios::binary);auto number=[&](){int n=0;f.read((char*)&n,4);return n;};
  int magic=number(),lods=number();if(magic!=0x34344a54)throw "bad";
  f.ignore(4*lods);number();int count=number();
  vector<Mesh> ms;
  for(int i=0;i<count;i++){
   int n=number(),nv=number(),nt=number();
   Mesh m;m.mat.resize(n);m.v.resize(nv);m.t.resize(nt);
   f.read(m.mat.data(),n); f.read((char*)m.v.data(),sizeof(P)*nv);f.read((char*)m.t.data(),nt*4);
   ms.push_back(std::move(m));
  }
  return ms;
 };
 auto run=[&](const char* in,const wchar_t* out,V eye,V look,float zoom,float hit=0.f){
  auto ms=read(in);
  vector<unsigned int> pixels(H*W,0xff69747e);
  vector<float> depth(H*W,1e7f);
  V view=unit(look-eye),right=unit(cross({0,0,1},view)),up=cross(view,right);
  V sun=unit({-.56f,-.44f,.83f}),half=unit(sun-view);
  for(int pass=0;pass<2;++pass)for(auto& mesh:ms){
   bool glass=mesh.mat.find("Solar")!=string::npos||mesh.mat.find("Window")!=string::npos||mesh.mat=="Windscreen";
   if(glass!=bool(pass))continue;
   bool bright=mesh.mat.find("Bright")!=string::npos||mesh.mat=="Chrome";
   bool coat=mesh.mat.find("Coat")!=string::npos||mesh.mat=="Car";
   bool red=mesh.mat.find("Optic")!=string::npos;
   vector<Point3> points;
   for(auto& v:mesh.v){
    V bump{0,0,0};
    if(hit>0&&kernel){
      float cp[9]={0,0,hit,0,0,0,.48f,0,0};kernel(1,&v.p,cp,&bump);
    }
    auto rel=v.p+bump-eye;
    float z=dot(view,rel);
    float k=zoom/z;
    V rgb={float(v.c[0]),float(v.c[1]),float(v.c[2])};
    points.push_back({W*.5f+dot(right,rel)*k,H*.5f-dot(up,rel)*k,z,v.n,rgb});
   }
   for(size_t i=0;i<mesh.t.size();i+=3){
    Point3 a=points[mesh.t[i]],b=points[mesh.t[i+1]],c=points[mesh.t[i+2]];
    float d=edge(a,b,c.x,c.y);
    if(std::abs(d)<.00001||a.z<=0||b.z<=0||c.z<=0)continue;
    int x0=std::max(0,int(std::min({a.x,b.x,c.x}))),x1=std::min(W-1,int(std::max({a.x,b.x,c.x})));
    int y0=std::max(0,int(std::min({a.y,b.y,c.y}))),y1=std::min(H-1,int(std::max({a.y,b.y,c.y})));
    for(int y=y0;y<=y1;++y)for(int x=x0;x<=x1;++x){
     float u=edge(b,c,x+.5f,y+.5f)/d,v=edge(c,a,x+.5f,y+.5f)/d,w=1-u-v;
     if(u<0||v<0||w<0)continue;
     int j=y*W+x;float z=u*a.z+v*b.z+w*c.z;
     if(z>=depth[j])continue;
     depth[j]=z;
     V n=unit(a.n*u+b.n*v+c.n*w),rgb=a.rgb*u+b.rgb*v+c.rgb*w;
     float spec=std::pow(std::max(0.f,dot(n,half)),bright?21.f:47.f)*(coat?148.f:red?103.f:bright?188.f:32.f);
     float diff=.51f+std::max(0.f,dot(sun,n))*.56f;
     V value=rgb*(diff+(red?.18f:0))+V{spec,spec,spec};
     if(coat)value=value+V{21,31,46}*std::max(0.f,n.z);
     if(glass){unsigned int h=pixels[j];value=value*.29f+V{float((h>>16)&255),float((h>>8)&255),float(h&255)}*.71f;}
     auto c8=[](float f){return unsigned(std::clamp(f,0.f,255.f));};
     pixels[j]=0xff000000|(c8(value.x)<<16)|(c8(value.y)<<8)|c8(value.z);
    }
   }
  }
  Bitmap bmp(W,H,W*4,PixelFormat32bppARGB,(BYTE*)pixels.data());
  CLSID encoder={0x557cf406,0x1a04,0x11d3,{0x9a,0x73,0,0,0xf8,0x1e,0xf3,0x2e}};
  auto result=bmp.Save(out,&encoder,nullptr);
  std::wcout<<out<<L" "<<result<<std::endl;
 };
 run("../CedarCoach/CedarRoadBody.tj",L"CoachRear.png",{-5.63f,0,.94f},{-2.22f,0,.596f},2670.f);
 run("../CedarCoach/CedarRoadBody.tj",L"CoachQuarter.png",{-5.86f,2.6f,2.07f},{-1.23f,0,.85f},2020.f);
 run("../CedarCoach/CrushCedarRoadBody.tj",L"CoachBent.png",{-5.63f,0,.94f},{-2.22f,0,.596f},2670.f,.88f);
 run("../CedarCoach/CedarRoadBody.tj",L"CoachLook.png",{-6.28f,0,2.44f},{-1.f,0,.85f},2390.f);
 GdiplusShutdown(token);
}
