# Sahaya Frontend & Backend Inventory

## 1. Pages & Routes
| Legacy Page | React Route | Purpose |
|---|---|---|
| `frontend/index.html` | `/` | Calm Sunrise landing screen with hero illustration, Begin CTA, Verified Directory link, and Emergency 112 link |
| `frontend/finder.html` | `/finder` | 4-step Guided Support Flow (Step 1: Concern Category, Step 2: Urgency P0–P3, Step 3: Age Group & Location + ephemeral note, Step 4: Matched Results) |
| *(New)* | `/chat` | Verified-user AI support chat with privacy notice and emergency 112 access |
| `frontend/results.html` | `/results` | Rule-matched guidance steps, P0 Emergency Banner (when triggered), and Verified Contact Cards with click-to-call |
| `frontend/directory.html` | `/directory` | Searchable & filterable directory of admin-verified national and local organisations |
| `frontend/login.html` | `/login` | Sign In and User Registration tabs (JWT session auth) |
| `frontend/admin.html` | `/admin` | Protected Administrator dashboard for system stats and CRUD management of Support Organisations |
| *(New)* | `/styleguide` | Interactive component & design token showcase (`Sunrise` palette, typography, states) |

## 2. Backend API Endpoints (`backend/app/routers/`)
| Method | Path | Auth | Request Payload / Query | Response Shape |
|---|---|---|---|---|
| `GET` | `/api/v1/health` | None | — | `{ status, service, version }` |
| `POST` | `/api/v1/auth/register` | None | `{ full_name, email, password, age_group?, city_district?, state? }` | `TokenResponse { access_token, token_type, user: UserResponse }` |
| `POST` | `/api/v1/auth/login` | None | `{ email, password }` | `TokenResponse { access_token, token_type, user: UserResponse }` |
| `GET` | `/api/v1/auth/me` | Bearer JWT | — | `UserResponse` |
| `GET` | `/api/v1/support/categories` | None | — | `ProblemCategoryResponse[]` |
| `GET` | `/api/v1/support/directory` | None | `?category&city_district&state&open_24x7&q` | `OrganisationResponse[]` |
| `POST` | `/api/v1/support/match` | Bearer JWT | `SupportGuidanceRequest` | `SupportGuidanceResponse` |
| `POST` | `/api/v1/support/match/guest` | None | `SupportGuidanceRequest` | `SupportGuidanceResponse` |
| `POST` | `/api/v1/chat` | Verified user JWT | `{ language: "en" \| "hi" \| "kn", messages: [{ role, content }] }` | `{ reply }` (messages are not persisted by Sahaya) |
| `GET` | `/api/v1/admin/stats` | Admin JWT | — | `{ directory, engine, usage_metrics_anonymized }` |
| `GET` | `/api/v1/admin/organisations` | Admin JWT | — | `OrganisationResponse[]` |
| `POST` | `/api/v1/admin/organisations` | Admin JWT | `OrganisationCreate` | `OrganisationResponse` (201) |
| `PUT` | `/api/v1/admin/organisations/{org_id}` | Admin JWT | `OrganisationUpdate` | `OrganisationResponse` |
| `DELETE` | `/api/v1/admin/organisations/{org_id}` | Admin JWT | — | 204 No Content |

The AI chat uses the Gemini API. Configure `GEMINI_API_KEY` on the backend; the key is never sent to the browser. Chat messages are sent to Google Gemini for replies and are not saved by Sahaya.
