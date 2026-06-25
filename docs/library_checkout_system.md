# Question 2: Smart Library Checkout System

## Goal

Prevent the same student from having two active checkouts for the same book while still preserving a complete audit trail of every checkout and return.

## Core Model

Use normalized tables because students, books, and checkout events are independent entities with clear relationships.

```sql
CREATE TABLE students (
    id BIGSERIAL PRIMARY KEY,
    university_id TEXT NOT NULL UNIQUE,
    full_name TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE books (
    id BIGSERIAL PRIMARY KEY,
    isbn TEXT,
    title TEXT NOT NULL,
    author TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE checkouts (
    id BIGSERIAL PRIMARY KEY,
    student_id BIGINT NOT NULL REFERENCES students(id) ON DELETE RESTRICT,
    book_id BIGINT NOT NULL REFERENCES books(id) ON DELETE RESTRICT,
    checked_out_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    due_at TIMESTAMPTZ NOT NULL,
    returned_at TIMESTAMPTZ,
    status TEXT NOT NULL CHECK (status IN ('active', 'returned', 'lost', 'cancelled')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE UNIQUE INDEX uniq_active_checkout_per_student_book
ON checkouts (student_id, book_id)
WHERE status = 'active';

CREATE INDEX idx_checkouts_student_history
ON checkouts (student_id, checked_out_at DESC);

CREATE INDEX idx_checkouts_book_history
ON checkouts (book_id, checked_out_at DESC);
```

## Why the Partial Unique Index Matters

A normal unique key on `(student_id, book_id)` would block a student from ever checking out the same book again. The requirement only blocks duplicate active checkouts. A partial unique index enforces exactly that:

- One active checkout is allowed.
- A second active checkout for the same student and book is rejected.
- After the old checkout becomes `returned`, a new active checkout can be inserted.

## Checkout Flow

```text
checkout(student_id, book_id):
  begin transaction
  verify student exists and is allowed to borrow
  verify book exists and is borrowable
  insert checkout row with status='active'
  if unique constraint fails:
      rollback
      return "student already has an active checkout for this book"
  commit
  return checkout confirmation
```

The database constraint is the final source of truth. Application-level pre-checks are useful for friendly errors, but they cannot safely prevent races by themselves.

## Return Flow

```text
return_book(checkout_id):
  begin transaction
  select checkout row for update
  if checkout does not exist:
      rollback and return "not found"
  if checkout is not active:
      rollback and return "already closed"
  update checkout set status='returned', returned_at=now()
  commit
```

`SELECT ... FOR UPDATE` prevents two return requests from closing the same active checkout in conflicting ways.

## Concurrency Strategy

If two checkout requests arrive at the same time:

1. Both requests attempt to insert an `active` checkout.
2. The partial unique index allows only one insert to commit.
3. The losing request receives a unique-constraint error.
4. The service maps that database error to a clear business message.

This is safer than relying on "check then insert" logic, because two workers can both pass the pre-check before either inserts.

## Edge Cases

| Case | Handling |
| --- | --- |
| Duplicate active checkout | Rejected by `uniq_active_checkout_per_student_book`. |
| Re-checkout after return | Allowed because returned rows are outside the active partial index. |
| Two simultaneous checkouts | One succeeds, one fails with a friendly duplicate-active-checkout error. |
| Two simultaneous returns | Lock the checkout row with `FOR UPDATE`; only the first return succeeds. |
| Missing student or book | Reject before insert with a validation error. |
| Lost book | Mark active checkout as `lost`; history remains intact. Business rules decide whether future checkout is allowed. |
| Audit/history requirement | Never overwrite checkout history. Insert new checkout rows and close old rows with `returned_at` and `status`. |
