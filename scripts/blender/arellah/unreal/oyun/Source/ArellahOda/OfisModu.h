// The office: the saved employees sit at their desks; one of them is walked round by keyboard.
#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/PlayerController.h"
#include "Calisan.h"
#include "OfisModu.generated.h"

/** a chair somebody can sit on: placed where the hips go, looking where she looks */
UCLASS()
class AOturmaYeri : public AActor
{
	GENERATED_BODY()
public:
	AOturmaYeri();
	/** calisan, yonetici or patron */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Ofis") FString Rol = TEXT("calisan");
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Ofis") FName Hareket = "yazma_e";
	UPROPERTY() TObjectPtr<ACalisan> Oturan;
	/** its chair, and how far that is rolled back */
	UPROPERTY() TObjectPtr<AActor> Sandalye;
	FVector SanYer; float Geri = 0; void Kaydir(float g);
};

UCLASS()
class AOfisModu : public AGameModeBase { GENERATED_BODY() public: AOfisModu(); };

UCLASS()
class AOfisKontrol : public APlayerController
{
	GENERATED_BODY()
public:
	bool bNet = true;   // sharp picture or faster game (Q)
	AOfisKontrol();
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type R) override;
	virtual void Tick(float Dt) override;
	UPROPERTY() TArray<TObjectPtr<ACalisan>> Kisiler;
	UPROPERTY() TArray<TObjectPtr<AOturmaYeri>> Yerler;
	UPROPERTY() TObjectPtr<class ACameraActor> Kam;
	int32 Secili = 0;
	ACalisan* Ben() const { return Kisiler.IsValidIndex(Secili) ? Kisiler[Secili].Get() : nullptr; }
	AOturmaYeri* Yeri(const ACalisan* C) const;
	AOturmaYeri* YakinBos(const ACalisan* C, float Uzak = 130.f) const;
	void Otur(ACalisan* C, AOturmaYeri* Y); void Kalk(ACalisan* C); void Degis(); void Cicege(ACalisan* C);
	bool bTur = false;
	/** somebody on the way into a chair or out of it */
	struct FGecis { TWeakObjectPtr<ACalisan> C; TWeakObjectPtr<AOturmaYeri> Y; int32 Evre = 0; float t = 0; FVector P0 = FVector::ZeroVector; float Y0 = 0; bool bIn = true; };
	TArray<FGecis> Gecisler; bool Gecste(const ACalisan* C) const { for (const FGecis& G : Gecisler) if (G.C == C && (G.bIn || G.Evre < 2)) return true; return false; }   // once she stands she is free; only her chair is still to roll back
 void GecisYuru(float Dt); void OturHemen(ACalisan* C, AOturmaYeri* Y); void Yasat(float Dt); TMap<TWeakObjectPtr<ACalisan>, float> Sira;
private:
	TSharedPtr<class SWidget> Yazi; void YaziKur();
	bool bGizli = false; float KamUzak = 0; float Yaw = 90, Pitch = -12, Boy = 270; FVector Odak = FVector::ZeroVector; bool bIlkKare = true; FVector2D Zorla = FVector2D::ZeroVector;
	struct FAdim { TFunction<void()> Is; float Bekle; FString Foto; }; TArray<FAdim> Adimlar; int32 Adim = 0, Evre = 0; float Kalan = 0; float Donme = 0; void Goruntu(); bool bSabitKam = false; FVector SabitYer; FRotator SabitBak; void TurKur(); void TurYuru(float Dt);
};
