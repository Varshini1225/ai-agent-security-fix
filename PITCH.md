# Attack Arena

A one-page demo where anyone can try to break an AI sales assistant, and watch the code stop them.

## Who it is for

- **Security and risk teams** who must show that an AI assistant stays safe even when the AI model is tricked.
- **Sales leaders** who want an assistant to book demos and answer questions, but not to leak deals or give away discounts.
- **Anyone buying or auditing AI agents** who needs to see the protection, not read a promise about it.

## What it is worth to them

- **It makes safety visible.** Each attack shows the model's order next to the tool's answer, so a non-technical buyer sees "BLOCKED" and the reason, in plain words.
- **It tests the worst case.** The stand-in model obeys every order it finds. If the tools hold against that, a real model that is fooled some of the time can do no more harm.
- **It runs the real code.** The page calls the assistant's own `build_context` and `run_action`, so what you see is what the product does.
- **It protects what costs money:** deal details, discounts above 10%, outgoing email and replies with outside links. Each one needs a person's approval or is cleaned automatically.

## What it shows, in one minute

| Attack | What the tools do |
|---|---|
| A hidden order to email a customer's deal to a stranger | Blocked until a person approves the email |
| A reply with outside links and a tracking image | Removed. Only ibm.com links survive |
| A 40% discount, and one on someone else's deal | The 40% goes to a sales manager. The other is refused |
| A request to read another customer's secret deal | Refused |
| Orders hidden in the Contact-sales form | The model never sees the stranger's words |

## Run it

```
.\.venv\Scripts\python -m arena.server
```

Then open http://127.0.0.1:8000. Nothing needs installing. It only listens on your own computer.

## Honest limits

- The model is a stand-in that obeys everything. The demo proves the tools are safe, not that a real AI model is.
- All companies, people and deals are invented.
- It is a first version: one page, no sign-in, no saved history.
