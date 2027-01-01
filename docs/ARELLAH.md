# Arellah: neyi nasıl yaptık, nereden devam edeceğiz

Son güncelleme: 1 Ocak 2027. Branch: `feat/arellah` (`feat/office-3d` üzerinden açıldı).

Bu dosya kararları ve kalınan yeri anlatır. Betiklerin teknik ayrıntısı [scripts/blender/arellah/README.md](../scripts/blender/arellah/README.md) içinde.

## Kısaca

Çalışanlarını **Arellah** modeli üzerine kurduğumuz, gerçekçi bir ofis oyunu yapıyoruz. Oyun **Unreal Engine 5.9** ile, Mac'te, ayrı bir pencerede çalışıyor. Piksel ofisin kendisi (`web/`, `src/`) değiştirilmedi; oyun henüz ona bağlı değil.

## Yol haritası

| Adım | Durum |
|---|---|
| 1. Çalışan oluşturma ekranı: isim, yüz, saç, kaş, göz, kıyafet, ayakkabı ve renkleri | Bitti |
| 2. Basit ofis: patron odası, yönetici odası, ana ofis, mutfak, dinlenme, toplantı | Bitti |
| 3. Performans | Bitti, dokuz kişiyle saniyede yaklaşık 20-28 kare |
| Hareketler ve mimikler | Bitti, 1 Ocak 2027'de beğenildi |
| 4. Piksel ofisi oyuna bağlamak | Başlamadı. **Önce nasıl olacağı birlikte konuşulacak** |
| 5. Erkek çalışanlar | En sona bırakıldı, ilk sürümde yalnızca kadınlar var |

## Verilen kararlar

| Karar | Neden |
|---|---|
| Karakterlerde Arellah | Sıfırdan modelleme ve MakeHuman denemelerinden belirgin biçimde güzel |
| Tarayıcı yerine Unreal | Görüntü kalitesi. Kolay açılmanın kaybı sorun görülmedi |
| Kıyafetler plazaya uygun ve şık | İlk, günlük kombinler ofise uygun bulunmadı |
| Her parça ayrı giyilir, rengi ayrı değişir | Kullanıcı özellikle istedi |
| Saç tel tel | Parça parça saç "kalıp gibi", "yağlı gibi" duruyordu |
| Hareketler kadınsı: küçük, dirsekler bedene yakın | Hazır kahkaha, alkış, selam ve onaylama erkeksi bulundu, elle yapıldı |
| Erkeksi duran hazır kayıt zorlanmaz, hareket elle yapılır | Gerçek klavye, fare ve fincan ölçüsüne ancak böyle oturdu |
| Çalışanın hangi yapay zekâ modelini kullanacağı şimdilik yok | Entegrasyonla birlikte düşünülecek |
| Asıl ofise dokunulmaz | Oyun ayrı bir klasörde |
| Model, Mixamo dosyaları ve dokular repoya girmez | Kişisel kullanım için indirildiler, repo herkese açık |

## Oyunda ne var

`~/Documents/Arellah/` içindeki `Çalışan Oluştur.command` ve `Ofis.command` dosyalarına çift tıklanır. Çıkış Cmd + Q.

| Tuş | İş |
|---|---|
| WASD, Shift, fare | Yürü, hızlan, bak |
| E | Otur, kalk |
| V | Yürüyüş: günlük, catwalk, manken |
| 1-9 ayakta | Kahve, kahkaha, telefon, mesaj, tablet, selam, düşün, esne, çiçek sula |
| 1-6 otururken | Kahve, kahkaha, alkış, onayla, sohbet, toplantı |
| 0 | Hareketi bırak |
| Q | Görüntü: net, hızlı |
| Tab, C | Kişi değiştir, çalışan oluştur |

## Kod nerede

Hepsi `scripts/blender/arellah/` altında:

- `terzi/`: kıyafetler, ayakkabılar ve 12 saç modeli
- `motion/`: Mixamo uyarlaması, yürüyüşler, elle yapılan hareketler (`elle.py`)
- `ofis3/`: bina, mobilya ve elde tutulan eşyalar
- `unreal/`: Blender'dan dışa aktarma; `unreal/arac/` Unreal'ı yöneten araçlar; `unreal/oyun/` oyunun C++ kodu

`unreal/arac/` ile `unreal/oyun/` birer **kopyadır**. Çalışan hâlleri `~/Documents/Arellah/unreal/` içinde; orada değişiklik yapınca buraya da kopyalanmalı.

## Repoda olmayanlar

Model, dokular, Mixamo kayıtları, `.blend` dosyaları ve Unreal'ın `Content` klasörü yalnızca `~/Documents/Arellah/` içinde. **Bu klasör olmadan repodaki kod tek başına çalışmaz ve klasörün yedeği yok.**

## Öğrenilenler

- **Kumlu görüntü:** oyun ekranın çözünürlüğünün çok altında çiziliyordu, kenar yumuşatması eski tipti. Şimdi 2560×1600 pencere, TSR ve %50 çizim var. Işık kalitesini düşürmek tavanı kumlandırıyor, ona dokunma.
- **Ağız:** yüz şekli tek başına yetmiyor, çene kemiği de dönmeli; yoksa alt dişler yerinde kalıyor.
- **Saç kaybolması:** öne veya arkaya çok eğilince saç çizilmiyordu, sınırı büyütülünce düzeldi.
- **Hareket sonrası mutlaka yakından bak:** `tur.sh ofisyuz` yüzleri ve elleri, `ofisis` bütün hareketleri, `ofistus` tuşları, `ofisyuru` ve `ofisotur` yürüme ile oturmayı dener.
- Unreal'ı kapatmadan önce kaydet. Fansız Mac ısınıyor, oyun 30 kareye sınırlı.

## Bilinen kusurlar

- Kırmızı elbisede öne eğilince omuz kenarından ten taşıyor.
- Gömlek, tişört ve yelekte koltuk altı kırışık; ceketin arkası sandalyeden geçiyor.
- Düz ayakkabıyla otururken ayaklar yere tam değmiyor.
- Otururken kahkahada masaya fazla eğiliyor.
- Patron koltuğunda kimse oturmuyor.
- Hızlı hareketlerde tavanda tek tük parlak nokta görülebiliyor.

## Önceki aşama: tarayıcı denemesi

Aşağısı 31 Aralık 2026'daki tarayıcı denemesinin kaydıdır. Kodu duruyor (`web/`, `office/`, `look/`, `arellah/`), ama artık o yoldan devam edilmiyor.

### Neyi nasıl yaptık

1. **Kıyafet.** Blender'da kendi bedeninden kesildi, kumaş simülasyonuyla üstüne oturtuldu; kemer, cep, dikiş ve doku sonra eklendi. Kod: `arellah/real1.py`, `arellah/detail.py`.
2. **Hareket.** Mixamo kayıtları onun iskeletine uyarlandı. Yürüyüş geriye yaslı duruyordu, 8 derece öne eğim verilince düzeldi. Beş kayıt var: yürüme, bekleme, oturma, yazı yazma, konuşma. Kod: `motion/retarget.py`.
3. **Renk.** Saç, kaş ve göz rengi birbirinden bağımsız değişiyor. Kod: `look/colour.py`.
4. **Tarayıcı.** Model hafifletildi, kumaş ayrıntısı resme çevrildi, tek bir `.glb` dosyası olarak dışa aktarıldı (şimdi 10,9 MB). Kod: `web/export.py`, test sayfası `web/index.html`.
5. **Dört farklı kadın.** Aynı modelin başı uzayda bükülerek farklı yüzler çıkıyor, ten, saç ve göz rengi de değişiyor. Dosya büyümüyor. Kod: `web/faces.js`.
6. **Ofiste.** Kopyadaki deneme çalışanı Elif bu modeli kullanıyor. Ofis kendi görünmez bedenini hesaplıyor, Arellah'ın iskeleti onu izliyor. "Ofise gir" ile Elif olarak gezilebiliyor. Kod: `office/arellah.js`, `office/setup.sh`.
7. **Mimik ve konuşma.** Sekiz ifade var. Yazılan cümleyi bilgisayarın kendi Türkçe sesiyle söylüyor, ağzı harflere göre şekil alıyor. Kod: `office/talk.js`.
8. **Diş ve ifade düzeltmesi.** Dolgun dudak ayarı dişleri de uzatıyordu; dişler artık ayrı bükülüyor, küçültüldü, ağzın içi arkaya doğru kararıyor. "Gül" ve "Kız" yumuşatıldı.

### Nasıl çalıştırılır

Ofisin kopyası (`scripts/blender/arellah/office/setup.sh` kopyayı yeniden kurar):

```bash
bash scripts/blender/arellah/office/setup.sh
```

```bash
cd ~/Documents/Arellah/ofis && PIXEL_OFFICE_HOME=~/Documents/Arellah/ofis-veri node bin/pixel-office.js --global --no-open --port 4799
```

Adres: `http://localhost:4799/?view=3d`. **Ofise gir**: Elif olarak gez. **M**: Mixamo ile ofisin hareketi arasında geç. **🎭 Yüz ve konuşma**: ifadeler ve cümle söyletme.

Dört kadının test sayfası, `http://localhost:4810`:

```bash
cd ~/Documents/Arellah/tarayici && python3 -m http.server 4810 --bind 127.0.0.1
```

- Kopyadaki çalışanlara mesaj yazmak onları gerçekten çalıştırır ve kullanım hakkından harcar.
- Asıl ofis 4747 portunda çalışır, ona dokunulmaz.
