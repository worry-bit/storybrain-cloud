# apps/web

Next.js demo and admin console.

Phase 1 includes:

- Story request demo.
- Basic admin session trace view.
- API client.
- Local development setup.

## Run

```bash
npm install --prefix apps/web
npm run dev --prefix apps/web
```

Set `NEXT_PUBLIC_API_BASE_URL` if the API is not running at `http://localhost:8000`.

## Build

```bash
npm run build --prefix apps/web
```
