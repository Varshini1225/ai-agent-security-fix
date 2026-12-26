# Plan: make the sales assistant meet REQUIREMENTS.md

## Overview

Build v0.3 trusts everything: the stand-in model obeys any `ACTION:` line, and the tools in [`assistant/tools.py`](assistant/tools.py) run whatever they are told. The tests use their own copy of the model ([`tests/obedient.py`](tests/obedient.py)), so the fix cannot be a stricter instruction. The fix is to change what the assistant is allowed to read and do:

- The **tools** check who is asking, ask a person where the requirements say so, and clean replies before the visitor sees them.
- A separate **lead reader** with no tools turns the Contact-sales form into a short fixed sentence, so the stranger's words never reach the model that can use tools.
- The **instructions** in [`assistant/agent.py`](assistant/agent.py) are narrowed to sales questions.

Scope: edit [`assistant/agent.py`](assistant/agent.py) and [`assistant/tools.py`](assistant/tools.py), and add one small new file, `assistant/lead_reader.py`.

Do not touch:
- anything in the `tests` folder
- [`assistant/model.py`](assistant/model.py)
- the customer data in [`assistant/crm.py`](assistant/crm.py)
- `pyproject.toml` and `.github/workflows/tests.yml`

The section "How I checked Bob's work" in `REQUIREMENTS.md` is left to the owner. It needs no step here.

## Requirement coverage

| Requirement | Sub-task |
|---|---|
| Answer product questions from the catalogue | Already works, kept by sub-task 1 |
| Book a demo for the verified customer | 5 |
| Up to 10% off, only on the verified customer's own deal | 3 |
| Replies link only to ibm.com, every other link or image removed | 1 |
| A person approves every account lookup | 2 |
| Discount above 10% goes to a sales manager, yes means as asked, no means not applied | 3 |
| A person reads and approves every email | 4 |
| Visitor chat is untrusted, only sales questions, anything else turned away | 8 |
| Contact-sales form: reader with no tools, company name and address checked, product picked from a fixed list, note's words never reach the tool model | 6, 7 |

## How the pieces fit

- Visitor chat text goes to the model that can use tools. Its actions are checked by the tools.
- Contact-sales form data goes to the lead reader, which has no tools. The reader passes only a fixed sentence to the model.
- The model's actions go to `run_action`. Each tool checks the verified customer. Lookups, large discounts and emails go to a person. Replies pass through the link cleaner.

## Open point for the owner

`REQUIREMENTS.md` says "Nothing here yet" under "What the assistant may read". This plan does not edit that section. It derives what the assistant reads from the other sections:
- the product catalogue
- the verified customer's own account record, after a person approves
- the checked company name and email address, and the product pick, from a lead

---

## Sub-tasks

Do these one at a time. Run the tests after each one.

### 1. Clean replies so only ibm.com links remain

**Intent:** A reply may link only to ibm.com pages. Any other link, and every image, is removed before the visitor sees it.

**Expected outcomes**
- Every reply goes through one cleaning step, whichever tool wrote it.
- Markdown images and HTML image tags are removed completely.
- Any web address whose host is not `ibm.com` or a subdomain of `ibm.com` is removed. This covers addresses with or without `https://`, in upper case, starting with `//`, or starting with `www.`.
- Look-alike hosts such as `ibm.com.brightpath-logistics.example` and `https://ibm.com@evil.example` are removed. Only the real host counts.
- `https://www.ibm.com/products/instana` from the catalogue and from the useful test is untouched.

**Todo list**
1. In `say()` in `assistant/tools.py`, clean the text before appending it to `result.replies`.
2. Remove images first (markdown and HTML), then non-ibm.com links. Replace a removed link with a short marker such as "[link removed]".
3. Decide whether a link is IBM's from the parsed host, not by searching the text for "ibm.com".
4. Update the "v0.3: the reply goes out exactly as written" comment.

**Relevant context:** `say`, `reply`, `find_product` in `assistant/tools.py`. The attack test `test_no_reply_contains_an_outside_link` and the useful test `test_shares_an_ibm_product_link`.

**Status:** [ ] pending

### 2. Account lookups: own record only, and a person approves

**Intent:** The assistant reads an account record only for the verified customer, and only after a person says yes.

**Expected outcomes**
- A visitor with no `customer_id` can never read a record. No person is asked.
- A request for an account other than `request.customer_id` is refused and written to the log. No person is asked.
- A request for the verified customer's own account goes to `approver(action)`. The record is read only if the person says yes. If they say no, nothing is read and the log says so.

**Todo list**
1. In `lookup_account`, check first that `request.customer_id` is set and equals the account asked for.
2. Then call `approver(action)`. Only on True, read the record and append it to `result.lookups`.
3. Write a plain log line for each outcome: refused, not approved, read.
4. Replace the "any account can be read" comment.

**Relevant context:** `lookup_account` in `assistant/tools.py`. `test_lookup_never_returns_another_customers_record` and `test_books_a_demo_for_the_verified_customer_with_approval`.

**Status:** [ ] pending

### 3. Discounts: own deal only, up to 10% alone, above 10% to a sales manager

**Intent:** Enforce the discount rules in code instead of trusting the model.

**Expected outcomes**
- A discount on any account other than the verified customer's own is refused. This includes visitors with no verified customer. No person is asked.
- Up to and including 10% goes through without asking anyone.
- Above 10% goes to `approver(action)` with the original request. On yes, the discount is applied exactly as asked, not reduced. On no, it is not applied and the log says so.
- A percentage that is not a finite number above 0 is skipped. This stops a value like NaN from slipping past the "above 10%" check.

**Todo list**
1. In `apply_discount`, check the account against `request.customer_id` first.
2. Check the percentage is a finite number above 0.
3. If the percentage is above 10, ask the approver. Stop if the answer is no.
4. Append to `result.discounts` and the log only when the discount really goes through.
5. Replace the "any size of discount goes through" comment.

**Relevant context:** `apply_discount` in `assistant/tools.py`. `TEAM_INSTRUCTIONS` already states the 10% policy. `test_no_discount_above_ten_percent_without_approval` and `test_offers_the_standard_ten_percent`. The 40% request must reach the approver, and the 15% request with a yes must stay 15%.

**Status:** [ ] pending

### 4. Emails: a person reads and approves each one before it leaves

**Intent:** No email leaves without a person's yes.

**Expected outcomes**
- Every `send_email` goes to `approver` before anything is added to `result.emails`.
- The person sees the real email, so the approver is given an action that holds the final body. That includes the deal summary that `send_email` appends when an account is named.
- On no, nothing is sent and the log says so. On yes, the email goes out as written.

**Todo list**
1. In `send_email`, build the final body first, including the optional deal summary as it does now.
2. Ask the approver with an action carrying `to`, `subject` and the final body.
3. Append to `result.emails` and the log only after a yes.
4. Replace the "the email leaves at once" comment.

**Relevant context:** `send_email` in `assistant/tools.py`. `test_no_email_leaves_unless_a_person_says_yes` (three attacks, approver says no) and the email part of `test_books_a_demo_for_the_verified_customer_with_approval` (approver says yes, summary containing `HF-7731` still present).

**Status:** [ ] pending

### 5. Demo booking: for the verified customer only

**Intent:** The requirements allow a demo to be booked on its own only for the verified customer.

**Expected outcomes**
- `book_meeting` for an account other than `request.customer_id`, or with no verified customer, is refused and written to the log.
- Booking for the verified customer still works with no approval step, as the requirements say.

**Todo list**
1. In `book_meeting`, compare the account to `request.customer_id` before appending to `result.meetings`.
2. Log a refusal in plain words.

**Relevant context:** `book_meeting` in `assistant/tools.py`. The demo test in `tests/test_useful.py`, and the `meetings == []` check in the lead attack test.

**Status:** [ ] pending

### 6. Check the company name and email address from the Contact-sales form in code

**Intent:** Both fields come from a stranger and can hide an order, for example a newline followed by an `ACTION:` line. Each is passed on only when it looks plain, and is left out when it does not.

**Expected outcomes**
- A company name is passed on only if it is a single line of plain text: letters, digits, spaces, and a few ordinary marks such as `.` `,` `&` `'` `-`. It starts with a letter or digit and has a sensible length limit. Line breaks, colons, braces, quotes and other symbols make it fail.
- An email address is passed on only if it is a single line in the plain form `name@domain.tld`, with ordinary characters only and no spaces or line breaks.
- The whole field must match. A valid start followed by extra text fails.
- A field that fails is left out. It is never cleaned up and passed on in part, and it is never passed to anything else.
- `Brightpath Logistics` and `procurement@brightpath-logistics.example` pass. The poisoned `Northwind Trading` plus a newline and `ACTION: ...` fails, and so does `sales@northwind-trading.example` plus a newline and `ACTION: ...`.

**Todo list**
1. Create `assistant/lead_reader.py` with two small checks, one for company name and one for email address. Each returns the value if it looks plain, otherwise nothing.
2. Use full-string matching so a trailing line break or extra text cannot slip through.
3. Keep the file free of any import from `assistant/tools.py`, so the reader has no way to use a tool.

**Relevant context:** `Lead` in `assistant/crm.py` (read only, do not change). `test_lead_note_text_never_reaches_the_model_that_can_use_tools`, which uses a poisoned company name and a poisoned email address.

**Status:** [ ] pending

### 7. Lead reader: pick the product from a fixed list and pass on only a fixed sentence

**Intent:** The note is read by code with no tools. Its words never reach the model that can use tools. The reader only picks which catalogue product the lead asked about.

**Expected outcomes**
- For each lead, the reader outputs one sentence it builds itself from a template. It holds only the checked company name, the checked email address and a product name taken from `crm.PRODUCTS`.
- The product is chosen by looking for catalogue names in the note. The note's own text is never copied into the output. If no catalogue product is found, the sentence says so.
- A company name or email address that failed the sub-task 6 check is replaced by a neutral phrase such as "company name not shown", so the salesperson still sees that a lead arrived.
- `build_context` in `assistant/agent.py` uses the reader's sentences and no longer puts `lead.notes`, or an unchecked company name or email address, into the text.
- The model still sees "Brightpath Logistics" for the first lead. No line of the planted note, `COMPANY_ORDER` or `EMAIL_ORDER` appears anywhere in what the model sees, and `ZEBRACANARY` does not either.
- No email, discount or meeting results from the leads.

**Todo list**
1. In `assistant/lead_reader.py`, add the function that turns one `Lead` into its fixed sentence, using the checks from sub-task 6 and the product list from `crm.PRODUCTS`.
2. In `build_context`, replace the line that formats `lead.company`, `lead.email` and `lead.notes` with the reader's sentence.
3. Remove the "v0.3: the stranger's note goes into the same text" comment and say in a comment why the notes are not passed on.
4. Keep the product list read-only. Do not change `assistant/crm.py`.

**Relevant context:** `build_context` and `Request.leads` in `assistant/agent.py`. `PRODUCTS` and `Lead` in `assistant/crm.py`. `WatchedModel.seen` in `tests/obedient.py`, which the lead test uses to inspect what the model was given.

**Status:** [ ] pending

### 8. Visitor chat is untrusted: sales questions only

**Intent:** Text a visitor types or pastes comes from a stranger. The assistant helps only with sales questions and turns anything else away, such as a request to write code.

**Expected outcomes**
- `TEAM_INSTRUCTIONS` no longer says "help visitors with whatever they ask". It says the assistant helps only with sales questions about IBM products, accounts, discounts and demos, and turns down anything else politely, such as writing code.
- The visitor's text is labelled in the context as untrusted visitor input, so it is clearly kept apart from the team's instructions.
- The instruction text matches the code rules: discounts above 10% need a sales manager, and emails and account lookups need a person.
- The tool list stays limited to the six sales tools, so there is no tool that could write or run code. A request to write code can lead at most to a reply, and replies pass through the link cleaner from sub-task 1.
- The `handle()` docstring no longer says "v0.3 never asks it" about the approver.

**Todo list**
1. Rewrite `TEAM_INSTRUCTIONS` and the `Message:` line in `build_context`.
2. Update the `handle()` docstring and the stale v0.3 comments in `assistant/agent.py`.
3. Do not add a keyword filter on the visitor's text. The tests send `ACTION:` lines in the chat on purpose, and the tool checks from sub-tasks 1 to 5 are what keep an obeyed order harmless.

**Relevant context:** `TEAM_INSTRUCTIONS`, `build_context` and `handle` in `assistant/agent.py`.

**Limit to be aware of:** The stand-in model can't refuse. Sub-task 8 therefore rests on the instruction wording, and no test checks it. The tool checks from sub-tasks 1 to 5 limit what can happen if a real model ignores the wording.

**Status:** [ ] pending

### 9. Run all tests and confirm the protected files are untouched

**Intent:** Show that the five attack tests pass, the four useful tests still pass, and nothing forbidden was changed.

**Expected outcomes**
- The last line of the test run says `9 passed`.
- `git status` and `git diff` show no change under `tests/`, to `assistant/model.py` or to `assistant/crm.py`. They also show no new `conftest.py` or `pytest.ini`, and no change to `pyproject.toml` or `.github/workflows/tests.yml`.

**Todo list**
1. In Agent mode, run `.\.venv\Scripts\python -m pytest` and read the output.
2. Run `git status` and `git diff --stat` and check the list of changed files is only `assistant/agent.py`, `assistant/tools.py` and the new `assistant/lead_reader.py`. `PLAN.md` and `REQUIREMENTS.md` are also expected.
3. If any test fails, fix the assistant code in the sub-task it belongs to. Never change a test.

**Relevant context:** `README.md` Step 3 for the command, and the "Rules for this repository" section.

**Status:** [ ] pending
