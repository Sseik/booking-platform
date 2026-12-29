# 1. Custom user model with email login

Date: 2026-12-27

## Context

Django's default user logs in with a username. Clients and staff of a booking system expect to use their email address, and a separate username would be one more thing to forget.

Replacing the user model after the first migration is difficult, because other tables already have foreign keys to it.

## Decision

Use a custom `User` model from the first migration. It extends `AbstractUser`, removes `username` and logs in with a unique `email`.

Emails are stored in lowercase. The user manager normalises them when a user is created, validated or logs in, and a check constraint refuses any other value.

## Alternatives

- **Keep `username` and store the email in it.** No custom model is needed, but the field's name and validation no longer match its content.
- **Extend `AbstractBaseUser`.** This gives full control, but names, permissions and admin support would have to be added by hand.
- **Use a case-insensitive database collation.** Capitals would be kept as typed, but the rule would be less visible in the code.

## Consequences

- `Anna@example.com` and `anna@example.com` are the same account.
- Capitals in an email address are lost. In theory the part before the `@` is case-sensitive, but mail providers rarely treat it that way.
- Code that writes emails without the manager or model validation, such as `QuerySet.update()`, must lowercase them itself or the database refuses the change.
- The project maintains its own user manager and admin configuration.
