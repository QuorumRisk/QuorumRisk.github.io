// Quórum Risk: registro de acceso al chequeo gratuito.
// Desplegar como aplicación web: ejecutar como propietario, acceso "Cualquier usuario".
// Propiedad de script obligatoria: LEADS_SHEET_ID (ID del registro comercial privado).
// Solo recibe correo, nombre, empresa y consentimientos. Nunca archivos, columnas ni resultados.

const LEADS_TAB = 'Leads web';
const CONSENT_VERSION = '2026-11-30-v1';
const DAILY_LIMIT = 500;     // registros por día como máximo
const BURST_LIMIT = 30;      // registros por ventana de 10 minutos como máximo
const DEDUPE_SECONDS = 21600; // mismo correo y mismo consentimiento: 6 horas sin fila nueva

function reply_(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
}

// Comprobación de salud sin escribir datos.
function doGet() {
  return reply_({ok: true, service: 'quorum-leads'});
}

function doPost(e) {
  let lock;
  try {
    const raw = e && e.postData && e.postData.contents;
    if (!raw || raw.length > 3000) return reply_({ok: false});
    const p = JSON.parse(raw);
    const email = String(p.email || '').trim().toLowerCase();
    const name = String(p.name || '').trim();
    const company = String(p.company || '').trim();
    const validEmail = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email);
    if (p.website || p.privacy !== true || email.length > 254 || !validEmail || name.length > 100 || company.length > 150) {
      return reply_({ok: false});
    }
    // Evita inyección de fórmulas en Sheets.
    const safe = v => /^[\s]*[=+\-@\t\r]/.test(v) ? "'" + v : v;
    const consent = p.marketing === true ? 'Sí' : 'No';

    lock = LockService.getScriptLock();
    if (!lock.tryLock(5000)) return reply_({ok: false});

    const cache = CacheService.getScriptCache();
    const key = 'lead_' + Utilities.base64EncodeWebSafe(Utilities.computeDigest(Utilities.DigestAlgorithm.SHA_256, email));
    if (cache.get(key) === consent) return reply_({ok: true});

    const burst = Number(cache.get('lead_burst') || 0);
    if (burst >= BURST_LIMIT) return reply_({ok: false});

    const props = PropertiesService.getScriptProperties();
    const today = Utilities.formatDate(new Date(), 'America/Bogota', 'yyyy-MM-dd');
    const day = String(props.getProperty('lead_day') || '').split('|');
    const daily = day[0] === today ? Number(day[1] || 0) : 0;
    if (daily >= DAILY_LIMIT) return reply_({ok: false});

    const sheetId = props.getProperty('LEADS_SHEET_ID');
    if (!sheetId) return reply_({ok: false});
    const sheet = SpreadsheetApp.openById(sheetId).getSheetByName(LEADS_TAB);
    if (!sheet) return reply_({ok: false});

    const stamp = Utilities.formatDate(new Date(), 'America/Bogota', 'yyyy-MM-dd HH:mm:ss');
    sheet.appendRow([stamp, safe(email), safe(name), safe(company), 'Chequeo', CONSENT_VERSION, consent, 'Nuevo registro']);
    SpreadsheetApp.flush();

    props.setProperty('lead_day', today + '|' + (daily + 1));
    cache.put('lead_burst', String(burst + 1), 600);
    cache.put(key, consent, DEDUPE_SECONDS);
    return reply_({ok: true});
  } catch (err) {
    return reply_({ok: false});
  } finally {
    if (lock && lock.hasLock()) lock.releaseLock();
  }
}
