# 2. Enforce data rules in the database

Date: 2026-12-28

## Context

Django validates a model only when `full_clean()` is called. Forms and the admin do this, but `save()`, `create()` and `update()` do not. A rule that exists only in Python can therefore be skipped by mistake.

Python checks are also unsafe under concurrent requests: two requests can both check a rule, both pass, and both save.

## Decision

A rule that must always hold is a PostgreSQL constraint, declared in the model's `Meta`, whenever a constraint can express it. Examples:

- a service has a positive duration and a price that is not negative
- a service name is unique within its business
- a user has at most one membership per business
- a shift or booking ends after it starts

Every constraint has a name, and tests check that the expected constraint refuses the data.

Rules that span several tables cannot be check constraints. They go in the model's `clean()`. For example, a booking's service and staff member must belong to the same business.

Allowed values such as roles, weekdays and booking statuses are checked by Django only.

## Alternatives

- **Validate only in Python.** Simpler, but easy to bypass and unsafe under concurrent requests.
- **Use database triggers for rules across tables.** These could not be bypassed, but the logic would live outside the Django code and be harder to test and maintain.

## Consequences

- Rules held by constraints apply to every write, including the shell, scripts and bulk updates.
- Changing a rule needs a migration, and existing rows must satisfy the new rule first.
- A broken constraint raises `IntegrityError`, so code that accepts user input should validate first to give a clear message.
- Rules in `clean()` are not guaranteed. Code that creates bookings must call `full_clean()`.
