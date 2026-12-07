"""Faithful FR→EN and EN→nb (bokmål) copy replacements for bundled templates."""

from __future__ import annotations

# Strings flagged for native-speaker review (appended in agent report).
UNCERTAIN_STRINGS: list[str] = []

CHERCHE_FR_EN: list[tuple[str, str]] = [
    ("Cherche en Corps FR", "Cherche en Corps"),
    ("CRÉATION · UN DUO DE OUILI NANA & RAPHAËL SAINT-LAURENT", "CREATION · A DUO BY OUILI NANA & RAPHAËL SAINT-LAURENT"),
    ("CRÉATION · UN DUO DE OUILI NANA &amp; RAPHAËL SAINT-LAURENT", "CREATION · A DUO BY OUILI NANA &amp; RAPHAËL SAINT-LAURENT"),
    ("· 2 interprètes", "· 2 performers"),
    ("scène & plein air", "stage & open air"),
    ("scène &amp; plein air", "stage & open air"),
    ("La quête de sens et de joie dans un monde en mouvement.", "A search for meaning and joy in a world in motion."),
    (
        "Le titre joue sur « chercher avec le corps » et l'écho d'un « encore » — l'exploration et l'éternel retour. À travers une série de tableaux liés, les danseurs passent de la tension au relâchement, de la connexion à la solitude, de la fragilité à la résilience. Ces contrastes reflètent nos contradictions intérieures tout en laissant entrevoir une possible harmonie.",
        'The title plays on "searching with the body" and the echo of "again": exploration and eternal return. Through a series of linked tableaux, the dancers move from tension to release, from connection to solitude, from fragility to resilience. These contrasts reflect our inner contradictions while hinting at a possible harmony.',
    ),
    (
        "Au fond, la pièce demande comment coexister malgré nos différences, et comment les quêtes individuelles s'accordent à un rythme collectif. Elle embrasse l'incertitude et invite à trouver du sens non dans des réponses figées, mais dans le geste partagé — ensemble et séparément.",
        "At its core, the piece asks how to coexist despite our differences, and how individual quests align with a collective rhythm. It embraces uncertainty and invites us to find meaning not in fixed answers, but in the shared gesture, together and apart.",
    ),
    ("Distribution", "Credits"),
    ("Vidéos", "Videos"),
    ("TEASER", "TEASER"),
    ("RÉFÉRENCE · SAN FRANCISCO", "REFERENCE · SAN FRANCISCO"),
    ("Contactez-nous pour obtenir la captation complète.", "Contact us to receive the full recording."),
    ("plus de vidéos sur la chaîne ↗", "more on our YouTube channel ↗"),
    ("durée ·", "duration ·"),
    ("chorégraphie · interprétation", "choreography · performance"),
    ("dossier de diffusion ↓", "download dossier ↓"),
    ("Les interprètes", "The performers"),
    ("Tarifs", "Performance fees"),
    ("Réserver Cherche en Corps ?", "Book Cherche en Corps?"),
    ("adaptable — plateau, festival, plein air", "adaptable: stage, festival, open air"),
    (
        "Compagnie binationale — un chorégraphe-interprète à Oslo, l'autre à Paris. Une collaboration franco-norvégienne où le hip-hop dialogue avec la danse contemporaine.",
        "A binational company: one choreographer-performer in Oslo, the other in Paris. A Franco-Norwegian collaboration where hip-hop meets contemporary dance.",
    ),
    ("Une seule représentation", "Single performance"),
    ("Deux représentations", "Two performances"),
    ("Trois représentations", "Three performances"),
    ("Une présentation pour un public ciblé.", "One presentation for a targeted audience."),
    ("Portée élargie, 250 € économisés par représentation.", "Expanded reach, €250 saved per show."),
    ("Meilleur rapport qualité-prix — 1 500 € d'économies au total.", "Best value — €1,500 total savings."),
    (
        "Tarifs indicatifs pour la version d'une heure. Versions 30 minutes et 10 minutes disponibles — contactez-nous. Ateliers et rencontres en complément : voir la page",
        "Indicative rates for the 1-hour version. 30-minute and 10-minute versions available — contact us. Workshops and talks as add-ons: see the",
    ),
    ("pack de tournée ↓", "touring pack ↓"),
    ("nous écrire →", "get in touch →"),
    (
        "bboy formé au Black Blanc Beur et Yeah Yellow, fondateur de THT. Il a dansé des États-Unis à l'Égypte.",
        "bboy trained with Black Blanc Beur and Yeah Yellow, founder of THT. He has performed from the US to Egypt.",
    ),
    (
        "bboy nourri par la danse contemporaine et une pratique somatique, il interroge la tradition par une recherche esthétique et philosophique du corps.",
        "a bboy shaped by contemporary dance and somatic practice, questioning tradition through an aesthetic and philosophical inquiry of the body.",
    ),
]

# Homepage EN block and shared EN UI (applied when lang is nb after EN block is selected).
SITE_EN_NO: list[tuple[str, str]] = [
    ("COMPAGNIE THT", "THT company"),
    ("compagnie tht", "THT company"),
    ("THT Company", "THT company"),
    ("workshops", "verksteder"),
    ("WORKS · WORKSHOPS · EVENTS", "VERK · VERKSTEDER · ARRANGEMENTER"),
    ("Urban dance.", "Urban dance."),
    ("First and foremost, dance.", "Først og fremst, dans."),
    (
        "Far from preconceived images, THT presents hip-hop and bboying for what they truly are: dance.",
        "Langt fra forutinntatte bilder viser THT hip-hop og bboying for det de virkelig er: dans.",
    ),
    ("discover the works ↓", "utforsk verkene ↓"),
    (
        "Three works in repertoire, solo to trio — built for main stages and open-air events alike.",
        "Tre verk i repertoaret, solo til trio: laget for både hovedscener og utendørs arrangementer.",
    ),
    (
        "Beginner workshops for all ages — hip-hop freestyle, bboying, house, popping — and an advanced bboying lab: style, musicality, technique.",
        "Nybegynnerverksteder for alle aldre: hip-hop freestyle, bboying, house, popping, og et avansert bboying-lab: stil, musikalitet, teknikk.",
    ),
    (
        "Battles, choreographed shows, photo & video — an eclectic team celebrating hip-hop culture.",
        "Battles, koreograferte forestillinger, foto og video: et eklektisk team som feirer hip-hop-kulturen.",
    ),
    ("REPERTOIRE 26–27 · AVAILABLE FOR TOURING", "REPERTOAR 26–27 · TILGJENGELIG FOR TURNÉ"),
    ("solo · 55 min · Ouili Nana", "solo · 55 min · Ouili Nana"),
    ("duet · 50 min · Nana / Saint-Laurent", "duo · 50 min · Nana / Saint-Laurent"),
    ("trio · 20 min · premiered 2025", "trio · 20 min · premiered 2025"),
    ("12 March 2027", "12. mars 2027"),
    (
        "Advanced bboying lab —",
        "Avansert bboying-lab:",
    ),
    (
        "every dancer is pushed to find their own voice: originality, personal expression, musicality, technique.",
        "hver danser oppfordres til å finne sin egen stemme: originalitet, personlig uttrykk, musikalitet, teknikk.",
    ),
    ("Beginner workshops —", "Nybegynnerverksteder:"),
    (
        "first steps into urban dance: hip-hop freestyle, bboying, house dance, popping. All ages.",
        "første steg inn i urban dance: hip-hop freestyle, bboying, house dance, popping. Alle aldre.",
    ),
    ("book a workshop →", "bestill verksted →"),
    ("artistic direction · choreography · performance", "kunstnerisk ledelse · koreografi · dans"),
    (
        "Trained with Black Blanc Beur and Yeah Yellow, a bboy first, he performed from the US to Egypt before founding THT. First prize for choreography at the Theater Without Funds festival (Alexandria).",
        "Utdannet ved Black Blanc Beur og Yeah Yellow, bboy først, han har danset fra USA til Egypt før han grunnla THT. Førstepris for koreografi ved Theater Without Funds-festivalen (Alexandria).",
    ),
    (
        "A bboy shaped by contemporary dance and somatic practice, he questions tradition through an aesthetic and philosophical inquiry of the body.",
        "En bboy formet av samtidsdans og somatisk praksis, han undersøker tradisjon gjennom en estetisk og filosofisk utforskning av kroppen.",
    ),
    ("lighting design · scenography", "lysdesign · scenografi"),
    (
        "Together with Tony Cordella and Tessa Raguel (performers, WINDOWS), he completes a team where light is part of the choreography.",
        "Sammen med Tony Cordella og Tessa Raguel (dansere, WINDOWS) fullender han et team der lyset er en del av koreografien.",
    ),
    ("youtube channel ↗", "YouTube-kanal ↗"),
    ("▶ FLEUR — trailer", "▶ FLEUR — trailer"),
    ("▶ Cherche en Corps — teaser", "▶ Cherche en Corps — teaser"),
    ("Stay in the loop", "Hold deg oppdatert"),
    ("Tour dates, new work, a few emails per season.", "Turnédatoer, nytt verk, noen få e-poster per sesong."),
    ("Email address *", "E-postadresse *"),
    ("City (optional)", "By (valgfritt)"),
    ("Organisation (optional)", "Organisasjon (valgfritt)"),
    (
        "I agree that my details (name, email, city, organisation) may be stored to send me THT Company news. I can withdraw consent anytime at compagnie.tht@gmail.com (GDPR).",
        "Jeg samtykker i at opplysningene mine (navn, e-post, by, organisasjon) kan lagres for å sende meg nyheter fra THT company. Jeg kan når som helst trekke samtykket tilbake på compagnie.tht@gmail.com (GDPR).",
    ),
    ("booking →", "booking →"),
    # Fleur EN → NO
    ("A WORK BY OUILI NANA", "ET VERK AV OUILI NANA"),
    (
        "A spellbinding journey where grace meets raw performance.",
        "En fengslende reise der ynde møter rå uttrykksevne.",
    ),
    (
        "Inseparable from the time it dances with, beauty endlessly veils and unveils itself. FLEUR tells this story through the language of the body and hip-hop dance. Like a flower feeding on its environment, beauty draws on our desires and our subjectivity, building a path where its movements open — until it fully blooms. Yet the flower, like beauty, so perfect in our eyes, remains ephemeral and fragile — to neglect, and to its own ecosystem.",
        "Uatskillelig fra tiden den danser med, skjuler og avslører skjønnheten seg i det uendelige. FLEUR forteller denne historien gjennom kroppens språk og hip-hop-dans. Som en blomst som henter næring fra omgivelsene, henter skjønnheten fra våre ønsker og vår subjektivitet, og åpner en vei der bevegelsene blomstrer. Blomsten, som skjønnheten, kan virke fullkommen, men er flyktig og skjør, overfor forsømmelse og sitt eget økosystem.",
    ),
    (
        "FLEUR presents the initiatory journey of a dancer through his [REDACTED] and his discovery of his environment, using the metaphor of a flower. Through gesture and dance, this metaphor illustrates the notion of grace and beauty, as well as the constant interaction between our individuality and our environment.",
        "FLEUR skildrer en dansers initiasjonsreise og oppdagelsen av omgivelsene, med blomsten som metafor. Gjennom gest og dans viser metaforen ynde og skjønnhet, og samspillet mellom vår individualitet og omgivelsene.",
    ),
    (
        "Born into a family of artists, Ouili discovered hip-hop dance in 2011 in Carrières-sous-Poissy. Trained with Black Blanc Beur and Yeah Yellow, a floor-focused bboy who also moves standing, he performed from the US to Egypt before turning to choreography. In Alexandria, at the Theater Without Funds festival, the first draft of FLEUR won him his first prize.",
        "Født i en kunstnerfamilie oppdaget Ouili hip-hop-dans i 2011 i Carrières-sous-Poissy. Utdannet ved Black Blanc Beur og Yeah Yellow, en bboy med fokus på gulvet som også beveger seg stående, han danset fra USA til Egypt før han vendte seg mot koreografi. I Alexandria, ved Theater Without Funds-festivalen, ga første utkast av FLEUR ham hans første pris.",
    ),
    ("direction · performance · lighting · music composition", "regi · dans · lys · musikkomposisjon"),
    ("CHOREOGRAPHIC INTENT", "KOREOGRAFISK INTENSJON"),
    (
        "FLEUR is meant to be an accessible show. Its narrative, though very abstract, is built on strong, striking images, like moving photographs, to guide the audience and immerse them in the world the show proposes.",
        "FLEUR er ment som en tilgjengelig forestilling. Fortellingen, selv om den er svært abstrakt, bygger på sterke, slående bilder, som bevegelige fotografier, for å lede publikum og dyppe dem inn i forestillingens univers.",
    ),
    (
        "The interpreter’s versatility takes the audience into completely different worlds. The show, centred mainly on bboying, draws on house dance, waacking, freestyle hip-hop and animation.",
        "Utøverens allsidighet tar publikum med til helt ulike verdener. Forestillingen, med bboying i sentrum, trekker på house dance, waacking, freestyle hip-hop og animation.",
    ),
    ("Theater Without Funds — best choreographic work", "Theater Without Funds — beste koreografiske verk"),
    ("National student dance competition — special mention", "Nasjonal studentdansekonkurranse — spesialomtale"),
    ('Finalist, "Balance ton talent"', 'Finalist, «Balance ton talent»'),
    ("SELECTED PERFORMANCES", "UTVALGTE FRAMFØRINGER"),
    ("▶ Lighting design at Le SAX", "▶ Lysdesign ved Le SAX"),
    ("▶ Photo session with LeDockerNoir", "▶ Fotosesjon med LeDockerNoir"),
    # Windows
    ("PREMIERED 2025 · CHOREOGRAPHY OUILI NANA", "PREMIERE 2025 · KOREOGRAFI OUILI NANA"),
    ("What if light didn't reveal — but confined?", "Hva om lyset ikke avslørte, men innesluttet?"),
    (
        "Inspired by Plato's allegory of the cave, WINDOWS places three dancers in windows of light cut out of the black stage. Each moves within their frame, prisoner of what they believe they see — until the windows shift, cross, and open. François Kaleka's",
        "Inspirert av Platons hulelignelse plasserer WINDOWS tre dansere i lysvinduer skåret ut av den svarte scenen. Hver beveger seg i sin ramme, fange av det de tror de ser, til vinduene forskyves, krysses og åpnes. François Kalekas",
    ),
    ("lighting · scenography", "lys · scenografi"),
    (
        "Our screens have become our windows: frames of light that claim to show the world and end up replacing it. WINDOWS brings that tension to the stage — three bodies, three frames, and the question of what we choose to look at.",
        "Skjermene våre er blitt vinduene våre: lysrammer som skal vise verden og ender med å erstatte den. WINDOWS bringer denne spenningen til scenen: tre kropper, tre rammer, og spørsmålet om hva vi velger å se på.",
    ),
    # Ateliers
    ("TEACHING · AROUND CHERCHE EN CORPS · ALL LEVELS", "UNDERVISNING · RUNDT CHERCHE EN CORPS · ALLE NIVÅ"),
    (
        "Complement the performance with activities that deepen engagement, encourage discussion, and connect the work with your community. Each offering strengthens the artistic and professional experience.",
        "Suppler forestillingen med aktiviteter som utdyper engasjement, åpner for samtale og knytter verket til publikum. Hvert tilbud styrker den kunstneriske og profesjonelle opplevelsen.",
    ),
    ("Talks & foundations", "Samtaler og grunnlag"),
    ("SHORT FORMATS · INDICATIVE FEES", "KORTE FORMAT · VEILEDENDE PRISER"),
    (
        "A conversation about our creative process and the making of Cherche en Corps.",
        "En samtale om vår skapende prosess og arbeidet med Cherche en Corps.",
    ),
    (
        "A live look at the choreographic process as the work takes shape.",
        "Et direkte innblikk i den koreografiske prosessen mens verket tar form.",
    ),
    ("B-boying foundations", "B-boying-grunnlag"),
    (
        "An introduction to floorwork, freezes, and improvisation rooted in hip-hop basics.",
        "En innføring i gulvarbeid, freezes og improvasjon med rot i hip-hop-grunnlaget.",
    ),
    ("MASTERCLASSES · HALF-DAY", "MASTERCLASSER · HALV DAG"),
    ("Dynamic storytelling", "Dynamisk fortelling"),
    (
        "A masterclass on turning emotion into movement and confident stage presence.",
        "En masterclass i å gjøre følelser til bevegelse og trygg tilstedeværelse på scenen.",
    ),
    (
        "A workshop exploring individuality, connection, and collective creation.",
        "Et verksted som utforsker individualitet, tilknytning og kollektiv skapelse.",
    ),
    (
        "A cross-disciplinary session blending hip-hop vocabulary with contemporary spatial and compositional tools.",
        "En tverrfaglig økt som blander hip-hop-vokabular med samtidige romlige og kompositoriske verktøy.",
    ),
    (
        "Activities can be combined to create a comprehensive program — pairing a workshop with an artist talk, or planning a full weekend of performances and engagement. Multiple bookings earn a reduction on the combined fee.",
        "Aktivitetene kan kombineres til et helhetlig program: verksted sammen med kunstnersamtale, eller en hel helg med forestillinger og møter. Flere bestillinger gir reduksjon på samlet pris.",
    ),
    ("reduction on combined fee", "reduksjon på samlet pris"),
    (
        "Content, length and progression adapt to your audience, your venue and your goals. Tell us what you have in mind — we build the format with you.",
        "Innhold, lengde og progresjon tilpasses publikum, sted og mål. Fortell hva du ønsker, så bygger vi formatet sammen med deg.",
    ),
    # Contact
    (
        "Booking a show, planning a workshop, a battle, a photo or video project — write to us, we answer fast.",
        "Booking av forestilling, verksted, battle, foto- eller videoprosjekt: skriv til oss, vi svarer raskt.",
    ),
    ("Carrières-sous-Poissy — Paris region, FR", "Carrières-sous-Poissy — Paris-regionen, FR"),
    ("WINDOWS — on request", "WINDOWS — på forespørsel"),
    ("name", "navn"),
    ("venue / organization (optional)", "spillested / organisasjon (valgfritt)"),
    ("send →", "send →"),
    ("sending…", "sender …"),
    (
        "Your message has been sent. We will get back to you soon — in the meantime, teasers are on our YouTube channel.",
        "Meldingen din er sendt. Vi svarer så snart vi kan. I mellomtiden finner du teasere på YouTube-kanalen vår.",
    ),
]

CHERCHE_EN_NO: list[tuple[str, str]] = [
    ("CREATION · A DUO BY OUILI NANA & RAPHAËL SAINT-LAURENT", "SKAPE · EN DUO AV OUILI NANA OG RAPHAËL SAINT-LAURENT"),
    ("CREATION · A DUO BY OUILI NANA &amp; RAPHAËL SAINT-LAURENT", "SKAPE · EN DUO AV OUILI NANA OG RAPHAËL SAINT-LAURENT"),
    ("· 2 performers", "· 2 utøvere"),
    ("stage & open air", "scene og utendørs"),
    ("A search for meaning and joy in a world in motion.", "Et søk etter mening og glede i en verden i bevegelse."),
    (
        'The title plays on "searching with the body" and the echo of "again": exploration and eternal return. Through a series of linked tableaux, the dancers move from tension to release, from connection to solitude, from fragility to resilience. These contrasts reflect our inner contradictions while hinting at a possible harmony.',
        'Tittelen leker med «å søke med kroppen» og ekkoet av «ennå»: utforskning og evig tilbakekomst. Gjennom en serie sammenhengende tablåer beveger danserne seg fra spenning til lettelse, fra nærhet til ensomhet, fra skjørhet til motstandskraft. Disse kontrastene speiler våre indre motsetninger og antyder en mulig harmoni.',
    ),
    (
        "At its core, the piece asks how to coexist despite our differences, and how individual quests align with a collective rhythm. It embraces uncertainty and invites us to find meaning not in fixed answers, but in the shared gesture, together and apart.",
        "I kjernen spør stykket hvordan vi kan sameksistere til tross for ulikheter, og hvordan individuelle søk følger en kollektiv rytme. Det omfavner usikkerhet og inviterer til å finne mening, ikke i faste svar, men i det delte bevegelsen, sammen og hver for seg.",
    ),
    ("Credits", "Medvirkende"),
    ("Videos", "Videoer"),
    ("duration ·", "varighet ·"),
    ("choreography · performance", "koreografi · dans"),
    ("download dossier ↓", "last ned dossier ↓"),
    ("The performers", "Utøverne"),
    ("Performance fees", "Honorarer"),
    ("Book Cherche en Corps?", "Bestille Cherche en Corps?"),
    ("adaptable: stage, festival, open air", "tilpassbart: scene, festival, utendørs"),
    (
        "A binational company: one choreographer-performer in Oslo, the other in Paris. A Franco-Norwegian collaboration where hip-hop meets contemporary dance.",
        "Et binasjonalt kompani: én koreograf-utøver i Oslo, den andre i Paris. Et fransk-norsk samarbeid der hip-hop møter samtidsdans.",
    ),
    ("Contact us to receive the full recording.", "Kontakt oss for å få den fulle opptakelsen."),
    ("REFERENCE · SAN FRANCISCO", "REFERANSE · SAN FRANCISCO"),
    ("more on our YouTube channel ↗", "mer på YouTube-kanalen vår ↗"),
    ("Single performance", "Én forestilling"),
    ("Two performances", "To forestillinger"),
    ("Three performances", "Tre forestillinger"),
    ("One presentation for a targeted audience.", "Én visning for et målrettet publikum."),
    ("Expanded reach, €250 saved per show.", "Større rekkevidde, €250 spart per forestilling."),
    ("Best value — €1,500 total savings.", "Best verdi: €1 500 spart totalt."),
    (
        "Indicative rates for the 1-hour version. 30-minute and 10-minute versions available — contact us. Workshops and talks as add-ons: see the",
        "Veiledende priser for én-timesversjonen. 30- og 10-minuttersversjoner tilgjengelig. Kontakt oss. Verksteder og samtaler som tillegg: se",
    ),
    ("touring pack ↓", "turnépakke ↓"),
    ("get in touch →", "ta kontakt →"),
    (
        "bboy trained with Black Blanc Beur and Yeah Yellow, founder of THT. He has performed from the US to Egypt.",
        "bboy utdannet ved Black Blanc Beur og Yeah Yellow, grunnlegger av THT. Han har danset fra USA til Egypt.",
    ),
    (
        "a bboy shaped by contemporary dance and somatic practice, questioning tradition through an aesthetic and philosophical inquiry of the body.",
        "en bboy formet av samtidsdans og somatisk praksis, som undersøker tradisjon gjennom en estetisk og filosofisk utforskning av kroppen.",
    ),
]

# Mark a few wording choices for native review
UNCERTAIN_STRINGS.extend(
    [
        "nb: «SKAPE · EN DUO» (CREATION · A DUO): confirm natural billing Norwegian.",
        "nb: «Honorarer» for performance fees (vs. «Forestillingspriser»).",
        "nb: «turnépakke» for touring pack.",
        "nb: FLEUR paragraph with [REDACTED] token left as in EN bundle.",
        "nb: wording for «neglect» in FLEUR flower paragraph (forsømmelse).",
        "en: «Credits» for French «Distribution» on Cherche page.",
    ]
)


def apply_pairs(template: str, pairs: list[tuple[str, str]]) -> str:
    for src, dst in sorted(pairs, key=lambda x: -len(x[0])):
        template = template.replace(src, dst)
    return template