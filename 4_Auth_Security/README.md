# Phase 4 — Authentication & Security

Securing APIs: who are you (authentication) and what can you do (authorization).

## Structure

```
Phase_4_Auth_Security/
├── 01_OAuth2_Password_Flow/    → Login form, token endpoint, bearer scheme
├── 02_JWT_Tokens/              → Create/validate JWTs, expiry, claims
├── 03_Password_Hashing/        → bcrypt, never store plain text
├── 04_Protected_Routes/        → Depends(get_current_user), securing endpoints
├── 05_RBAC/                    → Roles (admin/user), permission checks
├── 06_OAuth2_Scopes/           → Fine-grained permissions per token
├── 07_API_Key_Auth/            → Header/query key auth for services
```

## Timeline

- Week 7: Lessons 01–04 (core auth flow)
- Week 8: Lessons 05–07 (advanced patterns)

## Key Libraries

| Library | Purpose |
|---------|---------|
| `python-jose[cryptography]` | JWT encode/decode |
| `passlib[bcrypt]` | Password hashing |
| `python-multipart` | Form data (login form) |

## Install All

```bash
pip install python-jose[cryptography] passlib[bcrypt] python-multipart
```
