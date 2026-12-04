"""The 06 lab, Part 6 — Your verdict."""
from kit import CELLS, md, answer

CELLS.extend([
    md(r'''
---

## Part 6 — Your verdict (~10 min)

The code-along's question: *many teams read the same user profile. How should it be stored, and how do the teams agree on its shape?* It argued for Design A. Write your verdict in the text cell below, in a few sentences for each question, and give the step numbers of the results it rests on.

1. **Which design would you choose for RideLink's profiles, A or B?** Cite at least three results from Parts 2 to 5.
2. **What stays out of the document store, and why?**
3. **Design A keeps copies:** Sarah's last three rides, the driver's name in each, Ahmad's plan terms, a driver's weekly earnings. Where does each copy's original live, and what happens to the copy when the original changes?
'''),
    md("**Your verdict:** *(double-click to write here)*"),
    answer(r'''
One answer; yours may weigh the results differently.

1. **Design A, for the profile.** Most of what the app does concerns one user. Sarah's home screen is one document in Design A, and 6 documents from 3 collections in Design B, which a pipeline puts back together (2.4). Two of her payment methods change together in one update, all or nothing, in Design A, and in two updates in Design B (2.5). The rides team's query reads one collection in Design A, so one index takes it from 1,011 documents read to 137 (5.3, 5.4). Design B is simpler for questions across many users' parts, such as every item under $6 (2.6, 2.7); Design A still answers them, with a pipeline. Changes in steps (Part 3) and checks (Part 4) work the same way in both.
2. **Settlement.** A payment, the driver's balance and RideLink's commission must change together, and checks must hold across them (the code-along's close). A relational database does that in one transaction, with foreign keys and checks on every write. The transactional core, ride matching and payments, is a separate question with a different answer.
3. **Each copy, and its original:**
   - **Sarah's last three rides:** the original is in `rides`. A new ride is written to both (the code-along's 3.4), and `$slice` keeps the copy at three.
   - **The driver's name in each ride:** the original is the driver's profile. The copy is a snapshot of the name at the time of the ride, and stays as it was if the driver's name changes.
   - **Ahmad's plan terms:** the original is the plan, in `plans`. The snapshot records the terms he signed up to, and must not change when the plan does (the code-along's 3.5).
   - **A driver's weekly earnings:** the original is settlement, in the relational database. The profile's copy is refreshed from it, for the driver's home screen.

   Design B keeps no copies, and pays for that on every read (2.4).
'''),
    md(r'''
---

**Next: Topic 7.** The contract moves outward, to contracts between companies, written in XML: e-invoices, which must pass an XSD that is published in advance.
'''),
])
