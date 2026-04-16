# Általánosított Jelenléti és Pénzügyi App (SaaS Koncepció)

Szuper, hogy idáig eljutottunk, a Röpi App tényleg nagyon sokat tud! A következő szint az, hogy ezt a logikát egy **"SaaS" (Software as a Service) - azaz szolgáltatás alapú** modellé alakítjuk, amit bármilyen más csapat (foci, jóga, társasjáték klub) regisztráció után használhat.

Mivel kikerül a Google Sheets (amit amúgy is borzasztó bonyolult lenne dinamikusan, API fiókonként minden csapatnak létrehozni), tisztán Firestore alapokra helyezzük a rendszert. Ez nagyságrendekkel felgyorsítja az appot és egyszerűsíti a kódot!

---

## 1. Architektúra: A Multi-Tenant (Több bérlős) Rendszer
Ahelyett, hogy minden egyes sportcsapatnak külön Streamlit szervert és kódot kellene futtatnia, **egy darab központi alkalmazást** készítünk. 
A kulcs a "Klub" vagy "Csoport" (Workspace) fogalma.

### Adatbázis (Firestore) Struktúra
A hardkódolt nevek helyett egy hierarchikus adatbázist építünk:

*   🗂️ `clubs` (Gyűjtemény)
    *   📄 `club_id_12345` (Dokumentum - pl. "Gábor Focicsapata")
        *   `name`: "Pénteki Foci"
        *   `currency`: "HUF"
        *   `ticket_price`: 2000
        *   `admins`: ["gabor@gmail.com"]
        *   🗂️ `members` (Al-gyűjtemény a klubon belül) -> *Itt vannak a tagok*
        *   🗂️ `events` (Al-gyűjtemény) -> *Konkrét megrendezett alkalmak dátummal*
        *   🗂️ `attendances` (Al-gyűjtemény) -> *Ki, mikor, melyik eseményen volt jelen*
        *   🗂️ `invoices` (Al-gyűjtemény) -> *Számlák és költségek*

Amikor valaki bejelentkezik a Google fiókjával, az App megnézi, melyik `club` adminja/tagja, és **csak annak a klubnak az adatait** tölti be.

---

## 2. Dinamikus Paraméterezés és Dinamikus UI
Egyetlen fix fájlban (pl. `config.py`) sem lesznek nevek vagy árak. Ehelyett az első belépéskor a felhasználó létrehoz egy Klubot.

### A "Beállítások" Pult (Klub Manedzsment)
Egy külön adminisztrációs felületen az alábbiakat lehet kattintgatva beállítani és a Firestore-ba menteni:
1. **Tevékenység és Árazás:** 
   * "Mennyibe kerül egy alkalom?" (pl. 2500 Ft)
   * "Van-e türelmi küszöb?" (Tolerance)
2. **Tagok kezelése:**
   * Itt már nem egy Excel sheetből olvassuk a listát. Az appon belül lesz egy felület: "Új tag hozzáadása", amivel a `members` kollekcióba írunk.
   * Megadhatók a tagok egyedi kedvezményei (pl. Máté diák, neki csak 1000 Ft).
3. **Számla és Költség kategóriák:**
   * Lehessen címkézni a számlákat (pl. "Terembérlet", "Labdavásárlás", "Bíró").

---

## 3. QR Check-in Evolúció (Dinamikus Események)
A jelenlegi appban kvázi folyamatos a check-in. Az új appban bevezetjük a konkrét "Események" fogalmát.
* Az Admin hétfőn létrehoz egy Eseményt: "Kedd esti röpi – 2026.04.20".
* Az App generál egy **egyedi QR kódot** ehhez a konkrét eseményhez. 
* Az URL így néz ne ki: `app.url/?club=123&event=456`.
* Amikor a tag leolvassa a kódot, az app pontosan tudja, melyik csapat melyik edzéséről van szó. A nevek legördülő listája is dinamikusan az adott csapat `members` listájából töltődik be!

---

## 4. Központi E-mail Küldés (A "Rendszer" Email)
Mivel egyetlen `app.notifications@gmail.com` fiókot fogsz létrehozni:
* Ezt a fiókot biztonságosan bekötjük az app `secrets`-be.
* Amikor az alkalmazás emailt küld egy felhasználónak a havi elszámolásról, a **feladó mindig a központi email** lesz, DE a **Tárgy és a Tartalom dinamikus** lesz.
* *Példa:* Tárgy: `[Pénteki Foci] Havi Elszámolás - Április`
* Az e-mail törzsében pedig dinamikusan beemeljük a csapat nevét, és hogy az ő adminjuk kéri a pénzt (pl. Revolut linken keresztül).
* Így sosem kell felhasználónként API kulcsokkal bohóckodni.

---

## 5. Hogyan induljunk el? (A Migrációs / Fejlesztési Terv)

Ha úgy döntesz, hogy megcsináljuk az új repóban, a következőképp haladnánk:

1. **Repo és Alapok Létrehozása:**
   Új mappa, Streamlit alapok, és az új "Hitelesítés és Multi-tenant" belépő logika megírása.
2. **Klub létrehozás varázsló (Onboarding):**
   A legfontosabb, hogy egy új felhasználó be tudjon regisztrálni és készíteni egy "Helyet" a csapatának.
3. **Funkciók Átemelése és "Át-drótozása":**
   A jelenlegi jól működő modulokat (számítások, grafikonok) átemeljük, de a `get_attendance_rows_fs()` függvényeket átírjuk úgy, hogy mindig a `club_id` alapján kérjék le az adatokat. A Google Sheet "sync" és "fallback" sorokat örökre kidobjuk.
4. **Általánosított Kalkulátor Szoftver:**
   Az elszámoló algoritmust "vak" kalkulátornak építjük meg, ami csak a beadott `ticket_price` és `attendance_count` alapján mondja meg, ki mennyivel tartozik.

Ez az irány hihetetlenül profi, és egy nagyon menő portfólió-alkalmazást lehet belőle készíteni! Sokkal letisztultabb kódbázisunk lesz a Google Sheets kompatibilitási kényszer nélkül.
