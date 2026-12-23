# Jira Wrapped

Jira'daki yılını kaydırmalı bir özete, kısa bir videoya ve sana özel bir ünvana dönüştüren Claude skill'i. Kendi Claude hesabın ve kendi Jira'nla çalışır.

[English](#english)

![Örnek verilerle hazırlanmış özet videosu](docs/ornek.gif)

Görseldeki kişi ve sayılar örnektir.

## Ne gösteriyor?

- Yıl içinde tamamladığın iş sayısı ve iş bitirdiğin aylar
- En yoğun ayın
- En çok uğraştığın konular
- En uzun süren işin ve en hızlı bitirişin
- Hangi gün ve saatlerde iş bitirdiğine göre çalışma karakterin
- En uzun haftalık serin
- Yaptığın işlere göre bir ünvan
- LinkedIn için 1080 × 1350 görsel ve 58 saniyelik video

## Kurulum

Bir Claude hesabı ve Jira Cloud hesabı yeterli. Skill'ler ücretsiz planda da çalışır.

1. **ZIP'i indir.** [jira-yil-ozeti.zip dosyasını indir](https://github.com/mek12/jira-wrapped/raw/main/jira-yil-ozeti.zip). Açmana gerek yok. Tarayıcın kendiliğinden açarsa klasörü yeniden ZIP'le. GitHub'daki yeşil **Code > Download ZIP** düğmesini kullanma, o tüm depoyu indirir.
2. **Dosya oluşturmayı aç.** Claude'da **Settings > Capabilities** altında **Create and edit files** seçeneğini aç. Bazı hesaplarda adı **Code execution and file creation**.
3. **Skill'i yükle.** [claude.ai/plugins](https://claude.ai/plugins) sayfasında **Add > Upload plugin** seç ve ZIP'i yükle. Eski menüde bu adım **Customize > Skills > + > Create skill > Upload a skill** altında.
4. **Jira'yı bağla.** [Bağlayıcılar sayfasında](https://claude.ai/customize/connectors) **Atlassian**'ı bul, bağla ve Jira siteni seç. Şirket hesabında bir yöneticinin izin vermesi gerekebilir.
5. **Özetini iste.** Yeni bir sohbet aç ve şunu yaz:

   > Jira yıl özetimi çıkar

### Claude Code ile kurulum

```
git clone https://github.com/mek12/jira-wrapped.git
mkdir -p ~/.claude/skills
cp -r jira-wrapped/jira-yil-ozeti ~/.claude/skills/
```

Atlassian bağlayıcısı burada da gerekir. Sonra Claude Code'u yeniden başlat ve aynı cümleyi yaz.

## Görseli ve videoyu kaydetme

Claude'un verdiği HTML dosyasını indirip Chrome ya da Safari ile aç. Son ekrandaki **Görseli kaydet** ve **Videoyu kaydet** düğmelerini kullan. Video kaydı yaklaşık 58 saniye sürer, bu sırada sekmeyi açık tut.

## Verilerin

- Skill, Jira'dan yalnızca okur. Hiçbir işi değiştirmez.
- İşlerini senin Claude hesabın okur. Bu projenin bir sunucusu yoktur ve veriler projenin sahibine gönderilmez.
- Sayfaya iş başlıkları ve iş anahtarları yazılmaz. Yalnızca adın, sayılar, tarihler, konu adları, ünvan ve kısa gerekçesi görünür.
- Claude'a müşteri, şirket ve proje adlarını kullanmaması söylenir. Yine de paylaşmadan önce konu adlarını kendin kontrol et.

## Sayılar nasıl hesaplanıyor?

Sana atanmış ve o yıl tamamlanmış işler sayılır. "Won't Do" ya da "Duplicate" olarak kapatılanlar sayılmaz. Bir iş, tamamlandığı tarihin ayına yazılır. Bu yüzden boş görünen bir ay, o ay çalışmadığın anlamına gelmez.

Süreler, işin açılışından kapanışına kadar geçen zamandır. 10 dakikadan kısa süren işler en hızlı bitiriş sayılmaz, çünkü genellikle bittikten sonra kaydedilirler.

Konuları ve ünvanı Claude seçer. Beğenmezsen değiştirmesini isteyebilirsin.

## Jira olmadan denemek

```
cd jira-yil-ozeti
python3 scripts/build.py examples/isler.tsv examples/profil.json ornek.html
```

`ornek.html` dosyasını tarayıcıda aç. Python 3.9 veya üstü yeterli, başka paket gerekmez. Videoyu komut satırından üretmek istersen Chrome, `playwright` ve `ffmpeg` gerekir:

```
python3 scripts/video.py ornek.html ornek.mp4
```

## English

A Claude skill that turns your year in Jira into a swipeable recap, a short video and a title based on the work you did. It runs in your own Claude account, with your own Jira connection.

1. [Download jira-yil-ozeti.zip](https://github.com/mek12/jira-wrapped/raw/main/jira-yil-ozeti.zip). Do not unzip it.
2. In Claude, turn on **Create and edit files** under **Settings > Capabilities**.
3. Upload the ZIP at [claude.ai/plugins](https://claude.ai/plugins) with **Add > Upload plugin**.
4. Connect **Atlassian** on the [connectors page](https://claude.ai/customize/connectors). On a company account, an admin may need to allow it.
5. Start a new chat and write "Make my Jira year in review".

The recap follows the language you write in, Turkish or English. To save the image or the video, download the HTML file, open it in Chrome or Safari and go to the last screen.

The skill only reads from Jira. Issue titles and keys are not written to the page, but check the subject names before you share it.

## Lisans

[MIT](LICENSE). İçindeki yazı tipleri [SIL Open Font License](jira-yil-ozeti/assets/FONTS.txt) ile lisanslıdır.

Bu bağımsız bir projedir. Atlassian, Spotify ya da Anthropic ile bağlantısı yoktur. Jira, Atlassian'ın markasıdır.
