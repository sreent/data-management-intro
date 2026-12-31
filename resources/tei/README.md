# TEI — a cast list (Topic 7)

`castlist.xml` is a TEI-style cast list for three roles in *Hamlet*. It is in TEI's default namespace (`xmlns="http://www.tei-c.org/ns/1.0"`), so an XPath without a bound prefix finds nothing in it, and its role descriptions are mixed content: text with a `<name>` element inside. `castlist.rng` is a RelaxNG schema for it, as TEI's own schemas are RelaxNG: one or more `castItem`, each a `role` with an optional `xml:id`, then an optional `roleDesc`.

The Topic 7 code-along uses both, in Part 4. The past papers use TEI in the same way (cast lists, line groups, manuscript descriptions).
