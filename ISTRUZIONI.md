# Istruzioni per lo sviluppo in locale

Guida rapida per lavorare sul tema Toninato con WordPress in locale su Docker.

---

## 1. Prerequisiti

- **Docker Desktop** installato e avviato (l'icona della balena deve essere verde).
- **Git**.
- Porte libere: `8080` (sito) e `8081` (phpMyAdmin). Si cambiano nel file `.env`.

---

## 2. Indirizzi e credenziali

| Cosa             | Indirizzo                         | Credenziali                |
|------------------|-----------------------------------|----------------------------|
| Sito             | http://localhost:8080             | —                          |
| Pannello admin   | http://localhost:8080/wp-admin    | `rmweb` / `toninato2026rmw` |
| phpMyAdmin       | http://localhost:8081             | `toninato` / `toninato`    |
| Database (root)  | —                                 | `root` / `root`            |

Le credenziali del database si trovano nel file `.env`.

---

## 3. Prima installazione (su un PC nuovo)

Da eseguire una sola volta, dentro la cartella del progetto.

```bash
# 1. Clona la repo
git clone https://github.com/PictaManent/Toninato.git
cd Toninato

# 2. Crea il file .env partendo dall'esempio
cp .env.example .env            # Git Bash
Copy-Item .env.example .env     # PowerShell

# 3. Avvia i container
docker compose up -d

# 4. Installa WordPress (attendere qualche secondo dopo l'avvio)
docker compose run --rm wpcli wp core install --url=http://localhost:8080 --title=Toninato --admin_user=rmweb --admin_password=toninato2026rmw --admin_email=sviluppo@socialone.it --skip-email

# 5. Lingua italiana
docker compose run --rm wpcli wp language core install it_IT --activate

# 6. Attiva il tema
docker compose run --rm wpcli wp theme activate toninato
```

Se il punto 4 dà un errore di connessione al database, aspetta 10-20 secondi che MariaDB finisca di avviarsi e riprova.

---

## 4. Uso quotidiano

```bash
docker compose up -d       # avvia (o riavvia) l'ambiente
docker compose stop        # ferma i container, i dati restano
docker compose ps          # mostra lo stato dei container
docker compose logs -f wordpress   # log di WordPress/PHP in tempo reale (Ctrl+C per uscire)
```

Il tema si modifica direttamente nella cartella `theme/`: i cambiamenti si vedono subito ricaricando il browser, non serve riavviare niente.

---

## 5. Struttura del progetto

```
Toninato/
├── theme/                 ← il tema WordPress (l'unica parte da sviluppare)
│   ├── style.css          ← intestazione del tema (nome, versione)
│   ├── functions.php      ← supporti del tema, caricamento CSS/JS e font
│   ├── header.php         ← barra contatti, logo, menu
│   ├── footer.php         ← piè di pagina
│   ├── page.php           ← template predefinito delle pagine
│   ├── index.php          ← template di riserva (articoli, archivi, 404)
│   ├── page-templates/    ← template da scegliere nella pagina (Attributi → Template)
│   │   ├── template-home.php      ← "Home" (la homepage)
│   │   ├── template-servizi.php   ← "Servizi (elenco)"
│   │   ├── template-servizio.php  ← "Servizio (dettaglio)" per ogni area di attività
│   │   └── template-contatti.php  ← "Contatti"
│   ├── template-parts/    ← blocchi riusati: intestazione pagina, griglia servizi, contatti
│   ├── acf-json/          ← gruppi di campi di Secure Custom Fields (scritti da SCF, non a mano)
│   ├── inc/
│   │   ├── data.php       ← dati dell'attività predefiniti (riserva di "Dati dell'attività"), servizi e menu di riserva
│   │   ├── fields.php     ← funzioni per i campi (Secure Custom Fields) e contenuti predefiniti
│   │   └── template-tags.php ← icone, logo testuale, funzioni di supporto
│   └── assets/
│       ├── css/main.css   ← tutti gli stili (colori e font in :root in cima)
│       ├── js/main.js     ← menu mobile e animazioni di comparsa
│       ├── fonts/         ← Bacasime Antique e Tajawal (ospitati in locale, niente Google)
│       └── images/        ← foto dello studio e dei servizi
├── tools/seed-content.php ← crea pagine, immagini e menu (vedi sotto)
├── deploy.py              ← pubblica il tema sullo stage o in produzione
├── docker-compose.yml     ← configurazione dei container
├── .env.example           ← modello delle variabili (porte, credenziali)
├── .env                   ← variabili reali (NON va su git)
└── ISTRUZIONI.md          ← questo file
```

WordPress (core e plugin) e il database **non** stanno nella repo: vivono nei volumi Docker.

**Per cambiare telefoni, indirizzo, email e i testi dei riquadri contatti** si usa la voce **"Dati
dell'attività"** nel menu del pannello: header, footer, riquadri e pagina Contatti si aggiornano da soli.
I valori in `theme/inc/data.php` sono solo quelli di riserva (plugin spento o campo vuoto).

### Pagine e menu

Le pagine esistono davvero in WordPress (Pagine → Tutte le pagine), ognuna con il suo template:

| Pagina | Indirizzo | Template |
|--------|-----------|----------|
| Home (homepage) | `/` | Home |
| Lo Studio | `/lo-studio/` | predefinito |
| Garanzia di professionalità | `/garanzia-di-professionalita/` | predefinito |
| Servizi | `/servizi/` | Servizi (elenco) |
| 7 aree di attività | `/servizi/<nome>/` | Servizio (dettaglio) |
| Diritto civile | `/diritto-civile/` | predefinito |
| Diritto penale | `/diritto-penale/` | predefinito |
| Contatti | `/contatti/` | Contatti |

- I **testi** si modificano dall'editor di WordPress.
- **Home**: il testo di presentazione (riquadro bianco sotto la testata) è il contenuto della pagina; tutto il
  resto (testata, titoli delle sezioni, punti di forza, riquadri Diritto civile/penale, titolo delle
  recensioni) si modifica nel riquadro **"Contenuti della Home"** sotto l'editor, diviso in schede.
  Serve il plugin **Secure Custom Fields** (gratuito, compatibile con ACF). Se il plugin è spento o un campo è
  vuoto, il sito mostra i contenuti predefiniti (in `theme/inc/fields.php`).
- **Gruppi di campi**: si creano e modificano da **SCF → Gruppi di campi**. A ogni salvataggio SCF scrive un file
  `.json` in `theme/acf-json/` (Local JSON): va committato e arriva sullo stage con il deploy. Sullo stage
  (o su un PC nuovo) i campi funzionano subito; per modificare un gruppo lì, in SCF → Gruppi di campi
  aprire la voce **Sincronizzazione disponibile** e sincronizzarlo.
  ⚠️ Modificare i gruppi solo in locale: se si modificano sullo stage, il JSON cambia sul server e il deploy
  successivo lo sovrascrive.
- Le **schede dei servizi** (in Home, nella pagina Servizi e in fondo a ogni servizio) sono le pagine figlie di
  "Servizi": titolo, riassunto e immagine in evidenza di ciascuna, nell'ordine di Attributi pagina → Ordine.
- L'**immagine in evidenza** di ogni pagina è lo sfondo della sua intestazione.
- Il **riassunto** (excerpt) della pagina è la frase sotto il titolo.
- Il **sopratitolo** (la riga piccola sopra il titolo) è nel riquadro **"Intestazione della pagina"** nella
  colonna di destra dell'editor. Se è vuoto si usa quello predefinito (es. "Servizi" nelle pagine dei servizi).
- **Contatti**: i testi delle schede sono nel riquadro **"Contenuti della pagina Contatti"**; indirizzo,
  telefoni ed email in "Dati dell'attività". Più numeri dello stesso tipo diventano un elenco nella stessa scheda.
- **Modulo contatti** (pagina Contatti): plugin **Contact Form 7**. Campi, messaggi e destinatario si modificano in
  Contatto → Moduli di contatto → "Modulo contatti"; le email arrivano all'indirizzo di "Dati dell'attività".
  Il consenso privacy avrà il link all'informativa quando la pagina Privacy Policy sarà pubblicata
  (Impostazioni → Privacy): dopo, rigenerare il modulo con `seed-content.php update` o aggiungere il link a mano.
- **Mappa**: nella pagina Contatti si carica solo quando il visitatore preme "Mostra la mappa" (niente cookie di
  Google prima). L'indirizzo è quello di "Dati dell'attività".
- **Menu**: Aspetto → Menu. "Menu principale" è collegato all'header, "Menu footer" ai Link utili.
- **Favicon**: Aspetto → Personalizza → Identità del sito → **Icona del sito** (immagine quadrata, almeno
  512×512). Se viene rimossa, il sito usa le icone del tema in `theme/assets/favicon/`.
- **Recensioni Google** (in fondo alla home): arrivano dal plugin *Widgets for Google Reviews* (Trustindex).
  Si collega la scheda Google dello studio da Impostazioni → Widgets for Google Reviews; finché non è
  collegata, la sezione non compare ai visitatori.

Per ricreare pagine, immagini e menu (per esempio dopo `docker compose down -v`):

```bash
docker compose run --rm wpcli wp eval-file /tools/seed-content.php          # crea solo ciò che manca
docker compose run --rm wpcli wp eval-file /tools/seed-content.php update   # riscrive anche testi e menu
```

Lo script usa come autore l'utente `rmweb` e non crea doppioni se rilanciato. Se Secure Custom Fields è
attivo compila anche tutti i campi (Home, Dati dell'attività, sopratitoli, Contatti) con i contenuti
predefiniti: solo quelli ancora vuoti, o sempre con `update`.
⚠️ Con `update` le modifiche fatte a mano a testi, campi e menu vengono sovrascritte.

> In **Git Bash** anteporre `MSYS_NO_PATHCONV=1` al comando, altrimenti `/tools/...` viene trasformato in un
> percorso Windows e lo script non viene trovato.

---

## 6. Comandi WP-CLI utili

Tutti i comandi hanno la forma `docker compose run --rm wpcli wp <comando>`.

```bash
# Plugin
docker compose run --rm wpcli wp plugin list
docker compose run --rm wpcli wp plugin install <nome> --activate

# Temi
docker compose run --rm wpcli wp theme list

# Utenti
docker compose run --rm wpcli wp user list
docker compose run --rm wpcli wp user update rmweb --user_pass=nuovapassword

# Aggiornamenti
docker compose run --rm wpcli wp core update
docker compose run --rm wpcli wp plugin update --all

# Permalink "belli" (/nome-pagina/)
docker compose run --rm wpcli wp rewrite structure '/%postname%/'

# Svuotare la cache
docker compose run --rm wpcli wp cache flush
```

---

## 7. Backup e ripristino del database

> Usare **Git Bash**, non PowerShell: PowerShell 5 rovina la codifica dei file con `>` e non supporta `<`.

```bash
# Esporta il database in backup.sql
docker compose exec -T db mariadb-dump -u root -proot toninato > backup.sql

# Importa backup.sql nel database
docker compose exec -T db mariadb -u root -proot toninato < backup.sql
```

Dopo aver importato un database preso da un sito online, sostituire l'indirizzo:

```bash
docker compose run --rm wpcli wp search-replace 'https://sito-online.it' 'http://localhost:8080' --skip-columns=guid
```

I file `.sql` non vanno committati.

---

## 8. Ripartire da zero

```bash
docker compose down -v     # ATTENZIONE: cancella database, plugin e upload
docker compose up -d
```

Poi rifare i punti 4, 5 e 6 della prima installazione, ricreare l'utente `rmweb` e lanciare
`tools/seed-content.php` per pagine e menu. La cartella `theme/` non viene toccata.

---

## 9. Versioni del tema

La versione si trova in `theme/style.css` (`Version: X.Y.Z`):

- **Y (minor)** sale quando si aggiungono nuove funzionalità: `0.1.0` → `0.2.0`
- **Z (patch)** sale per correzioni e modifiche solo di grafica/CSS: `0.1.0` → `0.1.1`

La versione serve anche a forzare il browser a ricaricare il CSS dopo una modifica.

---

## 10. Stage online

| Cosa             | Valore |
|------------------|--------|
| Indirizzo        | https://www.demosocialone.it/toninato4/ |
| Pannello admin   | https://www.demosocialone.it/toninato4/wp-admin (`rmweb`) |
| Cartella FTP     | `/www.demosocialone.it/toninato4` (FileZilla → *Demosocialone.it*) |
| Database         | `Sql1892487_5`, prefisso tabelle `toninato4_wp_` |

Credenziali FTP e database: in FileZilla e nel `wp-config.php` dello stage, **non** nella repo.

> ⚠️ Lo spazio FTP contiene **tutti** i siti dei clienti e il database ospita altre demo:
> lavorare solo dentro `toninato4` e solo sulle tabelle `toninato4_wp_`.

### Pubblicare il tema sullo stage

```bash
python deploy.py --dry-run   # prova: mostra cosa verrebbe caricato, non tocca niente
python deploy.py             # pubblica (chiede conferma)
python deploy.py -y          # pubblica senza chiedere conferma
python deploy.py --full      # ricarica tutti i file, non solo quelli cambiati
```

**In produzione** (sito online), stesse opzioni con la destinazione davanti:

```bash
python deploy.py produzione --dry-run   # prova, non tocca niente
python deploy.py produzione             # chiede di scrivere "produzione" per confermare
python deploy.py produzione -y          # pubblica online senza chiedere conferma
```

- Senza destinazione si pubblica **sempre sullo stage**: provare prima lì.
- In produzione si ferma se il tema ha modifiche non committate (`--non-committate` per pubblicarle lo stesso).
- Alla fine controlla che la home risponda. Pubblica solo il tema: campi, testi e immagini del database no.

Su Windows c'è anche la scorciatoia `.\deploy` (accetta le stesse opzioni).

- Carica **solo** la cartella `theme/` in `/www.demosocialone.it/toninato4/wp-content/themes/toninato/`
  e rifiuta qualsiasi percorso fuori da lì.
- Carica solo i file cambiati e cancella dal server quelli eliminati in locale.
  L'elenco dei file pubblicati sta in `.deploy-manifest.json` nella cartella remota del tema.
- Segnala con `?` i file che stanno sul server ma non in locale (per esempio caricati a mano o prima
  del manifest): non li cancella, vanno tolti a mano se non servono, perché WordPress potrebbe usarli
  al posto dei template del tema (è successo con un vecchio `front-page.php`).
- Avvisa se ci sono modifiche al tema non ancora committate.
- Credenziali FTP: le legge dal sito *Demosocialone.it* di FileZilla. Su un PC senza FileZilla
  si mettono nel `.env` (vedi `.env.example`), che non va su git.
- Non tocca il database né i file di WordPress: pubblica solo il tema.
- Serve Python 3 (nessuna libreria da installare).

**Database:** il MySQL di Aruba non accetta connessioni dall'esterno; si gestisce da
phpMyAdmin del pannello Aruba. Il server è MySQL 8: negli import aggiungere in testa
`SET SESSION sql_mode='NO_ENGINE_SUBSTITUTION';` altrimenti le date `0000-00-00` di WordPress danno errore.

---

## 11. Problemi frequenti

| Problema | Soluzione |
|----------|-----------|
| `port is already allocated` | Un altro programma usa la porta: cambiare `WP_PORT` o `PMA_PORT` nel `.env` e rifare `docker compose up -d`. Se cambia la porta del sito, aggiornare anche l'URL: `wp option update home http://localhost:NUOVA` e `wp option update siteurl http://localhost:NUOVA`. |
| `Error establishing a database connection` | MariaDB si sta ancora avviando: aspettare qualche secondo. Se persiste, `docker compose logs db`. |
| `Cannot connect to the Docker daemon` | Docker Desktop non è avviato. |
| Le modifiche al CSS non si vedono | Ricaricare con Ctrl+F5 oppure alzare la versione in `style.css`. |
| Pagina bianca / errore PHP | `docker compose logs -f wordpress`: il debug è attivo e gli errori compaiono lì. |
| Le pagine danno 404 | Rigenerare i permalink: `docker compose run --rm wpcli wp rewrite flush`. |
