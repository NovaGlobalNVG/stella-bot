"""Testi del bot Stella in italiano, inglese e spagnolo.

Regole: testi semplici e corretti, mai promettere guadagni, mai scrivere
l'importo della liquidità. Il valore di NVG può salire o scendere.
"""

SITE_URL = "https://novaglobal-nvg.vercel.app"
CHANNEL_URL = "https://t.me/NovaGlobalNVG"
NVG_TOKEN = "0x8E97B5Bd5a3Fe64a834cA230A2B6f56d886A3315"

TEXTS = {
    "it": {
        "welcome": (
            "Ciao, sono Stella, la segretaria virtuale di NovaGlobal. ⭐\n\n"
            "Ti aiuto a mandare soldi con NVG su Polygon, in secondi e per pochi centesimi.\n"
            "Scrivimi o mandami un vocale, per esempio:\n"
            "• «manda 50 dollari a mamma»\n"
            "• «manda 10 dollari a +39...»\n"
            "• «manda 100 dollari a 0x...»\n\n"
            "Ti preparo il riepilogo con l'importo in NVG e il link per inviare dal sito. "
            "Il trasferimento lo fai tu dal tuo wallet: io non mando mai soldi da sola.\n\n"
            "⚠️ Non ti chiederò mai chiavi private, seed phrase o password. "
            "Se qualcuno te le chiede, non è NovaGlobal.\n\n"
            "Prezzo fisso: 1 NVG = 0,001 USDC. Il valore può salire o scendere."
        ),
        "help": (
            "Come si usa Stella:\n\n"
            "1. Scrivimi o manda un vocale con importo e destinatario:\n"
            "   «manda 50 dollari a mamma»\n"
            "2. Ti rispondo con l'importo in NVG e il link al sito.\n"
            "3. Apri il link, collega il wallet MetaMask su Polygon e conferma: "
            "i NVG arrivano in secondi.\n\n"
            "Comandi:\n"
            "/start — ricomincia\n"
            "/help — questo aiuto\n"
            "/annulla — cancella l'invio in corso\n\n"
            "Per il destinatario puoi usare l'indirizzo Polygon (0x...), "
            "un numero di telefono con prefisso (+39...) o un nome: se mi dai "
            "solo un nome, ti chiedo poi l'indirizzo o il telefono.\n\n"
            "Non chiedo mai chiavi private, seed phrase o password."
        ),
        "summary_ready": (
            "Pronto! 📋 Riepilogo:\n\n"
            "💸 Invii: {nvg} NVG{approx} (≈ {amount} {currency})\n"
            "👤 A: {recipient}\n"
            "⏱️ Arriva in secondi, commissione circa $0,01.\n\n"
            "Per inviare, copia questi dati nello strumento «Send NVG worldwide» sul sito:\n"
            "{copy_block}\n\n"
            "👉 {site}\n\n"
            "Apri il link nel browser di MetaMask (rete Polygon), collega il wallet "
            "e conferma. Il trasferimento lo fai tu: io non mando mai soldi da sola.\n"
            "Il valore di NVG può salire o scendere."
        ),
        "summary_need_address": (
            "Pronto! 📋 Riepilogo:\n\n"
            "💸 Invii: {nvg} NVG{approx} (≈ {amount} {currency})\n"
            "👤 A: {name}\n\n"
            "Per completare mi serve l'indirizzo Polygon (0x...) o il numero di "
            "telefono di {name}. Mandamelo qui e ti preparo il link per inviare."
        ),
        "phone_note": (
            "Il sito chiede l'indirizzo Polygon (0x...): chiedi a {recipient} "
            "il suo indirizzo e incollalo nel campo «Receiver Polygon address»."
        ),
        "ask_amount": (
            "Quanto vuoi mandare? Scrivimi l'importo, per esempio «50 dollari»."
        ),
        "ask_recipient": (
            "A chi mando {nvg} NVG (≈ {amount} {currency})? "
            "Scrivimi l'indirizzo Polygon (0x...), il numero di telefono (+39...) "
            "o il nome della persona."
        ),
        "ask_both": (
            "Dimmi quanto e a chi: per esempio «manda 50 dollari a mamma»."
        ),
        "voice_ready": (
            "Pronto! {nvg} NVG, circa {amount} {currency}, a {recipient}. "
            "Apri il link che ti ho mandato e conferma dal tuo wallet. "
            "Sono Stella, la tua segretaria virtuale."
        ),
        "voice_need_address": (
            "Pronto! {nvg} NVG, circa {amount} {currency}, a {name}. "
            "Mandami l'indirizzo Polygon o il numero di telefono di {name} "
            "e ti preparo il link per inviare."
        ),
        "stt_failed": (
            "Non ho capito il vocale, puoi ripeterlo o scrivermelo? "
            "Per esempio «manda 50 dollari a mamma»."
        ),
        "cancelled": "Ok, invio annullato. Quando vuoi, scrivimi «manda 50 dollari a mamma».",
        "error_generic": (
            "Qualcosa non ha funzionato, riprova. Se continua, scrivi «manda 50 dollari a mamma»."
        ),
    },
    "en": {
        "welcome": (
            "Hi, I'm Stella, NovaGlobal's virtual secretary. ⭐\n\n"
            "I help you send money with NVG on Polygon, in seconds and for a few cents.\n"
            "Write to me or send a voice message, for example:\n"
            "• «send 50 dollars to mom»\n"
            "• «send 10 dollars to +39...»\n"
            "• «send 100 dollars to 0x...»\n\n"
            "I'll prepare a summary with the amount in NVG and the link to send from the site. "
            "You send from your own wallet: I never send money by myself.\n\n"
            "⚠️ I will never ask for private keys, seed phrases or passwords. "
            "If anyone asks you for them, it's not NovaGlobal.\n\n"
            "Fixed price: 1 NVG = 0.001 USDC. The value can go up or down."
        ),
        "help": (
            "How to use Stella:\n\n"
            "1. Write or send a voice message with amount and recipient:\n"
            "   «send 50 dollars to mom»\n"
            "2. I reply with the amount in NVG and the link to the site.\n"
            "3. Open the link, connect your MetaMask wallet on Polygon and confirm: "
            "the NVG arrive in seconds.\n\n"
            "Commands:\n"
            "/start — restart\n"
            "/help — this help\n"
            "/cancel — cancel the current send\n\n"
            "As recipient you can use a Polygon address (0x...), "
            "a phone number with country code (+39...) or a name: if you give me "
            "only a name, I'll then ask for the address or phone number.\n\n"
            "I never ask for private keys, seed phrases or passwords."
        ),
        "summary_ready": (
            "Ready! 📋 Summary:\n\n"
            "💸 You send: {nvg} NVG{approx} (≈ {amount} {currency})\n"
            "👤 To: {recipient}\n"
            "⏱️ Arrives in seconds, fee about $0.01.\n\n"
            "To send, copy these details into the «Send NVG worldwide» tool on the site:\n"
            "{copy_block}\n\n"
            "👉 {site}\n\n"
            "Open the link in the MetaMask browser (Polygon network), connect your wallet "
            "and confirm. You send it yourself: I never send money by myself.\n"
            "The value of NVG can go up or down."
        ),
        "summary_need_address": (
            "Ready! 📋 Summary:\n\n"
            "💸 You send: {nvg} NVG{approx} (≈ {amount} {currency})\n"
            "👤 To: {name}\n\n"
            "To finish I need the Polygon address (0x...) or the phone number of {name}. "
            "Send it here and I'll prepare the link to send."
        ),
        "phone_note": (
            "The site asks for the Polygon address (0x...): ask {recipient} "
            "for their address and paste it in the «Receiver Polygon address» field."
        ),
        "ask_amount": (
            "How much do you want to send? Write the amount, for example «50 dollars»."
        ),
        "ask_recipient": (
            "Who should receive {nvg} NVG (≈ {amount} {currency})? "
            "Write the Polygon address (0x...), the phone number (+39...) "
            "or the person's name."
        ),
        "ask_both": (
            "Tell me how much and to whom: for example «send 50 dollars to mom»."
        ),
        "voice_ready": (
            "Ready! {nvg} NVG, about {amount} {currency}, to {recipient}. "
            "Open the link I sent you and confirm from your wallet. "
            "I'm Stella, your virtual secretary."
        ),
        "voice_need_address": (
            "Ready! {nvg} NVG, about {amount} {currency}, to {name}. "
            "Send me the Polygon address or the phone number of {name} "
            "and I'll prepare the link to send."
        ),
        "stt_failed": (
            "I didn't understand the voice message, can you repeat it or write it? "
            "For example «send 50 dollars to mom»."
        ),
        "cancelled": "Ok, send cancelled. When you want, write «send 50 dollars to mom».",
        "error_generic": (
            "Something went wrong, please try again. If it continues, write «send 50 dollars to mom»."
        ),
    },
    "es": {
        "welcome": (
            "Hola, soy Stella, la secretaria virtual de NovaGlobal. ⭐\n\n"
            "Te ayudo a enviar dinero con NVG en Polygon, en segundos y por unos centavos.\n"
            "Escríbeme o mándame un mensaje de voz, por ejemplo:\n"
            "• «manda 50 dólares a mamá»\n"
            "• «manda 10 dólares a +39...»\n"
            "• «manda 100 dólares a 0x...»\n\n"
            "Te preparo un resumen con el monto en NVG y el enlace para enviar desde el sitio. "
            "Tú envías desde tu billetera: yo nunca envío dinero sola.\n\n"
            "⚠️ Nunca te pediré claves privadas, frases semilla ni contraseñas. "
            "Si alguien te las pide, no es NovaGlobal.\n\n"
            "Precio fijo: 1 NVG = 0,001 USDC. El valor puede subir o bajar."
        ),
        "help": (
            "Cómo usar a Stella:\n\n"
            "1. Escríbeme o manda un mensaje de voz con el monto y el destinatario:\n"
            "   «manda 50 dólares a mamá»\n"
            "2. Te respondo con el monto en NVG y el enlace al sitio.\n"
            "3. Abre el enlace, conecta tu billetera MetaMask en Polygon y confirma: "
            "los NVG llegan en segundos.\n\n"
            "Comandos:\n"
            "/start — reiniciar\n"
            "/help — esta ayuda\n"
            "/cancelar — cancelar el envío actual\n\n"
            "Como destinatario puedes usar una dirección de Polygon (0x...), "
            "un número de teléfono con código de país (+39...) o un nombre: si me das "
            "solo un nombre, luego te pediré la dirección o el teléfono.\n\n"
            "Nunca pido claves privadas, frases semilla ni contraseñas."
        ),
        "summary_ready": (
            "¡Listo! 📋 Resumen:\n\n"
            "💸 Envías: {nvg} NVG{approx} (≈ {amount} {currency})\n"
            "👤 A: {recipient}\n"
            "⏱️ Llega en segundos, comisión de unos $0,01.\n\n"
            "Para enviar, copia estos datos en la herramienta «Send NVG worldwide» del sitio:\n"
            "{copy_block}\n\n"
            "👉 {site}\n\n"
            "Abre el enlace en el navegador de MetaMask (red Polygon), conecta tu billetera "
            "y confirma. Tú lo envías: yo nunca envío dinero sola.\n"
            "El valor de NVG puede subir o bajar."
        ),
        "summary_need_address": (
            "¡Listo! 📋 Resumen:\n\n"
            "💸 Envías: {nvg} NVG{approx} (≈ {amount} {currency})\n"
            "👤 A: {name}\n\n"
            "Para terminar necesito la dirección de Polygon (0x...) o el número de "
            "teléfono de {name}. Mándamelo aquí y te preparo el enlace para enviar."
        ),
        "phone_note": (
            "El sitio pide la dirección de Polygon (0x...): pídele a {recipient} "
            "su dirección y pégala en el campo «Receiver Polygon address»."
        ),
        "ask_amount": (
            "¿Cuánto quieres enviar? Escribe el monto, por ejemplo «50 dólares»."
        ),
        "ask_recipient": (
            "¿Quién recibe {nvg} NVG (≈ {amount} {currency})? "
            "Escribe la dirección de Polygon (0x...), el número de teléfono (+39...) "
            "o el nombre de la persona."
        ),
        "ask_both": (
            "Dime cuánto y a quién: por ejemplo «manda 50 dólares a mamá»."
        ),
        "voice_ready": (
            "¡Listo! {nvg} NVG, unos {amount} {currency}, a {recipient}. "
            "Abre el enlace que te mandé y confirma desde tu billetera. "
            "Soy Stella, tu secretaria virtual."
        ),
        "voice_need_address": (
            "¡Listo! {nvg} NVG, unos {amount} {currency}, a {name}. "
            "Mándame la dirección de Polygon o el número de teléfono de {name} "
            "y te preparo el enlace para enviar."
        ),
        "stt_failed": (
            "No entendí el mensaje de voz, ¿puedes repetirlo o escribirlo? "
            "Por ejemplo «manda 50 dólares a mamá»."
        ),
        "cancelled": "Ok, envío cancelado. Cuando quieras, escribe «manda 50 dólares a mamá».",
        "error_generic": (
            "Algo no funcionó, inténtalo de nuevo. Si continúa, escribe «manda 50 dólares a mamá»."
        ),
    },
}

# Parola per "circa" usata nel riepilogo quando la stima è approssimata (euro).
APPROX_WORD = {"it": " (circa)", "en": " (approx.)", "es": " (aprox.)"}


def t(lang: str, key: str, **kwargs) -> str:
    """Restituisce il testo nella lingua (italiano se manca)."""
    lang = lang if lang in TEXTS else "it"
    return TEXTS[lang][key].format(**kwargs)
