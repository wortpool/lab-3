# UniDone

Frontend MVP for laboratory work 3: build automation, environment modes, linting, and production artifacts with Vite.

## Scripts

```bash
npm run dev
npm run build
npm run preview
npm run lint
```

## Features

- Add new tasks through the form.
- Move tasks between `Planned`, `In progress`, and `Done`.
- Persist tasks in `localStorage`.
- Show the active app status from `VITE_APP_STATUS`.
- Build production artifacts into `dist/` with hashed asset names.

## Environment

`.env` is used for local development and is ignored by Git. `.env.production` contains the non-secret production status and can be committed.
