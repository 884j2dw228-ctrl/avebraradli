"""Publish the existing static site at permanent addresses, with no design changes."""
from pathlib import Path
import html
import json
import re
import xml.etree.ElementTree as ET

BASE = "https://avebraradli.com.tr"
source = Path("index-2.html").read_text(encoding="utf-8")

# Source-checked articles, appended in publication order.
extra_articles = [
    {"tr":["Site yönetimi park cezası kesebilir mi?","Apartman ve sitelerde otopark kullanımından kaynaklanan uyuşmazlıklar sıkça karşılaşılan sorunlar arasındadır. Peki bir site sakininin aracını yanlış yere park etmesi hâlinde yönetim kendisine para cezası uygulayabilir mi?\n634 sayılı Kat Mülkiyeti Kanunu’nun 18, 28, 32 ve 35. maddeleri uyarınca site yönetimi, ortak alanların kullanımına ilişkin hukuka uygun kuralları uygulayabilir. Otopark düzeninin belirlenmesi, geçiş yollarının açık tutulması ve diğer kat maliklerinin haklarının korunması bu kapsamda değerlendirilebilir. Ancak site yönetimi, kamu makamları gibi idari para cezası kesme yetkisine sahip değildir. Yönetimin tek taraflı olarak belirlediği bir tutarı “park cezası” adı altında aidata eklemesi, tek başına geçerli bir borç meydana getirmez.\nYönetim planı, kat maliklerini bağlayan sözleşme niteliğindedir. Yönetim planında geçerli bir ceza koşulunun bulunması hâlinde, bu koşulun somut olaya ve ilgili kişiye uygulanabilirliği ayrıca incelenir. Türk Borçlar Kanunu’nun 179–182. maddeleri uyarınca aşırı ceza tutarları hâkim tarafından indirilebilir. Ortak alana kusurlu davranışla verilen zararın tazmini ise ayrı bir hukuki konudur.\nÖncelikle yönetim planı, varsa kat malikleri kurulu kararı ve talep edilen bedelin dayanağı incelenmelidir. Kat malikleri kurulu kararına karşı iptal davası açılması bakımından KMK m. 33’teki süreler önem taşır. Kat mülkiyetinden kaynaklanan uyuşmazlıklarda dava açmadan önce kural olarak arabuluculuğa başvurulması gerekir.\nSite yönetiminin otopark düzenini sağlama yetkisi bulunmaktadır; ancak bu yetki, keyfî ve hukuki dayanaktan yoksun para cezaları uygulama hakkı vermez."],"en":["Can a residential complex management impose a parking fine?","Disputes about parking in apartment buildings and residential complexes are common. Can management impose a monetary penalty on a resident for parking in the wrong place?\nUnder Articles 18, 28, 32 and 35 of Condominium Law No. 634, management may enforce lawful rules on shared areas, including parking arrangements, keeping access routes clear and protecting other owners’ rights. However, management has no authority to impose administrative fines like a public authority. Unilaterally adding a sum to common charges as a parking fine does not by itself create a valid debt.\nThe management plan is a contract binding unit owners. If it contains a valid penalty clause, its applicability to the individual and circumstances must be assessed separately. Under Articles 179–182 of the Turkish Code of Obligations, a judge may reduce excessive contractual penalties. Compensation for damage to shared areas caused by fault is a separate legal issue.\nFirst examine the management plan, any resolution of the owners’ assembly and the legal basis of the requested payment. The time limits under Article 33 of the Condominium Law are important when seeking annulment of an owners’ assembly resolution. As a general rule, mediation is required before filing suit in disputes arising from condominium ownership.\nManagement may regulate parking but that authority does not permit arbitrary penalties without a legal basis."],"meta":{"cat":["Kat Mülkiyeti · Otopark","Condominiums · Parking"],"date":["Kaynak kontrolü: 1 Ocak 2027","Sources checked: 1 January 2027"],"links":[["634 sayılı Kat Mülkiyeti Kanunu, m. 18, 28, 32, 33, 35","Condominium Law No. 634, Arts. 18, 28, 32, 33, 35","https://www.mevzuat.gov.tr/MevzuatMetin/1.5.634.htm"],["5326 sayılı Kabahatler Kanunu, m. 22","Misdemeanours Law No. 5326, Art. 22","https://www.mevzuat.gov.tr/MevzuatMetin/1.5.5326.htm"],["6098 sayılı Türk Borçlar Kanunu, m. 179–182","Turkish Code of Obligations, Arts. 179–182","https://www.mevzuat.gov.tr/MevzuatMetin/1.5.6098.htm"],["6325 sayılı Kanun, m. 18/B","Law No. 6325, Art. 18/B","https://www.mevzuat.gov.tr/MevzuatMetin/1.5.6325.htm"]],"heads":[["Giriş","Introduction"],["Site yönetiminin yetkisinin sınırları","Limits of management authority"],["Yönetim planında ceza öngörülmüşse ne olur?","What if the management plan contains a penalty clause?"],["Haksız park cezasına karşı ne yapılabilir?","What can be done about an unjustified parking penalty?"],["Sonuç","Conclusion"]]}},
]
if extra_articles:
    prefix, tail = source.split("const posts=", 1)
    tail = tail.lstrip()
    article_data, end = json.JSONDecoder().raw_decode(tail)
    for article in extra_articles:
        article_data["tr"].append(article["tr"])
        article_data["en"].append(article["en"])
    source = prefix + "const posts=" + json.dumps(article_data, ensure_ascii=False) + tail[end:]
    marker = "];\nconst knLocal="
    assert source.count(marker) == 1
    source = source.replace(marker, "];\nknArticles.push(..." + json.dumps([a["meta"] for a in extra_articles], ensure_ascii=False) + ");\nconst knLocal=", 1)
    source = source.replace("knStr('Kaynak kontrolü 27.12.2026','Sources checked 27 Dec 2026')", "(info.date?info.date[iLang]:knStr('Kaynak kontrolü 27.12.2026','Sources checked 27 Dec 2026'))", 1)
    source = source.replace("knStr('Kaynak kontrolü: 27 Aralık 2026','Sources checked: 27 December 2026')", "(info.date?info.date[knLocal()]:knStr('Kaynak kontrolü: 27 Aralık 2026','Sources checked: 27 December 2026'))", 1)

out = Path("public")
out.mkdir(exist_ok=True)

sections = {
    "hakkimda": "Hakkımda",
    "calisma-alanlari": "Çalışma Alanları",
    "makaleler": "Hukuki Makaleler",
    "hukuk-gundemi": "Hukuk Gündemi",
    "hukuki-rehber": "Hukuki Rehber",
    "hukuk-sozlugu": "Hukuk Sözlüğü",
    "resmi-kaynaklar": "Resmî Kaynaklar",
    "paylasimlar": "Paylaşımlar",
    "mevzuat": "Resmî Gazete",
    "iletisim": "İletişim",
    "gizlilik": "Gizlilik ve KVKK",
}
decoder = json.JSONDecoder()
areas = decoder.raw_decode(source.split("areas:", 1)[1].lstrip())[0]
posts = decoder.raw_decode(source.split("const posts=", 1)[1].lstrip())[0]["tr"]
routes = {"#top": "/"}
titles = {"#top": ""}
texts = {}
for key, title in sections.items():
    routes["#" + key] = "/" + key + "/"
    titles["#" + key] = title
for kind, data, prefix in [
    ("area", areas, "/calisma-alanlari/"),
    ("article", posts, "/makaleler/"),
]:
    for i, (title, body) in enumerate(data):
        key = f"#{kind}/{i}"
        routes[key] = f"{prefix}{i+1}/"
        titles[key] = title
        texts[key] = body

def replace_once(doc, original, replacement):
    if doc.count(original) != 1:
        raise ValueError("Site template changed; review build rule: " + original[:80])
    return doc.replace(original, replacement, 1)

src = source
# The original hash URLs continue working. Ordinary links now point to real pages.
src = re.sub(r'href="(#[^"]+)"',
             lambda m: 'href="' + routes.get(m[1], m[1]) + '"', src)
helper = (
    "const adliRoutes=" + json.dumps(routes, ensure_ascii=False) + ";\n"
    "const adliPath=h=>adliRoutes[h]||h;\n"
    "const adliRoute=()=>{const h=location.hash;"
    "if(h&&Object.hasOwn(adliRoutes,h))return h;"
    "const path=location.pathname.replace(/index\\.html$/,'');"
    "return Object.keys(adliRoutes).find(k=>adliRoutes[k]===path)||'#top';};\n"
)
src = replace_once(src, "function route(){", helper + "function route(){")
src = replace_once(src, "location.hash||'#top'", "adliRoute()")
src = replace_once(src, "a.href='#area/'+i;", "a.href=adliPath('#area/'+i);")
src = replace_once(src, "a.getAttribute('href')===target", "a.getAttribute('href')===adliPath(target)")
src = replace_once(src, "l.href='#'+m[1]+'/'+i;", "l.href=adliPath('#'+m[1]+'/'+i);")
src = replace_once(src, "back.href=m[1]==='article'?'#makaleler':'#calisma-alanlari';",
                   "back.href=adliPath(m[1]==='article'?'#makaleler':'#calisma-alanlari');")
src = replace_once(src, 'href="#area/${i}"', 'href="${adliPath(\'#area/\'+i)}"')
src = replace_once(src, 'href="#article/${i}"', 'href="${adliPath(\'#article/\'+i)}"')
src = replace_once(src, "a.href=url;if(url.startsWith('https:'))", "a.href=adliPath(url);if(url.startsWith('https:'))")
src = replace_once(src, "fetch('./resmi-gazete.json'", "fetch('/resmi-gazete.json'")

def visible_tag(doc, element_id, hidden):
    pattern = r"<(?:main|div|section)\b[^>]*\bid=\"" + re.escape(element_id) + r"\"[^>]*>"
    def alter(m):
        raw = re.sub(r"\s+hidden(?=\s|>)", "", m[0])
        return raw[:-1] + (" hidden>" if hidden else ">")
    result, count = re.subn(pattern, alter, doc, count=1)
    if count != 1:
        raise ValueError("Missing page element " + element_id)
    return result

base_title = "Av. Ebrar Adlı | Adlı Hukuk ve Danışmanlık"
general = "Her uyuşmazlık kendi somut koşulları ve ilgili mevzuat çerçevesinde değerlendirilir."
for key, path in routes.items():
    doc = src
    detail = key in texts
    doc = visible_tag(doc, "top", detail)
    doc = visible_tag(doc, "adli13-home", key != "#top")
    doc = visible_tag(doc, "detail", not detail)
    for section in sections:
        doc = visible_tag(doc, section, key != "#" + section)
    title = (titles[key] + " | " if titles[key] else "") + base_title
    doc = replace_once(doc, "<title>" + base_title + "</title>",
                       "<title>" + html.escape(title) + "</title>\n"
                       + '<link rel="canonical" href="' + BASE + path + '">')
    if detail:
        body = "".join("<p>" + html.escape(p) + "</p>" for p in texts[key].split("\n"))
        body += '<p class="adli13-note">' + html.escape(general) + "</p>"
        doc = replace_once(doc, '<h2 id="detailTitle"></h2>',
                           '<h2 id="detailTitle">' + html.escape(titles[key]) + '</h2>')
        doc = replace_once(doc, '<div id="detailBody"></div>',
                           '<div id="detailBody">' + body + '</div>')
        if key.startswith("#article/"):
            doc = replace_once(doc, '<a class="adli13-back" href="/calisma-alanlari/" id="back">',
                               '<a class="adli13-back" href="/makaleler/" id="back">')
    target = out / path.strip("/") / "index.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(doc, encoding="utf-8")

ns = "http://www.sitemaps.org/schemas/sitemap/0.9"
ET.register_namespace("", ns)
urlset = ET.Element("{" + ns + "}urlset")
for path in routes.values():
    ET.SubElement(ET.SubElement(urlset, "{" + ns + "}url"), "{" + ns + "}loc").text = BASE + path
ET.ElementTree(urlset).write(out / "sitemap.xml", encoding="utf-8", xml_declaration=True)
(out / "robots.txt").write_text("User-agent: *\nDisallow:\nSitemap: " + BASE + "/sitemap.xml\n", encoding="utf-8")
print("Published", len(routes), "permanent URLs")

# Describe the existing public office identity on its contact page.
# No promotional keywords, reviews, service-area claims or design changes.
office = {
    "@context": "https://schema.org",
    "@type": "LegalService",
    "@id": BASE + "/iletisim/#ofis",
    "name": "Av. Ebrar Adlı",
    "alternateName": "Adlı Hukuk ve Danışmanlık",
    "url": BASE + "/",
    "telephone": "+905326497334",
    "address": {
        "@type": "PostalAddress",
        "streetAddress": "Başak Mahallesi, Ertuğrul Gazi Caddesi, No: 21/1, Daire: 48",
        "addressLocality": "Başakşehir",
        "addressRegion": "İstanbul",
        "postalCode": "34480",
        "addressCountry": "TR"
    },
    "hasMap": "https://www.google.com/maps/place//data=!4m2!3m1!1s0x14caaf004decf85f:0x618a8f195b8dabd3",
    "sameAs": ["https://www.instagram.com/avebraradli/"]
}
contact_path = out / "iletisim" / "index.html"
contact_doc = contact_path.read_text(encoding="utf-8")
markup = '<script type="application/ld+json">' + json.dumps(office, ensure_ascii=False) + '</script>\n'
contact_doc = replace_once(contact_doc, "</head>", markup + "</head>")
contact_path.write_text(contact_doc, encoding="utf-8")

# Neutral, page-specific summaries of existing published information.
# No promotional location variants or new legal claims.
section_descriptions = {
    "#top": "Av. Ebrar Adlı’nın internet sitesi: çalışma alanları, hukuki makaleler ve iletişim bilgileri.",
    "#hakkimda": "Av. Ebrar Adlı’nın mesleki geçmişi, eğitimi ve avukatlık faaliyetlerine ilişkin bilgiler.",
    "#calisma-alanlari": "Sitede yer alan hukuki çalışma alanları ve her bir alanın kapsamına ilişkin kısa açıklamalar.",
    "#makaleler": "Hukuki makaleler: mevzuat ve hukuki kavramlar hakkında genel bilgilendirici yazılar.",
    "#hukuk-gundemi": "Hukuk gündemindeki mevzuat ve yargı kararlarına ilişkin kaynak gösterilen bilgilendirmeler.",
    "#hukuki-rehber": "Arabuluculuk, boşanma, miras ve icra süreçleri hakkında genel hukuki rehberler.",
    "#hukuk-sozlugu": "Hukuk sözlüğü: hukuki terimlerin ve kavramların kısa açıklamaları.",
    "#resmi-kaynaklar": "Mevzuat, yargı ve kamu kurumlarına ait resmî internet kaynakları.",
    "#paylasimlar": "Av. Ebrar Adlı’nın hukuki bilgilendirme amaçlı paylaşımları ve ilgili bağlantılar.",
    "#mevzuat": "Resmî Gazete duyuruları ve yayımlanan düzenlemelere ilişkin kaynak bağlantıları.",
    "#iletisim": "Av. Ebrar Adlı’nın Başakşehir’deki bürosunun adresi, telefonu ve diğer iletişim bilgileri.",
    "#gizlilik": "İnternet sitesinin gizlilik ve kişisel verilerin korunmasına ilişkin açıklamaları.",
}
original_description = '<meta name="description" content="Av. Ebrar Adlı’nın internet sitesi: çalışma alanları, hukuki makaleler ve iletişim bilgileri.">'
def page_description(key):
    if key in section_descriptions:
        return section_descriptions[key]
    if key.startswith("#area/"):
        return texts[key]
    return texts[key].split(". ", 1)[0].strip().rstrip(".") + "."

assert len({page_description(key) for key in routes}) == len(routes)
for key, path in routes.items():
    target = out / path.strip("/") / "index.html"
    doc = target.read_text(encoding="utf-8")
    doc = replace_once(doc, original_description,
                       '<meta name="description" content="' + html.escape(page_description(key), quote=True) + '">')
    target.write_text(doc, encoding="utf-8")

# Add the verified office map; third-party content loads only upon visitor choice.
map_marker = '<span class="adli-en">View map</span> ↗</a></aside></div></div></section>'
map_embed = """
<details style="margin-top:1rem" ontoggle="if(this.open){const frame=this.querySelector('iframe');if(!frame.hasAttribute('src'))frame.src=frame.dataset.src;}">
  <summary style="cursor:pointer"><span class="adli-tr">Google Haritasını göster</span><span class="adli-en">Show Google Map</span></summary>
  <p style="font-size:0.8rem;margin:0.5rem 0"><span class="adli-tr">Haritayı açtığınızda Google Haritalar'a bağlantı kurulur.</span><span class="adli-en">Opening the map connects to Google Maps.</span></p>
  <iframe title="Av. Ebrar Adlı - Büro konumu / Office location" data-src="https://www.google.com/maps/embed?pb=!1m18!1m12!1m3!1d3006.725709770156!2d28.804119099999998!3d41.0968393!2m3!1f0!2f0!3f0!3m2!1i1024!2i768!4f13.1!3m3!1m2!1s0x14caaf004decf85f%3A0x618a8f195b8dabd3!2sAv.%20Ebrar%20ADLI!5e0!3m2!1str!2str!4v1798833449854!5m2!1str!2str" width="600" height="300" style="width:100%;height:300px;border:0" allowfullscreen="" loading="lazy" referrerpolicy="no-referrer"></iframe>
</details>
"""
for path in routes.values():
    target = out / path.strip("/") / "index.html"
    doc = target.read_text(encoding="utf-8")
    doc = replace_once(doc, map_marker, '<span class="adli-en">View map</span> ↗</a>' + map_embed + '</aside></div></div></section>')
    doc = replace_once(doc, "Bu hizmetlerin kendi gizlilik koşulları geçerlidir.", "Google Haritalar yerleşik haritası yalnızca ziyaretçinin açmasıyla yüklenir; bu durumda Google ile bağlantı kurulur. Bu hizmetlerin kendi gizlilik koşulları geçerlidir.")
    target.write_text(doc, encoding="utf-8")


# Give existing public artwork stable first-party URLs without changing its appearance.
import base64
assets = out / "gorseller"
assets.mkdir(exist_ok=True)
image_specs = [
    (r'<img class="adli13-art " src="(data:image/webp;base64,([^"]+))"', "themis.webp"),
    (r'<img src="(data:image/jpeg;base64,([^"]+))" alt="Adlı Hukuk ve Danışmanlık">', "avukat-ebrar-adli-logo.jpg"),
]
for pattern, filename in image_specs:
    matches = list(re.finditer(pattern, source))
    assert len(matches) == 1, filename
    data_uri, encoded = matches[0].groups()
    (assets / filename).write_bytes(base64.b64decode(encoded, validate=True))
    for path in routes.values():
        target = out / path.strip("/") / "index.html"
        doc = target.read_text(encoding="utf-8")
        doc = replace_once(doc, data_uri, "/gorseller/" + filename)
        if filename.endswith(".jpg"):
            doc = replace_once(doc, 'alt="Adlı Hukuk ve Danışmanlık"', 'alt="Avukat Ebrar Adlı – Adlı Hukuk ve Danışmanlık logosu"')
        target.write_text(doc, encoding="utf-8")

# Associate the existing public logo with the home page in the standard image sitemap.
image_ns = "http://www.google.com/schemas/sitemap-image/1.1"
ET.register_namespace("image", image_ns)
home = next(node for node in urlset if node.find(f"{{{ns}}}loc").text == BASE + "/")
image_entry = ET.SubElement(home, f"{{{image_ns}}}image")
ET.SubElement(image_entry, f"{{{image_ns}}}loc").text = BASE + "/gorseller/avukat-ebrar-adli-logo.jpg"
ET.ElementTree(urlset).write(out / "sitemap.xml", encoding="utf-8", xml_declaration=True)


# Add the approved appointment link to the contact page only.
appointment_target = out / "iletisim" / "index.html"
appointment_doc = appointment_target.read_text(encoding="utf-8")
appointment_link = """
<p style="margin:1rem 0 0">
  <a href="https://calendar.app.google/PurdqAZUZdcxia4c7" target="_blank" rel="noopener noreferrer"><span class="adli-tr">Görüşme randevusu</span><span class="adli-en">Book an appointment</span> ↗</a>
</p>
<p style="font-size:0.8rem;margin:0.4rem 0"><span class="adli-tr">Görüşmeler randevulu olup 45 dakikadır. Randevu bağlantısı Google Takvim sayfasını açar.</span><span class="adli-en">Meetings are by appointment and last 45 minutes. The appointment link opens Google Calendar.</span></p>
"""
appointment_doc = replace_once(appointment_doc, map_embed, appointment_link + map_embed)
appointment_target.write_text(appointment_doc, encoding="utf-8")
