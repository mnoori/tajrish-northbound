#include "Tehran.h"
#include "Graphics.h"
using namespace TJ;
using Page=EPage;
void FGraphics::Language(){
    const double W=Fa?151.:146.,X=Width-W-67,Y=57.;
    bool Seen=IsIn(X-8,Y-6,W+16.,58.);
    Quad(X-8,Y-6,W+16,58,A1(Ink,Seen?.96:.78));
    Button(U.bPad?TEXT("VIEW"):TEXT("L"),X+5.,Y+23,32,Seen?Amber:Paper,false);
    Label(Fa?TEXT("en"):TEXT("fa"),X+W-9,Y+21.,Fa?18.:28.,Seen?Amber:Paper,1.,U.bPad?64.:100.);
    if(Seen)U.Hot=100;
}
void FGraphics::Logo(){
    const double X=106.+X0*.34;
    const double Y=Y0+98.;
    Ray(X+23,Y,30.,Amber,World.Clock*2.36);
    Label(TEXT("setting"),X+75,Y,22.,A1(Paper,.97));
    if(Fa){
        Label(TEXT("tajrish"),X+493,Y0+239,159.,Paper,1.,504.);
        Label(TEXT("second"),X+493,Y0+391,54.,Amber,1.);
        Label(TEXT("subtitle"),X,Y0+391,21.,A1(Paper,.91),0);
    }else{
        Label(TEXT("title"),X,Y0+255,201.,Paper,0.,650.);
        double W=Label(TEXT("subtitle"),X+3,Y0+384.,39.,Amber);
        Quad(X+W+31.,Y0+369.,2.,32.,A1(Paper,.5));
        Label(TEXT("second"),X+W+62.,Y0+382,39.,Paper);
    }
}
void FGraphics::Rows(double X,double Y,double Step,double Size,double W){
    const int32 N=U.Rows.Num();
    double T=Ease(U.Tween*6.8);
    double Chosen=U.Prior>=0?FMath::Lerp(double(U.Prior),double(U.Row),T):U.Row;
    const double Base=Y+Chosen*Step;
    const double Active=Step*.904;
    Quad(X,Base-Active*.5,W,Active,Amber);
    // Folded right edge following the active row
    double End=X+W;
    Quad(End-13,Base-Active*.5+9.,Active*.47,Active*.47,Amber,45.);
    Line(End-55,Base,End-26,Base,Ink,2.87);
    Line(End-36,Base-9,End-26,Base,Ink,2.8);Line(End-36,Base+9,End-26,Base,Ink,2.8);
    for(int32 I=0;I<N;I++){
        const double V=Y+Step*I;
        const double Selected=Ease(1.-FMath::Abs(Chosen-I)*1.47);
        const Color C=FMath::Lerp(Paper,Ink,float(Selected));
        bool MouseOn=IsIn(X,V-Step*.5,W,Step);
        if(MouseOn)U.Hot=I;
        double XX=Fa?X+W-76:X+18.+Selected*10.;
        FString K=U.Rows[I];
        if(K==TEXT("another")&&A.Done==3)Label(TEXT("text.replay"),XX,V,Size,C,Fa?1.:0.,W-98.);
        else Label(TEXT("m.")+K,XX,V,Size*(Fa?1.06:1.),C,Fa?1.:0.,W-98.,-1,true,Selected<.3);
        if(K==TEXT("continue")&&A.Bookmark>0&&!Fa){
            for(int Jx=0;Jx<5;Jx++)Quad(X+W-171+Jx*18,V-3.,12.,6.,A1(C,Jx<A.Bookmark?.94:.33));
        }
    }
}
void FGraphics::Options(){
    const double W=922,X=CX-W*.5,Y=Y0+237.;
    Quad(0,0,Width,Height,A1(Shade,.84));
    Label(TEXT("p.settings"),X,Y0+119.,83.,Paper);
    Ray(X+W-30.,Y0+119.,31.,Amber,World.Age*4.);
    Line(X,Y-57.,X+W,Y-57.,A1(Paper,.31),1.6);
    for(int I=0;I<U.Rows.Num();I++){
        FString K=U.Rows[I];double H=Y+I*68.;
        bool Active=U.Row==I;
        const Color C=Active?Ink:Paper;
        if(Active)Quad(X-23,H-31.,W+46,62.,Amber);
        const bool Back=K==TEXT("back");
        if(IsIn(X-23,H-33.,W+46,67.)){
            U.Hot=I;U.Sub=Mouse.X>=X+W-301&&Mouse.X<X+W-150?-1:1;
        }
        Label(TEXT("m.")+K,X+4,H,32.,C,0,W*.54);
        if(Back)continue;
        Color Text=Active?Ink:Mint;
        auto Toggle=[&](bool On){Label(On?TEXT("v.on"):TEXT("v.off"),X+W-152,H,29.,Text,.5);};
        auto Dial=[&](double Value){
            const double Q=X+W-272.;
            Line(Q,H,Q+224,H,A1(Text,.25),5.);
            if(Value>0)Line(Q,H,Q+Value*224,H,Text,5.);
            Dot(Q+224*Value,H,8.,Text);
        };
        if(K==TEXT("language"))Label(Fa?TEXT("fa"):TEXT("en"),X+W-152,H,Fa?33.:26.,Text,.5);
        else if(K==TEXT("captions")){
            if(A.Subtitles==2)Label(TEXT("v.dual"),X+W-152,H,27.,Text,.5);
            else Toggle(A.Subtitles==1);
        }else if(K==TEXT("music"))Dial(A.Music);
        else if(K==TEXT("voices"))Dial(A.Voice);
        else if(K==TEXT("effects"))Dial(A.Effects);
        else if(K==TEXT("sensitivity"))Dial((A.Sense-.4)/1.8);
        else if(K==TEXT("assist"))Toggle(A.Guide);
        else if(K==TEXT("mirror"))Toggle(A.Mirror);
        else if(K==TEXT("motion"))Label(A.Motion?TEXT("v.full"):TEXT("v.reduced"),X+W-152,H,28.,Text,.5);
        else if(K==TEXT("detail"))Label(A.Quality==3?TEXT("v.native"):A.Quality==2?TEXT("v.high"):A.Quality==1?TEXT("v.balanced"):TEXT("v.fast"),X+W-152,H,28.,Text,.5);
        if(Active){
            for(double D:{-1.,1.}){
                double Cx=X+W-152+D*158.;
                Line(Cx,H-8,Cx+8.*D,H,Ink,2.6);Line(Cx,H+8,Cx+8.*D,H,Ink,2.6);
            }
        }
    }
    Hint(U.bPad?TEXT("B"):TEXT("ESC"),TEXT("back"),X,Y0+1015.,24.);
}
void FGraphics::Controls(){
    Quad(0,0,Width,Height,A1(Shade,.895));
    const double X=CX-818.,Y=Y0;
    Label(TEXT("p.controls"),X,Y+120.,81.,Paper);
    Label(U.bPad?TEXT("h.pad"):TEXT("h.keyboard"),X+1632.,Y+126.,30.,Amber,1.);
    struct Pair {const TCHAR* Name; const TCHAR* K; const TCHAR* Pad;};
    const Pair Road[]={
        {TEXT("gas"),TEXT("W / S"),TEXT("RT / LT")},{TEXT("steer"),TEXT("A D   /   MOUSE"),TEXT("LS / RS")},
        {TEXT("brake"),TEXT("SPACE"),TEXT("A")},{TEXT("rear"),TEXT("V"),TEXT("RB")},
        {TEXT("view"),TEXT("C"),TEXT("Y")},{TEXT("guide"),TEXT("G"),TEXT("LEFT")},
        {TEXT("cruise"),TEXT("B"),TEXT("LB")},{TEXT("exit"),TEXT("E"),TEXT("X")},
        {TEXT("car"),TEXT("R"),TEXT("RIGHT")}};
    const Pair Foot[]={
        {TEXT("walk"),TEXT("WASD   /   MOUSE"),TEXT("LS / RS")},{TEXT("run"),TEXT("SHIFT"),TEXT("LS")},
        {TEXT("talk"),TEXT("LMB / F"),TEXT("B")},{TEXT("frame"),TEXT("RMB   /   LMB"),TEXT("LT / RT")}};
    const Pair Sys[]={
        {TEXT("map"),TEXT("M"),TEXT("RS")},{TEXT("lang"),TEXT("L"),TEXT("VIEW")},{TEXT("photo"),TEXT("P"),TEXT("DOWN")},
        {TEXT("time"),TEXT("T"),TEXT("UP")},{TEXT("rain"),TEXT("U"),TEXT("MENU")},
        {TEXT("skip"),TEXT("SPACE"),TEXT("A")},{TEXT("pause"),TEXT("ESC"),TEXT("MENU")}};
    auto Draw=[&](const TCHAR* LabelKey,double L,double Top,const auto& Array,double LineH){
        Label(LabelKey,L,Top,34.,Mint);
        Quad(L,Top+32.,749.,1.5,A1(Paper,.29));
        Top+=77.;
        for(auto& R:Array){
            Label(TEXT("h.")+FString(R.Name),L,Top,27.,Paper,0,454.);
            FString Key=U.bPad?R.Pad:R.K;
            const double W=Button(Key,0,0,38.,Paper,false,false);
            Button(Key,L+747.-W,Top,38.,Paper);Top+=LineH;
        }
    };
    Draw(TEXT("h.road"),X,Y+248.,Road,73.);
    Draw(TEXT("h.foot"),X+881.,Y+248.,Foot,58.);
    Draw(TEXT("h.system"),X+881.,Y+571.,Sys,51.);
    Rows(X,Y+997.,64.,29.,294.);
}
void FGraphics::Result(){
    const double X=102.+X0*.51,Y=Y0;
    Mask(TEXT("haze"),0,0,Width*.77,Height,A1(Shade,.96));
    Mask(TEXT("shade"),0,Height*.56,Width,Height*.44,A1(Shade,.72));
    if(J.Story()){
        Ray(X+32.,Y+135.,34.,Amber,17.+World.Clock*2.54);
        Label(TEXT("text.later"),X+96,Y+134.,31.,Amber);
        Label(A.Done==3?TEXT("p.clear"):TEXT("p.complete"),X,Y+285.,133.,Paper,0.,723.);
        Label(A.Done==3?TEXT("text.fateC"):J.Path==1?TEXT("text.fateA"):TEXT("text.fateB"),X,Y+399,32.,Paper,0.,739.);
        Label(A.Done==3?TEXT("text.nextC"):J.Path==1?TEXT("text.nextA"):TEXT("text.nextB"),X,Y+456,29.,Fog,0.,714.);
        for(int I=0;I<2;++I){
            bool Lit=A.Done&(1<<I);double Left=X+I*247.;
            Quad(Left+5,Y+554,17,17,Lit?Mint:A1(Fog,.29),45.);
            if(Lit)Star(Left+13.5,Y+562,18.,Mint);
            Label(I?TEXT("text.caseB"):TEXT("text.caseA"),Left+46,Y+561,22.,Lit?Mint:Fog);
        }
    }else{
        Label(J.bNew?TEXT("text.new"):TEXT("text.time"),X,Y+177,34.,Amber);
        Counter(Time(J.Timer),X,Y+345,182.,Paper);
        Label(TEXT("text.best"),X,Y+510,28.,Amber);
        Counter(Time(A.Best),X+375,Y+505.,63.,Paper,.5);
    }
    Rows(X,Y+718.,79.,37.,553.);
}
void FGraphics::MainMenu(){
    U.Hot=-1;U.Sub=0;
    const double X=104+X0*.34;
    if(U.Page==Page::Map){MapPage();return;}
    if(U.Page==Page::Home){
        Mask(TEXT("haze"),0,0,Width*.631,Height,A1(Shade,.957));
        Mask(TEXT("shade"),0,Height*.59,Width,Height*.41,A1(Shade,.58));
        Mask(TEXT("edge"),0,0,Width,Height*.22,A1(Ink,.19));
        Logo();
        Rows(X,Y0+511.,U.Listed>8?53.:U.Listed>7?59.5:68.,U.Listed>8?32.:35.,466.);
        if(World.Places.Num()){
            const double XM=Width-417.;
            bool Over=IsIn(XM,51,177.,58.);
            if(Over)U.Hot=110;
            Quad(XM,51,177,58,A1(Ink,Over?.96:.78));
            Button(U.bPad?TEXT("RS"):TEXT("M"),XM+12.,80,32,Over?Amber:Paper);
            Label(TEXT("m.map"),XM+162,80,Fa?25.:22.,Over?Amber:Paper,1.,101.);
        }
        Language();
        Hint(U.bPad?TEXT("A"):TEXT("ENTER"),TEXT("select"),X,Y0+1015.,21.5);
        Label(TEXT("persian"),Width-76,Y0+1014.,26.,Paper,1.,380.,-1,true,true);
        if(A.Done){
            for(int32 I=0;I<2;I++){
                const Color C=A.Done&(1<<I)?Mint:A1(Paper,.32);
                double XX=X+295.+I*37.;
                Quad(XX,Y0+1008,14,14,C,45.);
            }
        }
    }else if(U.Page==Page::Pause){
        Mask(TEXT("haze"),0,0,Width*.81,Height,Shade);
        Quad(0,0,Width,Height,A1(Shade,.44));
        Ray(X+29,Y0+157,31.,Amber,World.Age*3.);
        Label(TEXT("setting"),X+83,Y0+156,25.,Paper);
        Label(TEXT("p.paused"),X,Y0+302.,119.,Paper);
        Rows(X,Y0+487.,83.,37.,506.);Language();
    }else if(U.Page==Page::Guide)Controls();
    else if(U.Page==Page::Options)Options();
    else if(U.Page==Page::Results)Result();
    else if(U.Page==Page::Quit){
        Quad(0,0,Width,Height,A1(Shade,.84));
        Label(TEXT("p.quit"),CX,CY-144.,91.,Paper,.5,950.);
        Label(TEXT("text.warning"),CX,CY-42.,31.,Fog,.5);
        Rows(CX-213.,CY+93.,78.,35.,426.);
    }
}
