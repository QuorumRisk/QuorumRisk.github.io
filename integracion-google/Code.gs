// Deploy as Google Apps Script web app, execute as owner; allow anonymous access.
// Set Script Property LEADS_SHEET_ID to the private commercial spreadsheet ID.
function doPost(e) {
  const reply = obj => ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
  let lock;
  try {
    const raw = e && e.postData && e.postData.contents;
    if (!raw || raw.length > 3000) return reply({ok:false});
    const p = JSON.parse(raw);
    const email = String(p.email || '').trim().toLowerCase();
    const name = String(p.name || '').trim();
    const company = String(p.company || '').trim();
    if (p.website || p.privacy !== true || email.length > 254 || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email) || name.length > 100 || company.length > 150) return reply({ok:false});
    // Prevent formula injection in Sheets. No file names, summaries or user rows accepted.
    const safe = v => /^[\s]*[=+\-@]/.test(v) ? "'" + v : v;
    lock = LockService.getScriptLock();
    if (!lock.tryLock(5000)) return reply({ok:false});
    const cache = CacheService.getScriptCache();
    const key = 'lead_' + Utilities.base64EncodeWebSafe(Utilities.computeDigest(Utilities.DigestAlgorithm.SHA_256,email));
    const consent = p.marketing === true ? 'Sí' : 'No';
    const version = '2026-11-30-v1';
    const recent = cache.get(key);
    if (recent === consent) return reply({ok:true});
    const sheetId = PropertiesService.getScriptProperties().getProperty('LEADS_SHEET_ID');
    if (!sheetId) return reply({ok:false});
    const sheet = SpreadsheetApp.openById(sheetId).getSheetByName('Leads web');
    if (!sheet) return reply({ok:false});
    const dayKey = 'lead_day_' + new Date().toISOString().slice(0,10);
    const props = PropertiesService.getScriptProperties();
    const daily = Number(props.getProperty(dayKey)||0);
    if (daily >= 500) return reply({ok:false});
    sheet.appendRow([new Date().toISOString(),safe(email),safe(name),safe(company),'Chequeo',version,consent,'Nuevo registro']);
    SpreadsheetApp.flush();
    props.setProperty(dayKey,String(daily+1));
    cache.put(key,consent,600);
    return reply({ok:true});
  } catch (err) {return reply({ok:false});}
  finally {if(lock && lock.hasLock()) lock.releaseLock();}
}
