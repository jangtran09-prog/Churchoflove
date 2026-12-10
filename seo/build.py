#!/usr/bin/env python3
"""Builds the SEO pages for churchoflove.app into ./out (drop into the site's dist/).

    python3 build.py        # writes out/ and runs the self-checks

A page lives at out/<path>.html and is served at /<path> (same as chapel.html -> /chapel).
To add a page: append one entry to PAGES with an "en" and an "es" version.
"""
import html, json, pathlib, re

SITE = "https://churchoflove.app"
HERE = pathlib.Path(__file__).parent
OUT = HERE / "out"
# Routes that already exist on the live site (links to them are allowed by the self-check).
LIVE = {"/", "/chapel", "/chapel?account", "/pricing", "/terms", "/privacy", "/refund-policy"}

T = {  # shared interface strings
    "en": dict(brand="Church of Love", enter="Enter the chapel", candle="Light a candle", rosary="Rosary",
               father="Father Gabriel", examen="Examination of conscience", other="Español", pray="Pray",
               doors="The doors are open.", guest="No account needed. Walk in and read the prayers as a guest.",
               foot="A quiet chapel online. Father Gabriel is an AI companion. For sacramental confession, visit a priest.",
               privacy='What you share belongs to you, as described in our <a href="/privacy">Privacy Policy</a>.',
               legal=[("Sign in", "/chapel?account"), ("Pricing", "/pricing"), ("Terms of service", "/terms"),
                      ("Privacy policy", "/privacy"), ("Refund policy", "/refund-policy")]),
    "es": dict(brand="Iglesia del Amor", enter="Entrar a la capilla", candle="Encender una vela", rosary="Rosario",
               father="Padre Gabriel", examen="Examen de conciencia", other="English", pray="Rezar",
               doors="Las puertas están abiertas.", guest="No necesitas cuenta. Entra y lee las oraciones como invitado.",
               foot="Una capilla tranquila en línea. El padre Gabriel es un compañero creado con inteligencia artificial. Para la confesión sacramental, acude a un sacerdote.",
               privacy='Lo que compartes te pertenece, como explica nuestra <a href="/privacy">Política de privacidad</a> (en inglés).',
               legal=[("Iniciar sesión", "/chapel?account"), ("Precios", "/pricing"), ("Términos", "/terms"),
                      ("Privacidad", "/privacy"), ("Reembolsos", "/refund-policy")]),
}

PRAYERS = {
    "en": [("Our Father", "Our Father, who art in heaven, hallowed be thy name; thy kingdom come; thy will be done on earth as it is in heaven. Give us this day our daily bread; and forgive us our trespasses, as we forgive those who trespass against us; and lead us not into temptation, but deliver us from evil. Amen."),
           ("Hail Mary", "Hail Mary, full of grace, the Lord is with thee. Blessed art thou among women, and blessed is the fruit of thy womb, Jesus. Holy Mary, Mother of God, pray for us sinners, now and at the hour of our death. Amen."),
           ("Glory Be", "Glory be to the Father, and to the Son, and to the Holy Spirit, as it was in the beginning, is now, and ever shall be, world without end. Amen.")],
    "es": [("Padre nuestro", "Padre nuestro, que estás en el cielo, santificado sea tu Nombre; venga a nosotros tu reino; hágase tu voluntad en la tierra como en el cielo. Danos hoy nuestro pan de cada día; perdona nuestras ofensas, como también nosotros perdonamos a los que nos ofenden; no nos dejes caer en la tentación, y líbranos del mal. Amén."),
           ("Ave María", "Dios te salve, María, llena eres de gracia; el Señor es contigo. Bendita tú eres entre todas las mujeres, y bendito es el fruto de tu vientre, Jesús. Santa María, Madre de Dios, ruega por nosotros, pecadores, ahora y en la hora de nuestra muerte. Amén."),
           ("Gloria", "Gloria al Padre, y al Hijo, y al Espíritu Santo. Como era en el principio, ahora y siempre, por los siglos de los siglos. Amén.")],
}

# (English name, Spanish name, scripture ref or None, fruit en, fruit es)
MYSTERIES = {
    "joyful": ("Joyful Mysteries", "Misterios Gozosos", [
        ("The Annunciation", "La Anunciación", "Lk 1:26-38", "humility", "humildad"),
        ("The Visitation", "La Visitación", "Lk 1:39-56", "love of neighbour", "amor al prójimo"),
        ("The Nativity", "El Nacimiento de Jesús", "Lk 2:1-20", "poverty of spirit", "pobreza de espíritu"),
        ("The Presentation in the Temple", "La Presentación en el Templo", "Lk 2:22-38", "obedience", "obediencia"),
        ("The Finding of Jesus in the Temple", "El Niño perdido y hallado en el Templo", "Lk 2:41-52", "joy in finding Jesus", "la alegría de encontrar a Jesús")]),
    "sorrowful": ("Sorrowful Mysteries", "Misterios Dolorosos", [
        ("The Agony in the Garden", "La Oración en el Huerto", "Mt 26:36-46", "sorrow for sin", "dolor de los pecados"),
        ("The Scourging at the Pillar", "La Flagelación", "Jn 19:1", "purity", "pureza"),
        ("The Crowning with Thorns", "La Coronación de espinas", "Mt 27:27-31", "courage", "fortaleza"),
        ("The Carrying of the Cross", "Jesús con la cruz a cuestas", "Lk 23:26-32", "patience", "paciencia"),
        ("The Crucifixion", "La Crucifixión y muerte de Jesús", "Lk 23:33-46", "perseverance", "perseverancia")]),
    "glorious": ("Glorious Mysteries", "Misterios Gloriosos", [
        ("The Resurrection", "La Resurrección", "Mt 28:1-10", "faith", "fe"),
        ("The Ascension", "La Ascensión", "Acts 1:6-11", "hope", "esperanza"),
        ("The Descent of the Holy Spirit", "La Venida del Espíritu Santo", "Acts 2:1-13", "love of God", "amor a Dios"),
        ("The Assumption of Mary", "La Asunción de María", None, "the grace of a happy death", "la gracia de una buena muerte"),
        ("The Coronation of Mary", "La Coronación de María", "Rev 12:1", "trust in Mary's intercession", "confianza en la intercesión de María")]),
    "luminous": ("Luminous Mysteries", "Misterios Luminosos", [
        ("The Baptism in the Jordan", "El Bautismo en el Jordán", "Mt 3:13-17", "openness to the Holy Spirit", "apertura al Espíritu Santo"),
        ("The Wedding at Cana", "Las Bodas de Caná", "Jn 2:1-11", "to Jesus through Mary", "a Jesús por María"),
        ("The Proclamation of the Kingdom", "El Anuncio del Reino", "Mk 1:14-15", "conversion", "conversión"),
        ("The Transfiguration", "La Transfiguración", "Mt 17:1-8", "desire for holiness", "deseo de santidad"),
        ("The Institution of the Eucharist", "La Institución de la Eucaristía", "Mt 26:26-29", "adoration", "adoración")]),
}
DAYS = [("monday", "lunes", "Monday", "joyful"), ("tuesday", "martes", "Tuesday", "sorrowful"),
        ("wednesday", "miercoles", "Wednesday", "glorious"), ("thursday", "jueves", "Thursday", "luminous"),
        ("friday", "viernes", "Friday", "sorrowful"), ("saturday", "sabado", "Saturday", "joyful"),
        ("sunday", "domingo", "Sunday", "glorious")]
ES_DAY = {"lunes": "lunes", "martes": "martes", "miercoles": "miércoles", "jueves": "jueves",
          "viernes": "viernes", "sabado": "sábado", "domingo": "domingo"}
ES_BOOK = {"Lk": "Lc", "Mk": "Mc", "Acts": "Hch", "Rev": "Ap"}


def es_ref(ref):
    book, verses = ref.split(" ")
    return f"{ES_BOOK.get(book, book)} {verses.replace(':', ',')}"


def prayers_html(lang):
    return "".join(f"<h3>{n}</h3><p class=prayer>{t}</p>" for n, t in PRAYERS[lang])


def mysteries_html(lang, key):
    i = 0 if lang == "en" else 1
    rows = []
    for m in MYSTERIES[key][2]:
        ref = m[2] and (m[2] if lang == "en" else es_ref(m[2]))
        fruit = ("Fruit: " if lang == "en" else "Fruto: ") + m[3 + i]
        rows.append(f"<li><strong>{m[i]}</strong>{f' ({ref})' if ref else ''}. {fruit}.</li>")
    return "<ol>" + "".join(rows) + "</ol>"


HOW = {
    "en": """<ol><li>Make the Sign of the Cross and say the Apostles' Creed.</li><li>Say one Our Father, three Hail Marys and one Glory Be.</li><li>Announce the first mystery and say one Our Father.</li><li>Say ten Hail Marys while you think about the mystery, then one Glory Be.</li><li>Do the same for the other four mysteries.</li><li>Finish with the Hail, Holy Queen and the Sign of the Cross.</li></ol>""",
    "es": """<ol><li>Haz la señal de la cruz y reza el Credo.</li><li>Reza un Padre nuestro, tres Avemarías y un Gloria.</li><li>Anuncia el primer misterio y reza un Padre nuestro.</li><li>Reza diez Avemarías mientras meditas el misterio y termina con un Gloria.</li><li>Haz lo mismo con los otros cuatro misterios.</li><li>Termina con la Salve y la señal de la cruz.</li></ol>""",
}


def day_table(lang):
    i = 0 if lang == "en" else 1
    head = ("Day", "Mysteries") if lang == "en" else ("Día", "Misterios")
    rows = "".join(
        f'<tr><td><a href="{"/rosary/" + d[0] if lang == "en" else "/es/rosario/" + d[1]}">{d[2] if lang == "en" else ES_DAY[d[1]].capitalize()}</a></td><td>{MYSTERIES[d[3]][i]}</td></tr>'
        for d in DAYS)
    return f"<table><tr><th>{head[0]}</th><th>{head[1]}</th></tr>{rows}</table>"


def day_page(d):
    en_slug, es_slug, en_day, key = d
    en_set, es_set, _ = MYSTERIES[key]
    es_day = ES_DAY[es_slug]
    return dict(img="Prayer-book.webp", en=dict(
        path=f"/rosary/{en_slug}", title=f"Rosary for {en_day}: The {en_set} · Church of Love",
        desc=f"Pray the rosary online today. On {en_day} the Church prays the {en_set}: the five mysteries, their fruits and the prayers, bead by bead.",
        kicker=f"Today's rosary · {en_day}", h1=f"The rosary for {en_day}: the {en_set}",
        intro=f"On {en_day} the rosary follows the {en_set}. Read the five mysteries below, then pray them bead by bead in the chapel.",
        body=f"<h2>The five {en_set}</h2>{mysteries_html('en', key)}<h2>How to pray the rosary</h2>{HOW['en']}<h2>The prayers</h2>{prayers_html('en')}<h2>The rosary for each day</h2>{day_table('en')}"), es=dict(
        path=f"/es/rosario/{es_slug}", title=f"Santo Rosario de hoy {es_day}: {es_set} · Iglesia del Amor",
        desc=f"Reza el Santo Rosario de hoy {es_day} en línea. Los {es_set}: los cinco misterios, sus frutos y las oraciones, cuenta por cuenta.",
        kicker=f"Rosario de hoy · {es_day}", h1=f"Santo Rosario del {es_day}: {es_set}",
        intro=f"El {es_day} se rezan los {es_set}. Lee los cinco misterios y luego rézalos cuenta por cuenta en la capilla.",
        body=f"<h2>Los cinco {es_set}</h2>{mysteries_html('es', key)}<h2>Cómo rezar el rosario paso a paso</h2>{HOW['es']}<h2>Las oraciones</h2>{prayers_html('es')}<h2>El rosario de cada día</h2>{day_table('es')}"))


PAGES = [
    dict(img="Candles.webp", en=dict(
        path="/light-a-candle", title="Light a Candle Online · Free Virtual Prayer Candle · Church of Love",
        desc="Light a virtual candle online for someone you love, for the sick or for someone who has died. Add your intention and pray in a quiet Catholic chapel.",
        kicker="Votive candles", h1="Light a candle online",
        intro="Some days you cannot get to a church. Step into the chapel, walk to the candles and light one for someone you love.",
        body="""<h2>How to light your candle</h2><ol><li>Enter the chapel. You can look around as a guest.</li><li>Create a free account and walk to the candle stand.</li><li>Add an intention if you wish, then light your candle and stay to pray.</li></ol>
<h2>Who people light a candle for</h2><ul><li>A loved one who is far away</li><li>Someone who is sick or facing surgery</li><li>Someone who has died</li><li>A thanksgiving, or a decision that weighs on you</li></ul>
<h2>A prayer when you light a candle</h2><p class=prayer>Lord, let this candle be a light for you to enlighten me in my difficulties and decisions. Let it be a fire to burn away my pride and my selfishness. I cannot stay long in your church; in leaving this candle, I wish to give you something of myself. Help me to continue my prayer in all that I do today. Amen.</p>
<h2>Questions</h2><h3>Is it free?</h3><p>Yes. Lighting a candle needs only a free account.</p><h3>Does a virtual candle replace a candle in church?</h3><p>No. A candle is a sign of your prayer, and the prayer is yours wherever you are. When you can visit a church, do.</p><h3>Do I have to write an intention?</h3><p>No, the intention is optional. Our <a href="/privacy">Privacy Policy</a> explains how we treat what you share.</p>"""), es=dict(
        path="/es/encender-una-vela", title="Encender una vela virtual gratis · Iglesia del Amor",
        desc="Enciende una vela virtual gratis por alguien que amas, por un enfermo o por un difunto. Escribe tu intención y reza en una capilla católica en línea.",
        kicker="Velas votivas", h1="Encender una vela virtual",
        intro="Hay días en que no puedes llegar a una iglesia. Entra a la capilla, acércate a las velas y enciende una por alguien que amas.",
        body="""<h2>Cómo encender tu vela</h2><ol><li>Entra a la capilla. Puedes recorrerla como invitado.</li><li>Crea una cuenta gratuita y acércate a las velas.</li><li>Escribe tu intención si lo deseas, enciende la vela y quédate a rezar.</li></ol>
<h2>Por quién se enciende una vela</h2><ul><li>Por un ser querido que está lejos</li><li>Por un enfermo o por alguien que va a operarse</li><li>Por un difunto</li><li>Para dar gracias o para pedir luz en una decisión difícil</li></ul>
<p>Puedes ofrecer tu vela a Dios pidiendo la intercesión de la Virgen María o de un santo, como la Virgen de Guadalupe, san Judas Tadeo o san Antonio.</p>
<h2>Oración al encender una vela</h2><p class=prayer>Señor, que esta vela sea luz para que me ilumines en mis dificultades y decisiones. Que sea fuego para que quemes en mí todo egoísmo y orgullo. No puedo quedarme mucho tiempo en tu iglesia; al dejar esta vela encendida quiero dejarte algo de mí. Ayúdame a prolongar mi oración en todo lo que haga hoy. Amén.</p>
<h2>Preguntas</h2><h3>¿Es gratis?</h3><p>Sí. Para encender una vela solo necesitas una cuenta gratuita.</p><h3>¿La vela virtual sustituye a la vela de la iglesia?</h3><p>No. La vela es un signo de tu oración, y la oración es tuya estés donde estés. Cuando puedas visitar una iglesia, hazlo.</p><h3>¿Tengo que escribir una intención?</h3><p>No, la intención es opcional. Nuestra <a href="/privacy">Política de privacidad</a> explica cómo tratamos lo que compartes.</p>""")),

    dict(img="Prayer-book.webp", en=dict(
        path="/rosary", title="Pray the Rosary Online · Mysteries for Each Day · Church of Love",
        desc="Pray the rosary online bead by bead in a virtual chapel. How to pray it step by step, which mysteries to pray each day, and the prayers.",
        kicker="The Holy Rosary", h1="Pray the rosary online",
        intro="Open the prayer book in the chapel and move from bead to bead at your own pace. Here is how the rosary works and which mysteries belong to each day.",
        body=f"<h2>Which mysteries to pray today</h2>{day_table('en')}<h2>How to pray the rosary step by step</h2>{HOW['en']}<h2>The prayers</h2>{prayers_html('en')}"), es=dict(
        path="/es/rosario", title="Rezar el Santo Rosario en línea · Misterios de cada día · Iglesia del Amor",
        desc="Reza el Santo Rosario en línea, cuenta por cuenta, en una capilla virtual. Cómo rezarlo paso a paso, los misterios de cada día y las oraciones.",
        kicker="El Santo Rosario", h1="Rezar el Santo Rosario en línea",
        intro="Abre el libro de oraciones en la capilla y avanza cuenta por cuenta, a tu ritmo. Aquí tienes cómo se reza y qué misterios corresponden a cada día.",
        body=f"<h2>Qué misterios se rezan hoy</h2>{day_table('es')}<h2>Cómo rezar el rosario paso a paso</h2>{HOW['es']}<h2>Las oraciones</h2>{prayers_html('es')}")),

    *[day_page(d) for d in DAYS],

    dict(img="Confessional.webp", en=dict(
        path="/father-gabriel", title="Father Gabriel · An AI Priest Companion to Talk To · Church of Love",
        desc="Talk with Father Gabriel, an AI spiritual companion, by voice or text. What he can help with, what he is not, and what it costs. First conversation free.",
        kicker="The confessional", h1="Talk with Father Gabriel, an AI spiritual companion",
        intro="It is two in the morning and there is no one to call. Father Gabriel is waiting in the confessional to listen and help you find words for prayer.",
        body="""<h2>What Father Gabriel is</h2><p>Father Gabriel is an AI companion in the Church of Love chapel. You can speak with him or write to him. He listens, answers gently, and can help you reflect and prepare for confession.</p>
<h2>What he is not</h2><ul><li>He is not a priest, and he is not a person.</li><li>A conversation with him is not the sacrament of confession. No absolution is given.</li><li>He can be mistaken. For questions of faith and for the sacraments, go to a priest in your parish.</li></ul>
<h2>When it helps</h2><ul><li>You want to prepare before going to confession</li><li>You are far from home and the church doors are closed</li><li>You have not prayed in a long time and do not know how to begin</li></ul>
<h2>What it costs</h2><p>Each account gets one free conversation. Further conversations are planned at US$2 each, for up to 45 minutes, with no subscription. See <a href="/pricing">pricing</a>.</p>
<h2>If you need a person now</h2><p>If you are in danger or thinking of harming yourself, call your local emergency number. To speak with a priest, contact your nearest parish.</p>"""), es=dict(
        path="/es/padre-gabriel", title="Padre Gabriel · Un compañero espiritual con IA para conversar · Iglesia del Amor",
        desc="Conversa con el padre Gabriel, un compañero espiritual creado con inteligencia artificial, por voz o por texto. Qué es, qué no es y cuánto cuesta. La primera conversación es gratis.",
        kicker="El confesionario", h1="Habla con el padre Gabriel, un compañero espiritual con IA",
        intro="Son las dos de la madrugada y no hay a quién llamar. El padre Gabriel te espera en el confesionario para escucharte y ayudarte a encontrar palabras para rezar.",
        body="""<h2>Qué es el padre Gabriel</h2><p>El padre Gabriel es un compañero creado con inteligencia artificial en la capilla de la Iglesia del Amor. Puedes hablarle o escribirle. Escucha, responde con delicadeza y te ayuda a reflexionar y a prepararte para la confesión.</p>
<h2>Qué no es</h2><ul><li>No es un sacerdote ni una persona.</li><li>Conversar con él no es el sacramento de la confesión. Aquí no se da la absolución.</li><li>Puede equivocarse. Para las dudas de fe y para los sacramentos, acude a un sacerdote de tu parroquia.</li></ul>
<h2>Cuándo ayuda</h2><ul><li>Quieres prepararte antes de confesarte</li><li>Estás lejos de casa y la iglesia está cerrada</li><li>Hace mucho que no rezas y no sabes cómo empezar</li></ul>
<h2>Cuánto cuesta</h2><p>Cada cuenta tiene una conversación gratis. Las siguientes costarán 2 USD cada una, hasta 45 minutos, sin suscripción. Consulta los <a href="/pricing">precios</a> (en inglés).</p>
<h2>Si necesitas a una persona ahora</h2><p>Si estás en peligro o piensas en hacerte daño, llama al número de emergencias de tu país. Para hablar con un sacerdote, contacta con tu parroquia más cercana.</p>""")),

    dict(img="Confessional.webp", en=dict(
        path="/examination-of-conscience", title="Examination of Conscience for Adults · Before Confession · Church of Love",
        desc="A short examination of conscience for adults based on the Ten Commandments, with the Act of Contrition and the steps of confession.",
        kicker="Before confession", h1="Examination of conscience before confession",
        intro="Find a quiet place, ask the Holy Spirit for light, and read the questions slowly. Do not hurry. Notice what stays with you.",
        body="""<h2>Questions from the Ten Commandments</h2><ol>
<li><strong>I am the Lord your God.</strong> Do I give God time each day? Have I put money, work or my own comfort before him?</li>
<li><strong>Do not take the Lord's name in vain.</strong> Have I used God's name carelessly or in anger?</li>
<li><strong>Keep holy the Lord's Day.</strong> Have I missed Sunday Mass without a serious reason? Do I rest and make room for my family?</li>
<li><strong>Honour your father and your mother.</strong> Do I care for my parents and those in my charge? Have I been harsh at home?</li>
<li><strong>Do not kill.</strong> Have I harmed anyone by violence, hatred or contempt? Have I refused to forgive?</li>
<li><strong>Do not commit adultery.</strong> Have I been faithful in thought and action? Have I used another person?</li>
<li><strong>Do not steal.</strong> Have I taken what is not mine, cheated, or wasted what belongs to others?</li>
<li><strong>Do not bear false witness.</strong> Have I lied, gossiped or damaged someone's good name?</li>
<li><strong>Do not covet your neighbour's wife.</strong> Do I guard my eyes and my imagination?</li>
<li><strong>Do not covet your neighbour's goods.</strong> Am I envious? Am I generous with those in need?</li></ol>
<h2>Act of Contrition</h2><p class=prayer>O my God, I am heartily sorry for having offended Thee, and I detest all my sins because of Thy just punishments, but most of all because they offend Thee, my God, who art all good and deserving of all my love. I firmly resolve, with the help of Thy grace, to sin no more and to avoid the near occasion of sin. Amen.</p>
<h2>How confession goes</h2><ol><li>Greet the priest and make the Sign of the Cross.</li><li>Say how long it has been since your last confession.</li><li>Confess your sins simply and honestly.</li><li>Listen to the priest and accept your penance.</li><li>Pray the Act of Contrition and receive absolution.</li></ol>
<p>In the chapel you can talk these questions through with <a href="/father-gabriel">Father Gabriel</a>, an AI companion. That is reflection only. The sacrament happens with a priest.</p>"""), es=dict(
        path="/es/examen-de-conciencia", title="Examen de conciencia para adultos · Para una buena confesión · Iglesia del Amor",
        desc="Un examen de conciencia breve para adultos según los Diez Mandamientos, con el acto de contrición y los pasos para confesarse bien.",
        kicker="Antes de confesarte", h1="Examen de conciencia para una buena confesión",
        intro="Busca un lugar tranquilo, pide luz al Espíritu Santo y lee las preguntas despacio. Sin prisa. Fíjate en lo que se te queda en el corazón.",
        body="""<h2>Preguntas según los Diez Mandamientos</h2><ol>
<li><strong>Amarás a Dios sobre todas las cosas.</strong> ¿Le doy tiempo a Dios cada día? ¿He puesto el dinero, el trabajo o mi comodidad por delante de él?</li>
<li><strong>No tomarás el nombre de Dios en vano.</strong> ¿He usado el nombre de Dios sin respeto o con ira?</li>
<li><strong>Santificarás las fiestas.</strong> ¿He faltado a misa el domingo sin un motivo serio? ¿Descanso y dedico tiempo a mi familia?</li>
<li><strong>Honrarás a tu padre y a tu madre.</strong> ¿Cuido de mis padres y de quienes dependen de mí? ¿He sido duro en casa?</li>
<li><strong>No matarás.</strong> ¿He hecho daño a alguien con violencia, odio o desprecio? ¿Me he negado a perdonar?</li>
<li><strong>No cometerás actos impuros.</strong> ¿He sido fiel de pensamiento y de obra? ¿He utilizado a otra persona?</li>
<li><strong>No robarás.</strong> ¿He tomado lo que no es mío, he hecho trampa o he malgastado lo ajeno?</li>
<li><strong>No darás falso testimonio ni mentirás.</strong> ¿He mentido, he murmurado o he dañado la fama de alguien?</li>
<li><strong>No consentirás pensamientos ni deseos impuros.</strong> ¿Cuido mi mirada y mi imaginación?</li>
<li><strong>No codiciarás los bienes ajenos.</strong> ¿Tengo envidia? ¿Soy generoso con quien pasa necesidad?</li></ol>
<h2>Acto de contrición</h2><p class=prayer>Dios mío, con todo mi corazón me arrepiento de todo el mal que he hecho y de todo lo bueno que he dejado de hacer. Al pecar, te he ofendido a ti, que eres el supremo bien y digno de ser amado sobre todas las cosas. Propongo firmemente, con la ayuda de tu gracia, hacer penitencia, no volver a pecar y huir de las ocasiones de pecado. Señor, por los méritos de la pasión de nuestro Salvador Jesucristo, apiádate de mí. Amén.</p>
<h2>Cómo es la confesión</h2><ol><li>Saluda al sacerdote y haz la señal de la cruz.</li><li>Di cuánto tiempo hace desde tu última confesión.</li><li>Confiesa tus pecados con sencillez y sinceridad.</li><li>Escucha al sacerdote y acepta la penitencia.</li><li>Reza el acto de contrición y recibe la absolución.</li></ol>
<p>En la capilla puedes repasar estas preguntas con el <a href="/es/padre-gabriel">padre Gabriel</a>, un compañero creado con inteligencia artificial. Es solo reflexión. El sacramento se celebra con un sacerdote.</p>""")),
]

CSS = (".intro{text-align:center;padding:clamp(48px,6vw,90px) 0 40px}.intro i{color:#795b39}.intro p{max-width:660px;margin:12px auto}.prose{margin-inline:auto}"
       ".page h1{font-size:clamp(38px,5vw,64px);letter-spacing:-.02em;margin:14px 0 22px}.page .cta{margin-top:22px}"
       ".prose{max-width:720px;padding-bottom:40px}.prose h2{font-size:clamp(26px,3vw,36px);margin:44px 0 14px}"
       ".prose h3{font-size:21px;margin:24px 0 6px}.prose p{margin:12px 0}.prose li{margin:8px 0}"
       ".prose img{display:block;width:min(360px,80%);height:auto;margin:0 auto}"
       ".prayer{font-style:italic;border-left:3px solid #d9c39c;padding-left:18px}"
       ".prose table{border-collapse:collapse;width:100%}.prose td,.prose th{text-align:left;padding:9px 6px;border-bottom:1px solid #d9c39c}"
       "footer nav{flex-direction:column;align-items:flex-start;gap:6px;font-size:15px}")


# Anonymous page analytics: no visitor id, referrer host only, skipped if the visitor declined analytics in the chapel.
# The server must accept action "page_step" on /api/chapel (events: page_view, enter_click).
TRACK = ("<script>(()=>{try{if(localStorage.getItem('church.analytics')==='decline')return}catch(e){}"
         "let r='';try{r=document.referrer?new URL(document.referrer).hostname:''}catch(e){}"
         "const send=event=>fetch('/api/chapel',{method:'POST',keepalive:true,headers:{'Content-Type':'application/json'},"
         "body:JSON.stringify({action:'page_step',event,page:location.pathname,lang:document.documentElement.lang,referrer:r,"
         "source:new URLSearchParams(location.search).get('utm_source')})}).catch(()=>{});"
         "send('page_view');addEventListener('click',e=>{if(e.target.closest&&e.target.closest('a[href^=\"/chapel\"]'))send('enter_click')},true)})()</script>")


def head(lang, title, desc, path, alt_path, image="hero.webp", extra=""):
    e = html.escape
    en, es = (path, alt_path) if lang == "en" else (alt_path, path)
    # Spanish pages remember the choice so the chapel opens in Spanish (language.js reads this key).
    remember = "<script>try{localStorage.setItem('chapel-language','es')}catch(e){}</script>" if lang == "es" else ""
    return (f'<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)}</title>'
            f'<meta name="description" content="{e(desc)}"><link rel="canonical" href="{SITE}{path}">'
            f'<link rel="alternate" hreflang="en" href="{SITE}{en}"><link rel="alternate" hreflang="es" href="{SITE}{es}">'
            f'<link rel="alternate" hreflang="x-default" href="{SITE}{en}">'
            f'<meta property="og:type" content="website"><meta property="og:site_name" content="{T[lang]["brand"]}">'
            f'<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">'
            f'<meta property="og:url" content="{SITE}{path}"><meta property="og:image" content="{SITE}/assets/landing/{image}">'
            f'<meta property="og:locale" content="{"en_US" if lang == "en" else "es_ES"}"><meta name="twitter:card" content="summary_large_image">'
            f'<link rel="icon" href="/assets/church-icon.svg"><link rel="stylesheet" href="/assets/landing/page.css?v=center-intro">{extra}{remember}{TRACK}')


def links(lang):
    t, es = T[lang], lang == "es"
    return [(t["candle"], "/es/encender-una-vela" if es else "/light-a-candle"), (t["rosary"], "/es/rosario" if es else "/rosary"),
            (t["father"], "/es/padre-gabriel" if es else "/father-gabriel"),
            (t["examen"], "/es/examen-de-conciencia" if es else "/examination-of-conscience")]


def anchors(items):
    return "".join(f'<a href="{h}">{n}</a>' for n, h in items)


def footer(lang, alt_path):
    t = T[lang]
    return (f'<footer id="legal"><div class="wrap"><div><strong>{t["brand"]}</strong><p>{t["foot"]}</p><p>{t["privacy"]}</p>'
            f'<small>© 2026 Church of Love</small></div><nav aria-label="{t["pray"]}">{anchors(links(lang))}'
            f'<a href="{alt_path}" hreflang="{"es" if lang == "en" else "en"}">{t["other"]}</a></nav>'
            f'<nav aria-label="{t["brand"]}"><a href="/chapel">{t["enter"]}</a>{anchors(t["legal"])}</nav></div></footer>')


def render(lang, p, alt, img):
    t, home = T[lang], "/" if lang == "en" else "/es"
    return (f'<!doctype html><html lang="{lang}"><head>{head(lang, p["title"], p["desc"], p["path"], alt["path"], img, f"<style>{CSS}</style>")}</head><body>'
            f'<header><a class="brand" href="{home}"><img src="/assets/church-icon.svg" width="36" height="36" alt="">{t["brand"]}</a>'
            f'<nav aria-label="Main">{anchors(links(lang)[:3])}</nav></header>'
            f'<main class="page"><section class="intro wrap"><i>{p["kicker"]}</i><h1>{p["h1"]}</h1><p>{p["intro"]}</p>'
            f'<a class="cta" href="/chapel">{t["enter"]}</a></section>'
            f'<article class="wrap prose"><img src="/assets/landing/{img}" alt="" loading="lazy">{p["body"]}</article>'
            f'<section class="closing"><h2>{t["doors"]}</h2><a class="cta" href="/chapel">{t["enter"]}</a><small>{t["guest"]}</small></section></main>'
            f'{footer(lang, alt["path"])}</body></html>')


HOME = {
    "en": dict(title="Church of Love · Virtual Catholic Chapel to Pray and Light a Candle Online",
               desc="Step inside a virtual Catholic chapel. Pray the rosary, light a candle online for someone you love, and talk with Father Gabriel, an AI companion."),
    "es": dict(title="Iglesia del Amor · Capilla católica virtual para rezar y encender una vela",
               desc="Entra a una capilla católica virtual. Reza el rosario, enciende una vela por alguien que amas y conversa con el padre Gabriel, un compañero con IA."),
}
# Spanish text for the homepage, replaced in order of appearance in base/index.html.
HOME_ES = [
    ('<html lang="en">', '<html lang="es">'), ('href="/"><img', 'href="/es"><img'),
    ('alt="">Church of Love</a>', 'alt="">Iglesia del Amor</a>'),
    ('>Product</a>', '>La capilla</a>'), ('>Legal</a>', '>Legal</a>'), ('>Partner Together</a>', '>Juntos</a>'),
    ('A quiet<br>moment<br>with God.', 'Un momento<br>de paz<br>con Dios.'),
    ('We built Church of Love for the days you wish you could step inside a church. Open the prayer book, light a candle for someone you love, and take a moment to pray.',
     'Creamos la Iglesia del Amor para los días en que quisieras entrar a una iglesia. Abre el libro de oraciones, enciende una vela por alguien que amas y tómate un momento para rezar.'),
    ('Why we built Church of Love', 'Por qué creamos la Iglesia del Amor'),
    ('Far from home.<br>Still close to God.', 'Lejos de casa.<br>Cerca de Dios.'),
    ('Imagine arriving in an unfamiliar city and looking for a church. You want to sit in a pew, say a prayer, or speak with a priest, but the doors are closed. Perhaps you’re at home, awake in the middle of the night, asking for God’s grace.',
     'Imagina que llegas a una ciudad desconocida y buscas una iglesia. Quieres sentarte en un banco, rezar o hablar con un sacerdote, pero las puertas están cerradas. O quizá estás en casa, despierto en plena noche, pidiendo la gracia de Dios.'),
    ('We made this chapel for moments like these. Wherever you are, a little faith and your love for God are enough to begin a prayer.',
     'Hicimos esta capilla para momentos así. Estés donde estés, un poco de fe y tu amor a Dios bastan para empezar a rezar.'),
    ('aria-label="Inside the chapel"', 'aria-label="Dentro de la capilla"'),
    ('</span> Church of Love <span', '</span> Iglesia del Amor <span'),
    ('<h3>A quiet moment with God.</h3>', '<h3>Un momento de paz con Dios.</h3>'),
    ('alt="A sunlit chapel with stained glass"', 'alt="Una capilla iluminada por el sol con vitrales"'),
    ('Open the<br>prayer book.', 'Abre el libro<br>de oraciones.'), ('alt="Prayer book and rosary"', 'alt="Libro de oraciones y rosario"'),
    ('alt="Three lit votive candles"', 'alt="Tres velas votivas encendidas"'), ('Light a candle.</h3>', 'Enciende una vela.</h3>'),
    ('Talk with<br>Father Gabriel.', 'Habla con el<br>padre Gabriel.'), ('alt="A confessional with a red curtain"', 'alt="Un confesionario con cortina roja"'),
    ('Come in as a guest, or keep a seat', 'Entra como invitado o guarda tu lugar'),
    ('alt="A visitor sitting in a chapel pew"', 'alt="Un visitante sentado en un banco de la capilla"'),
    ('<h3>As a guest</h3>', '<h3>Como invitado</h3>'), ('Walk and look around the chapel', 'Recorre la capilla'),
    ('Read the prayers', 'Lee las oraciones'), ('Nothing to sign up for', 'Sin registrarte'),
    ('alt="Walking in the chapel garden"', 'alt="Paseando por el jardín de la capilla"'),
    ('With a free account', 'Con una cuenta gratuita'), ('<li>Light a candle</li>', '<li>Enciende una vela</li>'),
    ('Visit the confessional and the garden', 'Visita el confesionario y el jardín'),
    ('Keep your seat and invite friends', 'Guarda tu lugar e invita a tus amigos'),
    ('Gather in the chapel.', 'Reúnanse en la capilla.'),
    ('Invite a friend to sit with you in the chapel and pray together. Get to know others in the pews. Once you become friends, you can keep in touch by private message.',
     'Invita a un amigo a sentarse contigo en la capilla y recen juntos. Conoce a otras personas en los bancos. Cuando se hagan amigos, podrán seguir en contacto por mensaje privado.'),
    ('alt="Parishioners gathered in prayer before the altar"', 'alt="Fieles reunidos en oración ante el altar"'),
    ('The doors are open.', T["es"]["doors"]), ('No account needed. Walk in and read the prayers as a guest.', T["es"]["guest"]),
    ('>Enter the chapel</a>', '>Entrar a la capilla</a>'),
]
JSONLD = {"@context": "https://schema.org", "@graph": [
    {"@type": "Organization", "@id": SITE + "/#org", "name": "Church of Love", "alternateName": "Iglesia del Amor",
     "url": SITE + "/", "logo": SITE + "/assets/church-icon.svg"},
    {"@type": "WebSite", "@id": SITE + "/#site", "name": "Church of Love", "url": SITE + "/", "inLanguage": ["en", "es"],
     "publisher": {"@id": SITE + "/#org"}},
    {"@type": "WebApplication", "name": "Church of Love", "url": SITE + "/chapel", "applicationCategory": "LifestyleApplication",
     "operatingSystem": "Any", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}}]}


def home(lang):
    """The live homepage with a new <head> and footer; body copy is untouched in English."""
    src = (HERE / "base/index.html").read_text(encoding="utf-8")
    path, alt = ("/", "/es") if lang == "en" else ("/es", "/")
    keep = "".join(re.findall(r'<link rel="preload"[^>]*>|<script>\s*if \(\[.*?</script>', src, re.S))
    extra = keep + "<style>footer nav{flex-direction:column;align-items:flex-start;gap:6px;font-size:15px}</style>" \
        + (f'<script type="application/ld+json">{json.dumps(JSONLD, ensure_ascii=False)}</script>' if lang == "en" else "")
    out = re.sub(r"<head>.*?</head>", lambda _: f"<head>{head(lang, HOME[lang]['title'], HOME[lang]['desc'], path, alt, extra=extra)}</head>", src, flags=re.S)
    out = re.sub(r'<footer id="legal">.*?</footer>', lambda _: footer(lang, alt), out, flags=re.S)
    if lang == "es":
        for a, b in HOME_ES:
            assert a in out, f"homepage text changed, update HOME_ES: {a[:50]}"
            out = out.replace(a, b)
    return out


def main():
    files = {"/": home("en"), "/es": home("es")}
    for p in PAGES:
        files[p["en"]["path"]] = render("en", p["en"], p["es"], p["img"])
        files[p["es"]["path"]] = render("es", p["es"], p["en"], p["img"])
    files_out = dict(files)
    sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + \
        "".join(f"  <url><loc>{SITE}{p}</loc></url>\n" for p in files) + "</urlset>\n"

    # Self-checks: every internal link and hreflang resolves, titles and descriptions are unique and present.
    titles, descs = set(), set()
    for path, doc in files.items():
        for href in re.findall(r'href="(/[^"#]*)', doc):
            if href.startswith("/assets/"):
                continue
            assert href in files or href in LIVE, f"{path}: broken link {href}"
        for href in re.findall(r'hreflang="[^"]+" href="' + re.escape(SITE) + r'([^"]*)"', doc):
            assert href in files, f"{path}: hreflang to missing page {href}"
        assert f'<link rel="canonical" href="{SITE}{path}">' in doc, f"{path}: canonical"
        assert doc.count("action:'page_step'") == 1, f"{path}: analytics snippet"
        assert len(re.findall(r"<h1", doc)) == 1, f"{path}: needs exactly one h1"
        title = re.search(r"<title>(.*?)</title>", doc).group(1)
        desc = re.search(r'name="description" content="(.*?)"', doc).group(1)
        assert title not in titles and desc not in descs, f"{path}: duplicate title or description"
        assert 50 <= len(html.unescape(desc)) <= 185, f"{path}: description length {len(desc)}"
        titles.add(title), descs.add(desc)
        lang = "es" if path.startswith("/es") else "en"
        assert f'<html lang="{lang}">' in doc, f"{path}: wrong lang"

    for path, doc in files_out.items():
        f = OUT / ("index.html" if path == "/" else path.lstrip("/") + ".html")
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(doc, encoding="utf-8")
    (OUT / "sitemap.xml").write_text(sitemap, encoding="utf-8")
    print(f"built {len(files_out)} pages + sitemap.xml into {OUT}")


if __name__ == "__main__":
    main()
