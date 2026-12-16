#pragma once
#include "CoreMinimal.h"
#include "Engine/World.h"
#include "Camera/CameraTypes.h"
#include "Components/StaticMeshComponent.h"
#include "GameFramework/PlayerController.h"
#include "TajrishGameMode.h"
#include "Valiasr.h"
#include "Ride.h"
#include "Performance.h"
#include "Case.h"
#include "Graphics.h"
#include "Neighbors.h"
#include "Postage.h"
#include "Shower.h"
#include "StreetDrive.h"
#include "Parkway.h"

class UDirectionalLightComponent;
class UMaterialParameterCollectionInstance;
class USpotLightComponent;
class USkyLightComponent;
class UExponentialHeightFogComponent;
class UMaterialInstanceDynamic;
class UInstancedStaticMeshComponent;
class UCanvas;
class UPointLightComponent;

namespace TJ
{
    inline double Rad(double Deg){return Deg*(UE_DOUBLE_PI/180.);}
    inline double Deg(double Radians){return Radians*(180./UE_DOUBLE_PI);}
    inline double Clamp01(double X){return FMath::Clamp(X,0.,1.);}
    inline double Ease(double X){X=Clamp01(X);return X*X*(3-2*X);}
    inline double Follow(double Speed,double Dt){return 1.-FMath::Exp(-Speed*Dt);}
    inline FVector Forward(double Yaw){return FVector(FMath::Cos(Rad(Yaw)),FMath::Sin(Rad(Yaw)),0.);}
    inline FVector Right(double Yaw){return Forward(Yaw+90.);}
    inline FLinearColor Hex(const TCHAR* Color){return FLinearColor::FromSRGBColor(FColor::FromHex(Color));}
    inline FString Option(const TCHAR* Key,FString Default=TEXT("")){FString S;if(FParse::Value(FCommandLine::Get(),Key,S))return S;return Default;}
    inline double Number(const TCHAR* Key,double Default){double Value=Default;FParse::Value(FCommandLine::Get(),Key,Value);return Value;}
    inline bool Flag(const TCHAR* Key){return FParse::Param(FCommandLine::Get(),Key);}
}
struct FFootprint
{
    FVector2D Center,Extent,Axis;
};
struct FBulb
{
    FVector P;
    FLinearColor Color;
    float Power,Radius;
};
struct FTehran
{
    ATajrishDirector* D;
    APlayerController* PC;
    UWorld* World;
    FValiasr Road;
    FTraveler Player;
    Cedar::FStreet Street;
    FPerformance Cast;
    TJ::FJourney Story;
    TJ::FPreferences Pref;
    TJ::FTypeset Type;
    TJ::FControl Menu;
    TJ::FCameraWalk Photo;
    TJ::FPostage Mail;
    TJ::FPassingRain Rain;
    struct FPlace {
        int32 Sheet;
        FVector Location;
        double Heading,Pitch,Parking;
        bool Drive;
        UTexture2D* Print=nullptr;
    };
    struct FChart {
        FVector2D Origin;
        double Zoom;
        UTexture2D* Plate;
        FVector2D Project(FVector V)const{return FVector2D(V.Y-Origin.Y,Origin.X-V.X)*Zoom;}
    };
    TArray<FPlace> Places;
    TArray<FChart> Charts;
    int32 Region=0;
    void ReadCharts();
    void TurnPage(int32 Sheet);
    void Travel(int32 Index);
    void TestChart();
    int32 NearestPlace()const;
    FString ProfileName;
    void Boot();
    void Begin(TJ::ERun Mode,int Chapter=0);
    void Jump(TJ::EBeat Beat);
    void Scene(double Dt);
    void StoryStep(double H);
    void Script(double Dt);
    void Clues(double Dt);
    void Direction(double Dt);
    void Hero(int32 Index,FVector Where,double Heading,bool Visible=true);
    void Mark(FVector P,const TCHAR* Hint,int Style=1);
    void Save(int32 Chapter=-1);
    void Load();
    FIntPoint LastView=FIntPoint::ZeroValue;
    void SetViewBudget(bool Force=false);
    void Sync();
    void Open(TJ::EPage Page);
    bool Navigate(double Dt);
    void Submit(int32 Row,int Adjust=0);
    void UpdateMenu();
    void SetMouse(bool Mouse);
    void Quit();
    bool Focus(const FVector& P,double Degrees) const;
    bool Interact()const;
    bool Select()const;
    void Conversation();
    void Tune(bool Good);
    void SetShot(double Dt);
    void Picture();
    void InitArt();
    void Animate(double Dt);
    void Atlas();
    void InitAudio();
    void Music(double Dt);
    void Sound(const TCHAR* Name,double Level=1.,double Speed=1.);
    void Guide(double H,double Station);
    TArray<FTrafficAgent> Traffic;
    FParkwaySignals Parkway;
    // Coordinates in metres from the centre of Nastaran's threshold.
    struct FPastryShop {
        FVector Origin=FVector::ZeroVector;
        FVector X=FVector::ForwardVector,Y=FVector::RightVector;
        FVector Counter=FVector::ZeroVector;
        double Yaw=0.,Pivot=0.,Travel=0.,Wait=0.,Previous=-1.,Ring=0.;
        int32 Baker=-1,Treat=2;
        UStaticMeshComponent* Leaf[2]={};
        UStaticMeshComponent* Tray=nullptr;
        bool IsHere()const{return Pivot>.5;}
        FVector Local(FVector P)const;
        FVector Spot(double A,double B,double H=0.)const;
        double Inside(FVector P)const;
        double OpenAngle()const;
        void Stock(FTehran& City);
        void Step(FTehran& City,double Dt);
        void Render();
        void Serve(FTehran& City,int32 Index);
        bool Blocks(FVector P)const;
    } Shop;
    struct FFolio {
        FVector Table=FVector::ZeroVector;
        double Heading=0.,Yaw=0.,Pitch=0.,Lean=0.,Elapsed=0.,Phase=0.,Orbit=0.;
        int32 Spread=0,To=0;
        bool Reading=false,Ready=false,Load=false;
        struct FTableKey {
            float Face[12]={};
            FVector Pos=FVector::ZeroVector;
            FQuat Q=FQuat::Identity;
            float Slope=0.f,Height=0.f;
        };
        struct FReader {
            UStaticMeshComponent* Body=nullptr;
            UStaticMeshComponent* Cup=nullptr;
            UStaticMeshComponent* Mist=nullptr;
            TArray<FTableKey> Clip;
            FVector Hip=FVector::ZeroVector;
            double Gain=1.,Side=0.;
        };
        TArray<FReader> Visitors;
        UStaticMeshComponent* Sheet=nullptr;
        UStaticMeshComponent* Scene[4][4]={};
        bool Busy()const{return Reading||Lean>.0;}
    } Book;
    struct FMarket {
        struct FProduce {
            FVector Home=FVector::ZeroVector,Pan=FVector::ZeroVector;
            int32 Grams=0,Kind=0;
            double Radius=0.;
            UStaticMeshComponent* Mesh=nullptr;
        } Goods[8];
        struct FKeyframe {
            FVector Pos=FVector::ZeroVector;
            FQuat Rot=FQuat::Identity;
            double Reach=0.;
        };
        TArray<FKeyframe> Keys;
        UStaticMeshComponent* Keeper=nullptr;
        UStaticMeshComponent* LED[4][10]={};
        int32 Lit[4]={-1,-1,-1,-1};
        FVector Stall=FVector::ZeroVector;
        FQuat Basis=FQuat::Identity;
        FVector2D Pointer=FVector2D(0,0);
        FVector2D Panel=FVector2D(1920,1080);
        double Yaw=0.,Pitch=0.,Time=0.,Lean=0.,Phase=0.,Glide=0.,Praise=0.,Travel=0.;
        double Reading=0.,Velocity=0.,Focus=0.;
        int32 Choice=0,Swap=-1,Queued=-1,Bits=0,Load=0,Round=0,Count=0,Orders=0,Hover=-1;
        bool Ready=false,Trading=false,Pull=false,Latched=false,Won=false,Aiming=false,Stick=false;
        bool Busy()const{return Trading||Lean>0.;}
        bool At(int32 I)const{return (Bits & (1<<I))!=0;}
        int32 Goal()const{return Round==0?1000:(Round==1?500:750);}
        int32 Grams(int32 Mask)const;
        FVector Here(FVector Local)const{return Stall+Basis.RotateVector(Local);}
        FVector Local(FVector Point)const{return Basis.UnrotateVector(Point-Stall);}
        FVector Place(int32 I)const{return At(I)?Goods[I].Pan:Goods[I].Home;}
        FVector2D Spot(const FTehran& City,int32 I)const;
        void Pose(FTehran& City);
        void Start(int32 I);
        void Step(FTehran& City,double Dt);
        void Close(bool Reset);
    } Market;
    void OpenMarket();
    void MarketView();
    bool Weigh(double Dt);
    void TestMarket();
    void StockBook();
    void CloseBook();
    void FoldPaper();
    bool ReadBook(double Dt);
    void ReadingView();
    void ReadTerrace();
    void VisitTerrace();
    void CheckBook();
    struct FTea {
        bool Sitting=false;
        double Depth=0.,Time=0.,Yaw=0.,Pitch=0.,StandYaw=0.,StandPitch=0.;
        bool Busy()const{return Sitting||Depth>.0;}
    } Tea;
    void HaveTea(double Dt);
    void TeaView();
    TSharedPtr<struct FTransit> Transit;
    TArray<FNeighbor> People;
    TArray<FVector> MarketRoute;
    double Pedestrian(int32 Index,double Dt,const FVector& Visitor,bool Attending);
    FNeighbor& Person(FString ModelName,double S,double Lane,double Yaw,int32 Role=0,double Size=1.);
    void Populate();
    void Neighbors(double Dt);
    double Remainder=0,SimTime=0;
    bool bTesting=false,bPhoto=false,bPaused=false,bAuto=false,bNoHUD=false;
    FString Demo;
    int32 LastTrial=0;
    bool bChase=true,bTaxiPark=false;
    double ChaseTarget=19.,TaxiClock=0.,TrafficPause=0.,EntryLock=0.;
    bool Hit(FKey Key) const{return Menu.Pressed.Contains(Key)||(!bTesting&&PC->WasInputKeyJustPressed(Key));}
    bool Down(FKey Key) const{return Menu.Pressed.Contains(Key)||Menu.Held.Contains(Key)||(!bTesting&&PC->IsInputKeyDown(Key));}
    void Input(double Dt);
    void RoadStep(double Dt);
    void OnFoot(double Dt);
    void SwitchMode();
    void ReturnToCar();
    void UpdateRide(double Dt);
    void Viewpoint(double Dt);
    void TrafficInit();
    void TrafficStep(double Dt);
    double CheckTraffic(double Dt);
    void TrafficDraw(double Dt);
    void ClearTraffic();
    void ResetTaxi();
    void SeparateCars(double Dt);
    FVector2D GroundNear(FVector Point,double S) const;
    bool Walkable(FVector Point,double S,const FNeighbor* Ignore=nullptr) const;
    double Ground(double S,double D) const;
    void Trial(float Dt);
    void Sweep();
    TSharedPtr<struct FFieldTest> FieldTest;
    void Watch();
    void Measure();
    void Report();
    void Bazaar();
    TJ::FCinema Garden;
    void LoadCinema();
    void WalkFerdows();
    void FramePrint(int Index);
    int32 InView(bool Close)const;
    double ScreenRatio()const;
    void Expose();
    void PhotoWalk(double Dt);
    void SeventhFrame();
    void SixTest();
    void CheckAisles();
    TArray<FVector> ReadWalk(const FString& Name) const;
    void DriveCheck();
    void TestSet();
    TMap<FString,UStaticMesh*> Library;
    TMap<FString,USceneComponent*> LocalHair;
    TSharedPtr<struct FCityFestival> Festival;
    TSharedPtr<struct FStreetAmbience> Ambience;
    TSharedPtr<struct FMotorCourt> SideTraffic;
    TSharedPtr<struct FStreetTalk> StreetTalk;
    TArray<FFootprint> Obstacles;
    TArray<FBulb> Lamps;
    TArray<UPointLightComponent*> Luminaries;
    TArray<int32> InUse;
    UPointLightComponent *KeyLight=nullptr,*HairLight=nullptr;
    double ContactFill=1.;
    struct FHour {
        double Blue=0.,Dawn=0.,Stamp=-1.,Notice=0.,EV=0.,Signal=0.,FromBlue=0.,FromDawn=0.;
        double SunStrength=7.32,Ambient=7.44,Bearing=-76.5,Altitude=17.8,Haze=.0071;
        int32 Override=-1,Index=0,Camera=-1;
        UMaterialParameterCollectionInstance* Airlight=nullptr;
        USpotLightComponent* Lights[2]={};
    } Hour;
    void StartSky();
    void Daylight();
    void ChangeLight(bool PhotoMode);
    void TestHour();
    void StreetBeat(double Dt);
    bool StreetChoice();
    void TalkTest();
    void ResetDialogue();
    void TraceDirection();
    void BeginDirection(int32 Id);
    int32 Compass=-1;
    struct FWalkSign {FVector P;int32 Type;};
    TArray<FWalkSign> Trail;
    FVector NextTurn=FVector::ZeroVector;
    double Remaining=0.;
    FString NextName;
    void Lights();
    void Lighting();
    UDirectionalLightComponent* Sun=nullptr;
    USkyLightComponent* Skylight=nullptr;
    UExponentialHeightFogComponent* Air=nullptr;
    UMaterialInstanceDynamic* SkyMaterial=nullptr;
    UStaticMeshComponent* Firmament=nullptr;
    FMinimalViewInfo View;
    FVector Eye=FVector(-7,0,1.6);
    FRotator Aim=FRotator(0.,0.,0.);
    float Fov=78;
    double Clock=0,Age=0,Wonder=0.;
    int32 Frame=0;
    bool bLab=false,bBare=false;
    FString ShotName,ShotPath;
    TArray<FString> Views;
    int32 ViewIdx=0;
    void SetInspection();
    int32 ShotAt=0,PendingAt=-1;
    double WallStart=0.;
    FTehran(ATajrishDirector* Actor):D(Actor),PC(Actor->GetWorld()->GetFirstPlayerController()),World(Actor->GetWorld()){}
    void Create();
    void Step(float Dt);
    void Paint(ATajrishHUD* Hud,UCanvas* Canvas);
    void Atmosphere();
    void UpdateSky();
    void UpdateView();
    UStaticMesh* Model(const FString& Name);
    UStaticMeshComponent* Object(const FString& Name,FVector P=FVector::ZeroVector,FRotator R=FRotator::ZeroRotator,FVector S=FVector::OneVector,bool Shadow=true,USceneComponent* Parent=nullptr);
    template<class T> T* Part(USceneComponent* Parent=nullptr){
        auto* Item=NewObject<T>(D);
        Item->SetMobility(EComponentMobility::Movable);
        Item->SetupAttachment(Parent?Parent:D->GetRootComponent());
        D->AddInstanceComponent(Item);
        return Item;
    }
    USceneComponent* Pivot(USceneComponent* Under=nullptr);
    void ReadCity();
    // Surveyed side streets use one gridded height field shared by every game mode.
    struct FFootGrid{
        TArray<int16> Height;
        int32 X=0,Y=0,Rate=0,Cols=0,Rows=0;
        void Load(const TCHAR* Source=TEXT("Drive/pavement.bin"));
        bool Query(FVector2D XY,double& Z) const;
    } FootGrid,Orchard;
    bool Sidewalk(FVector2D Point,double& Z)const{
        return FootGrid.Query(Point,Z)||(Road.Long()&&Orchard.Query(Point,Z));
    }
    struct FVariants{
        USceneComponent* Set=nullptr;
        TArray<FFootprint> Blocks;
        TArray<FBulb> Bulbs;
    } LocalSet,ExtendedSet;
    FValiasr OtherRoad;
    TArray<FVector> OrchardWalk;
    int32 ExtraFirst=-1,ExtraLast=-1,BaseBlockCount=0,BaseLightCount=0;
    void SelectRoad(bool Extended);
    void MorePeople();
    void CheckBoulevard();
    // This surface can overlap the pavement. A player's incoming height selects the deck or street.
    struct FBridge {
        enum class EFloor{Outside,Blocked,Deck};
        FVector Center=FVector::ZeroVector;
        FVector2D T=FVector2D::ZeroVector;
        double HalfSpan=0.,HalfStair=0.,HalfDeck=0.,Landing=0.,Flight=0.,Rise=0.,Start=0.,Base=0.;
        void Load(const TArray<FVector>& Survey);
        EFloor Project(FVector Point,double& Surface)const;
    } Bridge;
    TArray<FString> Rows(const FString& Name) const;
    void LoadSet(const FString& Name,TMap<FString,UInstancedStaticMeshComponent*>& Kits,USceneComponent* Under=nullptr);
    void Ready();
    void Drive(float Dt);
    void Release();
};
