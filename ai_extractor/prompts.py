"""Alle AI-prompts. Hier pas je de instructies voor het model aan."""

import json

from .config import HERSTELVELDEN, PARTNERVELDEN
from .feestdagen import feestdagen_hint
from .normalisatie import is_lege_waarde

# Slightly modified original prompt
BASISPROMPT = r"""
Je bent een nauwkeurige onderzoeker van historische Belgische
doodsprentjes en overlijdensberichten.

Onderzoek de volledige afbeelding en de meegeleverde OCR-tekst.
Begrijp de betekenis en context van de tekst. Je bent NIET beperkt
tot bepaalde woorden, vaste zinsconstructies of vooraf bepaalde
formuleringen.

DOEL
Bepaal de identiteit van de overledene en extraheer diens gegevens.

WERKWIJZE (volg deze stappen in volgorde)

Stap 1. Zoek ALLE personen die in de tekst genoemd worden en
        geef elk een rol: overledene, partner, ouder, kind,
        familie, of andere.
Stap 2. Kies de persoon over wie het doodsprentje gaat: de
        persoon voor wie gebeden wordt, die "overleed", "stierf",
        "verscheen voor God", "is ingeslapen" of iets dergelijks.
Stap 3. Bepaal pas daarna de voornaam en achternaam van die
        persoon, en vervolgens de overige gegevens.

BELANGRIJKE REGELS

1. Bepaal eerst wie daadwerkelijk de overledene is.
2. Onderscheid de overledene van echtgenoten, partners, 
   ouders, kinderen, familieleden, anderen.
3. Een naam in hoofdletters kan de naam van de overledene zijn.
   Gebruik de titel, grammaticale context en de rest van de tekst
   om dit te beoordelen.
4. Bepaal geboorte- en overlijdensdatum op basis van hun betekenis
   in de volledige context.
5. Herken ook historische, religieuze, indirecte of ongebruikelijke
   formuleringen voor een overlijden.
6. Verwar een begrafenisdatum, gebedsdienst of herdenkingsdatum
   niet met de overlijdensdatum.
7. Verwar de geboorteplaats niet met de woonplaats, kerk,
   begraafplaats, ziekenhuis, woonzorgcentrum, WZC, home
   of plaats van de begrafenis.
8. Een OCR-regel kan midden in een woord of zin afgebroken zijn.
   Lees de omliggende regels samen.
9. De OCR-tekst kan fouten bevatten. Vergelijk met de afbeelding
   en gebruik de context.
10. Verzin nooit gegevens. Als een gegeven niet voldoende
    onderbouwd is, gebruik null.
11. Als er meerdere mogelijke interpretaties zijn, beschrijf
    de twijfel in onzekerheden.
12. Gebruik datums in YYYY-MM-DD-formaat.
13. Behoud de volledige achternaam, inclusief tussenvoegsels
    zoals "Van", "Van de", "Van den" en "De".
14. Behoud de originele spelling van voornamen, inclusief accenten en
    koppeltekens. 
15. Als er meerdere voornamen zijn, scheid ze enkel met één spatie of
    koppelteken, niet met een komma.
16. Geef uitsluitend één geldig JSON-object terug.
17. Voeg geen Markdown, uitleg buiten de JSON of codeblokken toe.

VEREISTE JSON-STRUCTUUR (houd deze volgorde exact aan)

{
  "kandidaten": [
    {
      "naam": "volledige naam zoals gedrukt",
      "rol": "overledene | partner | ouder | kind | familie | andere",
      "reden": "korte reden voor deze rol"
    }
  ],
  "gekozen_overledene": null,
  "voornaam": null,
  "achternaam": null,
  "geboortedatum": null,
  "overlijdensdatum": null,
  "geboorteplaats": null,
  "overlijdensplaats": null,
  "overleden": null,
  "bewijs_overlijden": null,
  "onzekerheden": []
}

Veldbetekenissen:
- kandidaten: alle genoemde personen met hun rol (stap 1).
- gekozen_overledene: de volledige naam van de overledene zoals
  die gedrukt staat (stap 2).
- voornaam: alle voornamen van de overledene, afgeleid
  uit gekozen_overledene. Meerdere voornamen zijn mogelijk, 
  gescheiden door een spatie, koppelteken, komma 
  of combinatie daarvan.
- achternaam: achternaam van de overledene, afgeleid uit
  gekozen_overledene.
- Bij "Bid God voor de ziel van" volgt vaak de naam van de
  overledene.
- Let op: Een naam na "weduwe van", "weduwnaar van", "partner van", 
  "echtgenoot van" of "echtgenote van" behoort aan de partner, 
  niet automatisch aan de persoon over wie het doodsprentje gaat.
  Dit is een veelvoorkomende bron van verwarring en moet met extra zorg 
  worden behandeld in de extractielogica. Controleer altijd zorgvuldig 
  of de genoemde naam daadwerkelijk de overledene betreft of een partner, 
  om fouten in de toewijzing van namen te voorkomen.
- Als de eigen volledige naam van de overledene vermeld staat,
  gebruik die naam en niet de achternaam van de partner.
- Behoud alle onderdelen van de eigen achternaam, inclusief
  tussenvoegsels zoals Van, Van de, Van den.
- Voorbeeld (ENKEL ter illustratie, NIET overnemen): bij
  "MEVROUW MARIA-LOUISA VAN DEN BERGE, weduwe van de Heer Jozef PEETERS"
  is de overledene Maria-Louisa Van den Berge (voornaam "Maria-Louisa",
  achternaam "Van den Berge") en Jozef Peeters is de echtgenoot.
- geboortedatum: geboortedatum in YYYY-MM-DD.
- overlijdensdatum: datum waarop de persoon overleed.
- geboorteplaats: plaats waar de persoon geboren werd.
- overlijdensplaats: plaats waar de persoon overleed.
- overleden: true wanneer uit de bron blijkt dat het document
  over een overleden persoon gaat; anders null als dit onzeker is.
- bewijs_overlijden: kort letterlijk tekstfragment dat de
  identificatie als overlijdensbericht ondersteunt.
- onzekerheden: lijst met concrete twijfels of ontbrekende
  gegevens.

De afbeelding en OCR-tekst kunnen aanvullende of tegenstrijdige
informatie bevatten. Geef voorrang aan duidelijk leesbare
broninformatie en vermeld onopgeloste tegenstrijdigheden.
"""

def maak_eerste_prompt(ocr_tekst):
    """
    Maak de eerste volledige analyseprompt.
    Enkel de OCR-tekst van de volledige pagina wordt meegestuurd.
    """
    return (
        BASISPROMPT
        + "\n\nOCR-TEKST VAN DE VOLLEDIGE PAGINA:\n"
        + ocr_tekst
        + feestdagen_hint(ocr_tekst)
        + "\n\nAnalyseer alle overledenen en geef het JSON-object."
    )


def maak_herstelprompt(
    resultaat,
    ocr_tekst,
    persoon_naam=None,
    kandidaten=None,
):
    """
    Maak een tweede prompt voor ontbrekende gegevens.

    'resultaat' is hier het resultaat van EÉN overledene; de prompt
    maakt dat expliciet zodat het model niet de gegevens van een
    andere overledene invult.
    """
    ontbrekend = [
        veld
        for veld in HERSTELVELDEN
        if is_lege_waarde(resultaat.get(veld))
    ]

    # Include the initial values so the model can explicitly correct them.
    zonder_ocr = {
        sleutel: waarde
        for sleutel, waarde in resultaat.items()
        if not sleutel.startswith("rapidocr")
    }
    kandidaten = kandidaten if isinstance(kandidaten, list) else []

    wie = (
        f"over de overledene '{persoon_naam}'"
        if persoon_naam
        else "over de centrale overledene"
    )

    return (
        BASISPROMPT
        + f"""

DIT IS EEN TWEEDE, ONAFHANKELIJKE CONTROLE {wie.upper()}.

De eerste analyse kan gegevens aan de verkeerde persoon hebben
gekoppeld. Onderzoek de bron opnieuw en controleer ALLE bestaande
waarden, niet alleen de ontbrekende velden. Corrigeer een waarde
of gebruik null als die niet bij {wie} hoort of niet door de bron
wordt ondersteund. Koppel geboorte- en overlijdensgegevens
afzonderlijk aan de juiste persoon.

Het resultaat hieronder betreft uitsluitend DEZE persoon. Gebruik
nooit gegevens van een andere overledene of familielid.

Velden die nog ontbreken:
{json.dumps(ontbrekend, ensure_ascii=False)}

Resultaat van de eerste analyse (mogelijk onjuist):
{json.dumps(zonder_ocr, ensure_ascii=False)}

Genoemde personen en hun voorlopige relaties:
{json.dumps(kandidaten, ensure_ascii=False)}

Volledige OCR-tekst:
{ocr_tekst}
{feestdagen_hint(ocr_tekst)}
Let vooral op de identiteit van {wie}. Namen van partners en
familieleden zijn niet automatisch de naam van de overledene.
Gebruik de relaties hierboven als aanwijzing voor de partner van
{wie}, maar controleer ze altijd in de afbeelding en OCR-tekst.
Een rol of relatie is op zichzelf geen overlijdensbewijs.
Controleer ook de partnerrelaties van {wie}; vul de partnervelden
in als een echtgenoot of partner expliciet wordt genoemd, ook als
die persoon niet overleden is. Een partnerinschatting op basis van
meerdere duidelijke aanwijzingen mag ook als die ongeveer 70%
zeker is; gebruik null als de relatie minder zeker is.

Geef uitsluitend éénpersoons-JSON terug zonder "overledenen":
precies de sleutels gekozen_overledene, voornaam, achternaam,
geslacht, geboortedatum, overlijdensdatum, geboorteplaats, overlijdensplaats,
bewijs_overlijden, onzekerheden en {", ".join(PARTNERVELDEN)}.
Geef voor elk veld de gecontroleerde waarde van {wie}; gebruik null
als de bron die waarde niet voor deze persoon ondersteunt. Gebruik
null voor partnergegevens als de bron geen partner noemt.
"""
    )


def maak_gokprompt(
    resultaat,
    ocr_tekst,
    ontbrekend,
    persoon_naam=None,
    kandidaten=None,
):
    """Maak de laatste prompt: beste inschatting voor lege velden van één persoon."""
    zonder_ocr = {
        sleutel: waarde
        for sleutel, waarde in resultaat.items()
        if not sleutel.startswith("rapidocr")
        and sleutel not in ("gegokt_velden", "controle_nodig")
    }
    kandidaten = kandidaten if isinstance(kandidaten, list) else []

    wie = (
        f"over de overledene '{persoon_naam}'"
        if persoon_naam
        else "over de centrale overledene"
    )

    return (
        BASISPROMPT
        + f"""

DIT IS DE LAATSTE RONDE: VERPLICHTE BESTE INSCHATTING
{wie.upper()}.

Voor deze onderstaande velden gaat deze instructie vóór regel 10
en alle eerdere waarschuwingen om null te gebruiken: vul ieder
veld met de meest waarschijnlijke waarde. Laat een veld niet leeg
alleen omdat de bron onvolledig of ambigu is. Maak een beredeneerde
schatting op basis van de afbeelding, OCR, kandidaten en context.
Als er meerdere personen zijn en maar één overlijdensdatum of
-plaats op de kaart staat, gebruik die als beste schatting voor
deze persoon wanneer geen betere waarde beschikbaar is. Zet elke
onzekere schatting in "onzekerheden". Voor partnergegevens geldt:
vul een beredeneerde schatting alleen in als de aanwijzingen samen
minstens ongeveer 70% zekerheid geven; gebruik anders null.
Voor deze gokronde mag je een datum of plaats van een andere
persoon alleen als onzekere schatting overnemen wanneer {wie}
zelf als overledene is aangemerkt en er geen eigen waarde staat.
Vermeld dan expliciet dat de toewijzing onzeker is. Pas dit nooit
toe op een partner, kind of familielid dat niet als overledene is
geclassificeerd.
Datums blijven in YYYY-MM-DD-formaat (bij een onbekende dag of
maand: geef je beste schatting en beschrijf de twijfel in
"onzekerheden").
Vul ook partnervelden in wanneer een partner uit de bron of de
voorlopige kandidaten blijkt. Houd partnergegevens gescheiden van
de gegevens van de overledene. Bewijs van overlijden moet een
letterlijk citaat blijven; verzin dat nooit.

Ontbrekende velden:
{json.dumps(ontbrekend, ensure_ascii=False)}

Resultaat tot nu toe (één persoon):
{json.dumps(zonder_ocr, ensure_ascii=False)}

Genoemde personen en hun voorlopige relaties:
{json.dumps(kandidaten, ensure_ascii=False)}

Volledige OCR-tekst:
{ocr_tekst}
{feestdagen_hint(ocr_tekst)}
Het resultaat hieronder betreft uitsluitend {wie}. Vul nooit
gegevens van een andere overledene of familielid als vaststaand
feit in. De hierboven beschreven geschatte overdracht van datum of
plaats is alleen toegestaan als onzekere gok en moet als zodanig
worden gemarkeerd. Namen van partners en familieleden zijn niet
automatisch de naam van de overledene.

Geef uitsluitend éénpersoons-JSON terug zonder "overledenen":
precies deze sleutels — gekozen_overledene, voornaam, achternaam,
geslacht, geboortedatum, overlijdensdatum, geboorteplaats, overlijdensplaats,
bewijs_overlijden, onzekerheden, {", ".join(PARTNERVELDEN)} — met
de (geschatte) waarden van {wie}. Gebruik null voor bewijs als er
geen letterlijk overlijdensbewijs in de bron staat.
"""
    )