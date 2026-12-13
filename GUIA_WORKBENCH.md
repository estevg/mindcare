# Capturas en MySQL Workbench (GA6 AA2-EV01, EV02 y EV03) · unos 15 minutos

MySQL ya está corriendo en Docker (contenedor `mindcare-mysql`, usuario `root` sin contraseña, solo en tu Mac). Los scripts están en esta carpeta `sql/` y ya se probaron sin errores.

Guarda todas las capturas en `sql/capturas/` (Cmd + Shift + 4 y luego barra espaciadora para capturar solo la ventana, o arrastra sobre el resultado).

## 1. Conectar (2 min)
1. Abre **MySQL Workbench**.
2. Junto a "MySQL Connections" pulsa **+**.
3. Connection Name: `MindCare local` · Hostname: `127.0.0.1` · Port: `3306` · Username: `root` · no pongas contraseña.
4. **Test Connection** (debe decir que conectó) → **OK** y abre la conexión.

## 2. Taller Libreta (AA2-EV01) · 8 capturas (5 min)
1. **File → Open SQL Script** → `sql/libreta.sql`.
2. Pon el cursor en cada sentencia y pulsa **Cmd + Enter** (ejecuta solo esa). Captura el resultado de:
   1. `CREATE TABLE libreta` (mensaje verde abajo) → `01-create.png`
   2. `SHOW TABLES` → `02-show-tables.png`
   3. `DESCRIBE libreta` → `03-describe.png`
   4. los dos `INSERT` → `04-insert.png`
   5. `SELECT * FROM libreta` → `05-select.png`
   6. los `UPDATE` y el `SELECT` siguiente → `06-update.png`
   7. el `INSERT` de 5 registros y su `SELECT` → `07-insert-5.png`
   8. `SELECT COUNT(*)` → `08-count.png`
3. **File → Save Script** (ya está guardado; no hace falta cambiarlo).

## 3. Base de datos MindCare (AA2-EV03) · 2 capturas (3 min)
1. **File → Open SQL Script** → `sql/mindcare.sql`.
2. Pulsa el **rayo** (ejecutar todo). Captura el panel de salida con todas las sentencias en verde → `09-mindcare-ejecutado.png`.
3. En el panel izquierdo (Schemas) pulsa actualizar y despliega `mindcare` → Tables. Captura → `10-schemas.png`.

## 4. Diagrama y archivo .mwb (AA2-EV02 y EV03) (5 min)
1. **Database → Reverse Engineer…** → Next → Next → marca solo `mindcare` → Next → Execute → Next → Finish.
2. Se abre el diagrama. Acomoda las tablas para que no se crucen las líneas (arrastrándolas).
3. **File → Export → Export as PNG…** → `sql/capturas/11-diagrama-mindcare.png`.
4. **File → Save Model As…** → `sql/mindcare.mwb`.

Cuando termines, escríbeme "listo" y armo los tres documentos con tus capturas.
