# TruthLens browser extension (architecture)

The web app is already shaped for a later extension. Do **not** call Gemini from the extension — that would leak the API key.

```
Web page  →  highlight text
                ↓
     “Verify with TruthLens”
                ↓
   POST /api/analyze
   {
     "text": "<selection>",
     "url": "<page url>",
     "page_context": "<nearby paragraph>",
     "extension": true
   }
                ↓
   FastAPI  →  evidence layer  →  Gemini
                ↓
   Open https://<app>/results/<id>
```

## Suggested manifest (Manifest V3)

```json
{
  "manifest_version": 3,
  "name": "TruthLens",
  "version": "0.1.0",
  "permissions": ["contextMenus", "activeTab", "storage"],
  "host_permissions": ["http://localhost:8000/*", "https://*/*"],
  "background": { "service_worker": "background.js" },
  "content_scripts": [{ "matches": ["<all_urls>"], "js": ["content.js"] }]
}
```

Keep `API_BASE` configurable in extension storage so the same worker works against local and production backends. The backend already accepts `X-Session-Id` for history continuity.
