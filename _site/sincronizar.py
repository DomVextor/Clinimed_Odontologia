"""Render public clinic information into the static HTML checked into Git."""

import argparse
from html import escape
import json
from pathlib import Path
import re
from string import Template
from urllib.parse import quote, urlencode
from xml.etree import ElementTree as xml


SOURCE = Path(__file__).resolve().parent
ROOT = SOURCE.parent
CLINIC = json.loads((SOURCE / "clinica.json").read_text(encoding="utf-8"))
ADDRESS = CLINIC["enderecoAtendimento"]
if ADDRESS == "enderecoCadastral":
    ADDRESS = CLINIC[ADDRESS]
ORIGIN = CLINIC["url"]
CLINIC_ID = ORIGIN + "#clinica"
LEGAL_ADDRESS = CLINIC["enderecoCadastral"]
DOCTOR = CLINIC["profissional"]
TECHNICAL_LEAD = CLINIC["responsavelTecnica"]
DESCRIPTION = "Clínica odontológica em Votuporanga, São Paulo, com informações sobre tratamentos, saúde bucal e agendamento de avaliações."


def street(address):
    return f'{address["logradouro"]}, {address["numero"]}'


def full_address(address):
    return f'{street(address)}, {address["bairro"]}, {address["cidade"]}/{address["uf"]}, CEP {address["cep"]}'


def external(href, label):
    return f'<a href="{escape(href)}" target="_blank" rel="noopener noreferrer">{escape(label)}</a>'


def format_time(value):
    hour, minute = value.split(":")
    return f"{hour}h" if minute == "00" else f"{hour}h{minute}"


def map_url(embedded=False):
    query = f'{street(ADDRESS)}, {ADDRESS["bairro"]}, {ADDRESS["cidade"]}, {ADDRESS["uf"]}, Brasil'
    if embedded:
        return "https://www.google.com/maps?" + urlencode({"q": query, "output": "embed"}, quote_via=quote)
    return "https://www.google.com/maps/search/?" + urlencode({"api": 1, "query": query}, quote_via=quote)


def contact_url(channel, message=None):
    if channel == "telefone":
        return "tel:+" + CLINIC[channel]["digitos"]
    if channel in ("whatsapp", "whatsappAlternativo"):
        return "https://wa.me/" + CLINIC[channel]["digitos"] + ("?text=" + quote(message) if message else "")
    return "mailto:" + CLINIC["email"] + ("?subject=" + quote(message) if message else "")


def gmail_url(subject=None):
    params = {"view": "cm", "fs": "1", "to": CLINIC["email"]}
    if subject:
        params["su"] = subject
    return "https://mail.google.com/mail/?" + urlencode(params)


def education_item(course):
    name, _, institution = course.partition(" · ")
    detail = f"<span>{escape(institution)}</span>" if institution else ""
    return f"<li><strong>{escape(name)}</strong>{detail}</li>"


def tokens():
    booking_message = "Olá, gostaria de agendar uma avaliação."
    privacy_subject = "Privacidade e dados pessoais (LGPD)"
    privacy_channel = CLINIC["canalPrivacidade"]
    privacy_link = contact_url(privacy_channel, privacy_subject)
    values = {
        "marca": CLINIC["marca"],
        "razao": CLINIC["razaoSocial"],
        "cnpj": CLINIC["cnpj"],
        "cro": CLINIC["registroClinica"],
        "rua": street(ADDRESS),
        "bairro": ADDRESS["bairro"],
        "cidadeUF": f'{ADDRESS["cidade"]}/{ADDRESS["uf"]}',
        "cep": ADDRESS["cep"],
        "enderecoAtendimento": full_address(ADDRESS),
        "enderecoCadastral": full_address(LEGAL_ADDRESS),
        "telLink": contact_url("telefone"),
        "waLink": contact_url("whatsapp"),
        "agendamento": contact_url("whatsapp", booking_message),
        "waLinkAlternativo": contact_url("whatsappAlternativo"),
        "agendamentoAlternativo": contact_url("whatsappAlternativo", booking_message),
        "telefone": CLINIC["telefone"]["exibicao"],
        "whatsapp": CLINIC["whatsapp"]["exibicao"],
        "whatsappAlternativo": CLINIC["whatsappAlternativo"]["exibicao"],
        "email": CLINIC["email"],
        "emailWeb": gmail_url(),
        "contatoPrivacidade": privacy_link,
        "contatoPrivacidadeWeb": gmail_url(privacy_subject) if privacy_channel == "email" else privacy_link,
        "maps": map_url(),
        "mapaIncorporado": map_url(embedded=True),
        "consultaCNPJ": CLINIC["consultaCNPJ"],
        "profNome": DOCTOR["nome"],
        "profCargo": DOCTOR["profissao"],
        "profCRO": DOCTOR["registro"],
        "profQualificacao": DOCTOR["qualificacao"],
        "profAreas": " e ".join(DOCTOR["areasDeAtuacao"]),
    }
    result = {name: escape(value) for name, value in values.items()}
    hours = [
        (h["rotulo"], f'{format_time(h["abre"])} às {format_time(h["fecha"])}')
        for h in CLINIC["horarios"]
    ]
    hours.extend((day, "Fechado") for day in CLINIC["diasFechados"])
    result["horarios"] = "<br>".join(f"{escape(day)} · {escape(time)}" for day, time in hours)
    result["horariosContato"] = "\n".join(
        f'<div class="ct-hours-row"><span>{escape(day)}</span><strong>{escape(time)}</strong></div>'
        for day, time in hours
    )
    result["formacao"] = "\n        ".join(education_item(course) for course in DOCTOR["formacao"])
    result["especialidades"] = ""
    if DOCTOR["especialidadesRegistradas"]:
        specialties = ", ".join(DOCTOR["especialidadesRegistradas"])
        result["especialidades"] = f'<p>Especialidades registradas no CRO-SP: {escape(specialties)}</p>'
    result["rtRodape"] = ""
    result["rtInstitucional"] = ""
    result["rtPerfil"] = ""
    if TECHNICAL_LEAD:
        name = escape(TECHNICAL_LEAD["nome"])
        profession = escape(TECHNICAL_LEAD["profissao"])
        registry = escape(TECHNICAL_LEAD["registro"])
        result["rtRodape"] = f'\n      <p><strong>Responsável técnica</strong><br>{name}<br>{profession} · {registry}</p>'
        result["rtInstitucional"] = f'\n              <div><dt>Responsável técnica</dt><dd>{name} · {profession} · {registry}</dd></div>'
        if TECHNICAL_LEAD["registro"] == DOCTOR["registro"]:
            result["rtPerfil"] = '<p class="clinic-profile__registration">Responsável técnica da clínica</p>'
    return result


def entity():
    result = {
        "@type": "Dentist",
        "@id": CLINIC_ID,
        "name": CLINIC["marca"],
        "legalName": CLINIC["razaoSocial"],
        "taxID": CLINIC["cnpj"],
        "identifier": {"@type":"PropertyValue","propertyID":"CRO-SP","value":CLINIC["registroClinica"]},
        "description": DESCRIPTION,
        "url": ORIGIN,
        "logo": ORIGIN + "_IMAGES/logo-clinimed.png",
        "image": ORIGIN + "_IMAGES/clinica-fachada.png",
        "telephone": "+" + CLINIC["telefone"]["digitos"],
        "contactPoint": [
            {"@type":"ContactPoint","contactType":"WhatsApp","telephone":"+" + CLINIC[channel]["digitos"],"url":contact_url(channel)}
            for channel in ("whatsapp", "whatsappAlternativo")
        ],
        "email": CLINIC["email"],
        "address": {
            "@type": "PostalAddress",
            "streetAddress": f'{street(ADDRESS)}, {ADDRESS["bairro"]}',
            "addressLocality": ADDRESS["cidade"],
            "addressRegion": ADDRESS["uf"],
            "postalCode": ADDRESS["cep"],
            "addressCountry": "BR",
        },
        "openingHoursSpecification": [
            {"@type":"OpeningHoursSpecification","dayOfWeek":h["dias"],"opens":h["abre"],"closes":h["fecha"]}
            for h in CLINIC["horarios"]
        ],
        "hasMap": map_url(),
    }
    if CLINIC["redesSociais"]:
        result["sameAs"] = CLINIC["redesSociais"]
    return result


def generated_block(document, key, value):
    start = f"<!-- clinica:{key} -->"
    end = f"<!-- /clinica:{key} -->"
    pattern = re.escape(start) + r".*?" + re.escape(end)
    replacement = f"{start}\n{value.rstrip()}\n{end}"
    updated, count = re.subn(pattern, lambda _: replacement, document, count=1, flags=re.S)
    if count != 1:
        raise ValueError(f"Bloco ausente: {key}")
    return updated


def meta_tags(document, url):
    title = re.search(r"<title>(.*?)</title>", document, re.S)[1]
    description = re.search(r'<meta\s+name="description"\s+content="([^"]+)"', document, re.S)[1]
    tags = {
        "og:locale": "pt_BR",
        "og:site_name": CLINIC["marca"],
        "og:type": "article" if '"@type":"BlogPosting"' in document else "website",
        "og:title": title,
        "og:description": description,
        "og:url": url,
        "og:image": ORIGIN + "_IMAGES/clinica-fachada.png",
    }
    extra = []
    if not re.search(r'<link\s+rel="canonical"', document):
        extra.append(f'<link rel="canonical" href="{escape(url)}">')
    for key,value in tags.items():
        if not re.search(r'<meta\s+property="' + re.escape(key) + r'"', document):
            value = value if key in ("og:title", "og:description") else escape(value)
            extra.append(f'<meta property="{key}" content="{value}">')
    if extra:
        document = document.replace("</head>", "  " + "\n  ".join(extra) + "\n</head>", 1)
    return document


def footer_contact(path, values):
    phone = CLINIC["telefone"]["digitos"]
    whatsapp = CLINIC["whatsapp"]["digitos"]
    if path.stem == "profissionais" and phone == whatsapp:
        template = '''<div class="clinic-footer__contact-group">
          <span class="clinic-footer__meta-label">Telefone e WhatsApp</span>
          <strong>${telefone}</strong>
          <div class="professionals-contact-actions">
            <a href="${telLink}">Ligar</a>
            <a href="${waLink}" target="_blank" rel="noopener noreferrer">Abrir WhatsApp</a>
          </div>
        </div>'''
    else:
        template = '''<a class="clinic-footer__contact-item" href="${telLink}"><span class="clinic-footer__meta-label">Telefone</span><span>${telefone}</span></a>
        <a class="clinic-footer__contact-item" href="${waLink}" target="_blank" rel="noopener noreferrer"><span class="clinic-footer__meta-label">WhatsApp</span><span>${whatsapp}</span></a>'''
    return Template(template).substitute(values)


def sync_html(path, values):
    document = path.read_text(encoding="utf-8")
    url = ORIGIN + ("" if path.name == "index.html" else path.name)
    document = meta_tags(document,url)
    document = re.sub(r'<link\s+rel="canonical"\s+href="[^"]+"',f'<link rel="canonical" href="{escape(url)}"',document)
    document = re.sub(r'<meta\s+property="og:url"\s+content="[^"]+"',f'<meta property="og:url" content="{escape(url)}"',document)
    document = re.sub(r'href="https://wa\.me/\d+', f'href="{values["waLink"]}', document)
    for template in sorted(SOURCE.glob(f"{path.stem}-*.html")):
        key = template.stem.removeprefix(path.stem + "-")
        content = Template(template.read_text(encoding="utf-8")).substitute(values)
        document = generated_block(document, key, content)
    footer_values = {**values, "contatoPrincipal": footer_contact(path, values)}
    footer = Template((SOURCE/"rodape.html").read_text(encoding="utf-8")).substitute(footer_values)
    document = generated_block(document, "rodape", footer)
    document = re.sub(r'href="tel:\+\d+"', f'href="{values["telLink"]}"', document)
    document = re.sub(r'href="https://www\.google\.com/maps/search/[^"]+"', f'href="{values["maps"]}"', document)
    schema_pattern = re.compile(r'(<script type="application/ld\+json">)(.*?)(</script>)', re.S)

    def schema(match):
        parsed = json.loads(match[2])
        if parsed.get("@id") == CLINIC_ID or parsed.get("@type") == "Dentist" or path.name == "quem-somos.html":
            parsed = {"@context":"https://schema.org", **entity()}
        elif parsed.get("@type") in ("BlogPosting","Blog"):
            parsed["publisher"] = {"@id":CLINIC_ID}
            if parsed.get("@type") == "BlogPosting":
                parsed["author"] = {"@type":"Organization","@id":CLINIC_ID,"name":CLINIC["marca"]}
        return match[1] + json.dumps(parsed,ensure_ascii=False,separators=(",",":")).replace("<","\\u003c") + match[3]

    document = schema_pattern.sub(schema,document)
    if path.name == "index.html" and not schema_pattern.search(document):
        document = document.replace("</head>", '  <script type="application/ld+json"></script>\n</head>',1)
        metadata = json.dumps({"@context":"https://schema.org",**entity()},ensure_ascii=False,separators=(",",":"))
        document = document.replace('<script type="application/ld+json"></script>',f'<script type="application/ld+json">{metadata}</script>',1)
    return document


def sitemap(paths):
    tree = xml.Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    for path in paths:
        item = xml.SubElement(tree,"url")
        xml.SubElement(item,"loc").text = ORIGIN + ("" if path.name == "index.html" else path.name)
    xml.indent(tree)
    return '<?xml version="1.0" encoding="UTF-8"?>\n' + xml.tostring(tree,encoding="unicode") + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true",help="verify the generated pages without writing")
    args = parser.parse_args()
    paths = sorted(ROOT.glob("*.html"))
    values = tokens()
    outputs = {path:sync_html(path,values) for path in paths}
    outputs[ROOT/"sitemap.xml"] = sitemap(paths)
    outputs[ROOT/"robots.txt"] = f"User-agent: *\nAllow: /\n\nSitemap: {ORIGIN}sitemap.xml\n"
    changes = [path for path,content in outputs.items() if not path.exists() or path.read_text(encoding="utf-8") != content]
    if args.check and changes:
        parser.exit(1, "Páginas fora de sincronia: " + ", ".join(p.name for p in changes) + "\n")
    for path in changes:
        path.write_text(outputs[path],encoding="utf-8")
    print(f"{len(paths)} páginas, sitemap e robots.txt verificados.")


if __name__ == "__main__":
    main()
