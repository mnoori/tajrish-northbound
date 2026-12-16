#include "Tehran.h"
#include "Transit.h"
#include "Chenar.h"
#include "HAL/PlatformTime.h"
#include "Components/AudioComponent.h"
#include "Sound/SoundWave.h"
#include "Sound/SoundAttenuation.h"

using namespace TJ;
using B=EBeat;
namespace {
constexpr const TCHAR* ChenarTitles[]={
    TEXT("Chenar"),TEXT("Shomal"),TEXT("Neon Taxi"),TEXT("Aab o Aayeneh"),TEXT("Peyk"),
    TEXT("Blue Hour"),TEXT("Gilas"),TEXT("Valiasr"),TEXT("Haft"),TEXT("Last Light")
};
constexpr int32 ChenarCount=UE_ARRAY_COUNT(ChenarTitles);
// Seconds from the end of each master to the next downbeat. Preserve the
// final note while using the quiet reverb tail to bring in the next record.
constexpr double ChenarSegue[]={1.52,1.68,1.56,1.49,2.28,2.38,1.54,1.84,1.92,2.82};
static_assert(UE_ARRAY_COUNT(ChenarSegue)==ChenarCount);
// Positions in this file follow the road's metres. Unreal attenuates in cm.
void PositionAudio(UAudioComponent* Source,float Inner,float Range,float Spread,float Centre=0.f){
    Source->bAllowSpatialization=true;
    FSoundAttenuationSettings Shape;
    Shape.bSpatialize=true;
    Shape.bAttenuate=Range>0.f;
    Shape.AttenuationShapeExtents=FVector(100.f*Inner,0.,0.);
    Shape.FalloffDistance=100.f*Range;
    Shape.NonSpatializedRadiusStart=100.f*Spread;
    Shape.NonSpatializedRadiusEnd=100.f*Centre;
    Shape.NonSpatializedRadiusMode=ENonSpatializedRadiusSpeakerMapMode::Direct2D;
    Shape.StereoSpread=57.f;
    Source->SetAttenuationOverrides(Shape);
    Source->bOverrideAttenuation=true;
}
// Two decks allow a short crossfade without ever pitching music with vehicle speed.
// Live audio follows wall time. Offline capture advances the mixer one simulation
// step per frame, independently of how long the renderer spent on that frame.
struct FChenarReceiver {
    USoundWave* Shows[ChenarCount]={};
    USoundWave* Tags[ChenarCount]={};
    UAudioComponent* Decks[2]={};
    UAudioComponent* Presenter=nullptr;
    int32 Track=0,Deck=0;
    double At=0.,Last=0.,Gain=0.,OldGain=0.,Overlap=0.,Fade=.24;
    double TagEnd=0.,BedLevel=1.;
    bool Air=false,Held=false,Tuning=true,Outside=false,OfflineClock=false;
    void Init(FTehran& City){
        OfflineClock=City.bTesting&&Flag(TEXT("TJMix"));
        Presenter=City.Cast.Audio(true);
        PositionAudio(Presenter,16.f,4.f,3.6f,1.1f);
        for(auto& C:Decks){
            C=City.Cast.Audio(true);
            PositionAudio(C,16.f,4.f,3.6f,1.1f);
        }
        for(int32 I=0;I<ChenarCount;++I){
            const auto Key=FString::Printf(TEXT("FM%02d"),I+1);
            Shows[I]=City.Cast.Wave(Key,false);
            Tags[I]=City.Cast.Wave(FString::Printf(TEXT("DJ%02d"),I+1),false);
        }
        if(City.bTesting)Track=FMath::Clamp(int32(Number(TEXT("TJRadio="),1.))-1,0,ChenarCount-1);
        if(!Shows[Track])Select(1);
        if(City.bTesting&&Length()>1.)At=FMath::Clamp(Number(TEXT("TJRadioAt="),.0),.0,Length()-.5);
        Last=FPlatformTime::Seconds();
    }
    double Length()const{return Shows[Track]?Shows[Track]->Duration:0.;}
    void Select(int32 Step){
        for(int32 I=0;I<ChenarCount;++I){
            Track=(Track+(Step<0?-1:1)+ChenarCount)%ChenarCount;
            if(Length()>1.)break;
        }
        Tuning=true;At=0.;
    }
    void Start(FTehran& City,bool Auto,bool Talk){
        const int32 Next=1-Deck;
        Decks[Next]->Stop();
        Fade=Auto?.575:.19;
        OldGain=Gain;
        Overlap=Air?Fade:0.;
        Deck=Next;
        auto* D=Decks[Deck];
        D->SetSound(Shows[Track]);
        D->SetLowPassFilterEnabled(Outside);
        if(Outside)D->SetLowPassFilterFrequency(1780.f);
        D->SetVolumeMultiplier(.0002f);
        D->SetPaused(false);
        D->Play(float(At));
        Presenter->Stop();TagEnd=0.;
        if(Talk&&Tags[Track]&&At<.12&&!Flag(TEXT("TJNoHost"))){
            TagEnd=Tags[Track]->Duration;
            Presenter->SetSound(Tags[Track]);
            Presenter->SetLowPassFilterEnabled(Outside);
            if(Outside)Presenter->SetLowPassFilterFrequency(1780.f);
            Presenter->SetVolumeMultiplier(.0002f);
            Presenter->SetPaused(false);
            Presenter->Play();
        }
        Air=true;Tuning=false;Gain=0.;
        if(City.bTesting)UE_LOG(LogTemp,Display,TEXT("TJ :: Chenar FM%02d %s at %.3f / %.3f"),Track+1,ChenarTitles[Track],At,Length());
    }
    void Tick(FTehran& City,double Dt,double Goal,bool Pause,bool Foot,bool InProgram,bool Quiet){
        const double Now=FPlatformTime::Seconds();
        const double Elapsed=FMath::Max(0.,OfflineClock?Dt:Now-Last);
        Last=Now;
        if(!Shows[Track])return;
        if(Held!=Pause){
            Held=Pause;
            if(Air)for(auto* D:Decks)D->SetPaused(Pause);
            if(TagEnd>0.)Presenter->SetPaused(Pause);
        }
        if(Pause)return;
        const bool Enabled=City.Pref.Radio&&InProgram;
        if(!Enabled)Goal=0.;
        // The broadcast continues across a walk. Free a voice outside earshot.
        if(Enabled&&!Tuning)At+=Elapsed;
        const bool Auto=At>=Length()-FMath::Min(ChenarSegue[Track],Length()*.25);
        if(Auto)Select(1);
        if(Foot!=Outside){
            Outside=Foot;
            Presenter->SetLowPassFilterEnabled(Outside);
            if(Outside)Presenter->SetLowPassFilterFrequency(1780.f);
            for(auto* D:Decks){
                D->SetLowPassFilterEnabled(Outside);
                if(Outside)D->SetLowPassFilterFrequency(1780.f);
            }
        }
        // Preserve the stereo image in the car and leave the sound at the
        // dashboard when the player walks away. Never restart the song here.
        if(Air||Goal>.00035){
            const auto& Vehicle=City.Player.Motion;
            const FVector Place=Foot?Vehicle.Center(City.Road)+FVector(0.,0.,1.04):City.Eye;
            for(auto* D:Decks)D->SetWorldLocation(Place*100.);
            Presenter->SetWorldLocation(Place*100.);
        }
        const bool Talk=Enabled&&!Quiet&&!City.Cast.Talking()&&City.Cast.VoiceLevel>.001&&Goal>.00035;
        if(Goal>.00035&&(!Air||Tuning))Start(City,Auto,Talk);
        if(!Air){if(Enabled&&Tuning)Tuning=false;return;}
        Gain=FMath::Lerp(Gain,Goal,Follow(Goal<Gain?25.:10.,Dt));
        double In=1.;
        if(Overlap>0.){
            Overlap=FMath::Max(0.,Overlap-Dt);
            const double T=Overlap/Fade;
            In=FMath::Cos(T*UE_DOUBLE_HALF_PI);
            auto* Tail=Decks[1-Deck];
            Tail->SetVolumeMultiplier(float(FMath::Min(OldGain,Goal)*FMath::Sin(T*UE_DOUBLE_HALF_PI)));
            if(Overlap==0.)Tail->Stop();
        }
        if(TagEnd>0.){
            if(!Talk||Tuning||At>=TagEnd){Presenter->Stop();TagEnd=0.;}
            else Presenter->SetVolumeMultiplier(float(Gain*City.Cast.VoiceLevel*(Track==9?1.167:1.52)));
        }
        BedLevel=FMath::Lerp(BedLevel,TagEnd>0.?.78:1.,Follow(TagEnd>0.?19.:6.4,Dt));
        Decks[Deck]->SetVolumeMultiplier(float(Gain*In*BedLevel));
        if((Goal<.00035&&Gain<.0005)||(!Enabled&&Gain<.001)){
            for(auto* D:Decks)D->Stop();
            Air=false;Gain=Overlap=0.;
        }
    }
};
struct FBed {
    UAudioComponent* Source=nullptr;
    USoundWave* Clip=nullptr;
    double Gain=0.,Pitch=1.;
    bool Playing=false,Hold=false,Inside=false;
    void Setup(FPerformance& Studio,const TCHAR* Key,bool Loop=true,const TCHAR* Fallback=nullptr){
        Source=Studio.Audio();
        Clip=Studio.Wave(Key,Loop);
        if(!Clip&&Fallback)Clip=Studio.Wave(Fallback,Loop);
        Source->SetSound(Clip);
    }
    void Mix(double Dt,double Target,double PitchGoal=1.,bool Pause=false,bool Cabin=false,double Track=6.){
        if(!Source||!Clip)return;
        if(Hold!=Pause){Hold=Pause;if(Playing)Source->SetPaused(Pause);}
        if(Pause)return;
        if(Cabin!=Inside){
            Inside=Cabin;
            Source->SetLowPassFilterEnabled(Cabin);
            if(Cabin)Source->SetLowPassFilterFrequency(2480.f);
        }
        Gain=FMath::Lerp(Gain,Target,Follow(Track,Dt));
        Pitch=Playing?FMath::Lerp(Pitch,PitchGoal,Follow(17.2,Dt)):PitchGoal;
        if(Gain<.0007&&Target<.0004){
            if(Playing){Source->Stop();Playing=false;}
            Gain=0.;return;
        }
        Source->SetPitchMultiplier(float(FMath::Clamp(Pitch,.44,1.78)));
        Source->SetVolumeMultiplier(float(Gain));
        if(!Playing){Source->Play();Playing=true;}
    }
};
struct FVehicleMix {
    FBed Idle,Urban,Pull,Top,Intake,Wear,Tread,Wet,Skid,Wind,Scrape;
    UAudioComponent* Contacts[4]={};
    USoundWave* Damage[6]={};
    FVector Edge=FVector::ZeroVector;
    double LastHit=-10.,LastForce=0.,LastSlide=-10.,Tangential=0.,Chirp=-10.,Throttle=0.;
    int32 Channel=0;
    bool Held=false;
    void Init(FTehran& City){
        auto& Cast=City.Cast;
        // Pitch changes only with the crank speed. The four normalized layers
        // overlap around the geometric means of their recording speeds.
        Idle.Setup(Cast,TEXT("CamIdle"),true,TEXT("Low"));
        Urban.Setup(Cast,TEXT("CamUrban"),true,TEXT("Rev"));
        Pull.Setup(Cast,TEXT("CamPull"),true,TEXT("Pull"));
        Top.Setup(Cast,TEXT("CamTop"),true,TEXT("Pull"));
        Intake.Setup(Cast,TEXT("CamOpen"));Wear.Setup(Cast,TEXT("CamWear"));
        Tread.Setup(Cast,TEXT("Tires"));Wind.Setup(Cast,TEXT("Wind"));
        Skid.Setup(Cast,TEXT("TyreDry"),true,TEXT("Friction"));
        Wet.Setup(Cast,TEXT("TyreWet"));Scrape.Setup(Cast,TEXT("Scrub"));
        for(auto* Bed:{&Idle,&Urban,&Pull,&Top,&Intake,&Wear,&Tread,&Skid}){
            PositionAudio(Bed->Source,15.f,5.f,4.9f,1.83f);
        }
        PositionAudio(Scrape.Source,8.f,19.f,1.62f,.48f);
        for(auto& Hit:Contacts){
            Hit=Cast.Audio();
            PositionAudio(Hit,8.f,19.f,1.24f,.24f);
        }
        int32 I=0;
        for(auto* Name:{TEXT("BodyTap0"),TEXT("BodyTap1"),TEXT("BodyHit0"),TEXT("BodyHit1"),
                        TEXT("BodyCrush0"),TEXT("BodyCrush1")})Damage[I++]=Cast.Wave(Name);
        Cast.Wave(TEXT("TyreLash"));
    }
    void Reset(){
        LastHit=LastSlide=Chirp=-10.;
        LastForce=Tangential=Throttle=0.;
        for(auto* Sound:Contacts)Sound->Stop();
    }
    void Strike(FTehran& City,FVector Place,double Speed,double Slide){
        const double Now=City.SimTime;
        if(City.bPaused||City.bPhoto||City.Cast.FXLevel<=.0001)return;
        if(Slide>1.84){
            Edge=Place;
            LastSlide=Now;
            Tangential=Slide;
        }
        // A grazing impact can report repeated impulses over several physics
        // ticks. Keep one body sound, but allow an immediate harder collision.
        if(Speed<.29||(Now-LastHit<.237&&Now>=LastHit&&Speed<LastForce*1.64))return;
        LastHit=Now;LastForce=Speed;
        const int32 Grade=Speed<1.93?0:Speed<6.28?1:2;
        auto* Clip=Damage[Grade*2+(Channel&1)];
        if(!Clip)Clip=City.Cast.Wave(TEXT("Bump"));
        if(!Clip)return;
        auto* Sound=Contacts[Channel];
        Channel=(Channel+1)%4;
        const bool Inside=!City.Player.bOnFoot&&City.Player.Lens==0;
        const double Amp=(.202+.797*FMath::Sqrt(Clamp01(Speed/6.75)))*(City.Cast.Talking()?.67:1.);
        Sound->Stop();
        Sound->SetSound(Clip);
        Sound->SetWorldLocation(Place*100.);
        Sound->SetPitchMultiplier(float(1.081-.118*Clamp01(Speed/10.)+.029*FMath::Sin(Now*41.9)));
        Sound->SetLowPassFilterEnabled(Inside);
        if(Inside)Sound->SetLowPassFilterFrequency(3870.f);
        Sound->SetVolumeMultiplier(float(Amp*City.Cast.FXLevel));
        Sound->Play();
        if(City.bTesting)UE_LOG(LogTemp,Display,TEXT("TJ :: contact audio grade %d dv %.3f slide %.3f"),Grade,Speed,Slide);
    }
    void Mix(FTehran& City,double Dt,double Level,bool Pause,bool Cabin,bool Electric){
        const auto& Driver=City.Player;
        const auto& M=Driver.Motion;
        const auto& Dynamics=City.Street.Drive.State;
        const bool Physics=M.WorldPose&&!Electric&&City.Street.Initialized;
        if(Pause!=Held){
            Held=Pause;
            for(auto* Sound:Contacts)Sound->SetPaused(Pause);
        }
        const double Now=City.SimTime;
        const double Speed=FMath::Abs(M.Vel);
        const double RoadWater=Clamp01(City.Rain.Intensity);
        const double Gas=Clamp01(Driver.Input.Gas+.024*M.Accel);
        if(!Pause)Throttle=FMath::Lerp(Throttle,Driver.bOnFoot?0.:Gas,Follow(Gas>Throttle?12.7:6.2,Dt));
        const double RPM=FMath::Clamp(Driver.bOnFoot?825.:M.RPM,730.,6700.);
        const double A=Ease((RPM-1010.)/493.);
        const double B2=Ease((RPM-1830.)/901.);
        const double C=Ease((RPM-3310.)/1360.);
        const double Volume=Electric?0.:Level*(Driver.bOnFoot?.63:1.)*(.131+.211*Throttle+.12*Ease((RPM-811.)/3610.));
        const auto Centre=M.Center(City.Road);
        const auto Bonnet=Centre+M.Attitude(City.Road).Vector()*1.13+FVector(0.,0.,.648);
        if(Level>.0002||Idle.Playing||Pull.Playing){
            for(auto* Bed:{&Idle,&Urban,&Pull,&Top,&Intake,&Wear})Bed->Source->SetWorldLocation(Bonnet*100.);
            Tread.Source->SetWorldLocation(Centre*100.);
            Skid.Source->SetWorldLocation(Centre*100.);
        }
        Idle.Mix(Dt,Volume*FMath::Sqrt(1.-A),RPM/900.,Pause,Cabin,15.7);
        Urban.Mix(Dt,Volume*FMath::Sqrt(A*(1.-B2)),RPM/1680.,Pause,Cabin,15.7);
        Pull.Mix(Dt,Volume*FMath::Sqrt(B2*(1.-C)),RPM/3120.,Pause,Cabin,15.7);
        Top.Mix(Dt,Volume*FMath::Sqrt(C),RPM/5160.,Pause,Cabin,15.7);
        Intake.Mix(Dt,Volume*.36*Throttle*Ease((RPM-1440.)/1490.),RPM/3120.,Pause,Cabin,18.);
        const double Rough=Physics?Ease((Dynamics.EngineDamage-.054)/.61):0.;
        Wear.Mix(Dt,Volume*Rough*.546,.599+RPM/4720.,Pause,Cabin,7.);
        const double Roll=Driver.bOnFoot?0.:Level*FMath::Sqrt(Clamp01(Speed/26.));
        Tread.Mix(Dt,Roll*(.319-.076*RoadWater),.713+.022*Speed,Pause,Cabin);
        Wet.Mix(Dt,Roll*(.389*RoadWater),.796+.013*Speed,Pause,Cabin);
        Wind.Mix(Dt,Driver.bOnFoot?0.:Level*(Electric?.607:.348)*Ease(Speed/(Electric?19.4:24.3)),.71+.018*Speed,Pause,Cabin);
        // Cedar estimates per-patch power loss. It captures side slip as well
        // as a locked rear wheel, wheelspin, and modulation by ABS or traction.
        double Slip=Ease((FMath::Abs(M.Lat)-4.41)/4.43)+.32*Ease((Driver.Input.Brake-.79)*5.);
        double Patch=0.;
        if(Physics){
            Slip=Dynamics.Skid;
            for(int32 I=0;I<4;++I){
                if(Dynamics.Load[I]<220.)continue;
                const double Lost=FMath::Abs(Dynamics.WheelOmega[I]*Cedar::Radius-M.Vel);
                Patch=FMath::Max(Patch,Lost+FMath::Abs(Dynamics.SlipAngle[I])*Speed);
            }
            Slip=FMath::Max(Slip,.811*Ease((Patch-1.18)/8.74));
        }
        if(Driver.Input.Parking)Slip=FMath::Max(Slip,Ease(Speed/7.42));
        Slip=Driver.bOnFoot?0.:Ease((Slip-.069)/.878)*Ease((Speed+.27*Patch-1.13)/3.87);
        const double Squeal=Level*Slip*(.623-.313*RoadWater);
        const double Tone=.966+.146*Ease(Speed/21.)-.184*Slip+.009*FMath::Sin(M.WheelDistance*1.23);
        if(!Pause&&Slip>.49&&Skid.Gain<Squeal*.61&&Now-Chirp>1.07){
            City.Sound(TEXT("TyreLash"),.573*Slip*(1.-RoadWater*.64),Tone+.092);
            Chirp=Now;
        }
        Skid.Mix(Dt,Squeal,Tone,Pause,Cabin,Slip>.23?22.7:9.3);
        if(Now-LastSlide<.20)Scrape.Source->SetWorldLocation(Edge*100.);
        const double Rasp=Now-LastSlide<.19&&Now>=LastSlide?Ease((Tangential-1.71)/7.86):0.;
        Scrape.Mix(Dt,Level*.477*Rasp,.741+.027*FMath::Min(Tangential,23.),Pause,Cabin,Rasp>0.?22.:8.6);
    }
};
struct FPassing {
    UAudioComponent* Track=nullptr;
    UAudioComponent* Horn=nullptr;
    double Where=0.,InLane=0.,Rate=0.,Seconds=0.;
    void Init(FTehran& City){
        Track=City.Cast.Audio();
        Horn=City.Cast.Audio();
        PositionAudio(Track,3.4f,22.5f,1.93f,.42f);
        PositionAudio(Horn,4.6f,30.7f,1.42f,.34f);
    }
    void Place(const FTehran& City){
        const auto Point=City.Road.P(Where,InLane,.684)*100.;
        Track->SetWorldLocation(Point);
        Horn->SetWorldLocation(Point);
    }
    void Move(const FTehran& City,double Dt){
        if(Seconds<=0.)return;
        Seconds-=Dt;
        Where+=Rate*Dt;
        Place(City);
    }
};
}
struct FStreetAmbience {
    double LastDriverHorn=-1.;
    int32 DriverHorns=0;
    FChenarReceiver Radio;
    FVehicleMix VehicleAudio;
    FBed Title,Drive,Trial,Finale;
    FBed Avenue,Leaves,Water,Souk,Showers,Tapping;
    FBed Rotor,Inverter,Carriage;
    UAudioComponent* Announcer=nullptr;
    UAudioComponent* ServiceCues[3]={};
    bool Raised[3]={};
    double VoiceHold=0.,RideAge=-1.;
    int32 PrevStop=-2;
    bool Said=false,DoorClosed=false;
    TArray<UAudioComponent*> Events;
    int32 Index=0,NextCar=0;
    FPassing Cars[3];
    double Duck=1.,Meter=0.,Impact=0.,Timer=0.,Honk=4.,Fanfare=-1.,Wing=0.,Crossing=0.;
    bool Foot=false,InFlight=false,Stopped=false;
    int32 Gear=1,Stride=0,Turn=0,LastCar=-1;
    ERun Was=ERun::Inspect;
    FVector Prev=FVector::ZeroVector;
    FRandomStream Rng=FRandomStream(20171405);
    void Prepare(FTehran& City){
        auto& Cast=City.Cast;
        Radio.Init(City);
        VehicleAudio.Init(City);
        Title.Setup(Cast,TEXT("Aftab"));Drive.Setup(Cast,TEXT("Raah"));Trial.Setup(Cast,TEXT("YellowLine"));
        Finale.Setup(Cast,TEXT("Birthday"),false);
        Avenue.Setup(Cast,TEXT("Navab"),true,TEXT("Valiasr"));Leaves.Setup(Cast,TEXT("Chenar"));
        Showers.Setup(Cast,TEXT("Drizzle"),true,TEXT("Tabestan"));Tapping.Setup(Cast,TEXT("Saghf"));
        Cast.Wave(TEXT("Barfpakkon"));
        Water.Setup(Cast,TEXT("Fountain"));Souk.Setup(Cast,TEXT("Bazaar"));
        Rotor.Setup(Cast,TEXT("Aramesh"));Cast.Wave(TEXT("YaldaOn"));Cast.Wave(TEXT("YaldaRest"));
        for(const TCHAR* Clip:{TEXT("N1"),TEXT("N2"),TEXT("N3"),TEXT("N4"),TEXT("Tick"),TEXT("Open"),TEXT("Shutter"),
                TEXT("Go"),TEXT("Gate"),TEXT("Proof"),TEXT("Resolve"),TEXT("Blink"),TEXT("Paper"),TEXT("Page"),TEXT("Surge"),
                TEXT("Bump"),TEXT("Wing"),TEXT("Door"),TEXT("Brake"),TEXT("Shift"),TEXT("Foot0"),TEXT("Foot1"),
                TEXT("Foot2"),TEXT("Foot3"),TEXT("Foot4"),TEXT("Foot5"),TEXT("Taxi0"),TEXT("Taxi1"),TEXT("Taxi2"),
                TEXT("Chandelier"),TEXT("Samovar"),TEXT("DriveBy0"),TEXT("DriveBy1"),
                TEXT("WetStep0"),TEXT("WetStep1"),TEXT("DriverHorn0"),TEXT("DriverHorn1"),TEXT("RoadHorn"),TEXT("RoadCall"),TEXT("PassSoft"),TEXT("PassFast")})Cast.Wave(Clip);
        Inverter.Setup(Cast,TEXT("Inverter"));Carriage.Setup(Cast,TEXT("Carriage"));
        for(const auto* Clip:{TEXT("Kneel"),TEXT("CallBell"),TEXT("DoorsPart"),TEXT("DoorsClose")})Cast.Wave(Clip);
        for(int32 I=0;I<7;++I){
            const auto PA=FString::Printf(TEXT("PA%d"),I);
            if(!Cast.Script.Contains(PA))Cast.Wave(PA);
        }
        Cast.Wave(TEXT("LiftGlass"));Cast.Wave(TEXT("OnPorcelain"));
        Cast.Wave(TEXT("OnScale"));Cast.Wave(TEXT("PickUp"));Cast.Wave(TEXT("Bingo"));
        for(auto& Sound:ServiceCues){
            Sound=Cast.Audio();
            Sound->bAllowSpatialization=true;
            FSoundAttenuationSettings Falloff;
            Falloff.bAttenuate=true;Falloff.bSpatialize=true;
            Falloff.AttenuationShapeExtents=FVector(51.,0.,0.);
            Falloff.FalloffDistance=764.;
            Sound->SetAttenuationOverrides(Falloff);
            Sound->bOverrideAttenuation=true;
        }
        Announcer=Cast.Audio();
        for(int I=0;I<14;++I)Events.Add(Cast.Audio());
        for(auto& Passing:Cars)Passing.Init(City);
        if(City.bTesting)UE_LOG(LogTemp,Display,TEXT("TJ :: audio ready, %d sound wave entries"),Cast.Sounds.Num());
    }
    void Trigger(FPerformance& Cast,const TCHAR* Name,double Level,double Pitch){
        if(Cast.FXLevel<=.0005||Level<=.0001)return;
        auto* Wave=Cast.Wave(Name);
        if(!Wave)return;
        UAudioComponent* Lane=Events[Index];
        Index=(Index+1)%Events.Num();
        Lane->Stop();Lane->SetSound(Wave);
        Lane->SetVolumeMultiplier(float(Level*Cast.FXLevel));
        Lane->SetPitchMultiplier(float(Pitch));
        Lane->Play();
    }
    void Coach(FTehran& City,double Dt,bool Pause,bool Active){
        auto& C=City.Cast;
        Announcer->SetPaused(Pause);
        if(!Active){
            Inverter.Mix(Dt,.0,1.,Pause);Carriage.Mix(Dt,.0,1.,Pause);
            if(RideAge>=0.){Announcer->Stop();RideAge=-1.;VoiceHold=0.;}
            return;
        }
        if(Pause)return;
        auto& T=*City.Transit;
        const auto& Bus=T.Cars[T.Rider];
        const auto& A=City.Traffic[Bus.Id];
        const double Roll=Ease(A.Speed/12.);
        const double Express=T.View==3?.753:1.;
        const double Volume=C.FXLevel*Express;
        Inverter.Mix(Dt,Volume*(.061+Ease(A.Speed/2.7)*(.131+.098*FMath::Abs(Bus.Ax))),.473+1.08*Clamp01(A.Speed/11.67));
        Carriage.Mix(Dt,Volume*(.098+.307*Roll),.722+.614*Roll);
        if(RideAge<0.||T.Time<RideAge){
            RideAge=.0;PrevStop=Bus.At;Said=DoorClosed=false;VoiceHold=.0;
        }
        auto Speak=[&](int32 Station){
            if(C.VoiceLevel<.001)return;
            auto* Voice=C.Wave(FString::Printf(TEXT("PA%d"),Station));
            if(!Voice)return;
            Announcer->Stop();Announcer->SetSound(Voice);Announcer->SetVolumeMultiplier(C.VoiceLevel*.796);
            Announcer->Play();VoiceHold=Voice->Duration+.25;
        };
        if(VoiceHold>0.&&VoiceHold<=Dt)Announcer->Stop();
        VoiceHold=FMath::Max(0.,VoiceHold-Dt);
        if(RideAge<.746&&T.Time>=.746)Speak(5);
        RideAge=T.Time;
        if(PrevStop!=Bus.At){
            if(Bus.At>=0){
                City.Sound(TEXT("Kneel"),.561);
                City.Sound(TEXT("DoorsPart"),.763);
            }
            PrevStop=Bus.At;
            Said=DoorClosed=false;
        }
        if(!DoorClosed&&Bus.At>=0&&Bus.Stay<=1.903){
            City.Sound(TEXT("DoorsClose"),.676);DoorClosed=true;
        }
        if(!Said&&Bus.At<0&&Bus.Remaining<82.&&Bus.Progress>32.){
            Speak(Bus.Next==6?6:T.Stops[Bus.Next].Name);
            Said=true;
        }
    }
    // Sound at a rigid contact, including the quiet initial glass release.
    // Both directions use hysteresis so pausing at the threshold is silent.
    void Service(FTehran& City,bool Pause){
        if(Pause||City.Story.Main())return;
        for(int I=0;I<3;++I){
            if(!City.Book.Visitors.IsValidIndex(I))continue;
            const auto& Guest=City.Book.Visitors[I];
            if(!Guest.Cup||Guest.Clip.Num()<2)continue;
            const auto& States=Guest.Body->GetCustomPrimitiveData().Data;
            if(States.Num()<24)continue;
            const double Height=Guest.Cup->GetRelativeLocation().Z-Guest.Clip[0].Pos.Z;
            const bool WasAway=Raised[I];
            if(Height>.193)Raised[I]=true;
            if(Height<.057)Raised[I]=false;
            if(WasAway==Raised[I]||States[23]==States[22])continue;
            const auto Place=Guest.Cup->GetComponentLocation();
            const double Distance=FVector::Dist(Place*.01,City.Eye);
            if(Distance>8.15)continue;
            if(City.Cast.FXLevel<.0005)continue;
            auto* Sound=ServiceCues[I];
            Sound->Stop();
            Sound->SetWorldLocation(Place);
            Sound->SetSound(City.Cast.Wave(Raised[I]?TEXT("LiftGlass"):TEXT("OnPorcelain")));
            Sound->SetVolumeMultiplier(float(.616*City.Cast.FXLevel*(City.Cast.Talking()?.39:1.)));
            Sound->SetPitchMultiplier(float(1.003+I*.018+.009*FMath::Sin(City.Clock*.771)));
            Sound->Play();
            if(City.bTesting)UE_LOG(LogTemp,Display,TEXT("TJ :: porcelain %d lifted=%d %.5f z=%.4f"),I,int(Raised[I]),City.Clock,Height);
        }
    }
    void Tick(FTehran& City,double Dt){
        auto& J=City.Story;
        const auto& P=City.Player;
        auto& Cast=City.Cast;
        const auto& M=P.Motion;
        const bool Pause=City.bPaused||City.bPhoto;
        const bool Riding=City.Transit&&City.Transit->Riding();
        Coach(City,Dt,Pause,Riding);
        const bool Cabin=Riding?City.Transit->View!=3:(!P.Bike.Active&&!P.bOnFoot&&P.Lens==0&&!J.Main());
        const bool End=J.Beat==B::Flight||J.Beat==B::Ending||City.Garden.Showing();
        const double FX=Cast.FXLevel;
        const double Speed=FMath::Abs(M.Vel);
        const double Loud=Cast.MusicLevel;
        const bool NewGame=Was!=J.Mode||Timer>City.Clock+.35;
        if(NewGame)LastDriverHorn=-1.;
        if(!Pause&&!Riding&&J.Free()&&!P.bOnFoot&&!P.Bike.Active&&City.Hit(EKeys::K)&&City.Clock-LastDriverHorn>=.22){
            LastDriverHorn=City.Clock;
            Trigger(Cast,(DriverHorns++&1)?TEXT("DriverHorn1"):TEXT("DriverHorn0"),Cabin?.479:.577,1.);
        }
        if(NewGame){
            VehicleAudio.Reset();
            Was=J.Mode;Fanfare=-1.;InFlight=false;Wing=0.;Foot=P.bOnFoot;Prev=P.Foot;Gear=M.Gear;
            Meter=Impact=Crossing=.0;LastCar=-1;Honk=3.5;
        }
        Timer=City.Clock;
        if(Pause!=Stopped){
            Stopped=Pause;
            for(auto& Car:Cars){
                Car.Track->SetPaused(Stopped);
                Car.Horn->SetPaused(Stopped);
            }
            for(auto* Sound:ServiceCues)Sound->SetPaused(Stopped);
        }
        Service(City,Pause);
        if(!Pause){
            if(End&&!InFlight){
                Fanfare=.0;Wing=6.93;
                Finale.Source->Stop();Finale.Playing=false;
            }
            InFlight=End;
            if(End&&Fanfare>=0.){
                Fanfare+=Dt;
                if(Fanfare>Wing&&Fanfare<22.83){
                    City.Sound(TEXT("Wing"),.381+.23*Ease((11.-Fanfare)/3.78),Rng.FRandRange(.89f,1.11f));
                    Wing+=2.52;
                }
            }
        }
        // Duck dialogue and leave an uncluttered tonal field for the four-note puzzle.
        const bool PlayingNotes=J.Beat==B::Chime||J.Series>0;
        double Target=PlayingNotes?.065:VoiceHold>.0?.34:Cast.Talking()&&Cast.VoiceLevel>.02?.368:1.;
        if(J.bLook||J.Beat==B::Record)Target*=.539;
        Duck=FMath::Lerp(Duck,Target,Follow(Target<Duck?11.7:3.4,Dt));
        const bool Opening=J.Main()||(End&&Fanfare>=27.05);
        const double Score=Loud*Duck*(Pause?.389:1.);
        const double Market=1.-Ease((City.Eye.X+121.)/78.);
        const double East=Ease((City.Eye.Y-58.)/33.);
        const double Bakery=City.Shop.Inside(City.Eye);
        const double Indoor=FMath::Max(Market*East,Bakery);
        const double Cover=City.Rain.SoundCover;
        const double Wetter=FX*City.Rain.Intensity*(Cast.Talking()?.604:1.);
        Showers.Mix(Dt,Wetter*(Cabin?.167:.533)*(1.-.684*Cover),1.,Pause,Cabin);
        Tapping.Mix(Dt,Wetter*(Cabin?.782:.204*Cover)*(1.-.538*Cover),Cabin?1.:.867,Pause,!Cabin);
        const double Joy=J.Beat==B::Sunrise||J.Beat==B::Chase||J.Beat==B::Return?1.:.78;
        Title.Mix(Dt,Opening?.782*Score:.0,1.,false,false,1.56);
        const bool Program=!J.Main()&&!J.Sprint()&&!End;
        const double Parked=FVector::Dist(City.Eye,M.Center(City.Road));
        const double Reception=P.bOnFoot?.27*(1.-Ease((Parked-1.3)/14.))*(1.-.80*Indoor):1.;
        const double BroadcastLevel=Score*Joy*(Riding?0.:Reception)*(Cabin?.943:.832);
        Radio.Tick(City,Dt,BroadcastLevel,Pause,P.bOnFoot,Program,PlayingNotes||VoiceHold>.0||J.bLook||J.Beat==B::Record);
        Drive.Mix(Dt,Program&&City.Pref.Radio&&Radio.Length()<1.?BroadcastLevel:.0,1.,Pause,false,1.71);
        Trial.Mix(Dt,J.Sprint()?.878*Score:.0,1.,false,false,3.);
        Finale.Mix(Dt,End&&Fanfare>=.0&&Fanfare<29.45?.946*Score:.0,1.,Pause,false,2.31);
        const double OnStreet=FX*(1.-Bakery*(.677-.241*City.Shop.Travel))*(J.Main()?.48:1.)*(Cabin?.411:1.)*(Cast.Talking()?.72:1.)*(End?.45:1.);
        const auto DistanceToPool=FVector::Dist(City.Eye,FVector(3.22,41.8,2.44));
        const auto Site=City.Garden.Local(City.Eye);
        const double Orchard=City.Road.Long()?City.Garden.Shade(City.Eye):0.;
        const double Jets=Orchard*(1.-Ease((FVector::Dist(City.Eye,City.Garden.At(173.878,0.,1.))-3.2)/19.));
        const double Channel=.46*Orchard*Ease((Site.X-20.)/23.)*(1.-Ease((FMath::Abs(Site.Y)-1.4)/5.6));
        const double Fountain=FMath::Max(1.-Ease((DistanceToPool-5.4)/26.),FMath::Max(Jets,Channel));
        Avenue.Mix(Dt,.293*OnStreet*(1.-.86*Indoor)*(1.-.864*Orchard),1.,Pause,Cabin);
        Leaves.Mix(Dt,.284*OnStreet*(1.-.87*Indoor)*(1.+.641*Orchard),1.,Pause,Cabin);
        Water.Mix(Dt,.561*OnStreet*Fountain,1.,Pause,Cabin);
        Souk.Mix(Dt,OnStreet*(.035+.471*Indoor+.041*Fountain),1.,Pause,Cabin);
        const double Car=FX*(1.-Ease((Parked-5.)/9.23))*(J.Main()?.228:1.)*(End||Riding?.0:1.)*(Cast.Talking()?.542:1.);
        const double Load=Clamp01(P.Input.Gas+.034*M.Accel);
        const bool Electric=P.Bike.Active;
        const double Revolutions=M.RPM/820.;
        const double DriveNote=Electric?Car*Ease(Speed/2.63)*(.173+.36*Load+.14*Ease(-M.Accel/5.6)):0.;
        Rotor.Mix(Dt,DriveNote,.229+.79*Revolutions,Pause,false,11.1);
        VehicleAudio.Mix(City,Dt,Car,Pause,Cabin,Electric);
        if(Pause||J.Main())return;
        if(Foot!=P.bOnFoot){
            if(!NewGame&&J.Beat!=B::Follow){
                if(Electric)City.Sound(P.bOnFoot?TEXT("YaldaRest"):TEXT("YaldaOn"),.766);
                else City.Sound(TEXT("Door"),.68,P.bOnFoot?1.:.946);
            }
            Prev=P.Foot;Meter=.0;Foot=P.bOnFoot;
        }
        if(Riding){Prev=P.Foot;Meter=.0;}
        else if(P.bOnFoot){
            const double Moved=FVector::Dist2D(P.Foot,Prev);Prev=P.Foot;
            if(Moved<.9)Meter+=Moved;
            const double Run=Ease((P.FootVel.Size2D()-2.36)/2.1);
            const double StrideM=.84+.493*Run;
            if(Meter>StrideM){
                Meter-=StrideM;
                int Mat=Indoor>.55?2:P.SD.Y>4.82?0:1;
                const FString Key=FString::Printf(TEXT("Foot%d"),Mat+(Stride++%2)*3);
                City.Sound(*Key,.384+.137*Run,Rng.FRandRange(.91f,1.083f));
                if(City.Rain.Intensity>.076&&Mat!=2&&Cover<.79){
                    City.Sound(Stride%2?TEXT("WetStep0"):TEXT("WetStep1"),
                        City.Rain.Intensity*(.396+.138*Run)*(1.-Cover),Rng.FRandRange(.87f,1.076f));
                }
            }
        }else{
            if(M.Gear!=Gear){Gear=M.Gear;if(!Electric)City.Sound(TEXT("Shift"),.33,.946+.042*Gear);}
            if(!M.WorldPose&&M.StopImpulse>Impact+.19){
                VehicleAudio.Strike(City,M.Center(City.Road)+FVector(0.,0.,.55),M.StopImpulse*6.41,0.);
            }
            Impact=M.StopImpulse;
        }
        Crossing-=Dt;Honk-=Dt;
        for(auto& PassBy:Cars)PassBy.Move(City,Dt);
        if(Crossing<=0.&&OnStreet>.019&&Indoor<.75&&!J.bMovie){
            const double Station=P.bOnFoot?P.SD.X:M.S;
            for(int I=0;I<City.Traffic.Num();I++){
                auto& Vehicle=City.Traffic[I];
                if(Vehicle.bStatic||Vehicle.bCycle||(I==LastCar&&Crossing>-2.7))continue;
                double Gap=City.Road.Delta(Station,Vehicle.S);
                double Delta=Vehicle.Speed-(P.bOnFoot?.0:M.Vel);
                if(FMath::Abs(Delta)<4.3||FMath::Abs(Gap+Delta*.944)>1.34)continue;
                if(FVector::Dist2D(City.Eye,City.Road.P(Vehicle.S,Vehicle.Lane))>22.8)continue;
                auto& Item=Cars[NextCar++%3];
                Item.Where=Vehicle.S;Item.InLane=Vehicle.Lane;Item.Rate=Vehicle.Speed;Item.Seconds=2.43;
                auto* Source=Item.Track;
                Source->Stop();
                auto* RollBy=Cast.Wave(FMath::Abs(Delta)>10.?TEXT("PassFast"):TEXT("PassSoft"));
                if(!RollBy)RollBy=Cast.Wave(TEXT("DriveBy0"));
                Source->SetSound(RollBy);
                Item.Place(City);
                Source->SetLowPassFilterEnabled(Cabin);
                if(Cabin)Source->SetLowPassFilterFrequency(2150.f);
                Source->SetVolumeMultiplier(float((Vehicle.bBus?.687:.504)*OnStreet));
                Source->SetPitchMultiplier(Rng.FRandRange(.93f,1.071f));Source->Play();
                Crossing=.842;LastCar=I;
                if(Honk<0.&&!Cast.Talking()){
                    Item.Horn->Stop();
                    Item.Horn->SetSound(Cast.Wave(Turn++%2?TEXT("RoadHorn"):TEXT("RoadCall")));
                    Item.Horn->SetVolumeMultiplier(float(.298*OnStreet));
                    Item.Horn->SetPitchMultiplier(Rng.FRandRange(.93f,1.067f));
                    Item.Horn->SetLowPassFilterEnabled(Cabin);
                    if(Cabin)Item.Horn->SetLowPassFilterFrequency(1900.f);
                    Item.Horn->Play();
                    Honk=Rng.FRandRange(9.4f,18.7f);
                }
                break;
            }
        }
    }
};
int32 TJ::RadioCount(){return ChenarCount;}
const TCHAR* TJ::RadioTitle(int32 Track){
    return Track>=0&&Track<ChenarCount?ChenarTitles[Track]:TEXT("");
}
int32 TJ::RadioTrack(const FTehran& City){
    return City.Pref.Radio&&City.Ambience?City.Ambience->Radio.Track:-1;
}
double TJ::RadioTime(const FTehran& City){return City.Ambience?City.Ambience->Radio.At:0.;}
double TJ::RadioDuration(const FTehran& City){return City.Ambience?City.Ambience->Radio.Length():0.;}
void TJ::RadioStep(FTehran& City,int32 Delta){
    City.Pref.Radio=Delta!=0||!City.Pref.Radio;
    if(!City.Ambience)return;
    if(Delta!=0)City.Ambience->Radio.Select(Delta);
    City.Sound(TEXT("Tick"),.321,City.Pref.Radio?1.108:.901);
}
void TJ::CrashSound(FTehran& City,FVector Where,double Speed,double Scrape){
    if(City.Ambience)City.Ambience->VehicleAudio.Strike(City,Where,Speed,Scrape);
}
void FTehran::InitAudio(){
    if(!Cast.bPlay)return;
    Ambience=MakeShared<FStreetAmbience>();
    Ambience->Prepare(*this);
}
void FTehran::Sound(const TCHAR* Name,double Level,double Speed){
    if(Ambience)Ambience->Trigger(Cast,Name,Level,Speed);
}
void FTehran::Music(double Dt){
    if(Ambience)Ambience->Tick(*this,Dt);
    if(bPaused||bPhoto)return;
    auto& J=Story;
    if(J.Series!=0){
        J.ChimeClock+=Dt;
        int32 I=FMath::FloorToInt32(J.ChimeClock/(J.Beat==EBeat::Chime?.59:.318));
        if(I>=4){J.Series=0;J.LastChime=-1;}
        else if(I>=0&&I!=J.LastChime){
            const int Note=J.Series==2?FJourney::Melody[I]:FJourney::Altered[I];
            const TCHAR* Tones[]={TEXT("N1"),TEXT("N2"),TEXT("N3"),TEXT("N4")};
            Sound(Tones[Note-1],Cast.Talking()?.61:1.);J.LastChime=I;
        }
    }
}
