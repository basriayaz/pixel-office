#include "OfisModu.h"
#include "OlusturModu.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Brushes/SlateRoundedBoxBrush.h"
#include "Engine/GameViewportClient.h"
#include "Fonts/FontMeasure.h"
#include "Rendering/DrawElements.h"
#include "Widgets/SLeafWidget.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Framework/Application/SlateApplication.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GroomComponent.h"
#include "Kismet/GameplayStatics.h"
#include "Kismet/KismetSystemLibrary.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "Styling/CoreStyle.h"
#include "UnrealClient.h"
extern ENGINE_API float GAverageFPS;

AOturmaYeri::AOturmaYeri() { RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Kok")); }
AOfisModu::AOfisModu() { DefaultPawnClass = nullptr; PlayerControllerClass = AOfisKontrol::StaticClass(); HUDClass = nullptr; }
AOfisKontrol::AOfisKontrol() { PrimaryActorTick.bCanEverTick = true; bAutoManageActiveCameraTarget = false; }

void AOfisKontrol::BeginPlay()
{
	Super::BeginPlay(); UWorld* W = GetWorld(); FString T; bTur = FParse::Value(FCommandLine::Get(), TEXT("Deneme="), T);
	for (TActorIterator<AOturmaYeri> I(W); I; ++I) Yerler.Add(*I);
	// only the walls, the floor and the ceiling stop the camera: it may look in through a window or over a chair
	for (TActorIterator<AStaticMeshActor> I(W); I; ++I) { UStaticMeshComponent* M = I->GetStaticMeshComponent(); const FString N = GetNameSafe(M->GetStaticMesh()); if (N != TEXT("SM_bina_duvar") && N != TEXT("SM_bina_zemin") && N != TEXT("SM_bina_tavan")) M->SetCollisionResponseToChannel(ECC_Camera, ECR_Ignore); }
	for (AOturmaYeri* Y : Yerler) for (TActorIterator<AStaticMeshActor> I(W); I; ++I) { const FString N = GetNameSafe(I->GetStaticMeshComponent()->GetStaticMesh()); if ((N == TEXT("SM_sandalye") || N == TEXT("SM_patron_koltuk")) && FVector::Dist2D(I->GetActorLocation(), Y->GetActorLocation()) < 30) { Y->Sandalye = *I; Y->SanYer = I->GetActorLocation(); } }
	Yerler.Sort([](const AOturmaYeri& A, const AOturmaYeri& B) { return A.GetName() < B.GetName(); });
	TArray<FGorunum> L = bTur ? TArray<FGorunum>() : UCalisanKayit::Yukle()->Calisanlar;
	if (!L.Num()) { static const TCHAR* Ad[] = { TEXT("Elif"), TEXT("Zeynep"), TEXT("Defne"), TEXT("Melisa") }; int32 Ks = 4; FParse::Value(FCommandLine::Get(), TEXT("Kisi="), Ks); for (int32 i = 0; i < Ks; i++) { FMath::RandInit(21 + i * 7); FGorunum G; AOlusturKontrol::RastgeleYap(G); G.Isim = Ad[i % 4]; L.Add(G); } }   // nobody hired yet: four to try the office with
	FActorSpawnParameters P; P.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	for (int32 i = 0; i < FMath::Min(L.Num(), 9); i++)
	{
		ACalisan* C = W->SpawnActor<ACalisan>(FVector(1130 + (i % 3) * 90, -190 - 70 * (i / 3), 90), FRotator(0, -90, 0), P); C->bUzakSaca = true; C->Giydir(L[i]); Kisiler.Add(C);
		if (i) for (AOturmaYeri* Y : Yerler) if (Y->Rol == TEXT("calisan") && !Y->Oturan) { OturHemen(C, Y); break; }
	}
	Kam = W->SpawnActor<ACameraActor>(FVector(1130, 0, 170), FRotator(0, -90, 0), P); Kam->GetCameraComponent()->SetFieldOfView(72); Kam->GetCameraComponent()->bConstrainAspectRatio = false; SetViewTarget(Kam); if (Ben()) Possess(Ben()); SetViewTarget(Kam); Yaw = -90; FString Yt; if (Ben() && FParse::Value(FCommandLine::Get(), TEXT("Yuruyus="), Yt)) Ben()->Yuruyus = Yt == TEXT("manken") ? 2 : Yt == TEXT("catwalk") ? 1 : 0;
	Goruntu();
	YaziKur(); SetInputMode(FInputModeGameOnly()); bShowMouseCursor = false; if (T.StartsWith(TEXT("ofis"))) TurKur(); else bTur = false;
}
void AOfisKontrol::Goruntu()   // sharp: the screen's own resolution, rebuilt from half of it by TSR; quick: fewer points for a faster game. The light keeps its quality, or ceilings turn grainy
{
	for (const FString& S : { FString(TEXT("sg.PostProcessQuality 2")), FString(TEXT("sg.EffectsQuality 2")), FString(TEXT("r.AntiAliasingMethod 4")), FString(TEXT("r.TSR.History.ScreenPercentage 100")), FString(TEXT("r.Shadow.Virtual.ResolutionLodBiasDirectional 0.6")), FString(TEXT("r.Shadow.Virtual.SMRT.RayCountDirectional 4")), FString(bNet ? TEXT("r.ScreenPercentage 50") : TEXT("r.ScreenPercentage 40")) }) UKismetSystemLibrary::ExecuteConsoleCommand(this, S, this);
}
AOturmaYeri* AOfisKontrol::Yeri(const ACalisan* C) const { for (AOturmaYeri* Y : Yerler) if (Y->Oturan == C) return Y; return nullptr; }
AOturmaYeri* AOfisKontrol::YakinBos(const ACalisan* C, float Uz) const { AOturmaYeri* E = nullptr; for (AOturmaYeri* Y : Yerler) { const float d = FVector::Dist2D(Y->GetActorLocation(), C->GetActorLocation()); if (!Y->Oturan && d < Uz) { Uz = d; E = Y; } } return E; }
static constexpr float KAY = 54.f;   // from standing in front of the chair to sitting in it (the recording)
void AOturmaYeri::Kaydir(float g) { Geri = g; if (Sandalye) { Sandalye->SetActorLocation(SanYer - GetActorForwardVector() * g); Sandalye->SetActorEnableCollision(g < 1.f); } }
void AOfisKontrol::OturHemen(ACalisan* C, AOturmaYeri* Y)
{
	if (!C || !Y || Y->Oturan) return; Y->Oturan = C; C->GetCharacterMovement()->StopMovementImmediately(); C->GetCharacterMovement()->DisableMovement(); C->SetActorEnableCollision(false);
	C->SetActorLocationAndRotation(FVector(Y->GetActorLocation().X, Y->GetActorLocation().Y, 88), Y->GetActorRotation()); C->Temel = Y->Hareket; C->Oynat(Y->Hareket, 0.f);
}
void AOfisKontrol::Otur(ACalisan* C, AOturmaYeri* Y)
{
	if (!C || !Y || Y->Oturan || Gecste(C)) return; if (C->Mesgul()) C->Yap(0); Y->Oturan = C; C->GetCharacterMovement()->StopMovementImmediately(); C->GetCharacterMovement()->DisableMovement(); C->SetActorEnableCollision(false);
	Gecisler.RemoveAll([&](const FGecis& X) { return X.C == C || X.Y == Y; }); FGecis G; G.C = C; G.Y = Y; G.P0 = C->GetActorLocation(); G.Y0 = C->GetActorRotation().Yaw; G.bIn = true; Gecisler.Add(G); C->Oynat("yuruyus_d", .2f);
}
void AOfisKontrol::Kalk(ACalisan* C)
{
	AOturmaYeri* Y = Yeri(C); if (!Y || Gecste(C)) return; if (C->Mesgul()) C->Yap(0); FGecis G; G.C = C; G.Y = Y; G.bIn = false; G.P0 = C->GetActorLocation(); Gecisler.Add(G); C->Oynat("yazmadan_d", .25f, true);
}
void AOfisKontrol::GecisYuru(float Dt)
{
	for (int32 i = Gecisler.Num() - 1; i >= 0; i--)
	{
		FGecis& G = Gecisler[i]; ACalisan* C = G.C.Get(); AOturmaYeri* Y = G.Y.Get(); if (!C || !Y) { Gecisler.RemoveAt(i); continue; }
		const FVector F = Y->GetActorForwardVector(), O(Y->GetActorLocation().X, Y->GetActorLocation().Y, 88); const float Yw = Y->GetActorRotation().Yaw; G.t += Dt; auto Son = [&](int32 E) { G.Evre = E; G.t = 0; };
		if (G.bIn)
		{
			if (G.Evre == 0)   // the chair rolls back, she steps in front of it
			{
				const float S = FMath::Clamp(FVector::Dist2D(G.P0, O) / 115.f, .55f, 1.3f), a = FMath::Clamp(G.t / S, 0.f, 1.f), e = FMath::SmoothStep(0.f, 1.f, a); Y->Kaydir(FMath::Max(Y->Geri, KAY * FMath::Clamp(a * 1.6f, 0.f, 1.f))); C->SetActorLocationAndRotation(FMath::Lerp(G.P0, O, e), FRotator(0, G.Y0 + FMath::FindDeltaAngleDegrees(G.Y0, Yw) * e, 0));
				if (a >= 1) { Son(1); C->Oynat("otur_d", .25f, true); }
			}
			else if (G.Evre == 1) { if (G.t > .75f && !C->bOturur()) C->Oturt(true, .55f); if (C->AnimBitti()) { Son(2); C->SetActorLocation(O - F * KAY); C->Oynat("yazmaya_d", 0.f, true); } }
			else { const float a = FMath::Clamp(G.t / .75f, 0.f, 1.f), g = KAY * (1 - FMath::SmoothStep(0.f, 1.f, a)); Y->Kaydir(g); C->SetActorLocation(O - F * g); if (a >= 1 && C->AnimBitti()) { Y->Kaydir(0); C->SetActorLocation(O); C->Temel = Y->Hareket; C->Oynat(Y->Hareket, .35f); Gecisler.RemoveAt(i); } }
		}
		else
		{
			if (G.Evre == 0) { const float a = FMath::Clamp(G.t / .7f, 0.f, 1.f), g = KAY * FMath::SmoothStep(0.f, 1.f, a); Y->Kaydir(g); C->SetActorLocation(O - F * g); if (a >= 1 && C->AnimBitti()) { Son(1); C->SetActorLocation(O); C->Oynat("kalk_d", 0.f, true); } }
			else if (G.Evre == 1) { if (G.t > .85f && C->bOturur()) C->Oturt(false, .6f); if (C->AnimBitti()) { C->Temel = "bekleme_d"; C->Oynat("bekleme_d", .3f); C->SetActorLocation(O + FVector(0, 0, 3)); Y->Oturan = nullptr; C->GetCharacterMovement()->SetMovementMode(MOVE_Walking); Son(2); } }
			else if (!C->GetActorEnableCollision()) { FCollisionQueryParams Q(NAME_None, false, C); if (!GetWorld()->OverlapBlockingTestByChannel(C->GetActorLocation(), FQuat::Identity, ECC_Pawn, FCollisionShape::MakeCapsule(26, 84), Q)) C->SetActorEnableCollision(true); else C->SetActorLocation(C->GetActorLocation() - F * FMath::Min(30.f * Dt, 1.f)); }
			else if (Y->Oturan) Gecisler.RemoveAt(i);
			else if (FVector::Dist2D(C->GetActorLocation(), Y->GetActorLocation()) > 105.f) { const float g = FMath::Max(0.f, Y->Geri - 70.f * Dt); Y->Kaydir(g); if (g <= 0) Gecisler.RemoveAt(i); }   // she has gone: the chair rolls back to the desk
		}
	}
}
void AOfisKontrol::Yasat(float Dt)   // the others do not only type
{
	for (ACalisan* C : Kisiler) { if (C == Ben() || !Yeri(C) || Gecste(C)) continue; float& t = Sira.FindOrAdd(C, FMath::FRandRange(6.f, 30.f)); t -= Dt; if (t > 0) continue; if (C->Mesgul()) { C->Yap(0); t = FMath::FRandRange(14.f, 45.f); } else { static const int32 L[] = { 1, 1, 1, 2, 4, 6 }; const int32 n = L[FMath::RandRange(0, 5)]; C->Yap(n); t = n == 1 ? 9.f : n == 6 ? 14.f : 20.f; } }
}
void AOfisKontrol::Cicege(ACalisan* C)   // she turns to the nearest plant and stands at the right distance
{
	AActor* E = nullptr; float d = 260; for (TActorIterator<AStaticMeshActor> I(GetWorld()); I; ++I) if (GetNameSafe(I->GetStaticMeshComponent()->GetStaticMesh()) == TEXT("SM_bitki")) { const float x = FVector::Dist2D(I->GetActorLocation(), C->GetActorLocation()); if (x < d) { d = x; E = *I; } }
	if (!E) return; const FVector P = E->GetActorLocation(); FVector V = (C->GetActorLocation() - P).GetSafeNormal2D(); if (V.IsZero()) V = FVector(1, 0, 0); const FVector H(P.X + V.X * 72, P.Y + V.Y * 72, C->GetActorLocation().Z); C->SetActorLocation(H, true); C->SetActorRotation(FRotator(0, (-V).Rotation().Yaw + 14, 0));
}
void AOfisKontrol::Degis() { if (Kisiler.Num() < 2) return; Secili = (Secili + 1) % Kisiler.Num(); Possess(Ben()); if (AOturmaYeri* Y = Yeri(Ben())) { Ben()->GetCharacterMovement()->DisableMovement(); Ben()->SetActorLocation(FVector(Y->GetActorLocation().X, Y->GetActorLocation().Y, 88)); }   /* taking over somebody would let her fall off her chair */ bIlkKare = true; SetViewTarget(Kam); Yaw = Ben()->GetActorRotation().Yaw; }

void AOfisKontrol::Tick(float Dt)
{
	Super::Tick(Dt); GecisYuru(Dt); if (!bTur) Yasat(Dt); if (bTur) TurYuru(Dt); ACalisan* C = Ben(); if (!C || !Kam) return;
	float mx = 0, my = 0; GetInputMouseDelta(mx, my); Yaw += mx * 1.6f + Donme * Dt; Pitch = FMath::Clamp(Pitch + my * 1.4f, -60.f, 35.f);
	if (WasInputKeyJustPressed(EKeys::MouseScrollUp)) Boy = FMath::Max(120.f, Boy - 25); if (WasInputKeyJustPressed(EKeys::MouseScrollDown)) Boy = FMath::Min(420.f, Boy + 25);
	auto Bas = [this](const FKey& A, const FKey& B) { return IsInputKeyDown(A) || IsInputKeyDown(B) ? 1.f : 0.f; };
	FVector2D G(Bas(EKeys::W, EKeys::Up) - Bas(EKeys::S, EKeys::Down), Bas(EKeys::D, EKeys::Right) - Bas(EKeys::A, EKeys::Left)); if (!Zorla.IsZero()) G = Zorla;
	if (WasInputKeyJustPressed(EKeys::E)) { if (Yeri(C)) Kalk(C); else if (AOturmaYeri* Y = YakinBos(C)) Otur(C, Y); }
	if (WasInputKeyJustPressed(EKeys::Tab)) { Degis(); C = Ben(); }
	if (WasInputKeyJustPressed(EKeys::Q)) { bNet = !bNet; Goruntu(); }
	if (WasInputKeyJustPressed(EKeys::V)) C->Yuruyus = (C->Yuruyus + 1) % 3;
	static const FKey Sy[] = { EKeys::One, EKeys::Two, EKeys::Three, EKeys::Four, EKeys::Five, EKeys::Six, EKeys::Seven, EKeys::Eight, EKeys::Nine };
	if (!Gecste(C)) { for (int32 i = 0; i < 9; i++) if (WasInputKeyJustPressed(Sy[i])) { if (i == 8 && !Yeri(C)) Cicege(C); C->Yap(i + 1); } if (WasInputKeyJustPressed(EKeys::Zero)) C->Yap(0); }
	if (WasInputKeyJustPressed(EKeys::C)) { UGameplayStatics::OpenLevel(this, "/Game/Arellah/Olustur"); return; }
	if (!Yeri(C) && C->GetCharacterMovement()->MovementMode == MOVE_Walking) { const bool Hz = IsInputKeyDown(EKeys::LeftShift); C->GetCharacterMovement()->MaxWalkSpeed = C->Adim() * (Hz ? 1.5f : 1.06f); if (!G.IsNearlyZero()) { const FVector2D N = G.GetSafeNormal(); C->AddMovementInput(FRotator(0, Yaw, 0).RotateVector(FVector(N.X, N.Y, 0))); } }
	else if (Yeri(C) && !G.IsNearlyZero() && Zorla.IsZero()) Kalk(C);
	// the camera follows behind her shoulder and never goes through a wall
	const FVector H = C->GetActorLocation() + FVector(0, 0, Yeri(C) ? 38 : 62); Odak = bIlkKare ? H : FMath::VInterpTo(Odak, H, Dt, 12.f); bIlkKare = false; const FRotator R(Pitch, Yaw, 0); const FVector O = Odak + FRotationMatrix(FRotator(0, Yaw, 0)).GetUnitAxis(EAxis::Y) * 28; FVector S = O - R.Vector() * Boy; FHitResult V; FCollisionQueryParams Q(NAME_None, false, C); for (ACalisan* K : Kisiler) Q.AddIgnoredActor(K);
	if (GetWorld()->SweepSingleByChannel(V, Odak, S, FQuat::Identity, ECC_Camera, FCollisionShape::MakeSphere(14), Q)) S = V.Location;
	// pressed against a wall it would end up inside her head: then she is not drawn and one looks through her eyes
	KamUzak = FVector::Dist(S, Odak); if (!bGizli && KamUzak < 62.f) bGizli = true; else if (bGizli && KamUzak > 74.f) bGizli = false; for (ACalisan* K : Kisiler) { const bool Gz = K == C && bGizli && !bSabitKam; if (K->IsHidden() != Gz) K->SetActorHiddenInGame(Gz); }
	if (bSabitKam) Kam->SetActorLocationAndRotation(SabitYer, SabitBak); else Kam->SetActorLocationAndRotation(S, R);
}
// names over the heads and what the keys do
class SOfisYazi : public SLeafWidget
{
public:
	SLATE_BEGIN_ARGS(SOfisYazi) {} SLATE_END_ARGS()
	TWeakObjectPtr<AOfisKontrol> K; void Construct(const FArguments&, AOfisKontrol* X) { K = X; SetVisibility(EVisibility::HitTestInvisible); }
	virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(100, 100); }
	virtual int32 OnPaint(const FPaintArgs&, const FGeometry& M, const FSlateRect&, FSlateWindowElementList& O, int32 L, const FWidgetStyle&, bool) const override
	{
		if (!K.IsValid() || !K->Kam || !K->Ben()) return L; const FVector2D B = M.GetLocalSize(); const float Olc = B.Y / 1000.f; TSharedRef<FSlateFontMeasure> Ol = FSlateApplication::Get().GetRenderer()->GetFontMeasureService();
		auto Yaz = [&](const FString& S, FVector2D P, float Boy, FLinearColor R, bool Kutu) { const FSlateFontInfo F = FCoreStyle::GetDefaultFontStyle("Bold", FMath::Max(7, FMath::RoundToInt(Boy * Olc))); const FVector2D Z = Ol->Measure(S, F) * FVector2D(1.035f, 1.f); P -= Z * .5f; const FVector2D Pay(14 * Olc, 7 * Olc); static const FSlateRoundedBoxBrush Kt(FLinearColor(.018f, .013f, .010f, .72f)); if (Kutu) FSlateDrawElement::MakeBox(O, L, M.ToPaintGeometry(Z + Pay * 2, FSlateLayoutTransform(P - Pay)), &Kt, ESlateDrawEffect::None, Kt.TintColor.GetSpecifiedColor()); FSlateDrawElement::MakeText(O, L + 1, M.ToPaintGeometry(Z, FSlateLayoutTransform(P + FVector2D(0, 1.5))), S, F, ESlateDrawEffect::None, FLinearColor(0, 0, 0, .6f)); FSlateDrawElement::MakeText(O, L + 2, M.ToPaintGeometry(Z, FSlateLayoutTransform(P)), S, F, ESlateDrawEffect::None, R); };
		const FVector G = K->Kam->GetActorLocation(); const ACalisan* Bn = K->Ben();
		for (const ACalisan* C : K->Kisiler) { if (C == Bn) continue; const FVector P = C->GetActorLocation() + FVector(0, 0, K->Yeri(C) ? 58 : 112); FVector2D E; if (FVector::Dist(P, G) < 1100 && K->ProjectWorldLocationToScreen(P, E, true)) Yaz(C->Bak().Isim, E / M.Scale, 12, FLinearColor(1, .96f, .88f), true); }
		const bool Ot = K->Yeri(Bn) != nullptr; if (!K->Gecste(Bn) && (Ot || K->YakinBos(Bn))) Yaz(Ot ? TEXT("E   Kalk") : TEXT("E   Otur"), FVector2D(B.X * .5f, B.Y * .83f), 16, FLinearColor(.70f, .46f, .15f), true);
		Yaz(Bn->Bak().Isim + FString::Printf(TEXT("     V yürüyüş: %s"), Bn->Yuruyus == 2 ? TEXT("manken") : Bn->Yuruyus ? TEXT("catwalk") : TEXT("günlük")) + TEXT("     WASD yürü     Shift hızlı     Fare bak     Tab kişi değiştir     C çalışan oluştur") + (Bn && K->bNet ? TEXT("     Q görüntü: net") : TEXT("     Q görüntü: hızlı")), FVector2D(B.X * .5f, B.Y * .955f), 11, FLinearColor(.9f, .86f, .80f), true); FString Sr; for (int32 i = 1; i <= 9; i++) { const FString A = ACalisan::IsAdi(i, Ot); if (!A.IsEmpty()) Sr += FString::Printf(TEXT("%s%d %s"), Sr.IsEmpty() ? TEXT("") : TEXT("     "), i, *A); }
		if (!K->Gecste(Bn)) Yaz(Sr, FVector2D(B.X * .5f, B.Y * .905f), 11, FLinearColor(.80f, .60f, .30f), true); return L + 3;
	}
};
void AOfisKontrol::EndPlay(const EEndPlayReason::Type R) { if (Yazi.IsValid() && GetWorld() && GetWorld()->GetGameViewport()) GetWorld()->GetGameViewport()->RemoveViewportWidgetContent(Yazi.ToSharedRef()); Yazi.Reset(); Super::EndPlay(R); }
void AOfisKontrol::YaziKur() { Yazi = SNew(SOfisYazi, this); if (UGameViewportClient* V = GetWorld()->GetGameViewport()) V->AddViewportWidgetContent(Yazi.ToSharedRef(), 5); }
// ---- the trial: -Deneme=ofis (rooms) | ofisyuru (walking, doors, sitting)
void AOfisKontrol::TurKur()
{
	FString T; FParse::Value(FCommandLine::Get(), TEXT("Deneme="), T); auto Ekle = [this](TFunction<void()> F, float B, FString Fo = TEXT("")) { Adimlar.Add({F, B, Fo}); }; auto Bak = [](const TCHAR* Ad, bool b) { UE_LOG(LogTemp, Display, TEXT("DENEME %s: %s"), b ? TEXT("tamam") : TEXT("HATA"), Ad); };
	auto Gor = [this](FVector Y, FVector H) { bSabitKam = true; SabitYer = Y; SabitBak = (H - Y).Rotation(); }; Ekle([] {}, 10.f);
	if (T == TEXT("ofis"))
	{
		struct FG { const TCHAR* Ad; FVector Y, H; }; static const FG L[] = { {TEXT("ana"), {120, -480, 165}, {1500, -820, 95}}, {TEXT("ana2"), {2280, -980, 170}, {900, -700, 90}}, {TEXT("masa"), {760, -520, 150}, {640, -800, 95}}, {TEXT("patron"), {900, -1140, 160}, {380, -1400, 85}}, {TEXT("yonetici"), {1400, -1130, 160}, {1180, -1420, 90}}, {TEXT("toplanti"), {1490, -1140, 165}, {2150, -1380, 85}}, {TEXT("mutfak"), {690, -40, 160}, {250, -330, 95}}, {TEXT("dinlenme"), {1620, -390, 165}, {2150, -120, 60}} };
		for (const FG& X : L) { const FG* P = &X; Ekle([=] { Gor(P->Y, P->H); }, 1.4f, FString(TEXT("ofis_")) + X.Ad); }
	}
	if (T == TEXT("ofishiz"))   // what each thing costs, in milliseconds a frame
	{
		auto Kon = [this](const FString& S) { TArray<FString> L; S.ParseIntoArray(L, TEXT("|")); for (const FString& X : L) UKismetSystemLibrary::ExecuteConsoleCommand(this, X.TrimStartAndEnd(), this); }; TSharedRef<TPair<double, uint64>> Ba = MakeShared<TPair<double, uint64>>();
		auto Olc = [=, this](const FString& Ad, const FString& Ac, const FString& Kapa) { Ekle([=] { Kon(Ac); }, 1.6f); Ekle([=] { Ba->Key = FPlatformTime::Seconds(); Ba->Value = GFrameCounter; }, 3.f); Ekle([=] { const double S = FPlatformTime::Seconds() - Ba->Key; const uint64 N = GFrameCounter - Ba->Value; UE_LOG(LogTemp, Display, TEXT("DENEME hiz %-22s %6.1f ms  %5.1f kare"), *Ad, S * 1000 / N, N / S); Kon(Kapa); }, .1f); };
		struct FG { const TCHAR* Ad; FVector Y, H; }; static const FG Yr[] = { {TEXT("genel"), {120, -480, 165}, {1500, -820, 95}}, {TEXT("yakin"), {760, -520, 150}, {640, -800, 95}} };
		Ekle([=] { Kon(TEXT("t.MaxFPS 0|r.VSync 0")); }, 1.f);
		FString Li; FParse::Value(FCommandLine::Get(), TEXT("Olc="), Li, false); TArray<FString> Lz; Li.ParseIntoArray(Lz, TEXT("@"));   // -Olc=name:on|on:off|off@name2...
		for (const FG& X : Yr) { const FG* P = &X; Ekle([=] { Gor(P->Y, P->H); }, .5f); const FString A = X.Ad; Olc(A, TEXT(""), TEXT("")); for (const FString& Z : Lz) { TArray<FString> U; Z.ParseIntoArray(U, TEXT(":")); if (U.Num() == 3) Olc(A + TEXT(" ") + U[0], U[1].Replace(TEXT("="), TEXT(" ")), U[2].Replace(TEXT("="), TEXT(" "))); } }
	}
	if (T == TEXT("ofisyuz"))   // faces and hands from near
	{
		auto Cek = [=, this](const TCHAR* Ad, TArray<float> An, bool El) { for (int32 k = 0; k < An.Num(); k++) Ekle([=, this] { const USkeletalMeshComponent* M = Ben()->GetMesh(); const FVector F = Ben()->GetActorForwardVector(), S = Ben()->GetActorRightVector(); if (El) { const FVector H = (M->GetBoneLocation("CC_Base_L_Mid1") + M->GetBoneLocation("CC_Base_R_Mid1")) * .5f; Gor(H + F * 34 + S * (k % 2 ? 44 : -30) + FVector(0, 0, 38), H); } else { const FVector H = M->GetBoneLocation("CC_Base_Head") + FVector(0, 0, 2); Gor(H + F * 62 + S * 30, H - FVector(0, 0, 3)); } }, An[k], FString::Printf(TEXT("yz_%s_%d"), Ad, k)); };
		Ekle([=, this] { Ben()->SetActorLocationAndRotation(FVector(1190, -520, 90), FRotator(0, 60, 0)); }, 1.f);
		struct FI { int32 n; const TCHAR* Ad; TArray<float> An; }; static const FI A[] = { {2, TEXT("a_kahkaha"), {.9f, .5f, .9f}}, {6, TEXT("b_selam"), {1.f, .5f, .3f}}, {1, TEXT("c_kahve"), {1.f, 2.3f, .7f}}, {3, TEXT("d_telefon"), {3.f, .6f, .7f}} }; for (const FI& X : A) { const FI* P = &X; Ekle([=, this] { Ben()->Yap(P->n); }, .1f); Cek(P->Ad, P->An, false); Ekle([=, this] { if (Ben()->Mesgul()) Ben()->Yap(0); }, .8f); }
		Ekle([=, this] { for (AOturmaYeri* Y : Yerler) if (Y->Rol == TEXT("yonetici")) { Y->Oturan = nullptr; OturHemen(Ben(), Y); break; } }, 1.2f); Cek(TEXT("e_klavye"), {.5f, .5f}, true); Ekle([] {}, 5.3f); Cek(TEXT("f_fare"), {.4f, .3f, .4f}, true);
		static const FI B[] = { {2, TEXT("g_kahkaha"), {1.2f, .8f, .9f}}, {5, TEXT("h_sohbet"), {1.2f, .15f, .15f, .15f, .15f, .15f, 1.5f, .15f, .15f, .15f}}, {3, TEXT("i_alkis"), {1.f, .3f, .3f}}, {4, TEXT("j_onay"), {.6f, .5f, .5f}} }; for (const FI& X : B) { const FI* P = &X; Ekle([=, this] { Ben()->Yap(P->n); }, .1f); Cek(P->Ad, P->An, false); Ekle([=, this] { if (Ben()->Mesgul()) Ben()->Yap(0); }, .8f); }
	}
	if (T == TEXT("ofissac"))   // where the specks in the air come from, and does the hair stay on
	{
		auto Kon = [this](const TCHAR* S) { UKismetSystemLibrary::ExecuteConsoleCommand(this, S, this); }; auto Yuz = [=, this](float Uz) { const FVector F = Ben()->GetActorForwardVector(), S = Ben()->GetActorRightVector(), H = Ben()->GetMesh()->GetBoneLocation("CC_Base_Head"); Gor(H + F * Uz + S * Uz * .5f, H + FVector(0, 0, 2)); };
		auto Tuyler = [this](bool a, bool b) { TArray<UGroomComponent*> L; Ben()->GetComponents(L); for (UGroomComponent* C : L) C->SetVisibility(C->GetName() == TEXT("Tuy") ? b : a); };
		Ekle([=, this] { Ben()->SetActorLocationAndRotation(FVector(1190, -520, 90), FRotator(0, 60, 0)); }, .5f); Ekle([=] { Yuz(62); }, 2.f, TEXT("sc_a_hepsi")); Ekle([=] { Tuyler(true, false); }, 2.f, TEXT("sc_b_tuysuz")); Ekle([=] { Tuyler(false, false); }, 2.f, TEXT("sc_c_sacsiz")); Ekle([=] { Tuyler(true, true); Kon(TEXT("r.Lumen.Reflections.Allow 0")); }, 2.f, TEXT("sc_d_yansimasiz")); Ekle([=] { Kon(TEXT("r.Lumen.Reflections.Allow 1")); Kon(TEXT("r.AntiAliasingMethod 2")); }, 2.f, TEXT("sc_e_taa")); Ekle([=] { Kon(TEXT("r.AntiAliasingMethod 4")); }, .5f);
		Ekle([=, this] { for (AOturmaYeri* Y : Yerler) if (Y->Rol == TEXT("yonetici")) { Y->Oturan = nullptr; OturHemen(Ben(), Y); break; } }, 1.2f); Ekle([=, this] { Ben()->Yap(2); }, .1f); for (int32 k = 0; k < 10; k++) Ekle([=] { Yuz(k % 2 ? 110 : 62); }, .7f, FString::Printf(TEXT("sc_g_%d"), k));
	}
	if (T == TEXT("ofiskum"))   // the specks beside a moving head under different settings: three pictures each
	{
		auto Kon = [this](const FString& S) { TArray<FString> L; S.ParseIntoArray(L, TEXT("|")); for (const FString& X : L) UKismetSystemLibrary::ExecuteConsoleCommand(this, X, this); }; auto Lamba = [this](bool b) { for (TActorIterator<AStaticMeshActor> I(GetWorld()); I; ++I) { const FString N = GetNameSafe(I->GetStaticMeshComponent()->GetStaticMesh()); if (N == TEXT("SM_panel") || N == TEXT("SM_sarkit")) I->GetStaticMeshComponent()->SetAffectDynamicIndirectLighting(b); } };
		struct FK { const TCHAR* Ad; const TCHAR* K; int32 L; }; static const FK A[] = { {TEXT("a_simdi"), TEXT(""), 1}, {TEXT("b_isin10"), TEXT("r.Lumen.ScreenProbeGather.MaxRayIntensity 10"), 1}, {TEXT("c_isin3"), TEXT("r.Lumen.ScreenProbeGather.MaxRayIntensity 3"), 1}, {TEXT("d_lambasiz"), TEXT("r.Lumen.ScreenProbeGather.MaxRayIntensity 40"), 0}, {TEXT("e_ikisi"), TEXT("r.Lumen.ScreenProbeGather.MaxRayIntensity 10"), 0} };
		Ekle([=, this] { Ben()->SetActorLocationAndRotation(FVector(1190, -520, 90), FRotator(0, 60, 0)); const FVector F = Ben()->GetActorForwardVector(), S = Ben()->GetActorRightVector(), H = Ben()->GetMesh()->GetBoneLocation("CC_Base_Head"); Gor(H + F * 62 + S * 31, H + FVector(0, 0, 2)); }, .5f);
		for (const FK& X : A) { const FK* P = &X; Ekle([=] { Kon(P->K); Lamba(P->L != 0); }, 2.f); for (int32 k = 0; k < 3; k++) { Ekle([=, this] { Ben()->Yap(0); Ben()->Yap(6); }, .1f); Ekle([] {}, 1.3f + k * .4f, FString::Printf(TEXT("ku_%s_%d"), P->Ad, k)); Ekle([=, this] { if (Ben()->Mesgul()) Ben()->Yap(0); }, .5f); } }
	}
	if (T == TEXT("ofiskalite"))   // the same two views under different settings: -Olc=name:cmd|cmd@name2:cmd
	{
		FString Li; FParse::Value(FCommandLine::Get(), TEXT("Olc="), Li, false); TArray<FString> Lz; Li.ParseIntoArray(Lz, TEXT("@")); TSharedRef<TPair<double, uint64>> Ba = MakeShared<TPair<double, uint64>>(); Ekle([=, this] { UKismetSystemLibrary::ExecuteConsoleCommand(this, TEXT("t.MaxFPS 0"), this); Ben()->SetActorLocationAndRotation(FVector(1190, -520, 90), FRotator(0, 60, 0)); }, 1.f);
		for (const FString& Z : Lz) { FString Ad, K; Z.Split(TEXT(":"), &Ad, &K); K = K.Replace(TEXT("="), TEXT(" ")); Ekle([=, this] { TArray<FString> L; K.ParseIntoArray(L, TEXT("|")); for (const FString& X : L) UKismetSystemLibrary::ExecuteConsoleCommand(this, X, this); }, .3f);
			for (int32 v = 0; v < 3; v++) { Ekle([=, this] { const FVector P = Ben()->GetActorLocation(); Donme = 0; if (v == 2) { bSabitKam = false; Pitch = -4; Boy = 170; Yaw = 150; Donme = 45; } else if (v) Gor(FVector(120, -480, 165), FVector(1500, -820, 95)); else Gor(P + FVector(75, 95, 66), P + FVector(0, 0, 55)); }, 2.5f); Ekle([=] { Ba->Key = FPlatformTime::Seconds(); Ba->Value = GFrameCounter; }, 2.f); Ekle([=] { const double S = FPlatformTime::Seconds() - Ba->Key; UE_LOG(LogTemp, Display, TEXT("DENEME kalite %s %s %.1f kare"), *Ad, v == 2 ? TEXT("donerken") : v ? TEXT("genel") : TEXT("yakin"), (GFrameCounter - Ba->Value) / S); }, .05f, FString::Printf(TEXT("kal_%d_%s"), v, *Ad)); } }
	}
	if (T == TEXT("ofiskam"))   // every chair, looked round from eight sides and three heights
	{
		TSharedRef<int32> Kt = MakeShared<int32>(0); TSharedRef<int32> Tp = MakeShared<int32>(0);
		for (int32 y = 0; y < Yerler.Num(); y++) { Ekle([=, this] { if (Yeri(Ben())) Kalk(Ben()); AOturmaYeri* Y = Yerler[y]; if (Y->Oturan) Y->Oturan = nullptr; Otur(Ben(), Y); }, .3f);
			for (int32 a = 0; a < 8; a++) for (int32 p = 0; p < 3; p++) { const bool Fo = p == 1 && Yerler[y]->Rol != TEXT("calisan"); Ekle([=, this] { Yaw = a * 45.f; Pitch = -40.f + 30.f * p; bIlkKare = true; }, .12f, Fo ? FString::Printf(TEXT("kam_%s_%d"), *Yerler[y]->Rol, a) : FString()); Ekle([=, this] { (*Tp)++; if (KamUzak < 74.f && !Ben()->IsHidden()) { (*Kt)++; UE_LOG(LogTemp, Display, TEXT("DENEME kafanin icinde: %s aci %d uzak %.0f"), *Yerler[y]->Rol, a * 45, KamUzak); } }, .02f); } }
		Ekle([=] { UE_LOG(LogTemp, Display, TEXT("DENEME %s: %d bakisin %d tanesi kafanin icinde"), *Kt ? TEXT("HATA") : TEXT("tamam"), *Tp, *Kt); }, .1f);
	}
	if (T == TEXT("ofisadim"))   // eight moments of one walk, seen from in front and from the side, then standing
	{
		for (int32 b = 0; b < 2; b++)
		{
			Ekle([=, this] { Ben()->SetActorLocation(FVector(1190, -250, 90)); Yaw = -90; Zorla = {1, 0}; }, 1.1f);
			for (int32 i = 0; i < 8; i++) Ekle([=, this] { const FVector P = Ben()->GetActorLocation(); Gor(b ? P + FVector(265, -8, 12) : P + FVector(40, -270, 12), P + FVector(0, b ? -8 : -14, -4)); }, .02f, FString::Printf(TEXT("adim_%d%d"), b, i)); Ekle([this] { Zorla = {0, 0}; }, 1.2f);
			Ekle([=, this] { const FVector P = Ben()->GetActorLocation(); Gor(P + FVector(b ? 265 : 40, b ? 0 : -270, 12), P + FVector(0, 0, -4)); }, .3f, FString::Printf(TEXT("adim_%d9_dur"), b));
		}
	}
	if (T == TEXT("ofisis"))   // everything she can do, standing and sitting, three moments each
	{
		auto Cek = [=, this](const TCHAR* O, int32 n, bool Ot, TArray<float> An, bool Son) { for (int32 k = 0; k < An.Num(); k++) Ekle([=, this] { const FVector P = Ben()->GetActorLocation(), F = Ben()->GetActorForwardVector(), S = Ben()->GetActorRightVector(); if (n == 9 && !Ot) Gor(P + S * 235 + F * 60 + FVector(0, 0, 20), P + F * 40 - FVector(0, 0, 8)); else Gor(P + F * (Ot ? 135 : 205) + S * (Ot ? 150 : 120) + FVector(0, 0, Ot ? 45 : 35), P + F * 10 + FVector(0, 0, Ot ? 10 : 8)); }, An[k], FString::Printf(TEXT("is_%s%d_%d"), O, n, k)); };
		Ekle([=, this] { Ben()->SetActorLocationAndRotation(FVector(1190, -520, 90), FRotator(0, 60, 0)); }, 1.f);
		for (int32 n = 1; n <= 9; n++) { Ekle([=, this] { if (n == 9) { Ben()->SetActorLocation(FVector(200, -560, 90)); Cicege(Ben()); } Ben()->Yap(n); }, .4f); Cek(TEXT("a"), n, false, n == 1 ? TArray<float>{1.2f, 2.2f, 1.2f} : n == 3 ? TArray<float>{3.5f, 3.f, 3.f} : n == 9 ? TArray<float>{1.f, 2.f, 1.6f} : TArray<float>{1.f, 1.5f, 1.5f}, true); Ekle([=, this] { if (Ben()->Mesgul()) Ben()->Yap(0); }, .7f); }
		Ekle([=, this] { OturHemen(Ben(), Yerler[0]->Oturan ? Yerler[4] : Yerler[0]); for (AOturmaYeri* Y : Yerler) if (Y->Rol == TEXT("yonetici") && Yeri(Ben()) != Y) { Yeri(Ben())->Oturan = nullptr; OturHemen(Ben(), Y); break; } }, .8f);
		for (int32 n = 1; n <= 6; n++) { Ekle([=, this] { Ben()->Yap(n); }, .4f); Cek(TEXT("b"), n, true, n == 1 ? TArray<float>{1.2f, 2.2f, 1.2f} : TArray<float>{1.f, 1.f, 1.2f}, true); Ekle([=, this] { if (Ben()->Mesgul()) Ben()->Yap(0); }, .7f); }
	}
	if (T == TEXT("ofisotur"))   // really sitting down and getting up, moment by moment
	{
		auto Yan = [=, this] { AOturmaYeri* Y = Yerler[0]; for (AOturmaYeri* Q : Yerler) if (Q->Rol == TEXT("calisan") && FVector::Dist2D(Q->GetActorLocation(), FVector(990, -560, 0)) < FVector::Dist2D(Y->GetActorLocation(), FVector(990, -560, 0))) Y = Q; const FVector P = Y->GetActorLocation() + FVector(0, 0, 95), F = Y->GetActorForwardVector(), S = Y->GetActorRightVector(); Gor(P + S * 250 + F * 60 + FVector(0, 0, 25), P - F * 15 - FVector(0, 0, 8)); return Y; };
		Ekle([=, this] { AOturmaYeri* Y = Yan(); const FVector P = Y->GetActorLocation() + Y->GetActorRightVector() * -95; Ben()->SetActorLocationAndRotation(FVector(P.X, P.Y, 90), Y->GetActorRotation()); }, .8f); Ekle([=, this] { Otur(Ben(), Yan()); }, .02f);
		for (int32 k = 0; k < 12; k++) Ekle([] {}, .30f, FString::Printf(TEXT("ot_a%02d"), k)); Ekle([=, this] { Bak(TEXT("oturdu, masaya yaklasti"), !Gecste(Ben()) && Yeri(Ben()) && Yeri(Ben())->Geri < 1); }, 1.4f); Ekle([=, this] { Bak(TEXT("yazmaya basladi"), !Gecste(Ben()) && Yeri(Ben()) && Ben()->bOturur()); Kalk(Ben()); }, .02f);
		for (int32 k = 0; k < 12; k++) Ekle([] {}, .27f, FString::Printf(TEXT("ot_b%02d"), k)); Ekle([=, this] { Bak(TEXT("kalkti"), !Yeri(Ben()) && !Ben()->bOturur()); Yaw = 90; }, 1.f); Ekle([=, this] { const AOturmaYeri* Y = Yan(); Yaw = (Y->GetActorRightVector()).Rotation().Yaw; Zorla = {1, 0}; }, 1.6f); Ekle([=, this] { Zorla = {0, 0}; Bak(TEXT("sandalyenin yanindan yuruyup cikti"), FVector::Dist2D(Ben()->GetActorLocation(), Yan()->GetActorLocation()) > 100); }, 1.5f, TEXT("ot_c")); Ekle([=, this] { Bak(TEXT("sandalye yerine dondu"), Yan()->Geri < 1); }, .1f);
	}
	if (T == TEXT("ofistus"))
	{
		auto Tus = [](FKey K, bool Bas) { FSlateApplication& S = FSlateApplication::Get(); const FKeyEvent E(K, FModifierKeysState(), 0, false, 0, 0); if (Bas) S.ProcessKeyDownEvent(E); else S.ProcessKeyUpEvent(E); };
		TSharedRef<FVector> Ilk = MakeShared<FVector>(); Ekle([=, this] { FSlateApplication::Get().SetAllUserFocusToGameViewport(); *Ilk = Ben()->GetActorLocation(); Tus(EKeys::W, true); }, 1.5f); Ekle([=, this] { Tus(EKeys::W, false); Bak(TEXT("W tusu yurutur"), FVector::Dist(*Ilk, Ben()->GetActorLocation()) > 90); }, .8f, TEXT("tus_yazi"));
		Ekle([=, this] { *Ilk = Ben()->GetActorLocation(); Tus(EKeys::Right, true); }, 1.f); Ekle([=, this] { Tus(EKeys::Right, false); Bak(TEXT("sag ok yurutur"), FVector::Dist(*Ilk, Ben()->GetActorLocation()) > 40); Tus(EKeys::Tab, true); Tus(EKeys::Tab, false); }, .8f); Ekle([=, this] { Bak(TEXT("Tab kisi degistirir"), Secili == 1); Tus(EKeys::E, true); Tus(EKeys::E, false); }, 4.2f, TEXT("tus_kalk")); Ekle([=, this] { Tus(EKeys::One, true); Tus(EKeys::One, false); }, 1.4f, TEXT("tus_bir")); Ekle([=, this] { Bak(TEXT("1 kahve icirir"), Ben()->Mesgul()); Tus(EKeys::One, true); Tus(EKeys::One, false); }, .6f); Ekle([=, this] { Bak(TEXT("tekrar 1 birakir"), !Ben()->Mesgul()); Tus(EKeys::V, true); Tus(EKeys::V, false); }, .2f); Ekle([=, this] { Bak(TEXT("V yuruyusu degistirir"), Ben()->Yuruyus == 1); }, .1f); Ekle([=, this] { Bak(TEXT("E kaldirir"), !Yeri(Ben())); Tus(EKeys::E, true); Tus(EKeys::E, false); }, 5.5f, TEXT("tus_otur")); Ekle([=, this] { Bak(TEXT("E oturtur"), Yeri(Ben()) != nullptr); Tus(EKeys::C, true); Tus(EKeys::C, false); }, 3.f);
	}
	if (T == TEXT("ofisyuru"))
	{
		auto Git = [this](FVector2D H) { if (ACalisan* C = Ben()) { const FVector2D D = H - FVector2D(C->GetActorLocation()); Yaw = FMath::RadiansToDegrees(FMath::Atan2(D.Y, D.X)); Zorla = FVector2D(1, 0); } }; auto Vardi = [this](FVector2D H, float U) { return Ben() && FVector2D::Distance(H, FVector2D(Ben()->GetActorLocation())) < U; };
		Ekle([] {}, .5f, TEXT("yuru_0")); Ekle([=] { Git({1130, -430}); }, 1.6f, TEXT("yuru_1")); Ekle([=] { Git({1190, -1030}); }, 6.6f, TEXT("yuru_2")); Ekle([=, this] { Zorla = {0, 0}; Bak(TEXT("masalarin arasindan gecer"), Ben()->GetActorLocation().Y < -930); }, .8f, TEXT("yuru_dur"));
		Ekle([=] { Git({1290, -1060}); }, 1.3f); Ekle([=] { Git({1290, -1200}); }, 1.9f, TEXT("yuru_kapi")); Ekle([=, this] { Zorla = {0, 0}; Bak(TEXT("yonetici kapisindan girer"), Ben()->GetActorLocation().Y < -1130); }, .4f);
		Ekle([=] { Git({1390, -1300}); }, 1.6f); Ekle([=] { Git({1390, -1450}); }, 1.7f); Ekle([=] { Git({1290, -1470}); }, 1.f); Ekle([=, this] { Zorla = {0, 0}; AOturmaYeri* Y = YakinBos(Ben()); Bak(TEXT("bos sandalyeyi bulur"), Y && Y->Rol == TEXT("yonetici")); if (Y) Otur(Ben(), Y); }, 5.8f, TEXT("yuru_otur"));
		Ekle([=, this] { Bak(TEXT("oturur"), Yeri(Ben()) != nullptr); Kalk(Ben()); }, 4.6f, TEXT("yuru_kalk")); Ekle([=, this] { FCollisionQueryParams Q(NAME_None, false, Ben()); Bak(TEXT("kalkinca bir seye girmez"), !Yeri(Ben()) && !GetWorld()->OverlapBlockingTestByChannel(Ben()->GetActorLocation(), FQuat::Identity, ECC_Pawn, FCollisionShape::MakeCapsule(26, 84), Q)); }, .2f);
		Ekle([=] { Git({1390, -2200}); }, 3.f); Ekle([=, this] { Zorla = {0, 0}; Bak(TEXT("camdan disari cikmaz"), Ben()->GetActorLocation().Y > -1600 && Ben()->GetActorLocation().Z > 50); const ACalisan* E = Ben(); Degis(); Bak(TEXT("kisi degistirir"), Ben() != E && Yeri(Ben()) != nullptr); }, 1.6f, TEXT("yuru_degis")); Ekle([=, this] { Bak(TEXT("oturan yerinde kalir"), Yeri(Ben()) && FVector::Dist(Ben()->GetActorLocation(), Yeri(Ben())->GetActorLocation() + FVector(0, 0, 88)) < 2.f); Kalk(Ben()); }, 4.6f, TEXT("yuru_oteki")); Ekle([=, this] { Bak(TEXT("oteki de kalkar, yere basar"), !Yeri(Ben()) && FMath::Abs(Ben()->GetActorLocation().Z - 90) < 6.f && !Gecste(Ben())); }, .2f);
	}
}
void AOfisKontrol::TurYuru(float Dt)
{
	if (Adim >= Adimlar.Num()) { UE_LOG(LogTemp, Display, TEXT("DENEME bitti %d, ortalama kare %.1f"), Adimlar.Num(), GAverageFPS); bTur = false; UKismetSystemLibrary::QuitGame(this, this, EQuitPreference::Quit, false); return; }
	FAdim& A = Adimlar[Adim]; if (Evre == 0) { A.Is(); Kalan = A.Bekle; Evre = 1; return; } Kalan -= Dt; if (Kalan > 0) return;
	if (Evre == 1 && !A.Foto.IsEmpty()) { FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir() / TEXT("Deneme") / A.Foto + TEXT(".png"), true, false); Kalan = .1f; Evre = 2; return; } Adim++; Evre = 0;
}
