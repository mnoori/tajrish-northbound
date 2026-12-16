#include "Tehran.h"
#include "Engine/Canvas.h"
using namespace TJ;
void FGraphics::MapPage(){
    const auto& Places=World.Places;
    if(!Places.IsValidIndex(U.Row)||!World.Charts.IsValidIndex(World.Region))return;
    const auto& Choice=Places[U.Row];
    const int R=World.Region;
    const auto& Guide=World.Charts[R];
    const double X=X0+576.,Y=Y0,Left=X0+42.,Room=492.;
    const Color White=FLinearColor::White;
    const auto& P=World.Player;
    auto Print=[&](UTexture2D* T,double L,double Top,double W,double H){
        if(T)Canvas->K2_DrawTexture(T,V2(L,Top)*Scale,V2(W,H)*Scale,V2(0,0),V2(1,1),White,BLEND_Opaque);
    };
    Quad(0,0,Width,Height,Ink);
    Print(Guide.Plate,X,Y,1344.,1080.);
    Mask(TEXT("haze"),X,Y,203.,1080.,A1(Ink,.78));
    Mask(TEXT("edge"),X,Y,1344.,193.,A1(Ink,.83));
    Mask(TEXT("shade"),X,Y+879.,1344.,201.,A1(Ink,.92));
    auto At=[&](FVector Where){return V2(X+672.,Y+540.)+Guide.Project(Where);};
    auto Inside=[&](V2 C){return C.X>X+30.&&C.X<X+1314.&&C.Y>Y+133.&&C.Y<Y+931.;};
    if(R!=1&&World.Compass>=0&&P.bOnFoot&&J.Free()){
        V2 Old=At(P.Foot);
        const auto& Trail=World.Trail;
        const int32 Last=Trail.Num()-1;
        for(int32 I=0;I<=Last;I+=4){
            V2 Next=At(Trail[FMath::Min(I+3,Last)].P);
            if(Inside(Old)&&Inside(Next)){
                Line(Old.X,Old.Y,Next.X,Next.Y,Ink,8.);
                Line(Old.X,Old.Y,Next.X,Next.Y,Mint,4.57);
            }
            Old=Next;
        }
    }
    auto Street=[&](const TCHAR* Key,double Dx,double Dy,double Size=23.){
        Label(Key,X+Dx,Y+Dy,Fa?Size*1.2:Size,A1(Fog,.93),.5,347.,-1,true,true);
    };
    if(R==0){
        Street(TEXT("map.boulevard"),234.,422.);
        Street(TEXT("map.bridge"),1147.,611.);
        Street(TEXT("map.saleh"),581.,846.);
    }else if(R==1){
        Street(TEXT("map.boulevard"),471.,557.,25.);
    }else{
        Street(TEXT("map.boulevard"),206.,509.,24.);
        Street(TEXT("map.cinema"),1000.,857.,24.);
    }
    if(R==2){
        for(int I=0;I<World.Garden.Prints.Num();I++){
            const V2 V=At(World.Garden.Prints[I].Center);
            Quad(V.X-8,V.Y-8,16,16,Ink,45.);
            Quad(V.X-5.7,V.Y-5.7,11.4,11.4,(A.Photos&(1<<I))?Mint:Paper,45.);
        }
    }
    // Displaced callouts leave the exact deck or path point visible under the leader.
    auto Stop=[&](int Index,double Dx,double Dy,bool LeftOf=false){
        const auto& Place=Places[Index];
        const bool Selected=Index==U.Row;
        const V2 Here=At(Place.Location),Badge=Here+V2(Dx,Dy);
        const double H=Selected?29.:24.3;
        const FString Word=TEXT("map.")+U.Rows[Index];
        const double Size=(Fa?30.:25.)+(Selected?2.:0.);
        const double ALine=LeftOf?1.0:0.0;
        const double W=FMath::Min(WidthOf(Word,Size),278.)+56.;
        const double TX=Badge.X+(LeftOf?-1.:1.)*(H+12.);
        const double Start=Badge.X-ALine*W;
        const bool Over=IsIn(Start-8.,Badge.Y-32.,W+16.,64.)||V2::DistSquared(Here,Mouse)<19.*19.;
        if(Over)U.Hot=Index;
        const auto C=Selected?Amber:Over?Mint:Paper;
        if(Selected){
            double Pulse=A.Motion?FMath::Frac(U.In*.58):.1;
            double Rn=17.+23.*Pulse;
            Mask(TEXT("halo"),Here.X-Rn,Here.Y-Rn,2.*Rn,2.*Rn,A1(C,(1.-Pulse)*.87));
        }
        Line(Here.X,Here.Y,Badge.X,Badge.Y,A1(Ink,.87),5.2);
        Line(Here.X,Here.Y,Badge.X,Badge.Y,A1(C,.96),2.);
        Dot(Here.X,Here.Y,9.25,Shade);Dot(Here.X,Here.Y,5.76,C);
        Quad(Start,Badge.Y-21.7,W,43.4,A1(Shade,.85));
        Dot(Badge.X,Badge.Y,H+3.2,Ink);
        Dot(Badge.X,Badge.Y,H,C);
        Counter(FString::FromInt(Index+1),Badge.X,Badge.Y,Selected?33.:29.,Ink,.5);
        Label(Word,TX,Badge.Y,Size,C,ALine,278.,-1,true,true);
    };
    if(R==0){
        Stop(0,-57.,97.,true);Stop(1,66.,-64.);Stop(2,71.,-85.);
        Stop(3,-87.,-23.,true);Stop(4,88.,26.);Stop(9,-53.,-92.,true);Stop(10,-41.,92.,true);Stop(11,-82.,107.,true);Stop(12,135.,64.);
    }else if(R==1){
        Stop(0,82.,70.);Stop(5,-87.,-49.,true);Stop(6,78.,-21.);Stop(7,122.,12.);Stop(10,-77.,-49.,true);
    }else{
        Stop(7,96.,-40.);Stop(8,89.,-86.);
    }
    // Vehicle, walker and orientation arrow follow the real-world metre grid.
    if(J.Free()){
        auto Marker=[&](V2 V,bool Vehicle,double Angle){
            if(!Inside(V))return;
            if(Vehicle){
                Dot(V.X,V.Y,14.6,Shade);Quad(V.X-6.5,V.Y-6.5,13.,13.,Peach);
            }else{
                Dot(V.X,V.Y,14.6,Ink);Dot(V.X,V.Y,10.6,Mint);Dot(V.X,V.Y,4.2,Ink);
                V2 F(FMath::Sin(Rad(Angle)),-FMath::Cos(Rad(Angle))),B(-F.Y,F.X);
                V2 Tip=V+F*30.;
                for(double Dir:{-1.,1.}){
                    auto Edge=V+F*19.+B*Dir*9.;
                    Line(Tip.X,Tip.Y,Edge.X,Edge.Y,Ink,8.);
                    Line(Tip.X,Tip.Y,Edge.X,Edge.Y,Mint,4.);
                }
            }
        };
        const auto CarAt=P.Motion.Center(World.Road);
        if(P.bOnFoot)Marker(At(CarAt),true,0.);
        Marker(At(P.bOnFoot?P.Foot:CarAt),false,P.bOnFoot?P.Yaw:P.Motion.Heading(World.Road));
    }
    // Top navigation and language.
    const TCHAR* Names[]={TEXT("map.district"),TEXT("map.wide"),TEXT("map.garden")};
    double T=X+51.;
    Button(U.bPad?TEXT("LEFT"):TEXT("A"),T,Y+80.,33.,Paper);
    T+=U.bPad?99.:51.;
    for(int I=0;I<3;++I,T+=174.){
        bool Over=IsIn(T,Y+51.,170.,58.);
        if(Over)U.Hot=120+I;
        Quad(T,Y+51.,170.,58.,I==R?Paper:A1(Ink,.87));
        Label(Names[I],T+85.,Y+80.,Fa?28.:24.,I==R?Ink:Over?Amber:Paper,.5,153.);
    }
    Button(U.bPad?TEXT("RIGHT"):TEXT("D"),T+12.,Y+80.,33.,Paper);
    Language();
    double North=X+1234.;
    Dot(North,Y+208.,44.,A1(Ink,.88));
    Circle(North,Y+208.,43.,A1(Paper,.81),1.43);
    for(double I:{-1.,1.}){
        Line(North,Y+181.,North+I*12.,Y+211.,Amber,3.13);
        Line(North,Y+202.,North+I*12.,Y+211.,Amber,2.42);
    }
    Label(TEXT("map.n"),North,Y+228.,17.,Paper,.5);
    const double L=X+53.;
    double K=L;
    auto Key=[&](int I,const TCHAR* Name,Color C){
        const double Row=Y+964.;
        if(I==0)Line(K,Row,K+25.,Row,C,4.);
        if(I==1)for(int V=0;V<4;V++)Dot(K+V*8.,Row,2.71,C);
        if(I==2){Dot(K+13.,Row,9.,C);Dot(K+13.,Row,4.,Shade);}
        if(I==3)Quad(K+7,Row-6.,12.,12.,C);
        if(I==4)Quad(K+7,Row-6.,12.,12.,C,45.);
        K+=Label(Name,K+36.,Row,Fa?24.:21.,Paper,0.,203.,-1,true,true)+74.;
    };
    Key(0,TEXT("map.road"),Amber);
    if(R!=1)Key(1,TEXT("map.foot"),Mint);
    if(J.Free()){
        Key(2,TEXT("map.here"),Mint);
        if(P.bOnFoot)Key(3,P.Bike.Active?TEXT("map.stand"):TEXT("map.park"),Peach);
    }
    if(R==2)Key(4,TEXT("map.film"),Paper);
    if(R==1)Label(TEXT("map.full"),X+1262.,Y+965.,24.,Paper,1.);
    const double Units=R==1?200.:50.,End=X+1263.,StartBar=End-Units*Guide.Zoom;
    Line(StartBar,Y+1020.,End,Y+1020.,Paper,2.4);
    Line(StartBar,Y+1009.,StartBar,Y+1022.,Paper,2.4);Line(End,Y+1009.,End,Y+1022.,Paper,2.4);
    Label(R==1?TEXT("map.two"):TEXT("map.one"),StartBar-14.,Y+1017.,20.,Paper,1.);
    Label(TEXT("map.source"),L,Y+1018.,18.,A1(Fog,.92));
    // Indexed destination list and live-build contact print.
    Quad(0.,0.,X,Height,Ink);
    Line(X-.6,Y,X-.6,Y+1080.,A1(Fog,.36),1.25);
    Ray(Left+18,Y+62.,19.,Amber,U.In*2.);
    Label(TEXT("map.top"),Left+58,Y+62.,Fa?25.:20.,Amber);
    const double BackW=Hint(U.bPad?TEXT("B"):TEXT("ESC"),TEXT("back"),Left+Room,Y+62.,21.,1.);
    if(IsIn(Left+Room-BackW-12.,Y+35.,BackW+22.,55.))U.Hot=111;
    Label(TEXT("m.map"),Fa?Left+Room:Left,Y+138.,70.,Paper,Fa?1.:0.);
    const double Step=537./FMath::Max(1,Places.Num());
    for(int I=0;I<Places.Num();++I){
        const double Top=Y+209.+I*Step;
        bool On=U.Row==I;
        if(IsIn(Left,Top-.5*Step,Room,Step))U.Hot=I;
        if(On)Quad(Left,Top-.5*Step+1.,Room,Step-2.,Amber);
        else if(I!=0&&U.Row+1!=I)Line(Left+13.,Top-.5*Step,Left+Room-13.,Top-.5*Step,A1(Fog,.155));
        const double Id=Fa?Left+Room-32.:Left+32.;
        Dot(Id,Top,16.,On?Ink:A1(Paper,.14));
        Counter(FString::FromInt(I+1),Id,Top,23.,On?Amber:Paper,.5);
        Label(TEXT("map.")+U.Rows[I],Fa?Left+Room-67.:Left+67.,Top,Fa?30.8:27.91,On?Ink:Paper,Fa?1.:0.,Room-105.);
        if(On){
            const double Ax=Fa?Left+24.:Left+Room-24.,D=Fa?-1.:1.;
            for(double Sig:{-1.,1.})Line(Ax-D*5,Top+Sig*7.,Ax+D*3.,Top,Ink,2.74);
        }
    }
    double Start=Y+755.;
    const double ImageH=Room*9./16.;
    if(IsIn(Left,Start,Room,ImageH))U.Hot=U.Row;
    Print(Choice.Print,Left,Start,Room,ImageH);
    Mask(TEXT("shade"),Left,Start+ImageH-107.,Room,107.,A1(Shade,.95));
    Outline(Left,Start,Room,ImageH,A1(Paper,.31),1.34);
    const FString Style=U.Row==10?TEXT("line.shuttle"):Choice.Drive?(U.Row==5?TEXT("map.south"):TEXT("map.far")):TEXT("map.talk");
    double Tag=WidthOf(Style,18.)+23.;
    Quad(Left+14.,Start+14.,Tag,32.,A1(Ink,.91));
    Label(Style,Left+14.+Tag*.5,Start+30.,18.,Paper,.5);
    if(Choice.Drive){
        const double Bar=Start+ImageH-92.;
        const bool Scooter=P.Bike.Choice;
        // Do not hide the alternative behind another page. Both modes use
        // this exact waypoint. Only the vehicle changes.
        const bool Hot=IsIn(Left+14.,Bar-24.,Room-28.,48.);
        if(Hot)U.Hot=138;
        Quad(Left+14.,Bar-24.,Room-28.,48.,A1(Ink,.94));
        Button(TEXT("X"),Left+25.,Bar,29.,Hot?Paper:Amber,true);
        double N=Left+79.;
        const double Box=(Room-100.)*.5;
        for(int I=0;I<2;++I){
            const bool On=I==int(Scooter);
            const bool Over=IsIn(N,Bar-24.,Box,48.);
            if(Over)U.Hot=139+I;
            if(On)Quad(N,Bar-18.,Box,36.,Amber);
            else if(Over)Outline(N+1.,Bar-18.,Box-2.,36.,A1(Paper,.91),1.4);
            Label(I?TEXT("map.bike"):TEXT("map.car"),N+.5*Box,Bar,Fa?25.:20.,On?Ink:Paper,.5,Box-12.,-1,true,true);
            N+=Box;
        }
        if(Hot)Outline(Left+14.,Bar-24.,Room-28.,48.,Paper,1.);
    }
    double Go=Button(U.bPad?TEXT("A"):TEXT("ENTER"),Left+20.,Start+ImageH-35.,34.,Amber,true);
    Label(Choice.Drive?(P.Bike.Choice?TEXT("map.ridebike"):TEXT("map.ride")):TEXT("map.go"),Left+33.+Go,Start+ImageH-35.,Fa?30.:24.,Paper);
}
