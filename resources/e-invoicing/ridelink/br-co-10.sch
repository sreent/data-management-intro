<?xml version="1.0" encoding="UTF-8"?>
<schema xmlns="http://purl.oclc.org/dsdl/schematron">
  <pattern>
    <rule context="/Invoice/MonetaryTotal">
      <assert id="BR-CO-10" test="LineExtensionAmount = sum(/Invoice/InvoiceLines/InvoiceLine/LineAmount)">
        Sum of invoice line amounts must equal LineExtensionAmount.
      </assert>
    </rule>
  </pattern>
</schema>
