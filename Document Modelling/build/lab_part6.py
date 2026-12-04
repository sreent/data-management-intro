"""The 06 lab, Part 6 — Your verdict."""
from kit import CELLS, md, answer

CELLS.extend([
    md(r'''
---

## Part 6 — Your verdict (~15 min)

The code-along's question: *many teams read the same user profile. How should it be stored, and how do the teams agree on its shape?* It argued for Design A, with a contract that is written down, changed in steps, and checked. Write your verdict in the text cell below, in a few sentences for each question, and give the step numbers of the results it rests on.

1. **Which design would you choose for RideLink's profiles, A or B?** Cite at least three results.
2. **What stays out of the document store, and why?**
3. **Design A keeps copies:** Sarah's last three rides, the driver's name in each, Ahmad's plan terms, a driver's weekly earnings. Where does each copy's original live, and what happens to the copy when the original changes?
4. **How do RideLink's teams agree on the profile's shape, and change it without breaking each other's code?** Cite at least two results from Parts 3 and 4.
'''),
    md("**Your verdict:** *(double-click to write here)*"),
    answer(r'''
One answer; yours may weigh the results differently.

1. **Design A, for the profile.** Most of what the app does concerns one user. Sarah's home screen is one document in Design A, and 6 documents from 3 collections in Design B, which a pipeline puts back together (2.4). Two of her payment methods change together in one update, all or nothing, in Design A; in Design B they take two updates, and between them she has no default payment method (2.5). The rides team's query reads one collection in Design A, so one index takes it from 1,011 documents read to 137 (5.3, 5.4); in Design B, the vehicle and the zones it filters on are in two collections, `vehicles_b` and `preferences_b` (2.3), so no one index covers both. Design B is simpler for a question about one part across many users, such as every item under $6 (2.7); once the answer needs the rest of the profile, such as each item's merchant, it takes a `$lookup`, and a pipeline as long as Design A's (2.6, 2.8).
2. **Settlement.** A payment, the driver's balance and RideLink's commission must change together, and checks must hold across them (the code-along's close). A relational database does that in one transaction, with foreign keys and checks on every write. The transactional core, ride matching and payments, is a separate question with a different answer.
3. **Each copy, and its original:**
   - **Sarah's last three rides:** the original is in `rides`. A new ride is written to both (the code-along's 3.4), and `$slice` keeps the copy at three.
   - **The driver's name in each ride:** the original is the driver's profile. The copy is a snapshot of the name at the time of the ride, and stays as it was if the driver's name changes.
   - **Ahmad's plan terms:** the original is the plan, in `plans`. The snapshot records the terms he signed up to, and must not change when the plan does (the code-along's 3.5).
   - **A driver's weekly earnings:** the original is settlement, in the relational database. The profile's copy is refreshed from it, for the driver's home screen.

   Design B keeps the same copies: it moves parts of the profile, not copies. `recentRides` and the plan snapshot stay with each user's identity in `users_b`, and the weekly earnings move to `earnings_b`, still a copy of settlement's total (2.3).
4. **A contract, written down, changed in steps, and checked.**
   - **Written down:** the profile team keeps the shape as JSON Schema, on `users` as a validator. A new value is a change to the contract first: the validator refused Grace until the list of roles grew (3.3, 3.4).
   - **Changed in steps:** a new type gets a new name, and goes in three steps: expand, switch, then remove the old name (3.5 to 3.7). The last step is silent if a reader was missed: the old query found nobody, with no error (3.7).
   - **Checked:** the data first, then warn, then error. `$nor` found Aminah's menu, which an import had saved past a contract that said nothing about menus (4.3); warn mode saved Ah Huat's text price and logged it, and error mode refused the next one (4.5, 4.6).
   - **Each reader's own test:** the validator checks the contract as the profile team writes it, so only the food team's test would have caught prices saved as text (4.7). Between companies, RideLink checks each `ChargeRequest` against the gateway's contract before sending it (4.8).
'''),
    md(r'''
---

**Next: Topic 7.** The contract moves outward, to contracts between companies, written in XML: e-invoices, which must pass an XSD that is published in advance.
'''),
])
