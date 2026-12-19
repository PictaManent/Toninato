# Toninato

Tema WordPress su misura per lo Studio Legale dell'Avv. Stefania Toninato, realizzato da R.M.Web,
con ambiente di sviluppo locale in Docker.

| Ambiente | Indirizzo | Come si aggiorna |
|----------|-----------|------------------|
| Locale | http://localhost:8080 | le modifiche a `theme/` si vedono subito |
| Stage | https://www.demosocialone.it/toninato4/ | `python deploy.py -y` |
| Produzione | https://www.avvocatostefaniatoninato.it/ | `python deploy.py produzione -y` |

Altri documenti:

- [ISTRUZIONI.md](ISTRUZIONI.md): promemoria rapido dei comandi di tutti i giorni.
- [CLAUDE.md](CLAUDE.md): come è costruito il progetto, regole dell'agenzia e come usarlo come
  **base per i nuovi siti R.M.Web**.

## Cosa serve

- **Docker Desktop** avviato, con le porte `8080` e `8081` libere (si cambiano nel `.env`)
- **Git**
- **Python 3**, solo per pubblicare (nessuna libreria da installare)

## Prima installazione

Da fare una volta sola, dentro la cartella del progetto. Scegliere una password solo per l'ambiente locale.

```bash
cp .env.example .env
docker compose up -d

docker compose run --rm wpcli wp core install --url=http://localhost:8080 --title=Toninato --admin_user=rmweb --admin_password=<password> --admin_email=sviluppo@socialone.it --skip-email
docker compose run --rm wpcli wp language core install it_IT --activate
docker compose run --rm wpcli wp theme activate toninato
docker compose run --rm wpcli wp rewrite structure '/%postname%/'
docker compose run --rm wpcli wp plugin install secure-custom-fields contact-form-7 wp-reviews-plugin-for-google --activate

# Crea pagine, immagini, menu, campi e modulo contatti
docker compose run --rm wpcli wp eval-file /tools/seed-content.php
```

Se il primo comando `wp` dà un errore di connessione al database, aspettare 10-20 secondi e riprovare.

> In **Git Bash** anteporre `MSYS_NO_PATHCONV=1` all'ultimo comando, altrimenti `/tools/...` diventa un
> percorso Windows e lo script non viene trovato.

## Uso quotidiano

```bash
docker compose up -d                 # avvia
docker compose stop                  # ferma, i dati restano
docker compose logs -f wordpress     # errori di WordPress e PHP (Ctrl+C per uscire)
docker compose run --rm wpcli wp <comando>
```

- Sito: http://localhost:8080, pannello: http://localhost:8080/wp-admin
- phpMyAdmin: http://localhost:8081

⚠️ `docker compose down -v` cancella database, plugin e immagini locali: dopo va rifatta la prima installazione.

## Struttura

| Percorso | Cosa contiene |
|----------|---------------|
| `theme/` | il tema, l'unica parte che viene pubblicata |
| `theme/acf-json/` | gruppi di campi, scritti da Secure Custom Fields: non modificarli a mano |
| `tools/seed-content.php` | crea pagine, menu, immagini e modulo, e compila i campi |
| `deploy.py`, `deploy.cmd` | pubblicazione su stage e produzione |
| `docker-compose.yml`, `.env.example` | ambiente locale: WordPress, MariaDB, phpMyAdmin, WP-CLI |

WordPress, i plugin, le immagini caricate e il database **non** stanno nella repo.

## Dove si modificano i contenuti

| Cosa | Dove, nel pannello |
|------|--------------------|
| Telefoni, indirizzo, email, testi dei riquadri contatti | **Dati dell'attività** |
| Home | pagina Home: editor e riquadro "Contenuti della Home" |
| Schede dei servizi | pagine figlie di "Servizi": titolo, riassunto, immagine in evidenza |
| Pagina Contatti | riquadro "Contenuti della pagina Contatti" |
| Modulo contatti | Contatto → Moduli di contatto |
| Menu | Aspetto → Menu |
| Favicon | Aspetto → Personalizza → Identità del sito |
| Gruppi di campi | SCF → Gruppi di campi, **solo in locale**: il file JSON va committato |

Se un campo è vuoto, o Secure Custom Fields è spento, il sito mostra i contenuti predefiniti del tema.

`seed-content.php` crea solo ciò che manca. Con `update` in fondo al comando riscrive anche testi, campi e
menu: ⚠️ le modifiche fatte a mano vanno perse.

### Solo in produzione

Yoast SEO, Complianz (banner, Cookie Policy), Site Kit e Sucuri sono installati e configurati direttamente
sul sito online, come i testi di Privacy Policy e Cookie Policy: non ci sono in locale né sullo stage.
Se si collega Google Analytics, vanno aggiornati anche Complianz e la Privacy Policy.

## Pubblicare

1. Alzare la versione in `theme/style.css` (vedi sotto) e fare il commit.
2. Pubblicare sullo stage e controllare.
3. Pubblicare in produzione.

```bash
python deploy.py -y                     # stage
python deploy.py produzione --dry-run   # prova: mostra cosa cambierebbe, non tocca niente
python deploy.py produzione -y          # sito online
```

- Senza destinazione si pubblica **sempre sullo stage**.
- In produzione si ferma se il tema ha modifiche non committate. Senza `-y` chiede di scrivere "produzione".
- Pubblica **solo il tema**: pagine, testi, campi compilati, immagini e plugin non vengono toccati.
- Carica solo i file cambiati (`--full` li ricarica tutti) e alla fine controlla che la home risponda.
- Le righe con `?` sono file presenti sul server ma non in locale: vanno verificati, non vengono cancellati.
- L'accesso FTP si legge da FileZilla, oppure dal `.env` (vedi `.env.example`).

⚠️ Server e database ospitano anche altri siti: lavorare solo nella cartella di questo progetto e sulle
tabelle con prefisso `toninato4_wp_`.

## Versioni

`Version: X.Y.Z` in `theme/style.css`:

- **Y** per le nuove funzionalità: `1.0.1` → `1.1.0`
- **Z** per correzioni e modifiche solo grafiche: `1.0.1` → `1.0.2`

Il numero serve anche a far ricaricare il CSS ai browser.

## Backup del database locale

Usare Git Bash: Windows PowerShell rovina la codifica dei file con `>` e non supporta `<`.

```bash
docker compose exec -T db mariadb-dump -u root -proot toninato > backup.sql   # esporta
docker compose exec -T db mariadb -u root -proot toninato < backup.sql        # importa
```

I file `.sql` sono esclusi da git.

## Problemi frequenti

| Problema | Soluzione |
|----------|-----------|
| `port is already allocated` | cambiare `WP_PORT` o `PMA_PORT` nel `.env`, poi `docker compose up -d`. Se cambia la porta del sito, aggiornare anche le opzioni `home` e `siteurl` con `wp option update` |
| `Error establishing a database connection` | il database si sta avviando: aspettare, poi `docker compose logs db` |
| `Cannot connect to the Docker daemon` | avviare Docker Desktop |
| Le modifiche al CSS non si vedono | ricaricare con Ctrl+F5 |
| Pagina bianca o errore | `docker compose logs -f wordpress` |
| Le pagine danno 404 | `docker compose run --rm wpcli wp rewrite flush` |
| Tutto il sito va in errore su un server | controllare la versione di PHP: Contact Form 7 richiede almeno la **8.3** |
