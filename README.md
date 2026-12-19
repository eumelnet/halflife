# Half-Life · CD Edition im Browser

Dieses Projekt lädt die Einzelspieler-Daten der deutschen Half-Life-CD (Windows, `hlversion 1009`) mit dem JavaScript-Port von Xash3D. Die Engine rendert per WebGL. Es werden weder `Setup.exe` noch die Windows-DLLs ausgeführt. Die Original-CD bleibt unverändert.

## Schnellstart

Wenn `data/valve.zip` und `dist/` bereits vorhanden sind, reicht Python 3.12:

```bash
python3 start.py
```

[http://127.0.0.1:8082/](http://127.0.0.1:8082/) in einem Desktop-Browser mit aktiviertem WebGL öffnen. Einstieg auswählen, **Spiel starten** anklicken und ins Bild klicken, um die Maus zu erfassen. Die Seite lädt rund 360 MiB Spieldaten in den Arbeitsspeicher. Beim ersten Start kann das Bild einige Sekunden schwarz bleiben.

| Einstieg | Karte |
| --- | --- |
| Kampagne mit Bahnfahrt | `c0a0` |
| Anomale Materialien | `c1a0` |
| Training | `t0a0` |

WASD bewegt die Figur, die Maus steuert den Blick. Linke Maustaste feuert, `E` benutzt Gegenstände, `R` lädt nach, `F` schaltet die Taschenlampe, `Strg` duckt und die Leertaste springt. `Esc` gibt die Maus frei.

**Spielstände sind derzeit temporär.** Die Engine verwendet ein RAM-Dateisystem. Beim Neuladen oder Schließen des Tabs gehen die Spielstände verloren. Getestet wurden die drei Einstiege, nicht die gesamte Kampagne. CD-Audiospuren, Team Fortress Classic und Uplink sind nicht Teil dieses Imports.

## Erneut von CD einlesen

Für einen frischen Import unter Ubuntu/WSL: Python 3.12, `unshield`, Internetzugang und etwa 1 GiB freier Platz. Die CD muss `data1.cab` und `data1.hdr` enthalten.

```bash
sudo apt install unshield
python3 import_cd.py /mnt/d
python3 build.py
python3 start.py
```

`import_cd.py` entpackt die beiden InstallShield-Gruppen für das Hauptspiel, prüft das PAK-Verzeichnis und erstellt `data/valve.zip` mit dem Unterordner `valve/`. Die frühe CD hat keine `delta.lst`, die Xash3D auch im Einzelspieler benötigt. Der Import ergänzt die [Definitionen aus Valves Half-Life-SDK](https://github.com/ValveSoftware/halflife/blob/b1b5cf5892918535619b2937bb927e46cb097ba1/network/delta.lst). Das Archiv wird erst nach erfolgreicher Erstellung ersetzt.

`build.py` lädt den festgelegten Stand von [hl-engine-js](https://github.com/steren/hl-engine-js/tree/b500297e6b2917fa5dae85e247ff5b4752edf2af) mit BrowserFS und der Emscripten-Version von Xash3D. Beide Downloads werden per SHA-256 geprüft. Nach Änderungen an `game.js` oder `index.html` erneut `python3 build.py` ausführen. Beim Start ohne `dist/index.html` wird der Build automatisch ausgeführt.

## Docker

Im Projektverzeichnis:

```bash
docker build -t halflife-web:local .
docker run --rm --name halflife-web -p 127.0.0.1:8082:8080 \
  --mount "type=bind,src=$PWD/data/valve.zip,dst=/usr/share/nginx/html/data/valve.zip,readonly" \
  halflife-web:local
```

Port 8082 darf nicht gleichzeitig vom Python-Server belegt sein. Das Archiv muss für den Nginx-Prozess lesbar sein. Der Server stellt es unter `/data/valve.zip` bereit. Die CD-Daten sind weder im Build-Kontext noch im Image enthalten.

Ohne Mount kannst du die ZIP-Datei im Browser auswählen. Sie wird dann direkt vom Gerät gelesen und nicht hochgeladen:

```bash
docker run --rm -p 127.0.0.1:8083:8080 halflife-web:local
```

Für diese Variante [http://127.0.0.1:8083/](http://127.0.0.1:8083/) aufrufen und `data/valve.zip` auswählen.

## GitHub Actions und GHCR

Der [Docker-Workflow](.github/workflows/docker.yml) baut das Image bei Pull Requests und manuellen Starts zur Prüfung. Pushes auf `main`, `master` oder Tags mit Präfix `v` veröffentlichen es unter `ghcr.io/<owner>/<repository>` mit einem `sha-…`-Tag. Der Standardbranch erhält zusätzlich `latest`, ein Git-Tag wie `v1.0.0` den gleichnamigen Image-Tag.

Für das Repository `eumelnet/halflife` lässt sich nach dem ersten erfolgreichen Push auf `main` das Image mit `docker pull ghcr.io/eumelnet/halflife:latest` abrufen. Die Anmeldung des Workflows erfolgt über das von GitHub bereitgestellte `GITHUB_TOKEN`. Die CD-Daten bleiben außerhalb des Builds.
