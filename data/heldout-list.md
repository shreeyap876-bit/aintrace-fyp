# Held-out Acts

**Frozen:** 30 December 2026 (Week 4)

These Acts are kept for the final evaluation. They are never used to build or tune the grammar, the clean-up or the splitter. The PDFs are in `data/pdfs/`, named by SHA-256, and are not in the repository.

## The list

| Role | Title | Number | Date (BS) | Pages |
|---|---|---|---|---|
| 2074 omnibus Act | केही नेपाल कानूनलाई संशोधन, एकीकरण, समायोजन र खारेज गर्ने ऐन, २०७४ | 39 of 2074 | 2074-06-30 | 29 |
| 2075 Act that amends the Labour Act | केही नेपाल ऐन संशोधन गर्ने ऐन, २०७५ | 28 of 2075 | 2075-11-19 | 71 |
| 2081 Act that amends the Labour Act | सुशासन प्रवर्धन तथा सार्वजनिक सेवा प्रवाह सम्बन्धी केही नेपाल ऐनलाई संशोधन गर्ने ऐन, २०८१ | blank in the PDF | 2081-12-18 | 22 |
| Fallback | आर्थिक तथा व्यावसायिक वातावरण सुधार र लगानी अभिवृद्धि सम्बन्धी केही नेपाल ऐनलाई संशोधन गर्ने ऐन, २०८१ | blank in the PDF | 2081-12-18 | 45 |

The fallback is used only if one of the other three PDFs turns out to be unusable. The same rule protects it until then.

## Files

| Act | SHA-256 | Source |
|---|---|---|
| 2074 omnibus | `dc13f6a8932fad69f772e667ac7a33695e54fca5de87814bf41ffa2f25eb0150` | https://daobajhang.moha.gov.np/post/ka-ha-na-pa-l-ka-na-nal-ii-sa-sha-thhana-eka-karanae-sama-ya-jana-ra-kha-ra-ja |
| 2075 | `026f37fa1500b6faf51127527af012ba1402c23ac6f174af276f4019f792daf8` | https://hr.parliament.gov.np/np/bills/K2tBj1JP |
| 2081 | `04d7a4b913d0c308c7c252850ddd46627601705388ce4ccfeb6906088caa32e3` | https://hr.parliament.gov.np/np/bills/Vc3grxN8 |
| Fallback | `485b1044a82c9d05f87d30c8449387cf37ddc498c4268cf8e89cd502048c279e` | https://hr.parliament.gov.np/np/bills/4e1Hv1ED |

These are not Gazette copies, because the Gazette site timed out on 29 December 2026. The 2074 file is a Law Commission copy. The other three are the certified-bill files on Parliament's site and still say विधेयक (bill) in the heading.

## What has been looked at

- Before freezing, a script searched the OCR text of all four PDFs for the three 2075 test cases and printed only page numbers and match scores. None of the three was found. Their real source is in `docs/test-case-sources.md`.
- Page 1 of the 2075 Act was opened to confirm its title. That page also shows the first two instructions of its section 2. Nothing in the grammar, clean-up or splitter was changed because of it.
- No other instruction was read.
