# How to read these notes

These notes tell the lecture as a story, for reading after the class, or in its place if you missed it. They give the answer to each question that the lecture asks, a few lines after it, so they come out after the class. The story follows one small company and one invoice. You meet XML, schemas and XPath in the order that the company needed them.

You have a part in the story. Imagine that you are a developer at Kopi Tech, and that the invoice is yours to fix.

Three kinds of box appear along the way:

- **Before you read on** asks you a question. Stop, and write down your answer before you read the next paragraph, which gives the answer.
- **In the notebook** names the steps of the code-along notebook, `07-code-along-xml-for-contracts.ipynb`, that do what the section describes. Run them to see it for yourself.
- **In the exam** says how the past papers ask about the idea.

Every file, path and output in these notes comes from the same files as the notebook and the slides. When you run a step, you see what these notes show. A list of the words used, with what they mean, is at the end.

```contents
```

# The invoice that came back

Kopi Tech Pte Ltd is a small company in Singapore. It sells cloud hosting and IT support, and you are one of its developers. Every month, Kopi Tech sends an invoice to one of its customers, Marina Bay Trading Co.

Inside Kopi Tech, an invoice is a JSON document, kept by the billing service. It is the same kind of document that you worked with in Topic 6. Here is the invoice for November:

```json file=invoice.json label="invoice.json · November's invoice, as the billing service keeps it"
{
  "invoiceNumber": "KT-2026-0042",
  "issueDate": "30/11/2026",
  "customer": {
    "name": "Marina Bay Trading Co.",
    "address": "10 Collyer Quay, Singapore 049315"
  },
  "lines": [
    {"item": "Cloud hosting, November", "qty": 1, "price": 1200.00, "amount": 1200.00},
    {"item": "Technical support (hours)", "qty": 5, "price": 120.00, "amount": 650.00},
    {"item": "SSL certificates", "qty": 3, "price": 50.00, "amount": 150.00},
    {"item": "Domain renewals", "qty": 2, "price": 25.00, "amount": 50.00}
  ],
  "totals": {"tax": 180.00, "lines": 2000.00, "payable": 2180.00},
  "currency": "SGD",
  "paymentMethod": "bank_transfer",
  "dueDate": "2026-12-30",
  "notes": "Payment within 30 days of the invoice date."
}
```

In November 2026, Kopi Tech registered for GST (Singapore's goods and services tax), by choice, and that changed how its invoices must travel. IRAS, Singapore's tax authority, requires every business that registers for GST by choice to send its invoice data through **InvoiceNow**, Singapore's network for e-invoices [1]. The invoice to the customer goes through the same network. InvoiceNow is built on **Peppol**, an international standard for sending e-invoices.

The network does not take JSON. It takes XML, and only XML that meets a schema that the network publishes. So your team wrote export code that turns each JSON invoice into XML, and you sent November's invoice, number KT-2026-0042, through the network. It came back with these messages:

```out 2.4 short=first-try.xml bare label="Rejected: invoice KT-2026-0042 · messages shortened"
```

> [think] Look at the five messages. Is the file broken? Does any of them say that the XML cannot be read?

None of them does. The file is fine as XML: every tag is closed and every attribute value is in quotes, so a program can read it. The network's problem is something else. A date is written as 30/11/2026. An element called `Address` stands where the network expected `CompanyID`. A `TaxAmount` comes before a `LineExtensionAmount`. A payment code, `bank_transfer`, is not in the network's list. And there is an element called `Notes` that the network does not know. The file breaks rules, but they are the network's rules, not XML's.

This is where the topic starts. In Topic 6, RideLink's teams wrote their own contract for the user profile, in JSON Schema, and they could change it when they needed to. Kopi Tech has a contract too, but someone else wrote it, and Kopi Tech cannot change it. So the question for this topic is:

<p class="question">Kopi Tech must send its invoices in a format that someone else sets. How does it find out what the format requires, and check each invoice before it sends it?</p>

By the end of these notes, you can answer it in two halves: where to read what the format requires, and three checks to run, in order.

One note on names before we start. The network's real format, called UBL, uses long names, such as `cbc:IssueDate`. So that you learn the ideas first, Parts 1 to 3 use a shortened copy of the format, with short names such as `IssueDate`. Part 4 shows the real thing.

## Where XML is used today

You may wonder why anyone still uses XML. Isn't everything JSON now? Mostly, yes: most new services and apps send each other JSON. But XML stays in one kind of place: where a law or a standard sets the format, publishes the schema in advance, and expects every sender to follow it. A format like that changes slowly, because changing it means changing it for everyone at once.

| Where | Format | Now |
|---|---|---|
| Bank payments | ISO 20022 | Swift, the network that banks use for payment messages, moved payments between countries to it on 22 November 2025 [2] |
| E-invoices | Peppol (UBL) | Singapore: InvoiceNow, for GST-registered businesses step by step to 2031 [1]. Belgium: every invoice between businesses from 1 January 2026 [3] |
| Documents | Office files; TEI | A `.docx` file is a zip of XML files; scholars write plays and letters in TEI |

Tax filings (XBRL) and health records (HL7 CDA) belong on the same list. So Kopi Tech's position is a common one: JSON inside the company, and at its edge, a format that someone else sets.

# Part 1 · Parse: one invoice, written as XML

Before you can follow anyone's schema, you need to read XML itself. So let's put one line of the invoice side by side, in the two formats.

```json file=invoice.json label="invoice.json · the first line"
{
  "item": "Cloud hosting, November",
  "qty": 1,
  "price": 1200.00,
  "amount": 1200.00
}
```

```xml file=invoice.xml label="invoice.xml · as the network finally accepted it"
<InvoiceLine>
  <ItemName>Cloud hosting, November</ItemName>
  <Quantity>1</Quantity>
  <UnitPrice currencyID="SGD">1200.00</UnitPrice>
  <LineAmount currencyID="SGD">1200.00</LineAmount>
</InvoiceLine>
```

The two say the same thing in different ways. JSON gives each value a field name: `"qty": 1`. XML puts each value between a **start tag**, `<Quantity>`, and an **end tag**, `</Quantity>`, with the same name. The start tag, the content and the end tag together make an **element**.

The currency is written differently too. In the JSON, `"currency": "SGD"` appears once, for the whole invoice. In the XML, every amount carries its own currency as an **attribute**: a name and a quoted value inside the start tag, `currencyID="SGD"`. And the XML has a `Supplier`, Kopi Tech itself, whose details the export code adds: the billing service has no need to store its own company.

> [think] Look back at the JSON invoice at the start of these notes. For each line, is the amount the quantity times the price?

Three of the four lines are right. The technical support line is not: 5 hours at 120.00 is 600.00, but the JSON says 650.00. In the XML that the network finally accepted, the line says 600.00. Keep this line in mind. The network finds it too, in Part 3.

> [notebook] Steps 1.1 and 1.2 print the whole invoice, in JSON and in XML.

## An XML document is a tree

A program that reads XML does not see lines of text. It sees a tree. Here is the tree of the invoice:

```tree
```

At the top is one **root** element, `Invoice`. Every other element sits inside exactly one **parent**: `Supplier` is a child of `Invoice`, `Name` is a child of `Supplier`, and so on down.

The children also keep their order: the four `InvoiceLine` elements come out in the order they went in. This is different from JSON. In JSON, the order of an object's fields means nothing; only the order of an array's elements does. In XML, every element's children keep their order, and a schema can require one order. Remember that: one of the five errors in the rejected invoice is an order error.

## The rules for well-formed XML

Some rules are part of XML itself. They are the same for every XML file, whatever its schema:

| Rule | What it means |
|---|---|
| One root | one element holds all the others |
| Closed and nested | every start tag has its end tag, inside the same parent |
| Exact names | `</Note>` closes `<Note>`, not `<note>`: names are case-sensitive |
| Quoted values | `currencyID="SGD"`, never `currencyID=SGD` |
| Escaped text | `&` is written `&amp;`, and `<` is written `&lt;` |
| Empty elements | a start tag that closes itself, `<Paid/>`, needs no end tag |

A file that follows these rules is **well-formed**: a program called a **parser** can read it into a tree. A file that breaks even one of them is not XML at all. The parser gives you no tree, only error messages.

In the notebook, `%xpath` followed by a file name checks the file: is it well-formed? With `--xsd`, `--dtd` or `--rng` and a schema, it also checks that the file is valid (Parts 2 and 4). From Part 3, `%%xpath`, with two `%`, runs the XPath written below it on a file. Both run xmllint, the program that checks XML.

> [notebook] Step 1.3 checks that `invoice.xml` is well-formed: `%xpath invoice.xml` prints `✓ Well-formed`.

## Three mistakes

Here is a small piece of XML, the kind that export code writes when it builds XML by joining strings together. It has three mistakes.

```xml cell=1.4 label="slips.xml"
<PaymentMeans>
  <PaymentDueDate>2026-12-30</paymentDueDate>
  <Note>Hosting & support, November 2026</Note>
  <Amount currencyID=SGD>2180.00</Amount>
</PaymentMeans>
```

> [think] Find the three mistakes. Then: how many messages will the parser print?

Most people say three. The parser prints seven:

```out 1.4 short=parser label="Output of the parser · 7 messages, shortened"
```

The wrong case on line 2, `paymentDueDate`, gives one message, and so does the `&` on its own on line 3. The missing quotes on line 4 cause the rest. Once the parser has lost its place in the attribute, it cannot find the end of the start tag. Then it finds end tags that do not match, and on line 5, content after what it thinks is the end of the document.

So here is the habit to build: read the first message, fix that mistake, and run the parser again. After a broken tag, later messages can come from the same mistake.

The three fixes: `</PaymentDueDate>` repeats the start tag's name exactly; `&amp;`, an entity reference, writes the `&`; and `"SGD"` puts the value in quotes. In a real system, nobody makes these fixes by hand. The export code builds the tree with a library, and the library writes the file, with every quote, escape and end tag in place.

> [notebook] Step 1.4 runs the parser on the three mistakes. In step 1.5 you fix them.

## Element or attribute?

Look at one amount again:

```xml file=invoice.xml
<LineAmount currencyID="SGD">1200.00</LineAmount>
```

The amount is the element's content, and the currency is an attribute. Why not the other way?

| | Holds | So it |
|---|---|---|
| An attribute | one value about its element: a currency, an id, a unit, a language | cannot appear twice in one element, and cannot hold elements |
| An element | content: a value, a list, or a part with its own parts | can repeat, can nest, and keeps its order |

A simple rule: if it can repeat, nest or be long, make it an element; if it is one small value about its element, make it an attribute. For Kopi Tech, the choice is already made: the network's schema makes `currencyID` an attribute of every amount.

> [exam] Past papers ask you to list the attributes in a fragment. Watch for `xml:id`: it is an attribute, even though its name has a colon.

## How XML maps to JSON

Kopi Tech's export code turns JSON into XML. The past papers ask for the other direction: write this XML fragment as JSON. Four patterns cover most of it:

| In XML | In JSON | The pattern |
|---|---|---|
| `<ItemName>Cloud hosting, November</ItemName>` | `"ItemName": "Cloud hosting, November"` | An element with text becomes a field |
| `currencyID="SGD"` | `"currencyID": "SGD"` | An attribute also becomes a field: JSON has no attributes |
| `<InvoiceLine>` … four times | `"InvoiceLine": [ … ]` | Repeated elements become an array |
| `<Quantity>5</Quantity>` | `"Quantity": 5` | In XML, 5 is text; in JSON, 5 is a number |

In an exam answer, keep the XML's names, as the table does; the September 2021 paper's model answer does the same. Kopi Tech's own JSON uses names of its own (`"item"`, `"qty"`) and one currency for the whole invoice: that is its billing service's choice, not the plain mapping. An element with both an attribute and text, such as `LineAmount`, becomes an object with a field for the text: `"LineAmount": {"currencyID": "SGD", "value": 1200.00}`.

The last row matters most for what comes next. In JSON, quotes mark text: `"5"` is text, and `5` is a number. In XML, every value is text, until a schema says that it is a number or a date. That schema is Part 2.

# Part 2 · Validate: why the network rejected the invoice

So the first try was well-formed, and the network still rejected it. That is because the network checks more than XML's own rules. It checks each invoice against a schema that it publishes in advance, an **XSD** (XML Schema Definition). A file that parses *and* meets its schema is **valid**.

Here is the top of the schema, in the shortened copy that we use until Part 4:

```xml file=invoice.xsd label="invoice.xsd · the root element"
<xs:element name="Invoice">
  <xs:complexType>
    <xs:sequence>
      <xs:element name="InvoiceNumber" type="xs:string"/>
      <xs:element name="IssueDate" type="xs:date"/>
      <xs:element name="Supplier" type="PartyType"/>
      <xs:element name="Customer" type="PartyType"/>
      <xs:element name="InvoiceLines" type="InvoiceLinesType"/>
      <xs:element name="MonetaryTotal" type="MonetaryTotalType"/>
      <xs:element name="PaymentMeans" type="PaymentMeansType"/>
      <xs:element name="Note" type="xs:string" minOccurs="0"/>
    </xs:sequence>
  </xs:complexType>
</xs:element>
```

Notice first that an XSD is itself written in XML. Then read it for four things:

- **Names.** Each `xs:element` is an element that the invoice may hold.
- **Order.** `xs:sequence` says that the children come in this order.
- **How many.** `minOccurs` and `maxOccurs` say how many. If they are not written, both are 1, so every element here must appear exactly once, except `Note`, which has `minOccurs="0"`: it is optional.
- **Kind of value.** The `type` says what each element holds: a date, a string, or a named type further down the file, such as `PartyType`.

The invoice that the network finally accepted meets this schema:

```cell 2.2
```

## Types, patterns and code lists

In Part 1, every value was text. A schema gives each value a kind. The shortened schema does it in four ways.

A **built-in type**. A date is always written year, month, day: 2026-11-30. The schema also uses `xs:decimal`, `xs:positiveInteger` and `xs:string`.

```check
invoice.xsd | count(//*[@type='xs:positiveInteger']) > 0 | true
invoice.xsd | count(//*[@base='xs:decimal']) > 0 | true
```

```xml file=invoice.xsd
<xs:element name="IssueDate" type="xs:date"/>
```

A **pattern**. A Singapore company's registration number, its UEN, is nine digits and then a capital letter:

```xml file=invoice.xsd
<xs:simpleType name="UENType">
  <xs:restriction base="xs:string">
    <xs:pattern value="[0-9]{9}[A-Z]"/>
  </xs:restriction>
</xs:simpleType>
```

A **list of codes**. Only 30, 42 or 48. The codes come from UNCL4461, a list kept by the UN that Peppol uses:

```xml file=invoice.xsd
<xs:simpleType name="PaymentMethodCodeType">
  <xs:restriction base="xs:string">
    <xs:enumeration value="30"/>  <!-- credit transfer -->
    <xs:enumeration value="42"/>  <!-- payment to bank account -->
    <xs:enumeration value="48"/>  <!-- bank card -->
  </xs:restriction>
</xs:simpleType>
```

A **required attribute**. Every amount is a decimal number, and must say its currency, from a list of three: SGD, MYR or USD. `AmountType` is a complex type with simple content: its text is an `xs:decimal`, and `xs:extension` adds the `currencyID` attribute to it.

```xml file=invoice.xsd
<xs:complexType name="AmountType">
  <xs:simpleContent>
    <xs:extension base="xs:decimal">
      <xs:attribute name="currencyID" type="CurrencyType" use="required"/>
    </xs:extension>
  </xs:simpleContent>
</xs:complexType>
```

The first three are **simple types**: they hold only text, with rules. The last is a **complex type**: a type with child elements or attributes. A value of the wrong kind fails even when its element is in the right place. Two of the first try's errors are like that.

## Reading a long schema: the element contract card

The real Peppol invoice schema has thousands of lines, and nobody reads a schema like that from top to bottom. Instead, you read it one element at a time: the element that you are writing, or the one that a message complains about. For each element, you answer eight questions, each from one place in the XSD. We call the answers the element's **contract card**. Here it is for `InvoiceLine`:

| Field | Where to find it in the XSD | InvoiceLine |
|---|---|---|
| Name | `xs:element name="…"` | `InvoiceLine` |
| Parent | the element whose type declares it | `InvoiceLines` |
| Compositor: the order rule | `xs:sequence`, `xs:choice` or `xs:all` around it | `xs:sequence` |
| Cardinality: how many | `minOccurs`, `maxOccurs`: both 1 if not written | (1, unbounded) |
| Type | `type="…"`, or a type written inside | `InvoiceLineType`, complex |
| Children | the elements its type declares | `ItemName`, `Quantity`, `UnitPrice`, `LineAmount` |
| Restrictions | a simple type's pattern or list of values | none: a complex type |
| Attributes | `xs:attribute` in its type | none |

The cardinality, (1, unbounded), is the (min, max) of Topic 2: at least one line, and no upper limit.

Now try one yourself. Here is the type that declares `PaymentMethodCode`; its own type, `PaymentMethodCodeType`, is the list of codes above.

```xml file=invoice.xsd label="invoice.xsd · PaymentMeansType"
<xs:complexType name="PaymentMeansType">
  <xs:sequence>
    <xs:element name="PaymentMethodCode" type="PaymentMethodCodeType"/>
    <xs:element name="PaymentDueDate" type="xs:date"/>
  </xs:sequence>
</xs:complexType>
```

> [think] Fill in the card for `PaymentMethodCode`: its parent, the order rule, how many, its type and its restrictions.

Here is the card, as the notebook's `check_card` prints it when every field is right:

```out 2.3 label="The card for PaymentMethodCode"
```

The parent is `PaymentMeans`, because its type, `PaymentMeansType`, declares `PaymentMethodCode`. There is no `minOccurs` or `maxOccurs`, so the cardinality is (1, 1). The type is a simple type whose restriction is the list of codes. And the card already explains one of the five errors: `bank_transfer` is not in the list.

> [notebook] Step 2.1 prints the whole schema. In step 2.3 you fill in this card, and `check_card` says which fields match. Put a guess in every blank: while a blank is left, the cell only prints a reminder.

## The first try against the schema

Now you can run the network's check yourself, on the first try:

```cell 2.4 short=first-try.xml
```

They are the same five messages that the network sent. Now each one can get a name: the check that it fails. There are four checks: a **name** that the schema does not allow, elements in the wrong **order**, the wrong number of an element (**how many**), and a **value** of the wrong kind.

> [think] Name the check that each message reports. One of them is a trap: the message at line 12 names `Address`. Is `Address` the problem?

| Line | Element | Check | Where it came from in invoice.json |
|---|---|---|---|
| 4 | `IssueDate` | value | `"issueDate": "30/11/2026"`, a date written for people to read |
| 12 | the customer's `CompanyID` | how many | the customer record has no UEN |
| 41 | `TaxAmount` | order | `"totals"` lists tax first; the order of JSON fields means nothing |
| 46 | `PaymentMethodCode` | value | `"paymentMethod": "bank_transfer"`, the billing app's own code |
| 49 | `Notes` | name | the field `"notes"` |

`Address` is fine. The validator expected `CompanyID` after the customer's `Name`, found `Address`, and reported what it found. The error is the missing `CompanyID`, so the check is how many: there must be one, and there is none. A validator tells you where it noticed an error, which is not always where the error is.

The last column of the table is the interesting one. Every error came from Kopi Tech's JSON, through export code that did not follow the schema: a date written for people to read; a company number that the customer record never had; fields in whatever order the code wrote them, because in JSON the order of an object's fields means nothing; and the billing app's own payment code and field name.

Here, each of the five errors gave exactly one message. Do not expect that every time: a validator can hide errors. If `IssueDate` were missing altogether, xmllint would print a single message:

```run no-issuedate label="first-try.xml with its IssueDate taken out · output, shortened · not a notebook step"
```

That one message is about `Supplier`, and there is nothing about the other four errors, because the validator skipped the rest of `Invoice`'s children. So the habit from Part 1 holds here too: fix, then check again, until the validator says valid.

> [notebook] Step 2.4 runs the check. In step 2.5, after the lecture, you name the check that each error fails; in class, it is a show of hands.

## The second try

You fix the first try. Six lines change:

```xml file=second-try.xml label="second-try.xml · the six lines that changed"
<IssueDate>2026-11-30</IssueDate>
<CompanyID>200512345M</CompanyID>
<LineExtensionAmount currencyID="SGD">2000.00</LineExtensionAmount>
<TaxAmount currencyID="SGD">180.00</TaxAmount>
<PaymentMethodCode>30</PaymentMethodCode>
<Note>Payment within 30 days of the invoice date.</Note>
```

The date is written the way `xs:date` wants it. The customer's UEN, 200512345M, is added. The two totals swap places. The payment code becomes 30, a credit transfer; 42 would also pass, so the company has to decide, once, which code it means. And `Notes` becomes `Note`.

```cell 2.7
```

One more thing about fixes like these. In a real system, you do not fix each invoice by hand. You fix the code that writes the XML, once, and every later invoice is right.

> [notebook] In step 2.6 you write your own second try, `my-second-try.xml`, starting from a copy of the first, and step 2.7 checks it. Part 3 uses Kopi Tech's second try, `second-try.xml`, which Setup wrote, so your own fixes do not change Part 3's results.

## The older kind of schema: a DTD

Before XSD, schemas were written as a **DTD** (Document Type Definition). A DTD is written in its own syntax, not in XML, and the past papers still ask about DTDs. Here is the start of a DTD for the same invoice:

```dtd file=invoice.dtd label="invoice.dtd · the lines that the question needs"
<!ELEMENT Invoice (InvoiceNumber, IssueDate, Supplier, Customer, InvoiceLines,
                   MonetaryTotal, PaymentMeans, Note?)>
<!ELEMENT IssueDate (#PCDATA)>
<!ELEMENT Customer (Name, CompanyID, Address)>
…
<!ATTLIST LineAmount currencyID (SGD | MYR | USD) #REQUIRED>
<!ELEMENT MonetaryTotal (LineExtensionAmount, TaxAmount, PayableAmount)>
…
<!ELEMENT PaymentMethodCode (#PCDATA)>
```

| In a DTD | Means |
|---|---|
| `,` and `\|` | in this order; one of |
| `?` `*` `+` (no mark) | 0 or 1; 0 or more; 1 or more; exactly 1 |
| `#PCDATA` | text: any text at all |
| `<!ATTLIST … #REQUIRED>` | an attribute that must be there, here from the list `(SGD \| MYR \| USD)` |

> [think] Which of the first try's five errors will this DTD find?

```cell 2.9 short=dtd
```

It finds three of the five. It finds `Notes` (twice: once as content that `Invoice` does not allow, and once as an element with no declaration), the missing `CompanyID`, and the order in `MonetaryTotal`. It misses both value errors, 30/11/2026 and `bank_transfer`, because to a DTD the text of an element is `#PCDATA`: any text at all. A DTD can limit an attribute to a list of values, but not the text of an element.

That is why XSD replaced DTDs for data like invoices. DTDs are still used for documents, where the content is mostly text.

> [notebook] Steps 2.8 and 2.9 print the DTD and run it on the first try. In the lecture they are a question on the slides; run them in class if you have time, or afterwards.

## Valid, but is it correct?

The second try is valid. You send it.

> [think] The network checks the second try against the schema that it published, and the second try meets it. Will the network accept it?

It comes back again:

```text label="The second try: rejected again · message shortened"
[BR-CO-10] Sum of invoice line amounts must equal LineExtensionAmount.
```

This time it is not a schema error. It is a **business rule**, BR-CO-10: the line amounts must add up to the total. Add them up yourself:

```xml file=second-try.xml label="second-try.xml · the line amounts, and the total"
<LineAmount currencyID="SGD">1200.00</LineAmount>
<LineAmount currencyID="SGD">650.00</LineAmount>
<LineAmount currencyID="SGD">150.00</LineAmount>
<LineAmount currencyID="SGD">50.00</LineAmount>
…
<LineExtensionAmount currencyID="SGD">2000.00</LineExtensionAmount>
```

1200.00 + 650.00 + 150.00 + 50.00 = 2050.00, but the total says 2000.00. It is the technical support line from Part 1 again.

Every value has the right type, so the schema is satisfied. A schema checks the form of each value; it does not add values up. Peppol checks rules like BR-CO-10 after the schema, and the rules are written in XPath, which is Part 3. Here is what the two kinds of schema can check, and what they cannot:

| Does it check… | XSD | DTD |
|---|---|---|
| Names, order, how many | yes | yes |
| Kind of value: a date, a code list | yes | no: text is `#PCDATA` |
| That the values add up | no | no |

In the lecture, this is where the break comes.

# Part 3 · Extract: read the invoice with XPath

**XPath** is a language for picking parts out of an XML tree. It matters to Kopi Tech from two sides. Marina Bay Trading's system uses it to read each invoice that arrives: who sent it, how much to pay, and by when. And the network uses it for its business rules: BR-CO-10 is an XPath test.

Here is all of XPath that this topic uses; the sections below take it one piece at a time:

```nbtable cell="## Part 3 — Extract"
```

Let's start on the customer's side.

## A path from the root

```xpath file=invoice.xml out=3.1
/Invoice/Supplier/Name/text()
```

Read the path from left to right. The first `/` starts at the root of the document. Each next `/` steps down to a child: `Invoice`, then `Supplier`, then `Name`. The last step, `text()`, takes the text inside the element. Without it, you get the element itself, tags and all:

```xpath file=invoice.xml
/Invoice/Supplier/Name
```

A path that names every step from the root finds exactly what it names. The amount to pay and the due date work the same way:

```xpath file=invoice.xml out=3.3
/Invoice/MonetaryTotal/PayableAmount/text()
```

```xpath file=invoice.xml
/Invoice/PaymentMeans/PaymentDueDate/text()
```

## Any depth: //

> [think] `//` means "at any depth". How many results will `//Name/text()` give?

```xpath file=invoice.xml out=3.2
//Name/text()
```

Two. `//` looks at any depth, so it finds the supplier's `Name` and the customer's `Name`. `ItemName` is a different name, so it does not match: a name in a path matches exactly.

> [exam] `/` against `//` is a frequent question. A path with `/` must name every step. A path with `//` skips the steps in between, and may find more than you meant.

> [notebook] Steps 3.1 to 3.3: a path from the root, `//`, and a path that you write to the amount to pay.

## Filters: predicates

Now suppose that Marina Bay Trading wants only some of the lines: the ones with a quantity above 2.

```xpath file=invoice.xml out=3.4
//InvoiceLine[Quantity > 2]/ItemName/text()
```

The test in square brackets is a **predicate**: a filter that keeps only the nodes that match. A **node** is any part of the tree: an element, an attribute or a piece of text. XPath runs the test once for each `InvoiceLine` that it has found, and keeps the lines where the test is true. Inside the brackets, `Quantity` means the `Quantity` child of the line being tested. The comparison is numeric, because one side is a number.

The same pattern, with another test: the lines with an amount over 100.

```xpath file=invoice.xml out=3.5
//InvoiceLine[LineAmount > 100]/ItemName/text()
```

## Counting

> [think] How many elements in the invoice have a `currencyID` attribute? Count the amounts on the tree in Part 1: every amount has one.

```xpath file=invoice.xml out=3.6
count(//*[@currencyID])
```

Eleven: a `UnitPrice` and a `LineAmount` on each of the four lines, which makes eight, and the three totals. Here `*` matches any element, and `[@currencyID]` keeps the elements that have that attribute; `@` marks an attribute. Common wrong answers are 4, counting only the line amounts, and 7, forgetting the unit prices.

> [exam] "How many nodes does this path return?" is a common question. Count by hand from the tree, then check with `count()`.

> [notebook] Steps 3.4 to 3.6.

## The network's rule, BR-CO-10

Now to the network's side. After the schema, Peppol runs its business rules. They are written in a language called **Schematron**, and each rule is an XPath test. Here is BR-CO-10, simplified and with our short names. The official rule also turns each value into a decimal and rounds the sum to two places; the idea is the same.

```xml file=br-co-10.sch label="br-co-10.sch"
<rule context="/Invoice/MonetaryTotal">
  <assert id="BR-CO-10" test="LineExtensionAmount = sum(/Invoice/InvoiceLines/InvoiceLine/LineAmount)">
    Sum of invoice line amounts must equal LineExtensionAmount.
  </assert>
</rule>
```

The rule has a **context**, `MonetaryTotal`, and a **test**, which must be true. `sum()` adds up the values of the nodes that a path finds. Try it on the second try:

```xpath file=second-try.xml out=3.7
sum(//InvoiceLine/LineAmount)
```

That is 2050, while the total says 2000.00. Now write the whole test, from the root:

```xpath file=second-try.xml out=3.8
sum(//InvoiceLine/LineAmount) = /Invoice/MonetaryTotal/LineExtensionAmount
```

`false`: the rule fails, as the network said. Run the same test on `invoice.xml`, the third try, and it prints `true`:

```xpath file=invoice.xml
sum(//InvoiceLine/LineAmount) = /Invoice/MonetaryTotal/LineExtensionAmount
```

> [think] The Schematron test says just `LineExtensionAmount`. Why does our test need `/Invoice/MonetaryTotal/` in front of it?

Because a Schematron rule runs *at* its context. Inside the rule, `LineExtensionAmount` means the child of `MonetaryTotal`. Our path starts from the root of the document, which has no `LineExtensionAmount` child, so a bare `LineExtensionAmount` finds nothing, and the comparison is false. It is false on every file, right or wrong. That is why it is worth running a test on a file where it should pass: only a right answer prints `true` on `invoice.xml`.

```check
second-try.xml | sum(//InvoiceLine/LineAmount) = LineExtensionAmount | false
invoice.xml | sum(//InvoiceLine/LineAmount) = LineExtensionAmount | false
```

## Which line is wrong?

BR-CO-10 says that the lines and the total disagree, but not which value is wrong. It could be one of the lines, or the total. A second rule decides: each line's amount should be its quantity times its unit price.

```xpath file=second-try.xml out=3.9
//InvoiceLine[LineAmount != Quantity * UnitPrice]/ItemName/text()
```

Only technical support fails: 5 × 120.00 = 600.00, but the line says 650.00. The 650.00 was calculated at last month's rate, 130.00 an hour. Kopi Tech's billing service took the total from the quantities and prices, but left this line's own amount at the old rate. Notice that `*` means two things in XPath. Between two numbers, it multiplies. In `count(//*[@currencyID])`, it stood for any element.

So you fix the amount to 600.00 and send a third try. That third try is `invoice.xml`, the file that you opened at the start of Part 1: valid and correct. The network accepted it. Here is the whole story of the three tries:

| Try | File | What happened |
|---|---|---|
| First | `first-try.xml` | Rejected by the schema: five errors |
| Second | `second-try.xml` | Valid, but rejected by the business rule BR-CO-10 |
| Third | `invoice.xml` | Valid and correct: accepted |

```check
invoice.xml | //InvoiceLine[LineAmount != Quantity * UnitPrice]/ItemName/text() | (no results)
```

A schema checks the form of each value; rules like these check how the values fit together. Kopi Tech should run both before it sends an invoice.

> [notebook] Steps 3.7 to 3.9. In 3.8, run your test on both files.

## Exam practice: films

The past papers ask XPath questions about small XML files of films, music, books or plays, and they like to set traps. The notebook has a file of five films. Here is the first:

```xml file=films.xml label="films.xml · the first of five films"
<film id="tt1160419" title="Dune" year="2021">
  <director id="nm0898288" name="Denis Villeneuve"/>
  <cast>
    <actor id="nm3154303" name="Timothée Chalamet" role="Paul Atreides"/>
  </cast>
</film>
```

> [think] How many actors will `//film/actor` find?

```xpath file=films.xml
//film/actor
```

None. A `/` step goes to a child only, and an `actor` is a child of `cast`, not of `film`: it is a grandchild of `film`. `//film/cast/actor` or `//film//actor` finds all five.

```check
films.xml | count(//film/cast/actor) | 5
films.xml | count(//film//actor) | 5
```

The second trap: which films came out in 2023?

```xpath file=films.xml
//film[year=2023]/@title
```

Nothing again. `[year=2023]` tests a child *element* called `year`, and there is none: `year` is an attribute. With `@`:

```xpath file=films.xml
//film[@year=2023]/@title
```

The third trap is going up. `..` steps up to the parent. Which films is Cillian Murphy in?

```xpath file=films.xml
//actor[@name='Cillian Murphy']/../../@title
```

From `actor`, the first `..` goes up to `cast`, and the second goes up to `film`. A past paper asked why a path with `..` returned nothing; the answer was one `..` too few, or too many.

When a path finds nothing, the file is usually fine and the path is wrong. These are the usual causes:

| Cause | Example | Fix |
|---|---|---|
| A step is missing | `//film/actor` | `//film/cast/actor` |
| An attribute is written as an element | `//film[year=2023]` | `//film[@year=2023]` |
| A name is in the wrong case | `//name` | `//Name` |
| The file uses a namespace | `//castItem` in a TEI cast list | Part 4 |

An empty result is not an error. Read the path against the tree, one step at a time. The last row of the table leads to Part 4.

> [notebook] Steps 3.10 to 3.12, after the lecture, run these three traps.

# Part 4 · The real format: a Peppol invoice, and namespaces

Until now, we have used short names. On the real network, Kopi Tech's invoice is written in **UBL** (Universal Business Language), and every tag name in it is in a **namespace**. A namespace is a long name, a URI (Uniform Resource Identifier), for a set of tag names. It lets two formats use the same tag name without mixing them up: UBL's `ID` and another format's `ID` have different URIs, so a program can tell which is which.

Here is the start of the real invoice:

```xml file=invoice-ubl.xml label="invoice-ubl.xml · the start"
<Invoice xmlns="urn:oasis:names:specification:ubl:schema:xsd:Invoice-2"
         xmlns:cac="urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2"
         xmlns:cbc="urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2">
  <cbc:ID>KT-2026-0042</cbc:ID>
  <cbc:IssueDate>2026-11-30</cbc:IssueDate>
  …
```

The root declares three namespaces. `xmlns:cbc="…"` binds the **prefix** `cbc` to the URI of UBL's common basic components: single values, such as an ID or a date. `xmlns:cac="…"` binds `cac` to the common aggregate components: groups, such as an invoice line. And `xmlns="…"`, with no prefix, sets the **default namespace**: the namespace of every name that has no prefix, here `Invoice` itself. The `xs:` in Part 2's schema was a prefix too: it stands for the XML Schema namespace.

> [exam] Past papers ask you to name the namespaces that a file declares, as the March 2023 paper did for an OpenDocument file.

> [think] Will this path find the invoice number? `/Invoice/cbc:ID/text()`

```xpath file=invoice-ubl.xml ns=cbc out=4.1
/Invoice/cbc:ID/text()
```

No. In the file, `Invoice` has no prefix, but `xmlns="…"` puts it in the default namespace. In XPath 1.0, the version that the notebook's tools use, a name without a prefix means *no* namespace, so `/Invoice` does not match the root.

The fix has two halves: bind a prefix of your own to the default namespace's URI, and write that prefix on the step.

```xpath file=invoice-ubl.xml ns=inv,cbc out=4.2
/inv:Invoice/cbc:ID/text()
```

The prefix is yours to choose; `inv` is only an example. What matters is the URI, which must match the file's. In the notebook, `{INV}` stands for the URI of the Invoice namespace, which the Setup cells stored for you; so do `{CAC}`, `{CBC}` and `{TEI}`. The same fix works for any file with a default namespace, which is most real XML: UBL, TEI, XHTML, and the XML inside Office files.

> [notebook] Steps 4.1 and 4.2.

## BR-CO-10 on the real invoice

Here is the first line of the real invoice:

```xml file=invoice-ubl.xml label="invoice-ubl.xml · the first line of the invoice"
<cac:InvoiceLine>
  <cbc:ID>1</cbc:ID>
  <cbc:InvoicedQuantity unitCode="MON">1</cbc:InvoicedQuantity>
  <cbc:LineExtensionAmount currencyID="SGD">1200.00</cbc:LineExtensionAmount>
  <cac:Item><cbc:Name>Cloud hosting, November</cbc:Name></cac:Item>
  <cac:Price><cbc:PriceAmount currencyID="SGD">1200.00</cbc:PriceAmount></cac:Price>
</cac:InvoiceLine>
```

And here is BR-CO-10's sum, on the real file. Every element name has its own prefix: `cac` for `InvoiceLine`, a group; `cbc` for `LineExtensionAmount`, a single value.

```xpath file=invoice-ubl.xml ns=cac,cbc out=4.3
sum(//cac:InvoiceLine/cbc:LineExtensionAmount)
```

That is 2000: the accepted invoice passes. Forgetting the prefix on one element name is the most common mistake with namespaces.

An attribute is different. `currencyID` has no prefix in the file, so it is in no namespace, whatever the default namespace is, and its step takes no prefix: `//cac:InvoiceLine/cbc:LineExtensionAmount/@currencyID` finds the four currencies, and `@cbc:currencyID` finds nothing.

```check
invoice-ubl.xml ns=cac,cbc | //cac:InvoiceLine/cbc:LineExtensionAmount/@currencyID | SGD; SGD; SGD; SGD
invoice-ubl.xml ns=cac,cbc | //cac:InvoiceLine/cbc:LineExtensionAmount/@cbc:currencyID | (no results)
```

> [think] In UBL, a line's amount and the total of the lines have the same name, `cbc:LineExtensionAmount`. So what would `sum(//cbc:LineExtensionAmount)` give?

4000. `//cbc:LineExtensionAmount` finds five elements: the four lines' amounts, and the total, which adds the same 2000 again. So the path must say "inside an `InvoiceLine`".

```check
invoice-ubl.xml ns=cbc | count(//cbc:LineExtensionAmount) | 5
invoice-ubl.xml ns=cbc | sum(//cbc:LineExtensionAmount) | 4000
```

## A play in TEI

Namespaces are just as common in documents, and the exam uses documents to test them. **TEI** (Text Encoding Initiative) is the XML that scholars use to encode plays, letters and manuscripts. Here is part of the cast list of *Hamlet*:

```xml file=castlist.xml label="castlist.xml · part of the cast list"
<castList xmlns="http://www.tei-c.org/ns/1.0">
  …
  <castItem>
    <role xml:id="Ophelia">Ophelia</role>
    <roleDesc>daughter to <name>Polonius</name></roleDesc>
  </castItem>
  …
```

TEI's elements are in a default namespace of their own, with TEI's URI, so the file has the same trap: without a prefix on each step, `//castItem/role` finds nothing. Bind a prefix to TEI's namespace, and write it on every element name:

```xpath file=castlist.xml ns=tei out=4.4
//tei:castItem/tei:role/text()
```

```check
castlist.xml | //castItem/role/text() | (no results)
```

Look at `roleDesc` too: "daughter to" is text, and `Polonius` is an element inside it. Text with elements inside it is called **mixed content**. Documents mix text and markup like this all the time, and there is no natural way to write it in JSON (one way is an array of the pieces, `["daughter to ", {"name": "Polonius"}]`, but the markup is easy to lose), which is one reason why documents stay in XML.

> [exam] Two points for exam answers. First, the model answers do not always follow the namespace rule: the September 2022 paper's answers give results for paths written without prefixes on a TEI file. So say what the path is meant to select, and add one line: in XPath 1.0, the names need a prefix bound to TEI's namespace. Second, `xmlns` is written like an attribute, and the April 2021 mock paper counts it as one. If a question asks for an element's attributes, list the others, and add one line: `xmlns` declares a namespace, and XPath does not count it as an attribute.

> [notebook] Steps 4.3 and 4.4.

## Three schema languages, the same rules

TEI's schemas are written in a third schema language, **RelaxNG**. Here is the schema for the cast list:

```xml file=castlist.rng label="castlist.rng"
<element name="castList" ns="http://www.tei-c.org/ns/1.0"
         xmlns="http://relaxng.org/ns/structure/1.0">
  <oneOrMore>
    <element name="castItem">
      <element name="role">
        <optional><attribute name="xml:id"/></optional>
        <text/>
      </element>
      <optional>
        <element name="roleDesc">
          <mixed><zeroOrMore><element name="name"><text/></element></zeroOrMore></mixed>
        </element>
      </optional>
    </element>
  </oneOrMore>
</element>
```

Read it the way you read the DTD in Part 2: an element's children are listed in order, and `oneOrMore`, `optional` and `zeroOrMore` say how many. All three schema languages say the same things, in different words:

| Rule | DTD | XSD | RelaxNG |
|---|---|---|---|
| In this order | `(role, roleDesc?)` | `xs:sequence` | children listed in order |
| Exactly one | `role` | the default: no `minOccurs` or `maxOccurs` | `<element>` on its own |
| One or more | `castItem+` | `maxOccurs="unbounded"` | `<oneOrMore>` |
| Zero or one | `roleDesc?` | `minOccurs="0"` | `<optional>` |
| Zero or more, with text | `(#PCDATA \| name)*` | `minOccurs="0" maxOccurs="unbounded"`, with `mixed="true"` | `<zeroOrMore>` inside `<mixed>` |

`roleDesc` holds text and elements mixed. A DTD can say that only as `(#PCDATA | name)*`, with `#PCDATA` first: `name*` alone would reject the text. An XSD marks such a type `mixed="true"`, and RelaxNG wraps it in `<mixed>`.

> [think] Polonius is missing from the cast list. Write a `castItem` for him that `castlist.rng` rejects.

One answer is a `castItem` with a `roleDesc` but no `role`:

```xml cells label="polonius.xml · one answer"
<castList xmlns="http://www.tei-c.org/ns/1.0">
  <castItem>
    <roleDesc>Lord Chamberlain</roleDesc>
  </castItem>
</castList>
```

```cell 4.6 short=rng
```

The schema expected a `role` first, found a `roleDesc`, and said so. One more past-paper point (March 2023): a RelaxNG schema does not check whether a file is well-formed. The parser does that first, and the schema then checks the tree that the parser built. The same is true of an XSD and a DTD.

> [notebook] Steps 4.5 and 4.6, after the lecture: you write your own `castItem` and check it.

# Back to the question

Let's return to the question from the start:

<p class="question">Kopi Tech must send its invoices in a format that someone else sets. How does it find out what the format requires, and check each invoice before it sends it?</p>

The first half: Kopi Tech finds out what the format requires from what the network publishes. That is the schema, an XSD, which it reads one element at a time with the contract card; and the business rules, such as BR-CO-10, which are XPath tests.

The second half: it checks each invoice with the same three checks that the network runs, in this order.

```checks
```

The order matters. A schema can check only a file that has parsed, and a rule such as BR-CO-10 reads paths that only a valid file is sure to have: the schema requires a `LineExtensionAmount` in `MonetaryTotal`, so on a valid file the path always finds one. Kopi Tech runs all three checks before it sends an invoice, with the network's own schema and rules. The network runs them again when the invoice arrives, but by then a mistake means a rejected invoice that has to be sent again. The course textbook, in Chapter 7, calls this "validate before submission".

## XML or JSON?

One last question. Suppose that Kopi Tech also shows each invoice in a customer portal of its own. It has to make XML for the network anyway. Should the portal get XML too?

| | To Kopi Tech's own portal | To Marina Bay Trading, through InvoiceNow |
|---|---|---|
| Who sets the format | Kopi Tech's team, which builds both ends | The network: IRAS and Peppol |
| Format | JSON, as in Topic 6 | XML in UBL; the network does not take JSON |
| The contract | A JSON Schema that the team writes | The network's XSD and Peppol's business rules |
| Who can change it | The team, in steps (Topic 6) | Not Kopi Tech: it can only follow it |
| Where it is checked | In the API, the database, and tests that the reading teams write (Topic 6) | By Kopi Tech before sending, and by the network on arrival |

No. The portal is inside Kopi Tech: one team builds both ends and can change the format, so JSON with a JSON Schema that the team owns fits, as in Topic 6. The invoice to Marina Bay Trading goes to another company, through a network that sets the format, so Kopi Tech follows that format, in XML.

The choice depends on who sets the format. Between a company's own services, JSON is the usual choice. Where a regulator or a network publishes the format, the sender follows it, and many such formats are XML. The textbook, in Chapter 7, calls this line, between what a company controls and what it does not, the trust boundary.

## The same checks in JSON Schema

For the portal, Kopi Tech would write a JSON Schema, as the teams did in Topic 6. Most of today's checks have a JSON Schema keyword:

| Check | XSD | JSON Schema (Topic 6) |
|---|---|---|
| Names | only the elements it declares | `properties`; other names are errors only with `additionalProperties: false` |
| Order | `xs:sequence` | none: an object's fields have no order |
| How many | `minOccurs`, `maxOccurs` | `required`; `minItems` and `maxItems` for an array |
| Kind of value | types such as `xs:date`; patterns | `type`; `pattern` |
| Code lists | `xs:enumeration` | `enum` |
| Sums across values | none: Peppol's business rules (Part 3) | none: rules in code |

Two differences stand out. An XSD rejects any element that it does not declare; JSON Schema accepts other names unless `additionalProperties` is false. And the fields of a JSON object have no order, so there is no order to check: the first try's `TaxAmount` error, an order error, could not even happen in JSON. Neither language adds values up. BR-CO-10 needs XPath tests in XML, or code in either.

## A tree, tables or a graph?

A tree suits a document that travels whole, such as one invoice or one play. It suits shared data less well, and the films show why. In `films.xml`, each film holds its director and its cast, so the people are repeated: Christopher Nolan appears three times, and Timothée Chalamet and Cillian Murphy twice each.

```check
films.xml | count(//director[@name='Christopher Nolan']) | 3
films.xml | count(//actor[@name='Timothée Chalamet']) | 2
films.xml | count(//actor[@name='Cillian Murphy']) | 2
```

A corrected name must then be changed in every copy, and only the `id` attributes, by convention, say that two copies are the same person: nothing checks that they agree. A **relational model** keeps each person once, in a table of people, with tables for who directed and who acted in which film. Foreign keys check the links, and joins answer questions across films (Topics 3 to 5); sending one film, though, means joining its rows back into a document. A **graph** (Topic 8) makes films and people nodes, and directing and acting edges, so people shared across films fit naturally, and questions that follow links are short.

So a tree suits sending one film, or a document such as a play; for a database of films whose people are shared, tables or a graph suit better. The past papers ask for this comparison in 9 of their 10 sittings, often for many marks; practice P.16 in the notebook is one.

## Next: a graph

In Topic 8, the films from Part 3 become a graph, in RDF. Its contract is an ontology. An invoice that broke today's XSD was rejected; a fact that breaks an ontology is accepted, because the ontology describes the data but does not check it. For example, if the ontology says that a film's director is a person, a film whose director is described nowhere is still accepted: a program concludes that the director is a person.

# After reading: in the notebook

If you have read this far without the notebook, open it now: `07-code-along-xml-for-contracts.ipynb`, in the folder "XML for Contracts" of the course repository, with the Open in Colab button at its top. Run the two Setup cells, then the steps that these notes name. Most steps ask you a question before you run them, or have blanks to fill; the Answer under each step has a solution that works. Try the step before you open it.

After the lecture, the notebook has about an hour and a half of work, in the style of the past papers:

| In the notebook, after the lecture | What it practises |
|---|---|
| 2.5, 2.8–2.9, 3.10–3.12, 4.5–4.6 · the steps that the lecture asked about | the checks, the DTD, three films traps, RelaxNG |
| P.1–P.8 · paths, written from the question | Part 3, with positions (`[1]`, `last()`) and two tests in one filter (`and`, `or`); a TEI path |
| P.9–P.10 · an attribute in UBL; text in mixed content | Part 4: what takes a prefix, and what `text()` gives |
| P.11–P.14 · well-formed? valid? XML as JSON | Parts 1, 2 and 4, on files you have not seen |
| P.15–P.16 · two written answers | XML or JSON; a tree compared with tables and a graph |

In the practice, each path is written from the question alone, as in the exam, and an Expected line tells you whether your path is right.

# Words used in these notes

```words
```

# Sources

<ol class="sources">
<li id="source-1">IRAS, “GST InvoiceNow Requirement” (iras.gov.sg), and IRAS’s news release on the Committee of Supply 2026: InvoiceNow is required for newly incorporated companies that register for GST by choice from 1 November 2025, for every business that registers by choice from 1 April 2026, and for every GST-registered business by April 2031.</li>
<li id="source-2">Swift, press release of November 2025 (swift.com): payments between countries moved to ISO 20022 on 22 November 2025, when the old message format ended.</li>
<li id="source-3">European Commission, “eInvoicing in Belgium” (ec.europa.eu): e-invoices between businesses are mandatory from 1 January 2026, under a law of 6 February 2024.</li>
</ol>

The course textbook, Chapter 7, has more on validating before submission, the trust boundary, and XSD compared with JSON Schema (section 7.7). The past exam papers are in the course repository, in the folder `past-exam-papers`.
