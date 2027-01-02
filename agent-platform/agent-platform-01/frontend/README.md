# Agent Platform — frontend de démonstration

Frontend React + TypeScript + Vite.

## Démarrage
```bash
npm install
cp .env.example .env
npm run dev
```
Ouvrir http://localhost:5173.

## Build
```bash
npm run build
```

## API attendue
- GET/POST `/agents`
- GET/POST `/executions`
- GET `/executions/{id}`
- GET/POST `/repositories`
- GET `/approvals`
- POST `/approvals/{id}/approve`
- POST `/approvals/{id}/reject`

Les routes et types sont un contrat frontend proposé, à aligner avec FastAPI.
Le navigateur ne doit jamais accéder directement au système de fichiers ou au dépôt bare.
Configurer CORS pour `http://localhost:5173` et ajouter l'authentification backend.
