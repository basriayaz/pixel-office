#include "OlusturModu.h"
#include "SOlusturEkrani.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Framework/Application/SlateApplication.h"
#include "Widgets/SWindow.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GroomComponent.h"
#include "Kismet/GameplayStatics.h"
#include "Kismet/KismetSystemLibrary.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "UnrealClient.h"
extern ENGINE_API float GAverageFPS;

AOlusturModu::AOlusturModu() { DefaultPawnClass = nullptr; PlayerControllerClass = AOlusturKontrol::StaticClass(); HUDClass = nullptr; }
AOlusturKontrol::AOlusturKontrol() { PrimaryActorTick.bCanEverTick = true; bShowMouseCursor = true; bAutoManageActiveCameraTarget = false; }

void AOlusturKontrol::BeginPlay()
{
	Super::BeginPlay(); UWorld* W = GetWorld(); FActorSpawnParameters P; P.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	Kiz = W->SpawnActor<ACalisan>(FVector(0, 0, 88), FRotator(0, 90, 0), P); Kiz->SetActorEnableCollision(false); Kiz->GetCharacterMovement()->DisableMovement();
	Kam = W->SpawnActor<ACameraActor>(FVector(0, 560, 92), FRotator(0, -90, 0), P); Kam->GetCameraComponent()->SetFieldOfView(32); Kam->GetCameraComponent()->bConstrainAspectRatio = false; SetViewTarget(Kam);
	for (const TCHAR* S : { TEXT("r.AntiAliasingMethod 4"), TEXT("r.ScreenPercentage 50"), TEXT("r.TSR.History.ScreenPercentage 100") }) UKismetSystemLibrary::ExecuteConsoleCommand(this, S, this);
	Kayit = UCalisanKayit::Yukle(); Kiz->Giydir(G); FParse::Value(FCommandLine::Get(), TEXT("Deneme="), Tur);
	Ekran = SNew(SOlusturEkrani).Kontrol(this); if (UGameViewportClient* V = W->GetGameViewport()) V->AddViewportWidgetContent(Ekran.ToSharedRef(), 10);
	FInputModeGameAndUI Mo; Mo.SetHideCursorDuringCapture(false); Mo.SetWidgetToFocus(Ekran); SetInputMode(Mo); Sec(EBolum::Ust); if (!Tur.IsEmpty()) TurKur();
}
void AOlusturKontrol::EndPlay(const EEndPlayReason::Type R) { if (Ekran.IsValid() && GetWorld() && GetWorld()->GetGameViewport()) GetWorld()->GetGameViewport()->RemoveViewportWidgetContent(Ekran.ToSharedRef()); Ekran.Reset(); Super::EndPlay(R); }

void AOlusturKontrol::Tick(float Dt)
{
	Super::Tick(Dt); if (!Tur.IsEmpty()) TurYuru(Dt);
	if (!Kiz || !Kam) return;
	struct FYer { float Z, U; }; static const FYer Y[] = { {173,140},{161,245},{176,98},{175,90},{136,280},{66,400},{93,640},{14,210} }; const FYer& H = Y[(int32)Bolum]; const float a = 1.f - FMath::Exp(-5.f * Dt);
	const float zz = KamZ >= 0 ? KamZ : H.Z + (FKatalog::DuzAyak(G.Ayakkabi) ? -5.f : 0.f), uu = (KamUzak > 0 ? KamUzak : H.U) * Zum; Don = bSabit ? HedefDon : FMath::Lerp(Don, HedefDon, a); Bakis.Z = bSabit ? zz : FMath::Lerp(Bakis.Z, zz, a); Uzak = bSabit ? uu : FMath::Lerp(Uzak, uu, a);
	Kiz->SetActorRotation(FRotator(0, 90.f + Don, 0)); const FVector Yon(0, 1, 0), Yan(1, 0, 0); /* she turns, the light and the backdrop stay */ const float Kay = Ekran.IsValid() && Ekran->GetVisibility().IsVisible() ? .066f * Uzak : 0.f;   // she stands in the middle of what the panels leave free
	const FVector M = FVector(0, 0, Bakis.Z) + Yan * Kay; const FVector K = M + Yon * Uzak + FVector(0, 0, Uzak * .03f); Kam->SetActorLocationAndRotation(K, (M - K).Rotation());
}
FLinearColor& AOlusturKontrol::Renk(ERenk R)
{
	switch (R) { case ERenk::Ten: return G.TenRenk; case ERenk::Dudak: return G.DudakRenk; case ERenk::Sac: return G.SacRenk; case ERenk::Kas: return G.KasRenk; case ERenk::Goz: return G.GozRenk; case ERenk::Ust: return G.UstRenk; case ERenk::Alt: return G.AltRenk; case ERenk::Elbise: return G.ElbiseRenk; default: return G.AyakRenk; }
}
void AOlusturKontrol::Degisti() { if (Kiz) Kiz->Giydir(G); }
void AOlusturKontrol::Sec(EBolum B) { Bolum = B; Zum = 1; if (Ekran.IsValid()) Ekran->Yenile(); }
void AOlusturKontrol::Parca(FName Ad)
{
	switch (Bolum)
	{
	case EBolum::Sac: G.Sac = Ad; break;
	case EBolum::Ust: G.Ust = Ad; G.UstRenk = FKatalog::Asil(Ad); G.Elbise = NAME_None; break;
	case EBolum::Alt: G.Alt = Ad; G.AltRenk = FKatalog::Asil(Ad); G.Elbise = NAME_None; break;
	case EBolum::Elbise: if (G.Elbise == Ad) G.Elbise = NAME_None; else { G.Elbise = Ad; G.ElbiseRenk = FKatalog::Asil(Ad); } break;
	case EBolum::Ayak: G.Ayakkabi = Ad; G.AyakRenk = FKatalog::Asil(Ad); break;
	default: break;
	}
	Uydur(Bolum == EBolum::Alt); Degisti();
}
void AOlusturKontrol::Uydur(bool bAltYeni)
{
	if (G.Alt != "tenis" || (G.Ust != "yelek" && G.Ust != "ceket")) return;   // the full pleats do not fit under a jacket or a waistcoat
	if (bAltYeni) { G.Ust = "gomlek"; G.UstRenk = FKatalog::Asil(G.Ust); } else { G.Alt = "kalem"; G.AltRenk = FKatalog::Asil(G.Alt); }
}
void AOlusturKontrol::HazirYuz(int32 i) { G.YuzNo = i; G.Yuz = FKatalog::Yuzler()[i].Yuz; Degisti(); }
void AOlusturKontrol::Rastgele() { RastgeleYap(G); Degisti(); if (Ekran.IsValid()) Ekran->Yenile(); }
void AOlusturKontrol::RastgeleYap(FGorunum& G)
{
	auto R = [](int32 n) { return FMath::RandRange(0, n - 1); }; const TArray<FParca>&U = FKatalog::Ustler(), &A = FKatalog::Altlar(), &E = FKatalog::Elbiseler(), &Y = FKatalog::Ayakkabilar(), &S = FKatalog::Saclar(); const FString Ad = G.Isim;
	G = FGorunum(); G.Isim = Ad; G.YuzNo = R(FKatalog::Yuzler().Num()); G.Yuz = FKatalog::Yuzler()[G.YuzNo].Yuz; for (const FYuzAyar& F : FKatalog::YuzAyarlari()) { float& v = G.Yuz.FindOrAdd(F.Ad); v = FMath::Clamp(v + FMath::FRandRange(-.2f, .2f), -1.f, 1.f); }
	auto Sc = [&](ERenk K) { const TArray<FLinearColor>& L = SOlusturEkrani::Renkler(K); return L[R(L.Num())]; };
	G.Sac = S[R(S.Num())].Ad; G.SacRenk = Sc(ERenk::Sac); G.KasRenk = SOlusturEkrani::KasOnerisi(G.SacRenk); G.GozRenk = Sc(ERenk::Goz); G.TenRenk = Sc(ERenk::Ten);
	G.Ust = U[R(U.Num() - 2)].Ad; G.UstRenk = FMath::FRand() < .5f ? FKatalog::Asil(G.Ust) : Sc(ERenk::Ust); G.Alt = A[R(A.Num() - 2)].Ad; G.AltRenk = FMath::FRand() < .6f ? FKatalog::Asil(G.Alt) : Sc(ERenk::Alt);   // office clothes, not the sporty ones
	if (FMath::FRand() < .3f) { G.Elbise = E[R(E.Num())].Ad; G.ElbiseRenk = FMath::FRand() < .5f ? FKatalog::Asil(G.Elbise) : Sc(ERenk::Elbise); } G.Ayakkabi = Y[R(Y.Num() - 1)].Ad; G.AyakRenk = FMath::FRand() < .6f ? FKatalog::Asil(G.Ayakkabi) : SOlusturEkrani::Renkler(ERenk::Ayak)[R(8)];
}
void AOlusturKontrol::Soyle(const FString& S) { Bilgi = S; BilgiSon = FPlatformTime::Seconds() + 3.; }
void AOlusturKontrol::Kaydet()
{
	G.Isim = G.Isim.TrimStartAndEnd(); if (G.Isim.IsEmpty()) { Soyle(TEXT("Önce bir isim yaz")); return; }
	if (Kayit->Calisanlar.IsValidIndex(Duzenlenen)) Kayit->Calisanlar[Duzenlenen] = G; else Duzenlenen = Kayit->Calisanlar.Add(G);
	Soyle(Kayit->Yaz() ? G.Isim + TEXT(" kaydedildi") : FString(TEXT("Kaydedilemedi"))); if (Ekran.IsValid()) Ekran->Yenile();
}
void AOlusturKontrol::Ofis() { UGameplayStatics::OpenLevel(this, "/Game/Arellah/Ofis"); }
void AOlusturKontrol::Yeni() { Duzenlenen = -1; G = FGorunum(); G.Isim = TEXT(""); Degisti(); if (Ekran.IsValid()) Ekran->Yenile(); }
void AOlusturKontrol::Ac(int32 i) { if (!Kayit->Calisanlar.IsValidIndex(i)) return; Duzenlenen = i; G = Kayit->Calisanlar[i]; Degisti(); if (Ekran.IsValid()) Ekran->Yenile(); }
void AOlusturKontrol::Sil(int32 i) { if (!Kayit->Calisanlar.IsValidIndex(i)) return; const FString A = Kayit->Calisanlar[i].Isim; Kayit->Calisanlar.RemoveAt(i); Kayit->Yaz(); Duzenlenen = -1; Soyle(A + TEXT(" silindi")); if (Ekran.IsValid()) Ekran->Yenile(); }

// ---- the trial: -Deneme=esles (all tops with all bottoms) | ayak | kucuk (pictures for the cards) | yuz | ekran | renk
void AOlusturKontrol::TurKur()
{
	bSabit = true; const FString T = Tur; auto Ekle = [&](TFunction<void()> F, float B, FString Fo = TEXT(""), bool bA = false) { Adimlar.Add({F, B, Fo, bA}); };
	auto Kamera = [this](float Z, float U, float D) { KamZ = Z; KamUzak = U; HedefDon = D; };
	if (T == TEXT("ekran")) Ekran->PaletAc(ERenk::Sac); else Ekran->SetVisibility(EVisibility::Collapsed);
	Ekle([] {}, 12.f);   // shaders and hair settle
	if (T == TEXT("esles") || T == TEXT("eslesarka") || T == TEXT("eslesotur"))
	{
		const bool Ar = T == TEXT("eslesarka"), Ot = T == TEXT("eslesotur"); if (Ot) Ekle([this] { Kiz->Oynat("oturma_e"); }, 1.f);
		for (const FParca& U : FKatalog::Ustler()) for (const FParca& A : FKatalog::Altlar()) { const FName u = U.Ad, a = A.Ad; Ekle([=, this] { G.Sac = "alcaktopuz"; G.Ust = u; G.UstRenk = FKatalog::Asil(u); G.Alt = a; G.AltRenk = FKatalog::Asil(a); Degisti(); Kamera(Ot ? 82 : 112, Ot ? 300 : 250, Ar ? 160 : Ot ? 40 : 25); }, .55f, FString::Printf(TEXT("%s_%s_%s"), *T, *u.ToString(), *a.ToString())); }
	}
	if (T == TEXT("ayak"))
		for (const FParca& Y : FKatalog::Ayakkabilar()) for (const FParca& A : FKatalog::Altlar()) { const FName y = Y.Ad, a = A.Ad; Ekle([=, this] { G.Sac = "alcaktopuz"; G.Alt = a; G.AltRenk = FKatalog::Asil(a); G.Ayakkabi = y; G.AyakRenk = FKatalog::Asil(y); Degisti(); Kamera(40, 330, 35); }, .55f, FString::Printf(TEXT("ayak_%s_%s"), *y.ToString(), *a.ToString())); }
	if (T == TEXT("kucuk"))
	{
		auto Tut = [&](const TArray<FParca>& L, EBolum B, float Z, float U, float D) { for (const FParca& X : L) { const FName x = X.Ad; Ekle([=, this] { G = FGorunum(); G.Sac = B == EBolum::Sac ? x : FName("alcaktopuz"); Bolum = B; if (B != EBolum::Sac) Parca(x); if (B == EBolum::Ayak) { G.Alt = "kalem"; } Degisti(); Kamera(Z, U, D); }, B == EBolum::Sac ? 2.2f : .6f, TEXT("kucuk_") + x.ToString()); } };
		Tut(FKatalog::Ustler(), EBolum::Ust, 134, 165, 22); Tut(FKatalog::Altlar(), EBolum::Alt, 72, 330, 25); Tut(FKatalog::Elbiseler(), EBolum::Elbise, 106, 330, 22); Tut(FKatalog::Ayakkabilar(), EBolum::Ayak, 14, 105, 50); Tut(FKatalog::Saclar(), EBolum::Sac, 168, 165, 35);
	}
	if (T == TEXT("yuz") || T == TEXT("kucuk")) for (int32 i = 0; i < FKatalog::Yuzler().Num(); i++) Ekle([=, this] { G = FGorunum(); G.Sac = "alcaktopuz"; HazirYuz(i); Kamera(176, 92, 18); }, .7f, FString::Printf(TEXT("kucuk_yuz%d"), i));
	if (T == TEXT("yuz")) for (const FYuzAyar& F : FKatalog::YuzAyarlari()) for (int32 s : {-1, 1}) { const FName f = F.Ad; Ekle([=, this] { G = FGorunum(); G.Sac = "alcaktopuz"; G.Yuz.Add(f, (float)s); Degisti(); Kamera(175, 88, 25); }, .5f, FString::Printf(TEXT("yuz_%s_%s"), *f.ToString(), s < 0 ? TEXT("az") : TEXT("cok"))); }
	if (T == TEXT("renk")) for (int32 i = 0; i < 12; i++) Ekle([=, this] { FMath::RandInit(100 + i); Rastgele(); Kamera(92, 520, 15 + 10 * (i % 3)); }, 2.2f, FString::Printf(TEXT("renk_%d"), i));
	if (T == TEXT("kayit"))
	{
		Ekran->SetVisibility(EVisibility::SelfHitTestInvisible); auto Bak = [this](const TCHAR* Ad, bool b) { UE_LOG(LogTemp, Display, TEXT("DENEME %s: %s"), b ? TEXT("tamam") : TEXT("HATA"), Ad); };
		Ekle([this] { bSabit = false; Kayit->Calisanlar.Empty(); Kayit->Yaz(); Duzenlenen = -1; G.Isim = TEXT("  "); Kaydet(); }, .5f); Ekle([this, Bak] { Bak(TEXT("isimsiz kaydetmez"), Kayit->Calisanlar.Num() == 0); }, .2f);
		Ekle([this] { FMath::RandInit(7); Rastgele(); G.Isim = TEXT("Şule Çağrı"); Kaydet(); }, 2.f); Ekle([this] { Yeni(); FMath::RandInit(11); Rastgele(); G.Isim = TEXT("Elif"); Kaydet(); }, 2.f, TEXT("kayit_iki"), true);
		Ekle([this, Bak] { UCalisanKayit* K2 = UCalisanKayit::Yukle(); bool b = K2->Calisanlar.Num() == 2 && K2->Calisanlar[0].Isim == TEXT("Şule Çağrı"); for (int32 i = 0; b && i < 2; i++) b = FGorunum::StaticStruct()->CompareScriptStruct(&K2->Calisanlar[i], &Kayit->Calisanlar[i], 0); Bak(TEXT("diskten aynen okunur"), b); }, .2f);
		Ekle([this] { Ac(0); }, 1.5f, TEXT("kayit_ilk"), true); Ekle([this, Bak] { Bak(TEXT("kayitli acilir"), G.Isim == TEXT("Şule Çağrı") && Kiz->Bak().Sac == Kayit->Calisanlar[0].Sac); G.SacRenk = FLinearColor(.26f, .065f, .022f); Kaydet(); Bak(TEXT("ustune kaydeder"), Kayit->Calisanlar.Num() == 2 && Kayit->Calisanlar[0].SacRenk.Equals(G.SacRenk)); Sil(0); Bak(TEXT("siler"), UCalisanKayit::Yukle()->Calisanlar.Num() == 1); }, .5f);
		Ekle([this, Bak] { G.Elbise = NAME_None; G.Ust = "ceket"; Bolum = EBolum::Alt; Parca("tenis"); Bak(TEXT("uymayan esi degistirir"), G.Alt == "tenis" && G.Ust == "gomlek"); Bolum = EBolum::Ust; Parca("yelek"); Bak(TEXT("uymayan alti degistirir"), G.Ust == "yelek" && G.Alt == "kalem"); }, .5f);
	}
	if (T == TEXT("tikla"))
	{
		Ekran->SetVisibility(EVisibility::Visible); auto Bak = [](const TCHAR* Ad, bool b) { UE_LOG(LogTemp, Display, TEXT("DENEME %s: %s"), b ? TEXT("tamam") : TEXT("HATA"), Ad); };
		auto Yer = [](FVector2D P) { const FSlateRect R = GEngine->GameViewport->GetWindow()->GetClientRectInScreen(); return FVector2D(R.Left + P.X * (R.Right - R.Left), R.Top + P.Y * (R.Bottom - R.Top)); };
		auto Olay = [Yer](FVector2D P, FVector2D Once, bool Basili, FKey K, float Te = 0) { TSet<FKey> B; if (Basili) B.Add(EKeys::LeftMouseButton); return FPointerEvent(0, FSlateApplication::CursorPointerIndex, Yer(P), Yer(Once), B, K, Te, FModifierKeysState()); };
		auto Tik = [Olay](float x, float y) { FSlateApplication& S = FSlateApplication::Get(); const FVector2D P(x, y); S.ProcessMouseMoveEvent(Olay(P, P, false, EKeys::Invalid)); S.ProcessMouseButtonDownEvent(nullptr, Olay(P, P, true, EKeys::LeftMouseButton)); S.ProcessMouseButtonUpEvent(Olay(P, P, false, EKeys::LeftMouseButton)); };
		auto Suru = [Olay](FVector2D A, FVector2D B) { FSlateApplication& S = FSlateApplication::Get(); S.ProcessMouseMoveEvent(Olay(A, A, false, EKeys::Invalid)); S.ProcessMouseButtonDownEvent(nullptr, Olay(A, A, true, EKeys::LeftMouseButton)); FVector2D O = A; for (int32 i = 1; i <= 8; i++) { const FVector2D P = FMath::Lerp(A, B, i / 8.f); S.ProcessMouseMoveEvent(Olay(P, O, true, EKeys::Invalid)); O = P; } S.ProcessMouseButtonUpEvent(Olay(B, B, false, EKeys::LeftMouseButton)); };
		Ekle([this] { bSabit = false; Kayit->Calisanlar.Empty(); Kayit->Yaz(); FSlateApplication::Get().SetAllUserFocus(Ekran); Ekran->Yenile(); }, .6f);
		Ekle([Tik] { Tik(.055f, .25f); }, .6f); Ekle([this, Bak] { Bak(TEXT("kategoriye tiklama"), Bolum == EBolum::Sac); }, .1f);
		Ekle([Tik] { Tik(.919f, .245f); }, 1.f); Ekle([this, Bak] { Bak(TEXT("sac kartina tiklama"), G.Sac == "lob" && Kiz->Bak().Sac == "lob"); }, .1f);
		Ekle([Tik] { Tik(.055f, .165f); }, .6f); Ekle([Suru] { Suru({.883f, .650f}, {.94f, .650f}); }, .4f); Ekle([this, Bak] { Bak(TEXT("yuz ayarini surukleme"), Bolum == EBolum::Yuz && G.Yuz.FindRef("Y_yuz_gen") > .5f); }, .1f);
		Ekle([this, Suru] { HedefDon = 0; Suru({.35f, .5f}, {.45f, .5f}); }, .3f); Ekle([this, Bak] { Bak(TEXT("surukleyip dondurme"), FMath::Abs(HedefDon) > 10.f); }, .1f);
		Ekle([Tik] { Tik(.84f, .091f); FSlateApplication& S = FSlateApplication::Get(); S.ProcessKeyDownEvent(FKeyEvent(EKeys::A, FModifierKeysState(false, false, false, false, false, false, true, false, false), 0, false, 'a', 0)); for (TCHAR c : FString(TEXT("Gülşah"))) S.ProcessKeyCharEvent(FCharacterEvent(c, FModifierKeysState(), 0, false)); }, .4f); Ekle([this, Bak] { UE_LOG(LogTemp, Display, TEXT("DENEME yazilan ad: %s"), *G.Isim); Bak(TEXT("isim yazma"), G.Isim.Contains(TEXT("Gülşah"))); }, .1f);
		Ekle([Tik] { Tik(.905f, .929f); }, .5f, TEXT("tikla"), true); Ekle([this, Bak] { Bak(TEXT("Kaydet dugmesi"), Kayit->Calisanlar.Num() == 1); }, .1f);
		Ekle([this, Tik] { G.Ust = "tisort"; Tik(.777f, .929f); }, .5f); Ekle([this, Bak] { Bak(TEXT("Rastgele dugmesi"), G.Ust != "tisort" && G.Isim.Contains(TEXT("Gülşah"))); }, .1f);
	}
	if (T == TEXT("ekran")) for (int32 i = 0; i < (int32)EBolum::Sayi; i++) Ekle([=, this] { bSabit = false; Sec((EBolum)i); if (i == 6) Parca("gogus"); if (i == 7) G.Elbise = NAME_None, Degisti(); }, 2.6f, FString::Printf(TEXT("ekran_%d"), i), true);
}
void AOlusturKontrol::TurYuru(float Dt)
{
	if (Adim >= Adimlar.Num()) { UE_LOG(LogTemp, Display, TEXT("DENEME bitti %d, ortalama kare %.1f"), Adimlar.Num(), GAverageFPS); UKismetSystemLibrary::QuitGame(this, this, EQuitPreference::Quit, false); Tur = TEXT(""); return; }
	FAdim& A = Adimlar[Adim];
	if (Evre == 0) { A.Is(); Kalan = A.Bekle; Evre = 1; return; }
	Kalan -= Dt; if (Kalan > 0) return;
	if (Evre == 1) { if (A.Foto.IsEmpty()) { Adim++; Evre = 0; return; } FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir() / TEXT("Deneme") / A.Foto + TEXT(".png"), A.bArayuz, false); Kalan = .12f; Evre = 2; return; }
	Adim++; Evre = 0;
}
