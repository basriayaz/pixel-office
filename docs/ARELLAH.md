# Arellah: neyi nasıl yaptık, nereden devam edeceğiz

Son güncelleme: 31 Aralık 2026. Branch: `feat/arellah` (`feat/office-3d` üzerinden açıldı).

Bu dosya kararları ve kalınan yeri anlatır. Betiklerin teknik ayrıntısı [scripts/blender/arellah/README.md](../scripts/blender/arellah/README.md) içinde.

## Kısaca

3D ofisin çalışanlarını, hazır ve kaliteli bir model olan **Arellah** üzerine kuruyoruz. Şu an **deneme aşamasındayız**: amaç, bu modelle neler yapılabildiğini görmek. Ofisin kendisi (`web/`, `src/`) Arellah için değiştirilmedi; her şey ofisin ayrı bir kopyasında çalışıyor.

## Verilen kararlar

| Karar | Neden |
|---|---|
| Karakterlerde Arellah ile devam | Önceki yöntemlerden (sıfırdan modelleme, MakeHuman bedeni ve üzerine dikilen kıyafet) belirgin biçimde daha güzel. MakeHuman'da beden iyiydi, kıyafet giydirince bozuluyordu. |
| Güzelliği korumak önce gelir | Bol ve düz kıyafet beğenilmedi, Arellah'ın güzelliğini kaybettirdi. Üste oturan tişört ile cepli, dikişli kot kaldı. |
| Yürüme ve bekleme Mixamo'dan | Kopyada ikisi karşılaştırılabilir hâle getirildi, Mixamo seçildi. |
| Oturma, yazı yazma, koşma, zıplama, eğilme ofisin kendi hareketi | Masaya, sandalyeye ve klavyeye göre ayarlı. Mixamo'nun yazı yazmasında eller masanın üstünde kalıyordu. |
| Asıl ofise dokunulmaz | Denemeler `~/Documents/Arellah/ofis` kopyasında yapılır. Ofisin çizimleri ve mobilyası da yeniden çizilmez. |
| Modeli hafifletmek sonraya | Önce neler yapılabildiğini görüyoruz. |
| Çalışana gerçek iş verme sonraya | Önce karakterin kendisi. |
| Tarayıcıda devam | Unreal'da ayrı bir oyun fikri konuşuldu, şimdilik fikir olarak bırakıldı (aşağıda). |
| Model ve hareket dosyaları repoya girmez | Kişisel kullanım için indirildiler. |

## Neyi nasıl yaptık

1. **Kıyafet.** Blender'da kendi bedeninden kesildi, kumaş simülasyonuyla üstüne oturtuldu; kemer, cep, dikiş ve doku sonra eklendi. Kod: `arellah/real1.py`, `arellah/detail.py`.
2. **Hareket.** Mixamo kayıtları onun iskeletine uyarlandı. Yürüyüş geriye yaslı duruyordu, 8 derece öne eğim verilince düzeldi. Beş kayıt var: yürüme, bekleme, oturma, yazı yazma, konuşma. Kod: `motion/retarget.py`.
3. **Renk.** Saç, kaş ve göz rengi birbirinden bağımsız değişiyor. Kod: `look/colour.py`.
4. **Tarayıcı.** Model hafifletildi, kumaş ayrıntısı resme çevrildi, tek bir `.glb` dosyası olarak dışa aktarıldı (şimdi 10,9 MB). Kod: `web/export.py`, test sayfası `web/index.html`.
5. **Dört farklı kadın.** Aynı modelin başı uzayda bükülerek farklı yüzler çıkıyor, ten, saç ve göz rengi de değişiyor. Dosya büyümüyor. Kod: `web/faces.js`.
6. **Ofiste.** Kopyadaki deneme çalışanı Elif bu modeli kullanıyor. Ofis kendi görünmez bedenini hesaplıyor, Arellah'ın iskeleti onu izliyor. "Ofise gir" ile Elif olarak gezilebiliyor. Kod: `office/arellah.js`, `office/setup.sh`.
7. **Mimik ve konuşma.** Sekiz ifade var. Yazılan cümleyi bilgisayarın kendi Türkçe sesiyle söylüyor, ağzı harflere göre şekil alıyor. Kod: `office/talk.js`.
8. **Diş ve ifade düzeltmesi.** Dolgun dudak ayarı dişleri de uzatıyordu; dişler artık ayrı bükülüyor, küçültüldü, ağzın içi arkaya doğru kararıyor. "Gül" ve "Kız" yumuşatıldı.

## Nasıl çalıştırılır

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

## Repoda olmayanlar

Hepsi yalnızca `~/Documents/Arellah/` klasöründe. **Bu klasör olmadan repodaki kod tek başına çalışmaz ve klasörün yedeği yok.**

- `Arellah.blend`: kıyafeti ve hareketleriyle bitmiş sahne
- `kaynak/`: indirilen model ve Mixamo dosyaları
- `yapim/`: ara çalışma dosyaları
- `tarayici/`: `arellah.glb` ve test sayfası
- `ofis/`, `ofis-veri/`: ofisin kopyası ve deneme çalışanları (Elif, Mert, Selin)

## Bilinen kusurlar

- Kollarını kavuşturunca tişörtün omuz dikişinde küçük bir açıklık oluşuyor.
- Ağzı çok açılınca ("Şaşır") sol köşede, çok yakından, koyu bir diş izi görünüyor.
- Diş düzeltmesi öbür üç kadına da uygulanıyor, ama onlarda tek tek kontrol edilmedi.
- Saçta yakından bakınca ince açık renk çizgiler görülebiliyor.
- Konuşurken elleri oynamıyor. Mixamo'nun konuşma hareketi fazla teatral, bu yüzden kullanılmıyor.
- Yakından bakınca kol uçları tırtıklı, kemerin üst kenarı pürüzlü.
- Mixamo yürüyüşünde dizler hâlâ biraz bükük.
- Ses, bilgisayarın kendi sesi olduğu için robotik gelebilir.
- **Hız:** Elif bir karenin çizimine yaklaşık 4 ms ekliyor. Üç kişilik ofis 60 kare/sn sınırında. Birkaç Arellah daha eklemeden önce hafif bir kopya gerekecek.

## Sırada ne var

Karakterle ilgili henüz denenmeyenler. Sıra kesinleşmedi, öneri ilk maddeden başlamak:

1. **Farklı kıyafet:** önce gömlek ve kumaş pantolon, sonra etek ve ceket
2. **Farklı saç modeli:** uzun açık saç, topuz, kısa kesim
3. **Konuşurken el hareketleri**
4. **Vücut tipi ve yaş**
5. **Erkek karakter:** aynı kalitede ayrı bir model bulmak gerekiyor

Daha sonrası: modeli hafifletme, çalışana iş verip cevabını sesli söyletme, Arellah'ı asıl ofise taşıma.

## Bekleyen fikir: Unreal'da ayrı bir oyun

Kolay açılmanın ve şimdiki 3D ofisin kaybı sorun görülmedi. Çalışanlar yine bilgisayarda gerçek iş yapabilir; oyun, arkadaki ofis programına bağlanan yeni bir ekran olur. Denemenin yapılacağı Mac küçük bir sahne için yeterli görünüyor. En olası engel Xcode: Unreal 5.8 belgeleri 26.1.1 sürümünü öneriyor, kurulu olan 27.0. Bu fikre dönülürse ilk iş boş bir projeyi derlemek olmalı.
