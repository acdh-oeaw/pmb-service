# Entitäten per CSV in die PMB importieren

So müssen CSV-Dateien aufgebaut sein, damit sie automatisiert in die PMB importiert werden können. Eine Datei enthält immer nur Entitäten **eines** Typs:

| Entitätstyp | Modell        | Dateiname (Empfehlung)      | Vorlage |
|-------------|---------------|-----------------------------|---------|
| Person      | `Person`      | `<domain>_persons.csv`      | [persons.csv](import-templates/persons.csv) |
| Ort         | `Place`       | `<domain>_places.csv`       | [places.csv](import-templates/places.csv) |
| Institution | `Institution` | `<domain>_institutions.csv` | [institutions.csv](import-templates/institutions.csv) |
| Ereignis    | `Event`       | `<domain>_events.csv`       | [events.csv](import-templates/events.csv) |
| Werk        | `Work`        | `<domain>_works.csv`        | [works.csv](import-templates/works.csv) |

Jede Vorlage enthält alle Spalten des Typs und eine Beispielzeile, die vor dem Ausfüllen gelöscht wird.

### Bearbeiten in Google Sheets

Die Vorlagen können in Google Drive hochgeladen, als Google-Tabelle bearbeitet und über *Datei → Herunterladen → Kommagetrennte Werte (.csv)* exportiert werden. Das Format ist so gewählt, dass Sheets keine Werte verändert (getestet am 9.12.2026, deutsche Spracheinstellung). Deshalb:

- Beziehungen beginnen mit `r` (`r88:50`), sonst wird `88:50` zur Uhrzeit.
- Koordinaten stehen als `geo:48.20849,16.37208`, sonst wird `48.20849` zu `4.820.849`.
- Kein Wert darf mit `=` beginnen (Formel), führende Nullen gehen verloren (`0050` → `50`).

## 1. Allgemeine Regeln

- **Kodierung:** UTF-8 ohne BOM. Texte werden in Unicode-NFC normalisiert.
- **Feldtrenner:** Komma. **Textbegrenzer:** `"`; ein `"` im Wert wird verdoppelt (`""`).
- **Kopfzeile:** Spaltennamen genau wie unten (klein, ohne Leerzeichen). Reihenfolge beliebig, optionale Spalten dürfen fehlen.
- **Mehrere Werte in einer Zelle:** mit `|` getrennt, z. B. `Schriftsteller/Schriftstellerin|Arzt/Ärztin`. Leerzeichen um `|` werden entfernt; `|` darf in keinem Wert selbst vorkommen.
- **Leere Zelle:** kein Wert. Bei einer Aktualisierung (`pmb_id`) bleibt der bestehende Wert erhalten.
- **Eine Zeile = eine Entität.**

## 2. Spalten für alle Entitätstypen

| Spalte               | Pflicht   | Mehrfach | Inhalt |
|----------------------|-----------|----------|--------|
| `domain`             | **ja**    | nein     | Domain des Projekts, z. B. `schnitzler-briefe` (siehe Abschnitt 5). |
| `domain_uri`         | empfohlen | ja       | URL der Entität im Projekt, z. B. `https://schnitzler-briefe.acdh.oeaw.ac.at/pmb2121.html`. |
| `pmb_id`             | nein      | nein     | ID einer bestehenden PMB-Entität (nur die Zahl). Diese wird ergänzt statt eine neue angelegt. |
| `name`               | **ja**    | nein     | Hauptname bzw. Titel; bei Personen der Nachname. |
| `uris`               | nein      | ja       | Normdaten-URIs (GND, Wikidata, GeoNames, ÖBL …). |
| `start_date_written` | nein      | nein     | Anfangsdatum (Geburt, Gründung, Beginn, Entstehung). Formate siehe Abschnitt 6. |
| `end_date_written`   | nein      | nein     | Enddatum (Tod, Auflösung, Ende). |
| `person`, `place`, `work`, `institution`, `event` | nein | ja | Beziehungen (siehe Abschnitt 3). |
| `label_<labeltyp>`   | nein      | ja       | Weitere Namen, je Labeltyp eine Spalte, z. B. `label_person_pseudonym` für `Person_Pseudonym`. Nur Labeltypen des eigenen Entitätstyps. |
| `collection`         | nein      | ja       | ID der Sammlung. Lässt sich nicht aus dem Namen ableiten, **vorher bei der PMB-Redaktion erfragen.** |
| `notes`              | nein      | nein     | Anmerkungen. |
| `references`         | nein      | nein     | Literatur und Quellen. |
| `img_url`            | nein      | nein     | Bild-URL, z. B. Wikimedia Commons. |

### Dubletten

Vor dem Anlegen wird gesucht:

1. `pmb_id` gesetzt → diese Entität.
2. Eine URI aus `uris` oder `domain_uri` ist schon in der PMB → diese Entität.
3. Sonst wird neu angelegt; mit GND-, Wikidata- oder GeoNames-URI werden die Grunddaten von dort geholt und durch die CSV ergänzt.

Zeigen URIs einer Zeile auf verschiedene PMB-Entitäten, wird die Zeile nicht importiert.

### Vokabulare

Werte in `profession`, `title` und `kind` müssen exakt einem Eintrag des PMB-Vokabulars entsprechen, inklusive Kürzel (z. B. `Besiedelter Ort (A.BSO)`). Alternativ die ID des Eintrags; bei mehrdeutigen Namen ist das nötig. Unbekannte Werte werden nicht angelegt, sondern gemeldet.

## 3. Beziehungen

### Aufbau

Die Spalte (`person`, `place`, `work`, `institution`, `event`) gibt den Typ des Ziels an, die Zeile ist der Ausgangspunkt.

```text
r<beziehungs-id>:<ziel>
r<beziehungs-id>:<ziel>{<von>}
r<beziehungs-id>:<ziel>{<von>;<bis>}
```

- `r`: fester Anfang.
- `<beziehungs-id>`: ID des Beziehungstyps (siehe Spickzettel), bei gleichem Entitätstyp ggf. mit `-` (siehe „Richtung“).
- `:`: maßgeblich ist der **erste** Doppelpunkt, das Ziel darf also `https:` enthalten.
- `{<von>;<bis>}`: optionales Datum, Formate wie in Abschnitt 6. Jeder Teil darf leer sein.

| Eintrag (Spalte `place`, Personen-CSV) | Bedeutung |
|----------------------------------------|-----------|
| `r88:50`                                | geboren in Wien (PMB-ID 50) |
| `r88:50{1862-05-15}`                    | mit Datum |
| `r88:https://www.geonames.org/2761369`  | Ziel als URI |
| `r88:50{[5.?] Mai 1900<1900-05-05>}`    | mit geschriebenem Datum |
| `r1181:50{1870;1880}`                   | hält sich auf in Wien, von–bis |
| `r1181:50{;1880}`                       | nur Enddatum |
| `r88:50{1862-05-15}\|r89:50{1931-10-21}` | zwei Beziehungen |

### Ziel

Keine Namen, sondern ein Verweis:

| Form                       | Beispiel |
|----------------------------|----------|
| PMB-ID                     | `50` |
| PMB-URI                    | `https://pmb.acdh.oeaw.ac.at/entity/50/` |
| Normdaten-URI              | `https://www.geonames.org/2761369`, `https://d-nb.info/gnd/118609807` |
| Projekt-URI (`domain_uri`) | `https://schnitzler-briefe.acdh.oeaw.ac.at/pmb50.html` |

1. PMB-ID oder bekannte URI → diese Entität (sie muss den Typ der Spalte haben).
2. Unbekannte GND-, Wikidata- oder GeoNames-URI → Entität wird aus den Normdaten angelegt.
3. Sonst fehlt nur diese Beziehung; die Zeile wird importiert, der Verweis gemeldet.

### Richtung

- **Verschiedene Entitätstypen:** Die Richtung ergibt sich aus den Typen. `r88` heißt immer „Person geboren in Ort“, gleich ob in der Personen- oder der Orts-CSV. Ein `-` ist hier nicht erlaubt.
- **Gleicher Entitätstyp:** gelesen „Zeile *Beziehung* Ziel“; `-` kehrt die Richtung um. In der Zeile Arthur Schnitzler (2121), Spalte `person`:
  - `r1109:12695` = „Arthur Schnitzler *ist Elternteil von* Johann Schnitzler“ (falsch)
  - `r-1109:12695` = „Johann Schnitzler *ist Elternteil von* Arthur Schnitzler“ (richtig)

### Prüfungen

- Die Beziehungs-ID muss zu beiden Entitätstypen passen.
- Bestehende Beziehungen werden nie gelöscht oder ersetzt.
- Gleicher Typ, gleiche Entitäten, gleiche Daten → keine zweite Beziehung, auch wenn sie in zwei Dateien steht.
- Ein abweichender Geburts- oder Sterbeort wird zusätzlich angelegt und als Warnung gemeldet.

### Ablauf

1. Alle Dateien ohne Beziehungen importieren: Orte, Personen, Werke, Institutionen, Ereignisse.
2. Dann die Beziehungsspalten aller Dateien auswerten.

So kann eine Beziehung über `domain_uri` auf eine Entität derselben Lieferung verweisen.

### Spickzettel

„A → B“ liest sich von der erst- zur zweitgenannten Entität.

| Beziehung zwischen     | ID   | A → B                              | B → A                                | z. B. in |
|------------------------|------|------------------------------------|--------------------------------------|----------|
| Person – Ort           | 88   | geboren in                         | Geburtsort von                       | Personen-CSV, `place` |
| Person – Ort           | 89   | gestorben in                       | Sterbeort von                        | Personen-CSV, `place` |
| Person – Werk          | 1049 | hat geschaffen                     | geschaffen von                       | Werk-CSV, `person` |
| Person – Werk          | 5070 | hat geschaffen (Textgrundlage) von | wurde geschaffen (Textgrundlage) von | Werk-CSV, `person` |
| Person – Werk          | 1217 | hat geschaffen (Vertonung)         | wurde geschaffen (Vertonung) von     | Werk-CSV, `person` |
| Person – Ereignis      | 1256 | mitwirkend                         | hat mitwirkend                       | Ereignis-CSV, `person` |
| Person – Person        | 1109 | ist Elternteil von                 | ist Kind von                         | Personen-CSV, `person` |
| Institution – Ort      | 970  | angesiedelt in                     | enthält                              | Institutionen-CSV, `place` |
| Institution – Ereignis | 1351 | veranstaltet                       | veranstaltet von                     | Ereignis-CSV, `institution` |
| Ort – Ereignis         | 1202 | Veranstaltungsort von              | veranstaltet in                      | Ereignis-CSV, `place` |
| Ereignis – Werk        | 1201 | ist Aufführung von                 | wurde aufgeführt bei                 | Ereignis-CSV, `work` |

Alle Typen eines Paars: <https://pmb.acdh.oeaw.ac.at/apis/api/vocabularies/personplacerelation/>. Der Pfad lautet `<typ1><typ2>relation` in der Reihenfolge `person`, `institution`, `place`, `event`, `work` (z. B. `personperson`, `institutionplace`, `eventwork`).

## 4. Vorlagen nach Entitätstyp

Zusätzlich zu Abschnitt 2 gibt es diese Spalten. Die erste Zeile jedes Beispiels ist die Kopfzeile.

### 4.1 Person

| Spalte       | Pflicht | Mehrfach | Inhalt |
|--------------|---------|----------|--------|
| `name`       | ja¹     | nein     | Nachname |
| `first_name` | ja¹     | nein     | Vorname(n) |
| `gender`     | nein    | nein     | `female`, `male` oder `third gender` |
| `profession` | nein    | ja       | Berufe (Vokabular *ProfessionType*) |
| `title`      | nein    | ja       | Titel (Vokabular *Title*, z. B. `Baron/Baronin`) |

¹ Mindestens eines von beiden.

Labeltypen: `label_person_namensvariante_nachname`, `label_person_namensvariante_vorname`, `label_person_geburtsname_nachname`, `label_person_geburtsname-vorname`, `label_person_ehename_nachname`, `label_person_pseudonym`, `label_person_rufname`, `label_person_adoptierter-nachname`, `label_person_geschieden`, `label_person_verwitwet`

```csv
domain,domain_uri,pmb_id,name,first_name,gender,profession,title,start_date_written,end_date_written,uris,person,place,work,institution,event,label_person_pseudonym,label_person_geburtsname_nachname,collection,notes,references,img_url
schnitzler-briefe,https://schnitzler-briefe.acdh.oeaw.ac.at/pmb2121.html,2121,Schnitzler,Arthur,male,Schriftsteller/Schriftstellerin|Arzt/Ärztin,,1862-05-15,1931-10-21,https://d-nb.info/gnd/118609807|https://www.wikidata.org/entity/Q44331,r-1109:12695,r88:50{1862-05-15}|r89:50{1931-10-21},,,,Anatol,,,,,
```

### 4.2 Ort

| Spalte        | Pflicht | Mehrfach | Inhalt |
|---------------|---------|----------|--------|
| `kind`        | nein    | nein     | Ortstyp (Vokabular *PlaceType*, z. B. `Besiedelter Ort (A.BSO)`) |
| `coordinates` | nein    | nein     | `geo:<breite>,<länge>` mit Dezimalpunkt, z. B. `geo:48.20849,16.37208`. Liegt ein Wert außerhalb von ±90 bzw. ±180, bleiben `lat` und `lng` leer. |

Labeltypen: `label_ort_namensvariante`, `label_ort_früherer_name`

```csv
domain,domain_uri,pmb_id,name,kind,coordinates,start_date_written,end_date_written,uris,person,place,work,institution,event,label_ort_namensvariante,label_ort_früherer_name,collection,notes,references,img_url
wienerschnitzler,,,Wien,Besiedelter Ort (A.BSO),"geo:48.20849,16.37208",,,https://www.geonames.org/2761369|https://www.wikidata.org/entity/Q1741,,,,,,Vienna|Wean,Vindobona,,,,
```

### 4.3 Werk

| Spalte | Pflicht | Mehrfach | Inhalt |
|--------|---------|----------|--------|
| `kind` | nein    | nein     | Werktyp (Vokabular *WorkType*, z. B. `Roman`, `Mehraktiges Drama`, `Gedicht`) |

Labeltypen: `label_werk_namensvariante`, `label_werk_arbeitstitel`, `label_werk_unter-diesem-namen-oder-kürzel-veröffentlicht`, `label_werk_bibliografische-angabe`, `label_werk_link`

```csv
domain,domain_uri,pmb_id,name,kind,start_date_written,end_date_written,uris,person,place,work,institution,event,label_werk_namensvariante,label_werk_arbeitstitel,collection,notes,references,img_url
schnitzler-briefe,,,Liebelei,Mehraktiges Drama,1894,,https://d-nb.info/gnd/7522098-2,r1049:https://d-nb.info/gnd/118609807,,,,,,Das arme Mädel,,,,
```

### 4.4 Institution

| Spalte | Pflicht | Mehrfach | Inhalt |
|--------|---------|----------|--------|
| `kind` | nein    | nein     | Institutionstyp (Vokabular *InstitutionType*, z. B. `Verlag`, `Zeitschriftenredaktion`) |

Labeltypen: `label_institution_namensvariante`

```csv
domain,domain_uri,pmb_id,name,kind,start_date_written,end_date_written,uris,person,place,work,institution,event,label_institution_namensvariante,collection,notes,references,img_url
schnitzler-fischer,,,S. Fischer Verlag,Verlag,1886,,https://d-nb.info/gnd/43325-1,,r970:https://www.geonames.org/2950159,,,,S. Fischer|Fischer Verlag,,,,
```

### 4.5 Ereignis

| Spalte | Pflicht | Mehrfach | Inhalt |
|--------|---------|----------|--------|
| `kind` | nein    | nein     | Ereignistyp (Vokabular *EventType*, z. B. `Uraufführung`, `Vorlesung`, `Konzert`) |

`end_date_written` bei eintägigen Ereignissen leer lassen. Für Ereignisse gibt es keine Labeltypen, `label_…`-Spalten sind nicht erlaubt.

```csv
domain,domain_uri,pmb_id,name,kind,start_date_written,end_date_written,uris,person,place,work,institution,event,collection,notes,references,img_url
schnitzler-kultur,,,"Uraufführung von Liebelei, Burgtheater, 9.10.1895",Uraufführung,1895-10-09,,,r1256:https://d-nb.info/gnd/118605429{1895-10-09},r1202:14{1895-10-09},r1201:https://d-nb.info/gnd/7522098-2{1895-10-09},r1351:36247{1895-10-09},,,,,
```

## 5. Erlaubte Werte für `domain`

Maßgeblich ist `DOMAIN_MAPPING` in [pmb/settings.py](pmb/settings.py); neue Projekte werden dort vor dem Import eingetragen. Derzeit:

`anno`, `anno-theaterzettel`, `auden-musulin-papers`, `bahr-textverzeichnis`, `bahr-TSN`, `brahms-online`, `burgtheater`, `dla-marbach`, `dritte-walpurgisnacht`, `fackel`, `hanslick-online`, `ibsenstage`, `kraus-vorleser`, `legalkraus`, `oebl`, `oeml`, `pmb`, `schnitzler-bahr`, `schnitzler-briefe`, `schnitzler-fischer`, `schnitzler-interviews`, `schnitzler-kino`, `schnitzler-kultur`, `schnitzler-lektueren`, `schnitzler-mikrofilme`, `schnitzler-tagebuch`, `schnitzler-zeitungen`, `schoenberg-ue`, `schubert-digital`, `semantickraus`, `spielplan-oper`, `thun-korrespondenz`, `tillich-briefe`, `wedekind-korrespondenz`, `wien-wo-es-war`, `wienerschnitzler`, `wiengeschichtewiki`, `zweig-digital`

Normdaten-Domains (`gnd`, `wikidata`, `geonames`, `wikipedia`) sind nicht erlaubt; diese URIs gehören in `uris`.

Die Domain bestimmt, unter welcher Domain `domain_uri` gespeichert wird, und ordnet die Entität der Sammlung zu, deren `related_domain` sie enthält.

## 6. Datumsformate

Gilt für `start_date_written`, `end_date_written` und Daten in `{…}`:

| Eingabe                       | Bedeutung |
|-------------------------------|-----------|
| `1862-05-15`                  | Tag (empfohlen) |
| `1862-05`                     | Monat |
| `1862`                        | Jahr |
| `15.5.1862`                   | Tag, deutsche Schreibweise |
| `ab 1900`, `bis 1900`         | offener Zeitraum |
| `[5.?] Mai 1900<1900-05-05>`  | geschriebenes Datum: angezeigt wird der Text, gerechnet mit dem Datum in `<…>` |

In spitzen Klammern steht **immer genau ein ISO-Datum `YYYY-MM-DD`**. Bei unsicheren Daten mit mehreren Möglichkeiten nur das erste, z. B. `5. oder 6. Mai 1900<1900-05-05>`.

## 7. Fehlerbericht

Nicht importierbare Zeilen werden mit Zeilennummer und Grund gemeldet; die übrigen werden importiert. Gründe:

- `domain` fehlt oder ist nicht in `DOMAIN_MAPPING`,
- `name` fehlt (Personen: `name` und `first_name`),
- unbekannter oder mehrdeutiger Vokabularwert,
- Labeltyp passt nicht zum Entitätstyp,
- unbekannte Spalte (dann wird die ganze Datei nicht importiert),
- `pmb_id` existiert nicht oder hat einen anderen Entitätstyp,
- `collection`-ID existiert nicht,
- URIs einer Zeile zeigen auf verschiedene PMB-Entitäten.

Nur Warnung (Zeile wird importiert):

- Beziehung falsch aufgebaut (fehlendes `r` oder `:`, offene `{`),
- Beziehungs-ID existiert nicht, passt nicht zu den Typen oder hat ein `-` bei verschiedenen Typen,
- Ziel nicht auflösbar oder vom falschen Typ,
- Datum in `{…}` nicht interpretierbar,
- abweichender Geburts- oder Sterbeort.
