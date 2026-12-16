#include "Postage.h"
#include "Tehran.h"
#include "Engine/Canvas.h"
#include "ImageUtils.h"
#include "ImageCore.h"
#include "Serialization/Archive.h"
#include "HAL/FileManager.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Materials/MaterialInstanceDynamic.h"
using namespace TJ;

bool FPostage::CanUse(const FString& Leaf)const{
    if(Leaf.Len()<22||Leaf.Len()>47||!Leaf.StartsWith(TEXT("Tehran-"))||!Leaf.EndsWith(TEXT(".png")))return false;
    for(int I=7;I<Leaf.Len()-4;I++)if(!FChar::IsDigit(Leaf[I])&&Leaf[I]!='-')return false;
    return true;
}
void FPostage::Open(FTehran& W){
    TArray<FString> V;
    const auto Rows=W.Rows(TEXT("Letter.tsv"));
    if(Rows.IsEmpty()||Rows[0].ParseIntoArrayWS(V)!=4)return;
    Pillar=FVector(FCString::Atod(*V[0]),FCString::Atod(*V[1]),FCString::Atod(*V[2]));
    Heading=FCString::Atod(*V[3]);
    if(!FApp::CanEverRender()||(W.bTesting&&!Flag(TEXT("TJPostcard"))&&!Flag(TEXT("TJPostFull"))))return;
    // Automated tests can never see the player's roll or saved pin.
    Folder=W.bTesting?FPaths::Combine(W.ShotPath,TEXT("PrintTest"),FString::FromInt((int32)Number(TEXT("TJRoll="),0.))):
        FPaths::Combine(FPaths::ProjectSavedDir(),TEXT("Photos"));
    Stock=W.Object(TEXT("PaperGrip"),FVector::ZeroVector,FRotator::ZeroRotator,FVector::OneVector,false,W.Player.Cabin.Root);
    Paper=W.Object(TEXT("PaperPhoto"),FVector::ZeroVector,FRotator::ZeroRotator,FVector::OneVector,false,W.Player.Cabin.Root);
    if(!Stock||!Paper)return;
    Stock->SetHiddenInGame(true);Paper->SetHiddenInGame(true);
    Ink=Paper->CreateDynamicMaterialInstance(0);
    if(!Ink)return;
    Stamp=LoadObject<UTexture2D>(nullptr,TEXT("/Game/Tehran/Textures/T_Namak.T_Namak"));
    if(Stamp)W.D->Keep.Add(Stamp);
    bReady=true;
    TArray<FString> Files;
    IFileManager::Get().FindFiles(Files,*FPaths::Combine(Folder,TEXT("Tehran-*.png")),true,false);
    Files.Sort();
    for(int32 I=Files.Num()-1;I>=0;--I){
        if(CanUse(Files[I])){Latest=Files[I];break;}
    }
    FString Note;
    if(FFileHelper::LoadFileToString(Note,*FPaths::Combine(Folder,TEXT("OnTheDash.txt")))){
        Note.TrimStartAndEndInline();
        if(CanUse(Note))Display(W,Note);
    }
    if(W.bTesting)UE_LOG(LogTemp,Display,TEXT("TJ :: postcard loaded %d latest %d pinned %d stamp %d"),int(bReady),!Latest.IsEmpty(),!Pinned.IsEmpty(),Stamp!=nullptr);
}
void FPostage::Photograph(const FString& Path){
    if(!bReady)return;
    const FString Leaf=FPaths::GetCleanFilename(Path);
    if(CanUse(Leaf))Latest=Leaf;
}
bool FPostage::Remember(const FString& Leaf){
    // Only a local filename. No duplication or alteration of the full-size original.
    return FFileHelper::SaveStringToFile(Leaf.IsEmpty()?TEXT("-"):*Leaf,*FPaths::Combine(Folder,TEXT("OnTheDash.txt")),
        FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
}
bool FPostage::Display(FTehran& W,const FString& Leaf,bool bSave){
    if(!bReady||!CanUse(Leaf))return false;
    const FString Path=FPaths::Combine(Folder,Leaf);
    const int64 Bytes=IFileManager::Get().FileSize(*Path);
    if(Bytes<=32||Bytes>96*1024*1024)return false;
    // Read the PNG header before allocating a full-size image. Cut off
    // unreasonably large or damaged files in a user-editable photo roll.
    uint32 Width=0,Height=0;
    {
        TUniquePtr<FArchive> Reader(IFileManager::Get().CreateFileReader(*Path));
        if(!Reader)return false;
        uint8 BytesIn[24]={};
        Reader->Serialize(BytesIn,24);
        static const uint8 Tag[16]={137,80,78,71,13,10,26,10,0,0,0,13,73,72,68,82};
        if(Reader->IsError()||FMemory::Memcmp(Tag,BytesIn,16))return false;
        for(int I=0;I<4;++I){
            Width=(Width<<8)|BytesIn[16+I];
            Height=(Height<<8)|BytesIn[20+I];
        }
        if(Width<16||Height<16||Width>16384||Height>16384||uint64(Width)*Height>48ull*1024*1024)return false;
    }
    FImage Source;
    if(!FImageUtils::LoadImage(*Path,Source)||Source.SizeX!=int32(Width)||Source.SizeY!=int32(Height)||Source.NumSlices!=1)return false;
    // A 171 x 96 mm print. Keep proportions for 16:10 and ultrawide displays.
    const double Scale=FMath::Min(1.,960./FMath::Max(Width,Height));
    const int Wd=FMath::Max(1,FMath::RoundToInt(Width*Scale));
    const int Ht=FMath::Max(1,FMath::RoundToInt(Height*Scale));
    FImage Small;
    Source.ResizeTo(Small,Wd,Ht,ERawImageFormat::BGRA8,EGammaSpace::sRGB);
    auto* Texture=FImageUtils::CreateTexture2DFromImage(Small);
    if(!Texture)return false;
    // Keep the previous card and its texture whenever the save fails.
    if(bSave&&!Remember(Leaf))return false;
    if(Print)W.D->Keep.Remove(Print);
    Print=Texture;
    W.D->Keep.Add(Print);
    Ink->SetTextureParameterValue(TEXT("Souvenir"),Print);
    Ink->SetScalarParameterValue(TEXT("FrameRatio"),float(Wd)/Ht);
    Pinned=Leaf;
    Stock->SetHiddenInGame(false);Paper->SetHiddenInGame(false);
    if(W.bTesting)UE_LOG(LogTemp,Display,TEXT("TJ :: postcard pinned %dx%d -> %dx%d"),Source.SizeX,Source.SizeY,Wd,Ht);
    return true;
}
bool FPostage::Approach(FTehran& W,double Dt){
    Timer=FMath::Max(0.,Timer-Dt);
    if(!bReady||!W.Player.bOnFoot||W.Story.bMovie||!W.Story.Action.IsEmpty()||W.Cast.Talking())return false;
    auto& P=W.Player;
    const auto D=P.Foot-Pillar;
    if(D.Size2D()>3.176||D.Size2D()<.375||(D|Forward(Heading))<.235||!W.Focus(Pillar+FVector(0.,0.,1.294),41.2))return false;
    const bool Take=Latest.IsEmpty();
    const bool Remove=!Take&&Pinned==Latest;
    if(Timer<2.15)W.Story.Action=Take?TEXT("fresh"):Remove?TEXT("unpin"):TEXT("post");
    if(W.EntryLock>.0||Timer>2.15||!W.Interact())return true;
    if(Take){
        // A clear view back along the garden. Normal photo controls stay available.
        auto& C=W.Photo;
        C=FCameraWalk();C.Rot=(FVector(-72.4,-38.172,5.912)-W.Eye).Rotation();
        C.Focal=58.;C.Base=W.Wonder;C.Start=C.Pos=W.Eye;
        W.bPhoto=true;W.Cast.Hold(true);W.UpdateRide(0.);
        if(W.bTesting)UE_LOG(LogTemp,Display,TEXT("TJ :: postcard camera"));
        return true;
    }
    bool OK=false;
    if(Remove){
        OK=Remember(TEXT(""));
        if(OK){
            Stock->SetHiddenInGame(true);Paper->SetHiddenInGame(true);
            Pinned.Empty();
            if(W.bTesting)UE_LOG(LogTemp,Display,TEXT("TJ :: postcard unpinned"));
        }
    }else{
        OK=Display(W,Latest,true);
        if(!OK)Latest=Pinned;
    }
    W.Sound(OK?(Remove?TEXT("Tick"):TEXT("Proof")):TEXT("Open"));
    CardNote=OK?(Remove?TEXT("post.off"):TEXT("post.pin")):TEXT("post.fail");
    Timer=3.7;W.EntryLock=.348;W.Story.Action.Empty();
    return true;
}
void FPostage::Draw(FGraphics& G)const{
    if(Timer<=0.||!G.J.Free()||G.J.bMovie)return;
    const double Right=G.Width-G.X0-52.;
    const double Alpha=Ease((3.7-Timer)*4.)*Ease(Timer*3.);
    const double X=Right-421.+(G.A.Motion?(1.-Alpha)*489.:0.);
    const double Y=G.Y0+126.;
    if(CardNote!=TEXT("post.pin")||!Print){
        G.Quad(X,Y,421.,61.,G.A1(G.Ink,.917));
        G.Label(CardNote,X+210.,Y+30.,G.Fa?27.:23.,G.Paper,.5,386.);return;
    }
    const Color Ivory(.985f,.94f,.803f,1.f),Navy(.065f,.119f,.137f,1.f),Red(.488f,.079f,.025f,1.f);
    auto Frame=[&](UTexture2D* Image,double Left,double Top,double Width,double Height){
        if(!Image)return;
        double Factor=(double(Image->GetSizeX())/Image->GetSizeY())/(Width/Height);
        V2 UV(FMath::Min(1.,1./Factor),FMath::Min(1.,Factor));
        G.Canvas->K2_DrawTexture(Image,V2(Left,Top)*G.Scale,V2(Width,Height)*G.Scale,
            (V2(1.,1.)-UV)*.5,UV,Color::White,BLEND_Opaque);
    };
    G.Quad(X+5.,Y+8.,422.,352.,G.A1(G.Shade,.53));
    G.Quad(X,Y,421.,350.,Ivory);
    Frame(Print,X+13.,Y+13.,395.,222.);
    G.Label(TEXT("map.stop11"),X+21.,Y+263.,G.Fa?27.:24.,Navy,.0,239.);
    G.Label(TEXT("post.date"),X+21.,Y+291.,G.Fa?21.:18.,Red,.0,239.);
    G.Quad(X+316.,Y+243.,93.,64.,Color::White);
    Frame(Stamp,X+321.,Y+248.,83.,54.);
    for(int K=0;K<11;K++){
        G.Dot(X+321.+8.*K,Y+243.,2.2,Ivory);
        G.Dot(X+321.+8.*K,Y+307.,2.2,Ivory);
    }
    for(int K=0;K<7;K++){
        G.Dot(X+316.,Y+250.+8.*K,2.2,Ivory);
        G.Dot(X+409.,Y+250.+8.*K,2.2,Ivory);
    }
    G.Circle(X+307.,Y+270.,36.,Navy,1.67);
    G.Circle(X+307.,Y+270.,32.,Navy,1.);
    G.Ray(X+307.,Y+270.,12.,Navy,.117);
    G.Quad(X,Y+316.,421.,54.,G.A1(G.Ink,.969));
    G.Label(CardNote,X+210.5,Y+343.,G.Fa?27.:23.,G.Mint,.5,388.);
}
void FPostage::Trial(FTehran& W){
    auto& P=W.Player;
    const int K=W.Frame-65;
    auto Press=[&](FKey Key){W.Menu.Pressed.Add(Key);};
    if(Flag(TEXT("TJPinCheck"))){
        if(K==0){
            W.Travel(11);W.ReturnToCar();
            UE_LOG(LogTemp,Display,TEXT("TJ :: postcard restored %d"),int(Print&&Pinned==Latest));
        }
        return;
    }
    if(K==0){
        W.Travel(11);
        P.Foot=Pillar+Forward(Heading)*2.216;
        P.SD=W.GroundNear(P.Foot,P.SD.X);
        double Height;
        if(W.Sidewalk(FVector2D(P.Foot),Height))P.Foot.Z=Height;
        if(!W.Walkable(P.Foot,P.SD.X))UE_LOG(LogTemp,Error,TEXT("TJ :: post box blocked"));
        P.Yaw=Heading-180.;P.Pitch=-8.;P.bCameraSeed=true;
        if(Flag(TEXT("TJFa")))W.Pref.Language=1;
    }
    if(Flag(TEXT("TJUnpin"))){
        if(K==32)Press(EKeys::F);
        if(K==144)Press(EKeys::R);
        return;
    }
    if(K==29)Press(Latest.IsEmpty()?EKeys::F:EKeys::P);
    if(K==59)Press(EKeys::Enter);
    if(K==89)Press(EKeys::P);
    if(K==111)Press(EKeys::F);
    if(K==219)Press(EKeys::R);
    if(K==233)UE_LOG(LogTemp,Display,TEXT("TJ :: postcard done %d visible %d"),int(!Pinned.IsEmpty()&&Pinned==Latest&&Print),int(P.Cabin.bOn&&Paper&&!Paper->bHiddenInGame));
    if(K>=242&&K<281)P.Yaw=.741*(K-242);
}
