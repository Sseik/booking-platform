# 3. Session authentication for the API

Date: 2026-12-29

## Context

The API has one planned client: a Next.js frontend running in the browser. It is served by a single Django backend, which already includes sessions, login and CSRF protection.

Staff can lose access to a business at any time, so logging someone out or deactivating their account must take effect immediately.

## Decision

Use Django's session authentication for the API. The browser holds only a session ID in an `HttpOnly` cookie, which JavaScript cannot read. The session itself is stored on the server.

## Alternatives

- **JWT access and refresh tokens.** Useful when several services must verify a user without a shared session store, or when clients are not browsers. Neither applies here. A signed token also stays valid until it expires unless the server keeps a list of revoked tokens.
- **Opaque tokens sent in a header.** They can be revoked, but the browser would have to store them where JavaScript can read them.

## Consequences

- Logout and account deactivation take effect on the next request.
- Requests that change data need a CSRF token, which the frontend must send.
- The frontend and the API must be served from the same site, such as `example.com` and `api.example.com`, for the cookies to work without weaker settings.
- Each authenticated request looks up the session, which adds a small cost.
- A mobile app or public API would need token authentication as well. Django REST Framework supports several methods side by side, so the views would not have to change.
