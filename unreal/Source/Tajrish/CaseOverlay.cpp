#include "Tehran.h"
using namespace TJ;
using B=EBeat;
void FGraphics::Selection(){
    Mask(TEXT("shade"),0,Height*.39,Width,Height*.61,A1(Shade,.94));
    Mask(TEXT("edge"),0,0,Width,Height*.31,A1(Shade,.58));
    Label(TEXT("text.choose"),CX,Height-325.,42.,Paper,.5,960.,-1,true,true);
    double Y=Height-241.;
    for(int I=0;I<2;I++){
        const double X=CX+(I==0?-650:14.);
        const bool On=J.Fork==I;
        const Color C=On?Ink:Paper;
        Quad(X,Y,636.,132.,On?Amber:A1(Shade,.8));
        if(!On)Outline(X,Y,636.,132.,A1(Paper,.44),1.7);
        const double X1=Fa?X+608.:X+111.;
        Button(U.bPad?(I==0?TEXT("LB"):TEXT("RB")):(I==0?TEXT("1"):TEXT("2")),X+27.,Y+64.,52.,Paper,false);
        Label(I==0?TEXT("text.pull"):TEXT("text.tail"),X1,Y+46.,Fa?39.:33.,C,Fa?1.:0.,499.);
        Label(I==0?TEXT("text.trust"):TEXT("text.source"),X1,Y+93.,26.,On?A1(Ink,.82):Fog,Fa?1.:0.,477.);
        if(A.Done&(1<<I)){
            Quad(X+469.,Y-29.,167.,30.,Mint);
            Label(TEXT("text.solved"),X+552.,Y-14.,18.,Ink,.5);
        }
    }
    if(A.Done>0){
        const TCHAR* Tag=A.Done==3?TEXT("text.fact3"):A.Done==2?TEXT("text.fact2"):TEXT("text.fact1");
        Label(Tag,CX,72,25.,Mint,.5,740.,-1,true,true);
    }
    Hint(U.bPad?TEXT("A"):TEXT("ENTER"),TEXT("confirm"),CX,Height-53,23.,.5);
}
void FGraphics::Chime(){
    Mask(TEXT("haze"),0,0,Width*.69,Height,A1(Ink,.99));
    Mask(TEXT("shade"),0,Height*.44,Width,Height*.56,A1(Shade,.79));
    const double X=83.+X0*.52,Y=Y0;
    Feather(X+28.,Y+169.,29.,Amber);
    Label(TEXT("text.keys"),X+83.,Y+166.,25.,Amber);
    Label(TEXT("text.match"),X,Y+259.,56.,Paper,0.,847.);
    const TCHAR* Instructions=J.Bad>0.?TEXT("text.retry"):J.Series?TEXT("text.listen"):
        J.Notes>=4?TEXT("text.unlock"):TEXT("text.yourturn");
    Label(Instructions,X,Y+329.,32.,J.Bad>0?Peach:Mint);
    for(int32 I=0;I<4;I++){
        double XX=X+I*138.;
        const bool Active=I==J.LastChime&&J.Series;
        bool Past=I<J.Notes;
        const bool Seen=J.Series?I<=J.LastChime:true;
        Color C=Active?Amber:Past?Mint:Paper;
        if(J.Bad>0){C=Peach;Past=false;}
        Quad(XX,Y+391.,109.,6.,A1(C,Seen?1.:.18));
        if(Seen)Counter(FString::FromInt(FJourney::Altered[I]),XX+54.,Y+451.,Past||Active?76.:56.,A1(C,Past||Active?1.:.69),.5);
    }
    for(int I=0;I<4;I++){
        double Left=X+I*138.;
        double Base=Y+722.;
        bool Active=J.Series?(J.LastChime>=0&&FJourney::Altered[J.LastChime]==I+1):(J.Key==I);
        double H=115.+I*31.;
        Color C=Active?Amber:Paper;
        Quad(Left,Base-H,109.,H,Active?C:A1(Ink,.8));
        Outline(Left,Base-H,109.,H,A1(C,.82),2.);
        for(int k=0;k<=I;k++)Quad(Left+31.,Base-28.-12*k,47.,4.,Active?Ink:Fog);
        Counter(FString::FromInt(I+1),Left+54.,Base-H+44.,51.,Active?Ink:Paper,.5);
    }
    Hint(U.bPad?TEXT("Y"):TEXT("R"),TEXT("replay"),X,Y+815.,27.);
    Hint(U.bPad?TEXT("A"):TEXT("ENTER"),TEXT("confirm"),X+311.,Y+815.,27.);
}
void FGraphics::Meter(){
    const double T=J.Receipt;
    if(T<=.0||T>9.8||!J.Story())return;
    const double Rise=Ease(T/.53)-Ease((T-8.72)/.9);
    const double W=388.,H=333.,X=Width-54.-W+(W+74.)*(1.-Rise),Y=121.+Y0;
    Quad(X+5,Y+11,W,H,A1(Shade,.4));
    Quad(X,Y,W,H,Paper);
    for(int I=0;I<23;I++)Quad(X+4.+I*16.8,Y+H-6.,11.5,11.5,Paper,45.);
    Ray(X+36.,Y+43.,20.,Ink);
    Label(TEXT("text.meter"),X+78.,Y+43.,25.,Ink);
    Quad(X+22.,Y+80.,W-44.,1.8,A1(Ink,.59));
    Label(TEXT("text.route"),X+24.,Y+111.,25.,Ink);
    const TCHAR* Parts[]={TEXT("text.driver"),TEXT("text.person"),TEXT("text.fare")};
    const TCHAR* Fields[]={TEXT("text.you"),TEXT("text.roham"),TEXT("text.later")};
    const Color Red=Hex(TEXT("a83620"));
    for(int I=0;I<3;I++){
        Label(Parts[I],Fa?X+W-26:X+23.,Y+156.+I*44.,21.,A1(Ink,.79),Fa?1.:0.);
        Label(Fields[I],Fa?X+23:X+W-26.,Y+156.+I*44.,I==2?34.:26.,I==2?Red:Ink,Fa?0.:1.);
    }
    for(int I=0;I<28;I++)Quad(X+24.+I*12.,Y+274.,6.,1.6,A1(Ink,.43));
    Label(TEXT("text.mystery"),X+W*.5,Y+302.,21.,Red,.5);
}
void FGraphics::Dialogue(){
    if(J.Beat==B::Fork){Selection();return;}
    if(J.Beat==B::Chime){Chime();return;}
    if(J.bMovie){
        if(J.Beat==B::Confirm||J.Beat==B::Record){
            Mask(TEXT("shade"),0,Height*.55,Width,Height*.45,A1(Shade,.93));
            Label(TEXT("g.")+J.Goal,CX,Height-265.,46.,Paper,.5);
            if(!J.Action.IsEmpty())Hint(U.bPad?TEXT("A"):TEXT("F"),J.Action,CX,Height-162.,31.,.5);
        }
        if(J.Beat==B::Hello&&J.Time<5.4){
            double V=Ease((J.Time-.26)/.65)-Ease((J.Time-4.2)/1.05);
            Label(TEXT("text.loc"),78,Y0+158,32.,A1(Paper,V),0.,440.,-1,true,true);
            Label(TEXT("text.clock"),78,Y0+207,27.,A1(Amber,V),0.,264.,-1,true,true);
            Quad(57.,Y0+148,3.9,74.,A1(Amber,V));
        }
        return;
    }
    Meter();
    if(J.Series&&J.LastChime>=0){
        const double LX=Width-443.,Y=Height-288.;
        Quad(LX,Y,381.,83.,A1(Ink,.88));
        Label(J.Series==1?TEXT("text.tock"):TEXT("text.tick"),LX+26,Y+40.,21.,Amber,0.,135.);
        for(int I=0;I<=J.LastChime;I++){
            const int N=J.Series==1?FJourney::Altered[I]:FJourney::Melody[I];
            Quad(LX+172+I*47,Y+62.-N*11.,23.,N*11.,I==J.LastChime?Amber:Paper);
        }
    }
}
void FGraphics::Photograph(){
    const auto& P=World.Photo;
    Mask(TEXT("shade"),0,Height*.81,Width,Height*.19,A1(Shade,.83));
    Mask(TEXT("edge"),0,0,Width,165.,A1(Shade,.69));
    Label(TEXT("text.photo"),55.,66.,27.,Paper,0.,390.,-1,true,true);
    Counter(FString::FromInt(int(P.Focal)),Width-56,64.,46.,Amber,1.);
    for(double X:{Width/3.,2.*Width/3.})Quad(X,126.,1.,Height-275.,A1(Paper,.21));
    for(double Y:{Height/3.,2.*Height/3.})Quad(52.,Y,Width-104.,1.,A1(Paper,.21));
    if(P.Subject>=0){
        const auto Name=FString::Printf(TEXT("print.%d"),P.Subject);
        const double W=WidthOf(Name,31.);
        Quad(CX-W*.5-24.,18.,W+48.,76.,A1(Shade,.813));
        Label(Name,CX,49.,31.,Paper,.5,756.,-1,true,true);
        const double Step=(W+34.)/6.;
        for(int K=0;K<6;++K){
            const int Id=Fa?5-K:K;
            Quad(CX-(W+34.)*.5+Step*K+2.,78.,Step-4.,6.,(A.Photos&(1<<Id))?Mint:Id==P.Subject?Amber:A1(Fog,.34));
        }
    }
    if(P.Message>0.){
        const TCHAR* K=!P.bFiled?TEXT("text.writeFail"):P.Exposed>=0&&!P.bNovel?TEXT("text.copy"):P.Exposed>=0&&A.Photos==63?TEXT("text.six"):TEXT("text.shutter");
        Label(K,CX,120.,25.,P.bFiled?Mint:Peach,.5,815.,-1,true,true);
    }
    double X=52.;
    auto Key=[&](const TCHAR* K,const TCHAR* Pad,const TCHAR* T){X+=Hint(U.bPad?Pad:K,T,X,Height-66.,22.)+34.;};
    Key(TEXT("WASD"),TEXT("LS"),TEXT("walk"));
    Key(TEXT("Q E"),TEXT("LB RB"),TEXT("lift"));
    Key(TEXT("SCROLL"),TEXT("LT / RT"),TEXT("zoom"));
    if(!U.bPad){
        Key(TEXT("Z X"),TEXT("LB"),TEXT("roll"));
        Key(TEXT("L R"),TEXT("RB"),TEXT("exposure"));
    }
    Key(TEXT("T"),TEXT("UP"),TEXT("time"));
    Key(TEXT("H"),TEXT("Y"),TEXT("ui"));
    Key(TEXT("ENTER"),TEXT("A"),TEXT("shoot"));
    Hint(U.bPad?TEXT("B"):TEXT("P"),TEXT("exit"),Width-56.,Height-66.,22.,1.);
}
