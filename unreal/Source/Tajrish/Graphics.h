#pragma once
#include "CoreMinimal.h"
#include "Engine/Texture2D.h"
#include "Case.h"
class UCanvas;
struct FTehran;
namespace TJ {
struct FLetter
{
    UTexture2D* Sheet=nullptr;
    FVector2D Pos,Size;
    float Em=1.f,Mid=0.f;
};
struct FTypeset
{
    TMap<FString,FLetter> Items;
    TSet<FString> Warnings;
};
using Color=FLinearColor;
using V2=FVector2D;
struct FGraphics
{
    UCanvas* Canvas;
    FTehran& World;
    FJourney& J;
    FControl& U;
    FPreferences& A;
    bool Fa=false;
    double Width=1920,Height=1080,Scale=1,X0=0,Y0=0,CX=960,CY=540;
    V2 Mouse;
    Color Paper,Amber,Mint,Shade,Ink,Fog,Peach;
    FGraphics(UCanvas* C,FTehran& Host);
    static Color A1(Color C,double Op){C.A*=FMath::Clamp(Op,0.,1.);return C;}
    const FLetter* Glyph(const FString& Key,int Lang=-1);
    void Quad(double X,double Y,double W,double H,Color C,double Rotation=0.);
    void Mask(const FString& Name,double X,double Y,double W,double H,Color C,double Angle=0.);
    void Dot(double X,double Y,double Radius,Color C);
    void Line(double X,double Y,double X2,double Y2,Color C,double Weight=1.);
    void Circle(double X,double Y,double R,Color C,double Thick=2.,double From=0.,double To=360.,int32 N=48);
    void Outline(double X,double Y,double W,double H,Color C,double Weight=2.);
    void Ray(double X,double Y,double R,Color C,double Tilt=0.);
    void Star(double X,double Y,double R,Color C);
    void Feather(double X,double Y,double R,Color C);
    double Label(const FString& Key,double X,double Y,double Size,Color C,double Align=.0,double MaxW=1900.,int Lang=-1,bool Draw=true,bool Shadow=false);
    double WidthOf(const FString& Key,double Size,int Lang=-1);
    double Counter(const FString& String,double X,double Y,double Size,Color C,double Align=.0,bool Draw=true);
    double Button(const FString& Key,double X,double Y,double H,Color C,bool Invert=false,bool Draw=true);
    double Hint(const FString& Key,const FString& Label,double X,double Y,double H=26.,double Align=0.,bool Draw=true);
    bool IsIn(double X,double Y,double W,double H)const;
    void Language();
    void Logo();
    void MainMenu();
    void MapPage();
    void Controls();
    void Options();
    void Credits();
    void Result();
    void Rows(double X,double Y,double Step,double Size,double W);
    void Captions();
    void Dialogue();
    void Chime();
    void Selection();
    void Meter();
    void Trip();
    void Car();
    void Station();
    void Radar();
    void Stall();
    void Stage();
    void LampClock();
    void Speak();
    void WalkGuide();
    void Prompts();
    void Arrow(FVector P,int Style,double Distance);
    void Finder();
    void Photograph();
    void Show();
    FString Time(double S)const;
};
}
