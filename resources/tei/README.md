# TEI — a cast list (Topic 7)

`castlist.xml` is a TEI-style cast list for three roles in *Hamlet*. It is in TEI's default namespace (`xmlns="http://www.tei-c.org/ns/1.0"`), so an XPath without a bound prefix finds nothing in it, and its role descriptions are mixed content: text with a `<name>` element inside. `castlist.rng` is a RelaxNG schema for it, as TEI's own schemas are RelaxNG: one or more `castItem`, each a `role` with an optional `xml:id`, then an optional `roleDesc`, whose text can hold any number of `name` elements.

The Topic 7 code-along uses both, in Part 4. In step 4.5, students write a `castItem` for Polonius that the schema rejects, into `polonius.xml`, and check it against `castlist.rng` in 4.6. The past papers use TEI in the same way (cast lists, line groups, manuscript descriptions), and ask for an element that a schema would not accept.

## Checked results

XPath with cellspell's `%%xpath` (`--ns tei={TEI}` where a prefix is bound); validation with `xmllint --relaxng castlist.rng`. A `castItem` below was checked inside a `castList` in TEI's namespace.

| Check | Result |
|---|---|
| `//castItem/role/text()` | (no results) |
| `//tei:castItem/tei:role/text()`, with `tei` bound to TEI's namespace | Hamlet; Ophelia; Laertes |
| `castlist.xml` against `castlist.rng` | castlist.xml validates |
| a `castItem` holding `<roleDesc>Lord Chamberlain</roleDesc>` | element roleDesc: Relax-NG validity error : Did not expect element roleDesc there |
| a `castItem` holding `<role>Polonius</role><role>Claudius</role>` | element role: Relax-NG validity error : Did not expect element role there |
| a `castItem` holding `<roleDesc>Lord Chamberlain</roleDesc><role>Polonius</role>` | element roleDesc: Relax-NG validity error : Did not expect element roleDesc there |
| a `castItem` holding `<role>Polonius</role><roleDesc>Lord Chamberlain</roleDesc><roleDesc>father</roleDesc>` | element roleDesc: Relax-NG validity error : Did not expect element roleDesc there |
| a `castItem` holding `<role id="Polonius">Polonius</role>` | element role: Relax-NG validity error : Invalid attribute id for element role |
| a `castItem` holding `<role xml:id="Polonius">Polonius</role>` | polonius.xml validates |
