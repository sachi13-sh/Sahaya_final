# Sunrise Redesign – Design Notes

1. Kept `backend/` untouched and built the new Vite + React 18 application in `frontend-react/` (retaining `frontend/` for reference).
2. Guided selections travel strictly in React Router in-memory state (`location.state`), eliminating URL query parameter exposure (`?concern=...`).
3. `SafeExit` clears session/local storage (preserving language preference) and executes `window.location.replace("https://www.google.com")` on click or double-Escape.
