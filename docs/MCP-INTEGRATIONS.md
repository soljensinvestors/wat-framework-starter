# Guía de Integraciones (MCP + APIs)

> **Para quién es esto:** emprendedores conectando su negocio a Claude Code por primera vez. Vamos paso a paso. Cuando una pantalla cambie de nombre (pasa seguido), te lo advertimos y te damos el enlace oficial.

Esta guía cubre **dos formas** de conectar herramientas, y las vas a usar ambas:

1. **Conectores MCP** — Claude Code habla directo con una app (Google, Canva, tu CRM, etc.) desde el chat. Ideal para leer y actuar en el momento.
2. **APIs vía tools de Python** — tus scripts en `tools/` llaman a una API usando credenciales guardadas en `.env`. Ideal para procesos repetibles, automáticos y auditables.

**Regla de oro para todo este documento: conecta UNA integración, hazla funcionar de punta a punta, y solo entonces agrega la siguiente.** Conectar todo el primer día es la forma más segura de quemarte.

---

## Índice

- [(a) ¿Qué es MCP y cómo Claude habla con tus herramientas?](#a-qué-es-mcp-y-cómo-claude-habla-con-tus-herramientas)
- [(b) Seguridad primero](#b-seguridad-primero-léelo-antes-de-conectar-nada)
- [(c) Meta (Facebook / Instagram) — paso a paso](#c-meta-facebook--instagram--paso-a-paso)
- [(d) Google (Sheets / Drive / Calendar / Gmail)](#d-google-sheets--drive--calendar--gmail)
- [(e) Shopify](#e-shopify)
- [(f) CRM (genérico, estilo GoHighLevel)](#f-crm-genérico-estilo-gohighlevel)
- [(g) Supabase / Base de datos](#g-supabase--base-de-datos)
- [(h) Lo que nadie te cuenta (obstáculos reales)](#h-lo-que-nadie-te-cuenta-obstáculos-reales)

---

## (a) ¿Qué es MCP y cómo Claude habla con tus herramientas?

**MCP** (Model Context Protocol) es un estándar que le permite a Claude Code conectarse a herramientas externas —Google, Canva, Lovable, tu CRM, tu base de datos— y **usarlas** por ti: leer una hoja, buscar un correo, crear un evento, consultar tu tienda. Piensa en MCP como los "enchufes" universales entre Claude y el resto de tu stack.

Hay dos maneras de autorizar un conector MCP:

**Desde el chat de Claude Code**, con el comando:

```
/mcp
```

Te muestra los conectores disponibles y te lleva por el flujo de login (normalmente se abre el navegador para que autorices con tu cuenta). Algunos conectores (como los de claude.ai) se autorizan en la configuración de conectores de tu cuenta de claude.ai.

**Desde la terminal**, con el CLI:

```bash
# Ver los servidores MCP configurados
claude mcp list

# Agregar un servidor MCP nuevo (la sintaxis exacta depende del proveedor;
# consulta la doc oficial del conector)
claude mcp add <nombre>
```

> **Documentación oficial de MCP en Claude Code:** <https://docs.claude.com/en/docs/claude-code/mcp>

> **Cuándo MCP y cuándo API por Python:** usa **MCP** para tareas interactivas ("busca el correo de X", "crea el evento"). Usa **tools de Python + API** para procesos que quieres repetibles, agendables y con salvaguardas (`--dry-run`, `--commit`, `--max-per-run`). En la práctica vas a mezclar ambos.

---

## (b) Seguridad primero (léelo antes de conectar nada)

Conectar integraciones significa manejar **secretos** (tokens, keys). Un secreto filtrado puede costarte dinero o el control de tus cuentas. Cuatro reglas, sin excepción:

**1. Todo secreto vive en `.env`, y solo en `.env`.**
Nunca escribas un token dentro de un script, un workflow, una nota del vault, ni en el chat. Los tools leen los secretos desde `.env` a través de `tools/config.py`.

```python
# Así se hace (dentro de un tool):
from config import get_env
token = get_env("META_ACCESS_TOKEN")   # lee de .env, no está en el código
```

**2. `.env` NUNCA se sube a Git.**
Ya está listado en el `.gitignore` de este repo. Verifícalo:

```bash
grep '.env' .gitignore
# Debe aparecer una línea con .env
```

Si alguna vez ves `.env` en la lista de archivos por subir de `git status`, **detente** y sácalo. Nunca lo subas.

**3. Rota tus tokens.**
Un token es como una llave: si se te cae, cámbiala. Rota (regenera) tus tokens periódicamente y **de inmediato** si sospechas que se filtró (lo pegaste por error, lo compartiste, cambió alguien del equipo). Cada proveedor tiene un botón de "regenerar/revocar" en su panel; regenerar invalida el token viejo. Después de rotar, actualiza el valor en `.env`.

**4. Principio de menor privilegio.**
Pide **solo** los permisos (scopes) que tu tarea necesita. ¿Solo vas a **leer** pauta? Pide `ads_read`, no permisos de escritura. Menos permisos = menos daño posible si el token se filtra, y menos fricción en las revisiones del proveedor.

---

## (c) Meta (Facebook / Instagram) — paso a paso

Esta es la integración más laberíntica, así que va con el máximo detalle. El objetivo: obtener un **token** que tus tools puedan usar para leer pauta, publicar/leer comentarios, o manejar mensajes, y llenar las variables de Meta en tu `.env`.

> **Advertencia honesta:** la interfaz de Meta for Developers y Business Settings **cambia de nombre y de lugar seguido**. Los nombres exactos de los botones que menciono abajo pueden verse distintos cuando lo hagas. La **secuencia lógica** se mantiene. Ante cualquier duda, la fuente de verdad es la doc oficial: <https://developers.facebook.com/docs/>

### Paso C1 — Crear tu cuenta de desarrollador

Ve a <https://developers.facebook.com/> e inicia sesión con tu cuenta de Facebook. Acepta los términos para registrarte como desarrollador. (Necesitas una cuenta de Facebook personal; se usa solo como identidad de desarrollador.)

### Paso C2 — Crear una App tipo "Business"

En **My Apps → Create App**, elige el tipo **"Business"**. Ponle un nombre (el de tu empresa está bien) y asóciala a tu **Business Portfolio / Business Manager** si te lo pide.

> **Por qué "Business":** es el tipo que da acceso a Marketing API, permisos de Páginas e Instagram, y a los System Users (que vemos abajo). Los otros tipos no.

### Paso C3 — Agregar productos a la App

Dentro de tu App, en el panel, agrega los "productos" que vayas a usar (botón **Add Product / Set Up**):

- **Marketing API** — para leer/gestionar pauta (anuncios, insights).
- **Facebook Login for Business** — para el flujo de permisos/tokens de usuario.
- **Instagram** (Instagram Graph API / Instagram con Facebook Login) — para publicar, leer comentarios y métricas de IG.

Agrega solo los que necesitas hoy (menor privilegio, otra vez).

### Paso C4 — Configurar los permisos (scopes) según lo que harás

Los **scopes** definen qué puede hacer tu token. Pide únicamente los de tu caso de uso:

| Tarea | Scopes que necesitas |
|---|---|
| Leer pauta / insights de anuncios | `ads_read` |
| Leer comentarios y engagement de una Página de FB | `pages_read_engagement` |
| Responder/moderar comentarios en FB | `pages_manage_engagement` |
| Leer perfil y medios de Instagram | `instagram_basic` |
| Leer y responder comentarios de Instagram | `instagram_manage_comments` |
| Manejar mensajes/DMs de la Página | `pages_messaging` |

> **Lo que nadie te cuenta:** el 90% de los errores de Meta al empezar son **scopes faltantes**. Si un tool te devuelve un error de permisos (ver tabla de errores en la sección (h)), casi siempre es que el token no tiene el scope de esa acción. Vuelve aquí, agrega el scope y regenera el token.

### Paso C5 — Generar un token de PRUEBA en el Graph API Explorer

Para probar rápido, usa el **Graph API Explorer**: <https://developers.facebook.com/tools/explorer/>

1. Elige tu App en el selector.
2. En "Permissions", agrega los scopes del Paso C4.
3. Genera el token (**Generate Access Token**) y autoriza en el popup.

Ya tienes un token de usuario **de corta vida** (dura ~1-2 horas). Sirve para probar, **no** para automatizar. Para eso, sigue al Paso C6.

### Paso C6 — Canjear a un token de LARGA VIDA

Un token de usuario de corta vida se **canjea** por uno de larga vida (~60 días) con una llamada. Necesitas tu `META_APP_ID`, tu `META_APP_SECRET` (ambos en la App, sección **Settings → Basic**) y el token corto:

```bash
curl -G "https://graph.facebook.com/v21.0/oauth/access_token" \
  -d "grant_type=fb_exchange_token" \
  -d "client_id=TU_META_APP_ID" \
  -d "client_secret=TU_META_APP_SECRET" \
  -d "fb_exchange_token=TU_TOKEN_CORTO"
```

Ajusta `v21.0` a la versión que uses en `META_API_VERSION`. La respuesta trae un `access_token` de larga vida. Ese va en `META_ACCESS_TOKEN`.

### Paso C7 (RECOMENDADO) — Crear un System User token que NO expira

Para automatizaciones de verdad, lo mejor **no** es un token de usuario (siempre expira), sino un **System User token** de tu Business.

En **Business Settings → Users → System Users**:

1. Crea un System User (tipo Admin o Employee según necesites).
2. Asígnale los **assets** que va a tocar: la App, la Página de FB, la cuenta de Instagram, la cuenta publicitaria.
3. Genera un token para ese System User, seleccionando los mismos scopes del Paso C4.

> **Por qué esto es lo correcto para automatizar:** un System User token **no está atado a la sesión de una persona** y, configurado así, **no expira**. Es el estándar para procesos que corren solos. Guárdalo en `META_ACCESS_TOKEN`. Documentación: <https://developers.facebook.com/docs/development/build-and-test/system-user/>

### Paso C8 — Business Verification y App Review

Para permisos **avanzados** (los que tocan datos de otros usuarios, publicar a escala, etc.), Meta exige:

- **Business Verification** — verificar tu empresa (documentos legales) en Business Settings.
- **App Review** — enviar tu App a revisión explicando por qué usas cada permiso avanzado.

> **Lo que nadie te cuenta:** esto **toma tiempo** (de días a semanas) y puede rebotar la primera vez. Planifícalo con anticipación; no lo dejes para el día que lanzas. Para leer **tus propias** cuentas (tu pauta, tu Página, tu IG) con un System User bien configurado, muchas veces te alcanza sin App Review completo. Necesitas la revisión sobre todo cuando actúas sobre datos de **terceros**.

### Paso C9 — Dónde encontrar los IDs

Tus tools necesitan identificar exactamente qué Página, cuenta de IG y cuenta publicitaria usar:

- **Page ID (`FACEBOOK_PAGE_ID`)** — en tu Página de Facebook → **About / Página transparente**, o vía Graph API Explorer consultando `me/accounts`.
- **Instagram Business Account ID (`INSTAGRAM_BUSINESS_ACCOUNT_ID`)** — tu cuenta de IG debe ser **Business** o **Creator** y estar **vinculada** a la Página de FB. Se obtiene consultando `me/accounts?fields=instagram_business_account`.
- **Ad Account ID (`act_XXXXXXXX`)** — en Ads Manager, en el selector de cuentas, o en Business Settings → Accounts → Ad Accounts. Ojo: en las llamadas a la API se usa con el prefijo `act_`.
- **Page Access Token (`FACEBOOK_PAGE_ACCESS_TOKEN`)** — es un token específico de la Página (distinto del de usuario), útil para acciones sobre esa Página. Se obtiene desde `me/accounts` o asignando la Página al System User.

### Variables `.env` de Meta que debes llenar

```bash
META_ACCESS_TOKEN=            # token de larga vida o de System User (recomendado)
META_APP_ID=                  # Settings → Basic
META_APP_SECRET=              # Settings → Basic (¡secreto!)
META_API_VERSION=v21.0        # la versión de Graph API que uses
FACEBOOK_PAGE_ID=             # ID de tu Página
FACEBOOK_PAGE_ACCESS_TOKEN=   # token específico de la Página
INSTAGRAM_BUSINESS_ACCOUNT_ID=# ID de tu cuenta de IG Business
```

> **Recuerda:** nombres de botones y pantallas de Meta **cambian seguido**. La referencia siempre vigente: <https://developers.facebook.com/docs/>

---

## (d) Google (Sheets / Drive / Calendar / Gmail)

Objetivo: que tus tools lean y escriban en tus hojas y archivos de Google usando una **cuenta de servicio** (una "identidad de robot", ideal para automatizar sin tu login personal).

### Paso D1 — Crear un proyecto en Google Cloud Console

Ve a <https://console.cloud.google.com/> y crea un proyecto nuevo (arriba, selector de proyectos → **New Project**). Ponle el nombre de tu empresa.

### Paso D2 — Habilitar las APIs que vas a usar

En **APIs & Services → Library**, busca y habilita solo las que necesitas:

- **Google Sheets API** (para hojas de cálculo)
- **Google Drive API** (para archivos)
- **Google Calendar API** (para agenda) — opcional
- **Gmail API** (para correo) — opcional

### Paso D3 — Crear una Service Account

En **APIs & Services → Credentials → Create Credentials → Service account**:

1. Dale un nombre (ej. `wat-bot`).
2. Créala. No necesitas asignarle roles del proyecto para el caso básico de Sheets/Drive.

### Paso D4 — Descargar `credentials.json`

Entra a la Service Account → pestaña **Keys → Add Key → Create new key → JSON**. Se descarga un archivo. Guárdalo en tu `$WAT_ROOT` (por ejemplo como `credentials.json`) y **nunca** lo subas a Git (ya está en `.gitignore`).

### Paso D5 — El paso que TODOS olvidan: compartir el Sheet

La Service Account tiene su **propio email**, algo como:

```
wat-bot@tu-proyecto.iam.gserviceaccount.com
```

Ese email está dentro de `credentials.json` (campo `client_email`). **Debes compartir tu Google Sheet con ese email**, igual que compartirías con un colega:

1. Abre tu Sheet → botón **Share / Compartir**.
2. Pega el email de la Service Account.
3. Dale permiso de **Editor** (o **Viewer** si solo lees).

> **Lo que nadie te cuenta:** este es EL error clásico de Google. Todo está bien configurado, pero el tool devuelve "not found" o "permission denied" sobre la hoja. Motivo: **olvidaste compartir el Sheet con el email del service account.** El robot no ve nada que no le hayas compartido, aunque el Sheet sea tuyo.

### Variables `.env` de Google

```bash
GOOGLE_CREDENTIALS_FILE=credentials.json   # ruta al JSON descargado
GOOGLE_TOKEN_FILE=token.json               # se genera solo en flujos OAuth de usuario
GSHEET_MAIN_ID=                            # el ID de tu Sheet (va en la URL, entre /d/ y /edit)
```

> El **ID del Sheet** está en su URL: `https://docs.google.com/spreadsheets/d/`**`ESTE_ES_EL_ID`**`/edit`.

Referencias: Sheets API <https://developers.google.com/sheets/api> · Service accounts <https://cloud.google.com/iam/docs/service-account-overview>

---

## (e) Shopify

Objetivo: que tus tools lean productos y pedidos (y opcionalmente escriban) usando una **Custom App** del admin de tu tienda.

### Paso E1 — Crear una Custom App

En el admin de tu tienda: **Settings → Apps and sales channels → Develop apps → Create an app**. Ponle un nombre (ej. `wat-integration`).

> Si no ves "Develop apps", primero hay que habilitar el desarrollo de apps personalizadas (un clic, en esa misma pantalla).

### Paso E2 — Elegir los scopes (Admin API access scopes)

En la app → **Configuration → Admin API integration → Configure**, marca solo los permisos que uses:

- `read_products`, `write_products` — catálogo
- `read_orders` — pedidos
- (agrega otros solo si los necesitas)

### Paso E3 — Instalar la app y generar el Admin API access token

Instala la app en tu tienda (**Install app**) y luego revela el **Admin API access token**.

> **Lo que nadie te cuenta:** ese token se muestra **una sola vez**. Cópialo de inmediato a tu `.env`. Si lo pierdes, tienes que regenerarlo (lo cual invalida el anterior).

### Variables `.env` de Shopify

```bash
SHOPIFY_SHOP_NAME=            # el subdominio: si tu tienda es mitienda.myshopify.com → "mitienda"
SHOPIFY_API_TOKEN=           # el Admin API access token (empieza con shpat_...)
SHOPIFY_API_VERSION=2024-10  # la versión de la API que uses
```

Referencia: <https://shopify.dev/docs/api/admin>

---

## (f) CRM (genérico, estilo GoHighLevel)

La mayoría de los CRMs modernos se conectan igual: una **API key** (o "Private Integration token") y un **Location ID** (el ID de tu subcuenta/ubicación).

### Pasos generales

1. En tu CRM, ve a **Settings → API Keys / Private Integrations** (el nombre varía por proveedor).
2. Crea una API key / Private Integration token con los scopes mínimos que uses (contactos, oportunidades, calendarios…).
3. Copia tu **Location ID** (suele estar en la configuración de la subcuenta o en la URL del panel).

### Variables `.env` del CRM

```bash
CRM_API_KEY=            # tu API key / private integration token
CRM_LOCATION_ID=        # el ID de tu ubicación/subcuenta
CRM_API_VERSION=        # si tu CRM versiona su API (ej. una fecha o número)
```

> Como los nombres cambian entre proveedores, guíate por su documentación oficial de API. El patrón (key + location + version) es prácticamente universal.

---

## (g) Supabase / Base de datos

Objetivo: que tus tools guarden y consulten datos estructurados en tu propia base de datos (Postgres administrado por Supabase, o cualquier Postgres).

### Pasos

1. En <https://supabase.com/> crea un proyecto.
2. En **Project Settings → API** encuentras la **Project URL** y las **keys**. La **service key** (service_role) es de servidor y **muy poderosa**: trátala como el secreto más sensible de todos.
3. En **Project Settings → Database** encuentras la **connection string** (`DATABASE_URL`).

### Variables `.env` de Supabase / DB

```bash
SUPABASE_URL=      # Project URL, algo como https://xxxx.supabase.co
SUPABASE_KEY=      # service key (service_role) — ¡el secreto más sensible!
DATABASE_URL=      # connection string de Postgres (postgresql://...)
```

> **Lo que nadie te cuenta:** la `service_role` key **salta las reglas de seguridad por fila (RLS)**. Úsala solo en scripts de servidor (tus tools), **nunca** en algo que llegue al navegador o a un cliente público. Si se filtra, tiene acceso total a tu base.

Referencia: <https://supabase.com/docs>

---

## (h) Lo que nadie te cuenta (obstáculos reales)

Esta sección es la conversación honesta que ahorra semanas de frustración.

### 1. Los tokens de usuario EXPIRAN

Un token generado con tu login personal caduca (Meta: corto ~1-2h, largo ~60 días). Si tu automatización deja de funcionar "sin razón" a los dos meses, casi seguro **expiró el token**.

**Solución:** para procesos que corren solos, usa tokens que **no dependen de una persona**: un **System User token** en Meta (sección C7), una **Service Account** en Google (sección D3), un **Admin API token** en Shopify. Esos son estables.

### 2. Los permisos/scopes faltantes producen errores típicos

El error más común al empezar no es "está roto": es "le falta permiso". Si pediste `ads_read` pero intentas **escribir**, o te falta `instagram_manage_comments` para responder un comentario, la API te rebota. **Solución:** vuelve a la tabla de scopes de esa integración, agrega el que falta, y **regenera** el token.

### 3. Los RATE LIMITS se resuelven con backoff (ya está implementado)

Todas las APIs limitan cuántas llamadas puedes hacer por minuto/hora. Si te pasas, te frenan temporalmente. **Solución:** `tools/api_client.py` ya trae **reintentos con backoff exponencial** (espera cada vez más entre intentos). No tienes que resolverlo tú; reutiliza ese cliente en lugar de escribir llamadas crudas. (Esto es la Regla de Oro del WAT: buscar en `tools/` antes de reinventar.)

### 4. Business Verification y App Review toman tiempo

En Meta, los permisos avanzados requieren verificar tu negocio y pasar App Review. **Puede tomar días o semanas y rebotar la primera vez.** **Solución:** empieza el trámite temprano, con descripciones claras de por qué usas cada permiso, y mientras tanto trabaja con lo que sí puedes leer de tus propias cuentas.

### 5. Empieza por UNA integración

Repetimos porque es el error #1: no conectes cinco cosas el mismo día. Conecta una, haz que un tool la lea de verdad, y solo entonces sigue. Cada integración tiene su propia lista de "olvidos" (compartir el Sheet, copiar el token de Shopify a tiempo, vincular IG a la Página). De a una, los cazas; de a cinco, te ahogas.

### 6. El LOOP DE MEJORA convierte cada obstáculo en solución permanente

Cuando choques con cualquiera de estos muros, no lo resuelvas "en tu cabeza" y sigas. Documenta el arreglo:

1. Identifica qué se rompió (lee el error completo).
2. Arregla el tool.
3. Verifica que funciona.
4. Actualiza la tabla de "Errores conocidos y soluciones" del workflow.
5. Guarda el aprendizaje en `$VAULT_ROOT/10 Aprendizajes/` (con aprobación).

Activa el `agents/agente-aprendizaje.md` para cerrar el ciclo. Así, el "token expirado" que hoy te costó una tarde, mañana es una nota de una línea que **nadie del sistema vuelve a sufrir**. Esa es la diferencia entre juntar scripts y construir un negocio que se documenta solo.

### Tabla de errores comunes de Meta

| Código | Significado | Acción |
|---|---|---|
| **#10** | Permiso denegado / la app no tiene permiso para esta acción | Falta un scope o falta App Review para ese permiso avanzado. Agrega el scope (sección C4) y/o envía App Review. |
| **#190** | Access token inválido o **expirado** | Regenera el token. Para automatizar, migra a System User token (C7) que no expira. |
| **#200** | Permisos insuficientes sobre el objeto (Página/IG/Ad Account) | El token no tiene acceso a ese asset. Asigna el asset al System User y/o agrega el scope de esa Página/cuenta. |
| **#4 / #17 / #32** | Rate limit (demasiadas llamadas) | Espera y reintenta con backoff — ya implementado en `tools/api_client.py`. |
| **#100** | Parámetro inválido o campo/ID equivocado | Revisa que el ID (Page, IG, `act_` de la cuenta) y los `fields` de la consulta sean correctos (sección C9). |
| **#803** | El objeto no existe o no es visible para este token | Verifica el ID y que el token tenga acceso a ese objeto. |

> Referencia oficial de códigos de error de Meta: <https://developers.facebook.com/docs/graph-api/guides/error-handling/>

---

## Enlaces oficiales (fuente de verdad de cada proveedor)

Las interfaces cambian; estos enlaces se mantienen actualizados. Ante cualquier duda, gánale a la captura de pantalla vieja y ve directo a la doc:

- **MCP en Claude Code** — <https://docs.claude.com/en/docs/claude-code/mcp>
- **Meta for Developers** — <https://developers.facebook.com/docs/>
- **Meta — manejo de errores (códigos)** — <https://developers.facebook.com/docs/graph-api/guides/error-handling/>
- **Meta — System Users** — <https://developers.facebook.com/docs/development/build-and-test/system-user/>
- **Google Sheets API** — <https://developers.google.com/sheets/api>
- **Google — Service Accounts** — <https://cloud.google.com/iam/docs/service-account-overview>
- **Shopify Admin API** — <https://shopify.dev/docs/api/admin>
- **Supabase Docs** — <https://supabase.com/docs>

---

> Siguiente paso: vuelve a **[SETUP.md → Paso 4](./SETUP.md#paso-4--conectar-tu-primera-integración)** con tu integración ya conectada y sus variables llenas en `.env`.
