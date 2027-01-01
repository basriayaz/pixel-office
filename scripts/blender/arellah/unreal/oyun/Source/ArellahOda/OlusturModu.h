// The employee creation screen: game mode, controller with the camera, and a trial tour (-Deneme=...).
#pragma once
#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/PlayerController.h"
#include "Calisan.h"
#include "OlusturModu.generated.h"

enum class EBolum : uint8 { Yuz, Sac, Kas, Goz, Ust, Alt, Elbise, Ayak, Sayi };
enum class ERenk : uint8 { Ten, Dudak, Sac, Kas, Goz, Ust, Alt, Elbise, Ayak };

UCLASS()
class AOlusturModu : public AGameModeBase { GENERATED_BODY() public: AOlusturModu(); };

UCLASS()
class AOlusturKontrol : public APlayerController
{
	GENERATED_BODY()
public:
	AOlusturKontrol();
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type R) override;
	virtual void Tick(float Dt) override;
	UPROPERTY() TObjectPtr<ACalisan> Kiz;
	UPROPERTY() TObjectPtr<class ACameraActor> Kam;
	UPROPERTY() TObjectPtr<UCalisanKayit> Kayit;
	FGorunum G; EBolum Bolum = EBolum::Ust; int32 Duzenlenen = -1; FString Bilgi; double BilgiSon = 0;
	void Degisti(); void Sec(EBolum B); void Parca(FName Ad); void Uydur(bool bAltYeni); void HazirYuz(int32 i); void Rastgele(); static void RastgeleYap(FGorunum& G); void Kaydet(); void Ofis(); void Yeni(); void Ac(int32 i); void Sil(int32 i);
	FLinearColor& Renk(ERenk R);
	void Dondur(float Derece) { HedefDon += Derece; }
	void Yaklas(float K) { Zum = FMath::Clamp(Zum * K, .45f, 1.35f); }
	void Soyle(const FString& S);
private:
	float Don = 0, HedefDon = 0, Zum = 1; FVector Bakis = FVector(0, 0, 92); float Uzak = 560;
	TSharedPtr<class SOlusturEkrani> Ekran;
	// ---- the trial
	struct FAdim { TFunction<void()> Is; float Bekle; FString Foto; bool bArayuz; };
	TArray<FAdim> Adimlar; int32 Adim = 0; float Kalan = 0; int32 Evre = 0; FString Tur; float KamZ = -1, KamUzak = 0; bool bSabit = false; void TurKur(); void TurYuru(float Dt);
};
