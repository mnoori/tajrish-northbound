#include "Tehran.h"
#include "Transit.h"
#include "HAL/FileManager.h"
using namespace TJ;
void FTehran::Ready(){
    Demo=Option(TEXT("TJDemo="));
    bTesting=!ShotName.IsEmpty();
    bNoHUD=bTesting&&!Flag(TEXT("TJHUD"));
    bAuto=Flag(TEXT("TJAuto"));
    if(Flag(TEXT("TJPhysics")))DriveCheck();
    Player.Motion.Place(Number(TEXT("TJS="),3.),Number(TEXT("TJD="),0.));
    Player.Motion.Vel=Number(TEXT("TJV="),0.);
    Player.Lens=FMath::RoundToInt32(Number(TEXT("TJLens="),0));
    Player.Ride.Assemble(*this,TEXT("Cedar"),false,true);
    Player.Cabin.Assemble(*this);
    Mail.Open(*this);
    StockBook();OpenMarket();
    TrafficInit();
    Populate();MorePeople();
    Shop.Stock(*this);
    Cast.Init(*this);
    Cast.bSeated=Flag(TEXT("TJPassenger"));
    if(auto Line=Option(TEXT("TJLine="));!Line.IsEmpty())Cast.Add(Line,int32(Number(TEXT("TJPerson="),-1.)));
    Boot();
    if(Flag(TEXT("TJWalk")))SwitchMode();
    UpdateRide(.01);
    Viewpoint(.01);
}
void FTehran::Drive(float Dt){
    if(Frame<5||Frame%24==0){
        // Only the local browser launcher sets this process variable. A
        // regular Windows session remains independent of the browser tab.
        static const FString LocalSeat=FPlatformMisc::GetEnvironmentVariable(TEXT("TJ_SECOND_SUN_SESSION"));
        if(!LocalSeat.IsEmpty()&&!IFileManager::Get().FileExists(*LocalSeat)){
            FPlatformMisc::RequestExit(false,TEXT("Left local browser game"));return;
        }
        SetViewBudget();
    }
    if(bTesting&&!Demo.IsEmpty())Dt=float(Number(TEXT("TJDt="),Dt));
    // The face material needs last frame's *final* expression, including any
    // eye direction and attention overrides from the conversation camera.
    if(!bTesting||!Flag(TEXT("NullRHI"))){
        auto Previous=[](UStaticMeshComponent* Body){
            if(!Body||!Body->IsVisible())return;
            const auto& Values=Body->GetCustomPrimitiveData().Data;
            if(Values.Num()<12)return;
            float Last[12];
            FMemory::Memcpy(Last,Values.GetData(),sizeof(Last));
            Body->SetCustomPrimitiveDataFloatArray(24,MakeArrayView(Last));
        };
        Previous(Cast.Passenger);
        for(auto& A:People)if(!A.bHidden&&(A.Role>0||FVector::DistSquared2D(A.P,Eye)<34.*34.))
            Previous(A.Body);
    }
    Menu.Pressed.Reset();Menu.Held.Reset();
    Trial(Dt);
    const bool Waiting=Navigate(Dt);
    if(!bPaused&&!bPhoto){
        Cast.Play(Dt);
        if(!Waiting)Input(Dt);
        else{Player.Input={};Player.Input.Parking=true;}
        Clock+=Dt;
        if(!Market.Busy()&&Market.Swap>=0)Market.Step(*this,Dt);
        Scene(Dt);
        if(bPhoto){Music(Dt);return;}
        Remainder+=Dt;
        constexpr double H=1./120.;
        while(Remainder>=H){
            SimTime+=H;
            TrafficStep(H);
            if(!Player.bOnFoot)Shop.Step(*this,H);
            if(Player.bOnFoot){
                if(Street.Initialized)Street.ContinueTraffic(*this,H);
                if(!Transit||!Transit->Riding())OnFoot(H);
            }
            else RoadStep(H);
            Remainder-=H;
        }
        UpdateRide(Dt);
        TrafficDraw(Dt);
        if(Street.Initialized)Street.Display(*this,Dt);
        Neighbors(Dt);
        Animate(Dt);
        VisitTerrace();Market.Pose(*this);
        Viewpoint(Dt);
        Direction(Dt);
        if(Story.bChoice||Story.bMovie)Player.Input={};
    }
    if(!Views.IsEmpty()&&!bLab)SetInspection();
    Music(Dt);
    if(bTesting&&Flag(TEXT("TJStreetTest")))Street.Trace(*this);
}
void FTehran::Release(){Cast.Reset();}


