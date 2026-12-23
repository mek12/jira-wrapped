---
name: jira-yil-ozeti
description: Kişinin kendi Jira verisinden paylaşılabilir bir yıl sonu özeti, kısa bir video ve ünvan hazırlar. "Jira yıl özetimi çıkar", "Jira'da yılım nasıl geçti", "Jira year in review", "my Jira recap" gibi isteklerde kullan. Tek bir Jira işini aramak ya da güncellemek için kullanma.
---

# Jira yıl özeti

Kişinin bir yılda tamamladığı Jira işlerinden kaydırmalı bir özet sayfası ve kısa bir video üret: toplam iş, iş bitirdiği aylar, en yoğun ayı, konuları, en uzun ve en hızlı işi, çalışma karakteri ve yaptığı işlere dayanan bir ünvan. Kişinin yazdığı dilde konuş. Sayfa Türkçe (`tr`) ve İngilizce (`en`) olabilir.

Jira'dan yalnızca oku. Hiçbir işi oluşturma, düzenleme, taşıma ya da yorumlama.

## 1. Bağlantıyı kontrol et

Atlassian (Jira) araçların yoksa dur. Kişiden Claude ayarlarındaki bağlayıcılar bölümünden **Atlassian** bağlayıcısını eklemesini iste. Şirket hesabında bunu bir yöneticinin açması gerekebilir. Veri uydurma. Kişi yalnızca örnek görmek isterse `examples/` içindeki dosyaları kullan.

## 2. Kişiyi ve siteyi bul

- Adı, gelen işlerdeki `assignee.displayName` alanından al. `atlassianUserInfo` yalnızca hesap kimliği verebilir. Sayfada tek bir ad kullan, soyadı yazma. Birden fazla ön adı varsa ve hangisini kullandığını bilmiyorsan sor.
- `getAccessibleAtlassianResources` ile `cloudId` değerini al. Birden fazla Jira sitesi varsa hangisi olduğunu sor.
- Yıl söylenmediyse içinde bulunulan yılı al. Ocak ayındaysan bir önceki yılı al.

## 3. Tamamlanan işleri çek

`searchJiraIssuesUsingJql` aracıyla iki sorgu çalıştır (2026 örneği). İlki asıl sorgudur:

```
assignee = currentUser() AND resolved >= "2026-01-01" AND resolved < "2027-01-01" ORDER BY key ASC
```

İkincisi, bitmiş ama Jira'nın çözüm tarihi yazmadığı işleri yakalar:

```
assignee = currentUser() AND statusCategory = Done AND resolved IS EMPTY AND statusCategoryChangedDate >= "2026-01-01" AND statusCategoryChangedDate < "2027-01-01" ORDER BY key ASC
```

- Yalnızca şu alanları iste: `summary`, `issuetype`, `labels`, `components`, `resolution`, `created`, `resolutiondate`, `statuscategorychangedate`.
- `view` parametresi varsa `evidence` seç, yoksa çözüm tarihi gelmeyebilir. `searchResultMode` parametresi varsa ilk sayfada `all` seç ve `totalCount` ile okuduğun iş sayısını karşılaştır.
- Yanıt uzun olabilir. Araç sonucu bir dosyaya kaydedildiyse o dosyayı bir script ile oku.
- `maxResults` değerini 100 yap. Yanıtta `pageInfo.hasNextPage` doğruysa `endCursor` değerini `nextPageToken` olarak verip devam et.
- Tam 100 sonuç geldi ama sayfa bilgisi yoksa ya da sonraki sayfa hata verirse aynı sorguyu ay ay çalıştır. Bir ay da 100 sonuç verirse o ayı ikiye böl. Aynı işin iki kez gelmesi sorun değil, script anahtara göre teke indirir.
- İkinci sorgu hata verirse atla ve ilkiyle devam et. İkisi de boşsa kişiye söyle, sayfa üretme.
- Listeyi eksik bıraktıysan bunu kişiye söyle. Eksik sayıyı tam sayı gibi sunma.

Tamamlanma tarihi `resolutiondate`, o boşsa `statuscategorychangedate` olur. Çözümü "Won't Do", "Duplicate", "Cannot Reproduce" ya da bunların çevirisi olan işleri alma.

## 4. Konulara ayır

İş başlıklarını, etiketleri ve bileşenleri okuyup 4 ile 7 arasında konu belirle ve her işi bir konuya koy. Başlığı tek başına anlaşılmayan alt görevlerin üst işine (`parent`) bak. Konu, işin uzmanlık alanını söylemeli: "Arama sıralaması", "Ödeme altyapısı", "Test otomasyonu". "Hata", "Görev" ya da "Diğer" gibi adlar bir şey anlatmaz. "Diğer" yalnızca gerçekten sığmayan az sayıda iş içindir.

`isler.tsv` dosyasını sekmeyle ayrılmış dört sütunla yaz: anahtar, açılış zamanı (`created`), tamamlanma zamanı, konu. Zamanları Jira'nın verdiği gibi saatiyle yaz. Saat `Z` ya da `+0000` ile bitiyorsa önce kişinin yerel saatine çevir. İş başlıklarını dosyaya yazma.

```
ABC-12	2026-02-26T10:15	2026-03-04T16:40	Ödeme altyapısı
ABC-15	2026-03-09T09:02	2026-03-09T11:30	Mutabakat
```

## 5. Ünvanı ver

Ünvan, kişinin en çok iş tamamladığı bir ya da iki konuya dayanmalı ve başka birine aynen verilemeyecek kadar özgül olmalı. 2 ile 4 kelime, en fazla 48 karakter.

| İşlerin çoğu | Örnek ünvan |
| --- | --- |
| Öneri ve sıralama modelleri | Öneri Sistemleri Mimarı |
| Ödeme ve mutabakat | Ödeme Akışlarının Bekçisi |
| CI/CD, sürüm, altyapı | Kesintisiz Yayın Ustası |
| Hata çözümü, eski kod | Eski Kod Arkeoloğu |
| Tasarım sistemi, arayüz | Piksel Düzeninin Mimarı |
| Müşteri talepleri | Çıkmaz Talep Çözücüsü |
| Analiz, planlama, koordinasyon | Belirsizlik Tercümanı |

Tablo yalnızca tonu gösterir, oradan seçmek zorunda değilsin. Ünvan övücü ve hafif esprili olsun, alay etmesin. Kıdem ya da gerçek bir görev unvanı iddia etmesin ("CTO", "Kıdemli Müdür" olmaz).

`reason` alanına ünvanın nedenini veriye dayanarak tek cümleyle yaz (en fazla 180 karakter). Cümledeki sayılar script çıktısıyla aynı olmalı.

## 6. Gizlilik

Sayfa sosyal medyada paylaşılacak. Konu adlarında, ünvanda ve gerekçede müşteri, şirket, proje kod adı, kişi adı, iş anahtarı ya da açıklanmamış ürün bilgisi geçmesin. Emin olamadığın adı genelleştir: "Acme ödeme entegrasyonu" yerine "Ödeme entegrasyonu".

## 7. Sayfayı üret

`profil.json` yaz:

```json
{"name": "Deniz", "year": 2026, "asOf": "2026-12-23", "lang": "tr",
 "title": "Ödeme Akışlarının Bekçisi",
 "reason": "Tamamladığın 142 işin 59'u ödeme altyapısı içindi."}
```

`asOf` verinin çekildiği gündür. Geçmiş bir yıl için o yılın 31 Aralık gününü yaz. Ardından bu skill'in klasöründeki script'i çalıştır:

```
python3 scripts/build.py isler.tsv profil.json jira-yil-ozeti.html
```

Script sayıları kendisi hesaplar ve ekrana basar. Gerekçedeki sayı farklıysa `profil.json` dosyasını düzeltip yeniden çalıştır. HTML'i elle yazma ya da değiştirme.

### En uzun işi kontrol et

Script en uzun süren üç işi anahtarıyla ekrana basar. Eski işler bazen bir temizlikte topluca kapatılır ve gerçek olmayan bir süre gösterir. İlk sıradaki işin durum geçmişine bak (`getJiraIssue` ile `changelog` ya da `listJiraIssueChangelogs`). Tüm işlerin geçmişini çekme, yanıt çok büyür.

Şunlardan biri doğruysa o satırın açılış zamanını `-` yap, script'i yeniden çalıştır ve yeni birinci işe bak:

- İş doğrudan Backlog, To Do ya da bekleme durumundan kapatılmış.
- İşi kişinin kendisi değil, başkası kapatmış.
- İş kapanmadan önce aylarca beklemeye alınmış.

Geçmişe erişemiyorsan bunu kişiye söyle ve sürenin açılıştan kapanışa hesaplandığını belirt.

Script 10 dakikadan kısa süren işleri en hızlı bitiriş saymaz, çünkü bunlar genellikle bittikten sonra kaydedilir. Veri yetersizse en uzun iş, en hızlı bitiriş ya da çalışma karakteri ekranını kendisi çıkarır. Bu durumda eksik ekranı uydurma.

## 8. Videoyu üret

Kişi istemese de videoyu dene:

```
python3 scripts/video.py jira-yil-ozeti.html jira-yil-ozeti.mp4
```

Script Chrome, playwright ve ffmpeg ister ve yaklaşık bir dakika sürer. "VİDEO ÜRETİLEMEDİ" derse kurulumla uğraşma. Aynı videoyu kişi, sayfanın son ekranındaki **Videoyu kaydet** düğmesiyle kendi tarayıcısında üretebilir.

Video yaklaşık 58 saniye, 1080 × 1350 ve sessizdir.

## 9. Teslim et

- `jira-yil-ozeti.html` dosyasını, üretildiyse videoyu da ver.
- Görseli ya da videoyu kaydetmek için HTML dosyasını indirip Chrome veya Safari ile açmasını ve son ekrana gitmesini söyle. Video kaydı sürerken sekme açık kalmalı.
- Yanıtında ünvanı, toplam işi ve en yoğun ayı yaz.
- Sayıların işin tamamlandığı tarihe dayandığını söyle. Boş görünen bir ay, o ay çalışılmadığı anlamına gelmez, yalnızca o ay kapatılan iş yoktur.
- Paylaşmadan önce konu adlarına göz atmasını iste. Ünvanı ya da konu adlarını beğenmezse değiştirip yeniden üret.
