#include "Tehran.h"
#include "Local.h"
#include "Transit.h"
#include "Chenar.h"
using namespace TJ;
using B=EBeat;

void FGraphics::Arrow(FVector P,int Style,double Distance){
    const FVector Q=World.Aim.UnrotateVector(P-World.Eye);
    const double ScaleX=CX/FMath::Tan(.5*Rad(World.Fov));
    double X=CX+ScaleX*(Q.Y/FMath::Max(Q.X,.05));
    double Y=CY-ScaleX*(Q.Z/FMath::Max(Q.X,.05));
    const double Left=86.,Right=Width-86.,Top=84.,Bottom=Height-179.;
    bool Edge=Q.X<=.0||X<Left||X>Right||Y<Top||Y>Bottom;
    X=FMath::Clamp(X,Left,Right);Y=FMath::Clamp(Y,Top,Bottom);
    if(Q.X<=.0){Y=CY;X=Q.Y>0.?Right:Left;}
    Color C=Style==3||Style==5||Style==7?Mint:Amber;
    if(Style==7&&!Edge){
        if(X<657.&&Y<173.)return;
        const double Blink=14.7+1.89*FMath::Sin(World.Clock*3.52);
        Dot(X,Y,Blink+2.,A1(Shade,.88));
        Circle(X,Y,Blink,Mint,2.25,0.,360.,23);
        Star(X,Y,7.48,Mint);
        if(Distance>7.3){
            const auto NumberString=FString::FromInt(FMath::RoundToInt32(Distance));
            const double W=Counter(NumberString,0.,0.,24.,Paper,0.,false);
            const double Units=WidthOf(TEXT("text.m"),18.);
            const double Span=W+Units+4.;
            Quad(X-Span*.5-7.,Y-51.,Span+14.,30.,A1(Shade,.77));
            Counter(NumberString,X-Span*.5,Y-37.,24.,Paper);
            Label(TEXT("text.m"),X+Span*.5,Y-34.,18.,Paper,1.);
        }
        return;
    }
    if(Edge){
        const double Az=FMath::Atan2(Y-CY,X-CX);
        const V2 Pt(X,Y);
        V2 End=Pt+V2(FMath::Cos(Az),FMath::Sin(Az))*34.;
        Dot(X,Y,24.,A1(Shade,.83));
        for(double D:{-.669,.669}){
            V2 Other=End-19.*V2(FMath::Cos(Az+D),FMath::Sin(Az+D));
            Line(End.X,End.Y,Other.X,Other.Y,Shade,8.);Line(End.X,End.Y,Other.X,Other.Y,C,4.3);
        }
    }
    if(Style==6){
        if(Edge)Feather(X,Y,15.,C);
        return;
    }
    if(!Edge&&Style==2){
        Y-=8.+3.*FMath::Cos(World.Clock*3.72);
        Line(X-11,Y-9,X,Y,Ink,7.);Line(X,Y,X+11,Y-9,Ink,7.);
        Line(X-11,Y-9,X,Y,C,4.);Line(X,Y,X+11,Y-9,C,4.);
    }else{
        double R=Style==4?16.:20.;
        Quad(X-R,Y-R,2*R,2*R,A1(Ink,.87),45.);
        Quad(X-R*.73,Y-R*.73,1.46*R,1.46*R,C,45.);
        if(Style==4)Quad(X-4,Y-4,8.,8.,Ink);
        else Dot(X,Y,6.,Ink);
    }
    if(Distance>3.&&(!Edge||X>128.&&X<Width-128.)){
        const auto Text=FString::FromInt(FMath::RoundToInt32(Distance));
        const double W=Counter(Text,0,0,31.,Paper,0.,false);
        const double H=Style==2?Y-37.:Y+47.;
        const double Units=WidthOf(TEXT("text.m"),18.);
        const double X1=X-.5*(W+5+Units);
        Quad(X1-9,H-18,W+Units+23.,36.,A1(Shade,.81));
        Counter(Text,X1,H,31.,Paper);
        Label(TEXT("text.m"),X1+W+5,H+3,18.,Paper);
    }
}
void FGraphics::Car(){
    const auto& P=World.Player;
    const auto& M=P.Motion;
    const double X=Width-152.,Y=Height-158.;
    Mask(TEXT("glow"),X-211,Y-211,422,422,A1(Shade,.82));
    const int32 V=FMath::RoundToInt32(FMath::Abs(M.Vel)*3.6);
    const double R=93.;
    Circle(X,Y,R,A1(Paper,.23),4.,144.,396.,72);
    Circle(X,Y,R,World.bAuto?Mint:Amber,5.,144.,144.+252.*Clamp01(V/92.),FMath::Max(1,V));
    for(int I=0;I<=12;I++){
        V2 Dir(Forward(144.+I*21.));V2 Center(X,Y);
        const V2 A1x=Center+Dir*(R-8.),B1=Center+Dir*(R-(I%3==0?17.:12.));
        Line(A1x.X,A1x.Y,B1.X,B1.Y,A1(Paper,.79),1.7);
    }
    Counter(FString::FromInt(V),X,Y-11,93.,Paper,.5);
    Label(TEXT("text.km"),X,Y+47.,Fa?17.:19.,Paper,.5,131.);
    if(World.bAuto||!P.bGuided||M.Vel<-.12){
        Quad(X-70.,Y+77.,140.,34.,A1(Shade,.68));
        if(M.Vel<-.12)Label(TEXT("key.R"),X,Y+94.,24.,Amber,.5);
        else Label(World.bAuto?TEXT("text.cruise"):TEXT("text.hand"),X,Y+94.,21.,World.bAuto?Mint:Amber,.5);
    }
}
void FGraphics::Radar(){
    auto& P=World.Player;auto& Road=World.Road;
    const V2 C(159.,Height-165.);
    const auto At=P.bOnFoot?P.Foot:P.Motion.Center(Road);
    const double S=P.bOnFoot?P.SD.X:P.Motion.S;
    const double Yaw=P.bOnFoot?P.Yaw:P.Motion.Heading(Road);
    const bool InMarket=P.bOnFoot&&At.X<-113.&&At.Y>75.;
    const double Zoom=InMarket?3.091:P.bOnFoot?2.51:1.25;
    auto Map=[&](const FVector& Pos){
        FVector V=Pos-At;return C+Zoom*V2(V|Right(Yaw),-(V|Forward(Yaw)));
    };
    Mask(TEXT("glow"),C.X-209,C.Y-189,418.,391.,A1(Shade,.66));
    Dot(C.X,C.Y,108.,A1(Shade,.76));
    Circle(C.X,C.Y,108.,A1(Paper,.34),1.8,0.,360.,72);
    const double R=96.;
    // Minimap is projected from the same metric road as the tyres, including the far carriageway.
    for(double Layer:{0.,1.}){
        auto Paint=[&](double First,double Last,bool Here){
            const double Step=3.6;
            V2 Q=Map(Road.P(First));
            for(double Z=First+Step;Z<=Last;Z+=Step){
                V2 T=Map(Road.P(Z));
                if((T-C).SizeSquared()<R*R&&(Q-C).SizeSquared()<R*R){
                    const bool Ahead=Road.Delta(S,Z)>.0;
                    const bool Shine=Here&&Ahead&&!P.bOnFoot;
                    Color K=Layer==0.?A1(Paper,.19):Shine?Amber:A1(Fog,.57);
                    Line(Q.X,Q.Y,T.X,T.Y,K,Layer==0.?FMath::Min(21.,10.*Zoom):Shine?4.5:2.);
                }
                Q=T;
            }
        };
        const double Pivot=Road.At(1082.);
        if(S<Pivot)Paint(Pivot-S-103.,Pivot-S+103.,false);
        else Paint(Road.At(1070.),World.Road.L,false);
        Paint(S-108.,S+112.,true);
    }
    if(Road.Long()&&World.Street.IsActive(World)){
        const V2 A0=Map(Road.P(729.08)),B0=Map(Road.P(Road.CrossNorth()));
        const V2 Midway=.5*(A0+B0);
        if((Midway-C).SizeSquared()<85.*85.){
            Line(A0.X,A0.Y,B0.X,B0.Y,A1(Mint,.71),5.);
            Dot(Midway.X,Midway.Y,4.8,Ink);
            Circle(Midway.X,Midway.Y,4.,Mint,2.);
        }
        for(const auto& Car:World.Traffic){
            if(Car.bStatic&&!Car.Loose)continue;
            const auto Q=Map(Car.Loose?Car.Shifted:Road.P(Car.S,Car.Lane));
            if((Q-C).SizeSquared()<95.*95.)Dot(Q.X,Q.Y,Car.Loose?3.46:2.03,Car.Loose?Peach:Paper);
        }
    }
    if(Road.Long()&&At.X<-231.&&At.Y<-446.){
        // Unlike the main road, the garden and both flights of stairs are
        // read directly from the route used to test the walkable surface.
        auto& G=World.Garden;
        const auto& Walk=World.OrchardWalk;
        for(int I=1;I<Walk.Num();I++){
            const V2 A1x=Map(Walk[I-1]),B1=Map(Walk[I]);
            if((A1x-C).SizeSquared()<R*R&&(B1-C).SizeSquared()<R*R){
                Line(A1x.X,A1x.Y,B1.X,B1.Y,A1(Paper,.23),11.);
                Line(A1x.X,A1x.Y,B1.X,B1.Y,A1(Paper,.78),1.7);
            }
        }
        for(int I=0;I<G.Prints.Num();I++){
            auto Pt=Map(G.Prints[I].Center);
            if((Pt-C).SizeSquared()>R*R)continue;
            Quad(Pt.X-5.,Pt.Y-5.,10.,10.,Ink,45.);
            Quad(Pt.X-3.5,Pt.Y-3.5,7.,7.,(A.Photos&(1<<I))?Mint:Amber,45.);
        }
        const V2 Gate=Map(G.At(21.94,0.,0.));
        if((Gate-C).SizeSquared()<R*R)Star(Gate.X,Gate.Y,8.,Amber);
    }
    if(P.bOnFoot&&At.X<-12.&&At.Y>38.&&World.MarketRoute.Num()>2){
        // Aisles follow real walkable positions without showing other locations through the walls.
        const auto& Walk=World.MarketRoute;
        for(int32 I=1;I<Walk.Num();I++){
            const V2 A0=Map(Walk[I-1]),B0=Map(Walk[I]);
            if(FMath::Min((A0-C).SizeSquared(),(B0-C).SizeSquared())>R*R*1.79)continue;
            auto Q=A0;
            int N=FMath::CeilToInt32((B0-A0).Size()/6.);
            for(int Jx=1;Jx<=N;Jx++){
                auto T=FMath::Lerp(A0,B0,double(Jx)/N);
                if((Q-C).SizeSquared()<R*R&&(T-C).SizeSquared()<R*R){
                    Line(Q.X,Q.Y,T.X,T.Y,A1(Amber,.23),9.);
                    Line(Q.X,Q.Y,T.X,T.Y,A1(Amber,.76),2.);
                }
                Q=T;
            }
        }
        V2 Door=Map(FVector(-120.175,90.945,0.));
        Door=C+(Door-C).GetClampedToMaxSize(93.);
        Quad(Door.X-7,Door.Y-7,14.,14.,Ink,45.);
        Quad(Door.X-4.7,Door.Y-4.7,9.4,9.4,Mint,45.);
        for(const auto& A0:World.People)if(!A0.bHidden&&A0.P.X<-72.){
            auto T=Map(A0.P);
            if((T-C).SizeSquared()<R*R)Dot(T.X,T.Y,1.79,A1(Paper,.67));
        }
    }
    if(P.bOnFoot&&World.Compass>=0){
        V2 Old=C;
        for(int I=0;I<World.Trail.Num();I+=4){
            V2 Next=Map(World.Trail[I].P);
            if((Next-C).SizeSquared()>R*R)break;
            Line(Old.X,Old.Y,Next.X,Next.Y,Mint,3.7);
            Old=Next;
        }
        Dot(Old.X,Old.Y,4.,Mint);
    }else if(J.bPoint){
        V2 Goal=Map(J.Marker);
        Goal=C+(Goal-C).GetClampedToMaxSize(92.);
        Dot(Goal.X,Goal.Y,8.5,Ink);Dot(Goal.X,Goal.Y,6.,Mint);
    }
    if(P.bOnFoot){
        V2 V=C+(Map(P.Motion.Center(Road))-C).GetClampedToMaxSize(93.);
        Quad(V.X-5,V.Y-6,10,12,Paper);
    }
    const double X=C.X,Y=C.Y;
    Dot(X,Y,13.,Ink);
    Line(X-8,Y+9,X,Y-10,Paper,4.6);Line(X,Y-10,X+8,Y+9,Paper,4.6);
    Line(X-6,Y+7,X,Y+4,Paper,4.);Line(X,Y+4,X+6,Y+7,Paper,4.);
}
void FGraphics::Finder(){
    const double W=Width-152.,H=Height-193.,L=76.,Top=78.;
    const Color C=J.Subject>=0?Mint:Paper;
    for(double I:{0.,1.})for(double T:{0.,1.}){
        double X=L+I*W,Y=Top+T*H;
        Line(X,Y,X+(1.-2.*I)*62.,Y,C,3.);
        Line(X,Y,X,Y+(1.-2.*T)*62.,C,3.);
    }
    Circle(CX,CY,47.,A1(Ink,.83),5.,0.,360.,52);
    Circle(CX,CY,47.,C,2.32,0.,360.,52);
    for(int I=0;I<4;I++){
        const V2 D=V2(Forward(I*90.)),X=V2(CX,CY);
        V2 A1x=X+D*36.,B1=X+D*58.;
        Line(A1x.X,A1x.Y,B1.X,B1.Y,C,3.);
    }
    Dot(CX,CY,3.5,C);
    if(J.Closest>=0)Arrow(J.Witness[J.Closest],6,0.);
    if(J.Bad>0.)Label(TEXT("text.miss"),CX,CY+111,26.,Paper,.5,670.,-1,true,true);
    if(J.Pulse>0.){
        Quad(0,0,Width,Height,A1(Paper,.59*FMath::Pow(J.Pulse,4.)));
        if(J.Pulse>.32)Label(TEXT("text.success"),CX,CY+111,26.,Mint,.5,640.,-1,true,true);
    }
}
void FGraphics::Prompts(){
    auto& P=World.Player;
    if(!J.Action.IsEmpty()){
        FString K=U.bPad?TEXT("B"):TEXT("F");
        if(J.Action==TEXT("rear"))K=U.bPad?TEXT("RB"):TEXT("V");
        if(J.Action==TEXT("out"))K=U.bPad?TEXT("X"):TEXT("E");
        if(J.Action==TEXT("recall"))K=U.bPad?TEXT("RIGHT"):TEXT("R");
        if(J.Action==TEXT("braking"))K.Empty();
        if(J.Action==TEXT("capture")||J.Action==TEXT("frame"))K=U.bPad?TEXT("RT"):TEXT("LMB");
        double W=Hint(K,J.Action,0,0,27.,0.,false);
        double Y=Height-61.;
        if(J.Beat==B::Scan)Y=Height-66.;
        Quad(CX-W*.5-22.,Y-31,W+44,62.,A1(Ink,.87));
        if(!K.IsEmpty())Hint(K,J.Action,CX,Y,27.,.5);
        else Label(TEXT("a.")+J.Action,CX,Y,28.,Mint,.5);
        return;
    }
    if(J.Beat==B::Mirror||J.bMovie||J.bChoice)return;
    const bool Foot=P.bOnFoot;
    const bool Move=FMath::Abs(P.Motion.Vel)>1.5;
    if((J.Free()&&J.Time>18.||J.Story()&&J.Time>10.||J.Sprint()&&J.Time>7.)&&Move)return;
    const double Y=Height-54.;
    struct Keypair{FString K,A;};
    TArray<Keypair,TInlineAllocator<4>> H;
    auto Add=[&](const TCHAR* K,const TCHAR* G,const TCHAR* T){H.Add({U.bPad?G:K,T});};
    if(Foot){
        Add(TEXT("WASD"),TEXT("LS"),TEXT("walk"));Add(TEXT("SHIFT"),TEXT("LS"),TEXT("run"));
        if(J.Free()){
            Add(TEXT("P"),TEXT("DOWN"),TEXT("photo"));
            Add(TEXT("R"),TEXT("RIGHT"),P.Bike.Active?TEXT("recallbike"):TEXT("recall"));
        }
    }else if(!Move||J.Beat==B::Follow&&J.Time<5.){
        Add(TEXT("W"),TEXT("RT"),TEXT("go"));Add(TEXT("A D"),TEXT("LS"),TEXT("steer"));
        if(!J.Sprint())Add(TEXT("B"),TEXT("LB"),TEXT("cruise"));
        if(J.Free())Add(TEXT("E"),TEXT("X"),P.Bike.Active?TEXT("offbike"):TEXT("out"));
    }else{
        Add(TEXT("C"),TEXT("Y"),TEXT("view"));
        if(!J.Sprint())Add(TEXT("B"),TEXT("LB"),TEXT("cruise"));
        if(J.Free()){Add(TEXT("T"),TEXT("UP"),TEXT("time"));Add(TEXT("P"),TEXT("DOWN"),TEXT("photo"));}
    }
    if(J.Free()&&World.Places.Num())Add(TEXT("M"),TEXT("RS"),TEXT("map"));
    double W=0.;
    for(const auto& E:H)W+=Hint(E.K,E.A,0,0,23.,0.,false)+32.;
    double X=CX-.5*(W-32.);
    Quad(X-19.,Y-28.,W+6.,56.,A1(Ink,.74));
    for(const auto& E:H)X+=Hint(E.K,E.A,X,Y,23.)+32.;
}
void FGraphics::Stage(){
    if(J.bMovie||J.bChoice)return;
    if(J.Free()&&World.StreetTalk&&World.StreetTalk->Active()){Speak();return;}
    if(J.Free()&&World.Market.Busy()){Stall();return;}
    if(J.Free()&&World.Book.Busy()){
        const auto& B=World.Book;
        if(!B.Reading||B.Lean<.67)return;
        const int Places[]={0,4,5,7};
        const int32 Page=B.Phase<.50?B.Spread:B.To;
        const FString Key=FString::Printf(TEXT("map.stop%d"),Places[Page]);
        double X=Fa?Width-50.:50.,Side=Fa?1.:0.;
        const double W=Label(Key,0.,0.,31.,Amber,.0,1900.,-1,false)+56.;
        Quad(X-W*Side,39.,W,80.,A1(Ink,.84));
        Quad(X-W*Side,39.,4.,80.,Amber);
        Label(Key,X+(Fa?-27.:27.),72.,31.,Paper,Side);
        for(int I=0;I<4;++I)Dot(X+(Fa?-1.:1.)*(31.+I*18.),101.,I==Page?4.35:3.,I==Page?Amber:A1(Paper,.6));
        auto Pair=[&](const FString& K,const FString& V,double At,bool Draw){
            return Hint(K,V,At,Height-61.,26.,0.,Draw);
        };
        const FString A0=U.bPad?TEXT("LB"):TEXT("A"),A1Key=U.bPad?TEXT("RB"):TEXT("D"),
            A2=U.bPad?TEXT("A"):TEXT("ENTER"),A3=U.bPad?TEXT("B"):TEXT("F");
        const FString Keys[]{A0,A1Key,A2,A3};
        const FString Acts[]{TEXT("pageback"),TEXT("pageon"),TEXT("visit"),TEXT("closebook")};
        double Span=-32.;
        for(int I=0;I<4;++I)Span+=Pair(Keys[I],Acts[I],0.,false)+32.;
        double At=CX-Span*.5;
        Quad(At-23.,Height-94.,Span+46.,67.,A1(Ink,.89));
        for(int J0=0;J0<4;++J0){
            int I=Fa?3-J0:J0;
            At+=Pair(Keys[I],Acts[I],At,true)+32.;
        }
        return;
    }
    if(J.Free()&&World.Tea.Busy()){
        if(World.Tea.Sitting&&World.Tea.Depth>.77&&World.Tea.Time<6.)Prompts();
        return;
    }
    if(J.Free()&&World.Transit&&World.Transit->Riding()){
        const auto& T=*World.Transit;
        const auto& Coach=T.Cars[T.Rider];
        const bool Park=Coach.At>=0,Here=Park&&Coach.Open>.73&&Coach.Stay>1.;
        const int Stop=Park?Coach.At:Coach.Next;
        const int Last=(Coach.Next+T.Stops.Num()-1)%T.Stops.Num();
        const double Route=World.Road.Ahead(T.Stops[Last].S,T.Stops[Coach.Next].S);
        const double Progress=Park?.0:Clamp01(1.-Coach.Remaining/Route);
        const bool North=Last>=3&&Last<8;
        const double X=55.,Y=42.,Room=407.,L=Fa?X+Room-24.:X+24.,Just=Fa?1.:0.;
        const auto Active=T.Requested?Amber:Mint;
        Quad(X,Y,Room,193.,A1(Ink,.849));
        Quad(X,Y,Room,4.7,Active);
        Label(TEXT("line.title"),L,Y+32.,Fa?23.:20.,Active,Just,192.);
        Label(North?TEXT("line.north"):TEXT("line.south"),2*X+Room-L,Y+32.,Fa?23.:19.,Fog,1.-Just,175.);
        Label(T.Requested?TEXT("line.exit"):Park?TEXT("line.here"):TEXT("line.next"),L,Y+77.,Fa?22.:18.,T.Requested?Amber:Fog,Just,333.);
        auto Where=FString::Printf(TEXT("line.%d"),T.Stops[Stop].Name);
        Label(Where,L,Y+117.,Fa?39.:38.,Paper,Just,Room-46.);
        const double Sep=(Room-62.)/9.,Base=X+31.;
        double Position=((Last+1)%9)+Progress;
        for(int I=0;I<=9;++I){
            auto On=I<=Position;
            double H=Base+Sep*I;
            if(I<9)Line(H,Y+164.,H+Sep,Y+164.,(I+1<=Position)?Active:A1(Fog,.45),3.);
            Dot(H,Y+164.,I==0||I==9?6.81:4.47,On?Active:Fog);
        }
        const double F=Base+Sep*Position;
        Dot(F,Y+164.,12.,Active);Dot(F,Y+164.,5.32,Ink);
        if(T.Time<2.95)return;
        const auto Act=T.Requested?TEXT("cancelride"):Here?TEXT("disembark"):TEXT("request");
        const TCHAR *One=U.bPad?TEXT("B"):TEXT("F"),*Two=U.bPad?TEXT("Y"):TEXT("C"),*Three=U.bPad?TEXT("RIGHT"):TEXT("R");
        const double Size=24.,Row=Height-58.;
        const double W1=Hint(One,Act,0,0,Size,0.,false);
        const double W2=Hint(Two,TEXT("seat"),0,0,Size,0.,false);
        const auto Return=World.Player.Bike.Active?TEXT("recallbike"):TEXT("tocar");
        const double W3=Hint(Three,Return,0,0,Size,0.,false);
        const double Total=W1+W2+W3+79.;
        double Start=CX-.5*Total;
        Quad(Start-21.,Row-29.,Total+42.,58.,A1(Ink,.854));
        Hint(One,Act,Start,Row,Size);
        Hint(Two,TEXT("seat"),Start+W1+39.5,Row,Size);
        Hint(Three,Return,Start+W1+W2+79.,Row,Size);
        return;
    }
    if(J.Free())WalkGuide();
    auto& P=World.Player;
    bool Scan=J.Beat==B::Scan;
    const bool V=J.Beat==B::Mirror;
    if(!Scan&&!V){
        Radar();
        if(!P.bOnFoot)Car();
        if(!P.bOnFoot&&World.Street.IsActive(World))Station();
        if(J.bPoint&&World.Compass<0)Arrow(J.Marker,J.MarkerType,J.Distance);
        if(J.Pulse>0.)Mask(TEXT("edge"),0.,0.,Width,186.,A1(Amber,J.Pulse*.26));
    }
    if(Scan)Finder();
    const bool HasGuide=World.Road.Survey&&!P.bOnFoot&&World.Street.IsActive(World)&&World.Compass<0&&J.Goal.IsEmpty();
    bool Info=J.Story()||J.Sprint()||(J.Time<8.&&!HasGuide)||P.bOnFoot;
    if(Info){
        const double X=Scan?106.:59.,Y=Scan?114.:67.;
        const double S=P.bOnFoot?P.SD.X:P.Motion.S;
        const TCHAR* Zone=S<19.||S>World.Road.Plaza?TEXT("text.loc"):S>World.Road.TurnA-48.&&S<World.Road.TurnB+47.?TEXT("text.bend"):TEXT("text.val");
        if(P.bOnFoot&&P.Foot.X<-76.&&P.Foot.Y>66.)Zone=P.Foot.X<-130.&&P.Foot.Y>97.?TEXT("text.teki"):TEXT("text.bazaar");
        if(P.bOnFoot&&P.Foot.X>44.&&FMath::Abs(P.Foot.Y-60.)<29.)Zone=TEXT("map.river");
        if(P.bOnFoot&&P.Foot.Z>4.6&&P.Foot.Y>119.&&P.Foot.X>-59.&&P.Foot.X<-22.)Zone=TEXT("map.stop2");
        if(P.bOnFoot&&P.Foot.X< -29.&&P.Foot.X> -77.&&P.Foot.Y< -25.72&&P.Foot.Y> -44.8)Zone=TEXT("map.stop11");
        if(P.bOnFoot&&World.Shop.Inside(P.Foot)>.56)Zone=TEXT("map.stop9");
        const bool Garden=World.Garden.Inside;
        if(Garden||World.Road.Long()&&FMath::Abs(S-World.Road.Museum)<41.)Zone=TEXT("text.garden");
        if(World.Road.Survey){
            const auto& R=World.Road;
            if(FMath::Min(FMath::Abs(S-R.ParkwaySouth),FMath::Abs(S-R.ParkwayNorth))<171.)Zone=TEXT("dash.parkway");
            if(FMath::Abs(S-R.Vanak)<191.)Zone=TEXT("dash.vanak");
        }
        const TCHAR* L=J.Sprint()?TEXT("text.sprint"):Scan?TEXT("text.app"):Zone;
        const FString Goal=J.Goal.IsEmpty()?FString():TEXT("g.")+J.Goal;
        const double Face=Fa?37.:33.;
        const double W=FMath::Clamp(Goal.IsEmpty()?0.:WidthOf(Goal,Face),310.,630.);
        const double H=J.Goal.IsEmpty()?58.:109.;
        Quad(X-11,Y-26,W+56.,H,A1(Shade,.79));
        Quad(X-11,Y-26,4.,H,Amber);
        const double X1=Fa?X+W+17.:X+16.;
        Label(L,X1,Y+2.,Fa?26.:20.,Amber,Fa?1.:0.);
        if(!Goal.IsEmpty())Label(Goal,X1,Y+47,Face,Paper,Fa?1.:0.,632.);
        if(Garden){
            const double WidthEach=(W+56.)/6.;
            for(int I=0;I<6;I++){
                const bool Found=(A.Photos&(1<<I))!=0;
                const double XX=X-11.+WidthEach*(Fa?5-I:I);
                Quad(XX,Y+H-23.,WidthEach-4.,6.52,Found?Mint:I==World.Garden.Guide?Amber:A1(Shade,.76));
            }
        }
        if(Scan||J.Beat==B::Chase){
            for(int I=0;I<3;I++){
                double XX=X-11+(W+56.)/3.*I;
                bool Got=Scan?J.Has(I):I<J.Gates;
                Quad(XX,Y+86.,(W+56.)/3.-3.,7.,Got?Mint:A1(Ink,.74));
            }
        }
    }
    if(J.Sprint()){
        Quad(Width-403,45.,343.,114.,A1(Shade,.88));
        Counter(Time(J.Timer),Width-229,88.,62.,Paper,.5);
        Label(TEXT("text.best"),Width-380.,134.,19.,Amber);
        Counter(Time(A.Best),Width-87.,134.,28.,Fog,1.);
        if(J.Beat==B::Countdown||J.Time<1.25){
            if(J.Countdown<=3.){
                Dot(CX,CY-42,112.,A1(Ink,.82));
                Ray(CX,CY-42,179.,A1(Amber,.49),World.Clock*61.);
                Dot(CX,CY-42,99.,Ink);
                if(J.Beat==B::Countdown)Counter(FString::FromInt(FMath::CeilToInt32(J.Countdown)),CX,CY-42,149.,Paper,.5);
                else Label(TEXT("text.go"),CX,CY-42.,77.,Mint,.5);
            }
        }
    }
    Prompts();
}

void FGraphics::Station(){
    auto& Street=World.Street;
    const auto& M=World.Player.Motion;
    const auto& V=Street.Drive.State;
    const double Time=World.Clock;
    const double Just=Fa?1.:.0;
    const bool Stationary=FMath::Abs(M.Vel)<.55;
    const bool Reading=World.Compass<0&&J.Goal.IsEmpty()&&!World.Player.bPullOver;
    const int Track=TJ::RadioTrack(World);
    const double Last=Time-Street.LastRadio;
    const bool Full=(Last<6.28||Stationary)&&Reading;
    if((Full||Track>=0)&&World.Hour.Notice<=.0&&Reading){
        const double L=Width-400.,Top=42.,W=352.;
        const double H=Full?126.:53.;
        const double Position=Fa?L+W-21.:L+21.;
        Quad(L,Top,W,H,A1(Shade,.79));
        Quad(L+(Fa?W-3.:0.),Top,3.,H,Track<0?Fog:Mint);
        // The station clock drives the progress line, including on re-entry.
        auto Progress=Clamp01(TJ::RadioTime(World)/FMath::Max(.001,TJ::RadioDuration(World)));
        if(Track>=0)Quad(L,Top+H-2.,W*Progress,2.,A1(Mint,.83));
        Label(Full?TEXT("dash.name"):FString::Printf(TEXT("dash.t%d"),Track%10),Position,Top+25.,Fa?25.:20.,Full?Mint:Paper,Just,196.);
        Label(TEXT("dial.fm"),Fa?L+22.:L+W-22.,Top+26.,19.,Paper,1.-Just,104.);
        if(Full){
            Label(Track<0?TEXT("dash.off"):FString::Printf(TEXT("dash.t%d"),Track%10),Position,Top+63.,Fa?35.:31.,Paper,Just,W-45.);
            Label(TEXT("dial.keys"),L+W*.5,Top+101.,16.8,Fog,.5,W-48.);
        }
    }
    const double Delta=World.Road.Delta(M.S,World.Road.Crossover(M.S));
    const bool Upcoming=Delta<131.&&Delta>-7.&&Reading&&FMath::Abs(M.Psi)<.7;
    if(Street.Practice!=Cedar::FStreet::EPractice::Off&&Reading){
        const double X=48.,Y=J.Time<8.&&!World.Road.Survey?113.:42.,W=408.;
        const bool Done=Street.Practice==Cedar::FStreet::EPractice::Done;
        const bool Ready=Street.Practice==Cedar::FStreet::EPractice::Ready;
        Quad(X,Y,W,78.,A1(Shade,.88));
        Quad(Fa?X+W-3.:X,Y,3.,78.,Done?Mint:Amber);
        Label(Done?TEXT("dash.facing"):TEXT("dash.practice"),Fa?X+W-22.:X+22.,Y+22.,Fa?23.:18.,Done?Mint:Amber,Just,W-45.);
        Label(Done?TEXT("dash.release"):Ready?TEXT("dash.begin"):TEXT("dash.hold"),Fa?X+W-22.:X+22.,Y+52.,Fa?28.:22.,Paper,Just,W-46.);
    }else if(Upcoming){
        double X=48.,Y=J.Time<8.&&!World.Road.Survey?113.:42.,W=366.;
        const bool Close=Delta<15.;
        Quad(X,Y,W,72.,A1(Shade,.87));
        const double E=Fa?X+W-38.:X+41.;
        const Color K=Close?Amber:Mint;
        Circle(E,Y+31.,12.,K,3.3,-180.,0.,18);
        Line(E+12.,Y+31.,E+12.,Y+52.,K,3.3);
        Line(E-12.,Y+31.,E-12.,Y+44.,K,3.3);
        Line(E-12.,Y+45.,E-19.,Y+37.,K,3.3);
        Line(E-12.,Y+45.,E-5.,Y+37.,K,3.3);
        Label(Close?TEXT("dash.left"):TEXT("dash.turn"),Fa?X+W-78.:X+75.,Y+35.,Fa?30.:24.,Paper,Just,Close?260.:151.);
        if(!Close){
            const double N0=Fa?X+57.:X+W-63.;
            Counter(FString::FromInt(FMath::RoundToInt32(Delta)),N0,Y+34.,32.,K,.5);
            Label(TEXT("text.m"),N0+35.,Y+37.,16.,Paper,.5,25.);
        }
    }else if(Reading&&World.Road.Survey&&FMath::Abs(M.Psi)<.88){
        const auto& R=World.Road;
        const double S=M.S;
        const bool LastStop=S>=R.ParkwayNorth+42.;
        const bool Square=S>=R.ParkwaySouth+42.&&S<R.Vanak+38.;
        const double Next=LastStop?R.Plaza:Square?R.Vanak:S<R.ParkwaySouth+42.?R.ParkwaySouth:R.ParkwayNorth;
        const double Ahead=FMath::Max(.0,Next-S);
        const double Y=42.;
        Quad(48.,Y,366.,Stationary?97.:68.,A1(Shade,.84));
        Label(LastStop?TEXT("dash.tajrish"):Square?TEXT("dash.vanak"):TEXT("dash.parkway"),Fa?393.:68.,Y+30.,Fa?26.:21.,Paper,Just,204.);
        const double N=Fa?109.:335.;
        Counter(FString::FromInt(FMath::RoundToInt32(Ahead)),N,Y+31.,28.,Mint,.5);
        Label(TEXT("text.m"),N+45.,Y+33.,16.,Paper,.5,25.);
        if(Stationary)Label(TEXT("dash.survey"),231.,Y+72.,Fa?22.:17.,Fog,.5,335.);
    }else if(Reading&&J.Time<11.&&M.Trip<70.&&Stationary&&!U.bPad){
        const double Y=J.Time<8.?113.:42.;
        Quad(48.,Y,366.,52.,A1(Shade,.77));
        Label(TEXT("dial.f2"),Fa?370.:87.,Y+26.,23.,Mint,.5);
        Label(TEXT("dash.shortcut"),Fa?329.:122.,Y+26.,Fa?26.:20.,Paper,Just,270.);
    }
    if(Time-Street.RepairAt<2.4){
        Quad(CX-153.,Height-192.,306.,53.,A1(Shade,.88));
        Label(TEXT("dash.fixed"),CX,Height-166.,Fa?30.:24.,Mint,.5,284.);
    }
    const double ImpactAlpha=Ease(1.-(Time-Street.DamageAt)/.42);
    if(ImpactAlpha>.001&&World.Pref.Motion)Mask(TEXT("edge"),0.,0.,Width,Height*.24,A1(Peach,.214*ImpactAlpha));
    if(V.Damage>.012||V.EngineDamage>.01||V.SteeringDamage>.01||V.Panel[0]+V.Panel[1]+V.Panel[2]+V.Panel[3]>.045){
        const double Left=Width-354.,Top=Height-372.,W=306.;
        const bool Show=Time-Street.DamageAt<6.||Stationary;
        auto DamageColor=[&](int32 Panel){
            const auto Amount=V.Panel[Panel];
            return Amount<.025?A1(Paper,.55):Amount<.32?Amber:Peach;
        };
        double X=Width-112.,Y=Height-155.;
        if(Show){
            Quad(Left,Top,W,85.,A1(Shade,.90));
            X=Left+W-41.;Y=Top+42.;
            const auto Key=V.SteeringDamage>.044?TEXT("dash.pull"):V.EngineDamage>.076?TEXT("dash.power"):TEXT("dash.hit");
            Label(Key,Fa?Left+W-91.:Left+22.,Top+24.,Fa?28.:22.,Peach,Just,W-108.);
            Label(TEXT("dial.repair"),Left+31.,Top+59.,20.,Mint,.5);
            Label(TEXT("dash.repair"),Fa?Left+W-91.:Left+57.,Top+59.,Fa?23.:18.,Paper,Just,W-148.);
        }else{X=Width-270.;Y=Height-155.;}
        Quad(X-16.,Y-25.,32.,50.,A1(Shade,.76));
        Quad(X-11.,Y-22.,22.,5.,DamageColor(0));Quad(X+9.,Y-14.,4.,28.,DamageColor(1));
        Quad(X-11.,Y+17.,22.,5.,DamageColor(2));Quad(X-13.,Y-14.,4.,28.,DamageColor(3));
        Quad(X-6.,Y-10.,12.,17.,A1(Fog,.52));
    }
}

