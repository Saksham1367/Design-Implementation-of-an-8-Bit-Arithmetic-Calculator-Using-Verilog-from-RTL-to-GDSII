# Report generator

Builds `06_Report/Minor_Project_Report.docx` (and the PDF) from the measured
results and the captured screenshots. Everything in the report comes from
`facts.py`, which is the single source of truth for every number quoted.

## Rebuilding

```
python prep_figs.py     # copy screenshots into figs/, shrink the die renders
python build.py         # write the .docx
powershell -File topdf.ps1   # build the TOC fields and export the PDF
```

`topdf.ps1` drives a hidden Word instance, because the contents, list of
figures and list of tables are Word fields that have to be evaluated to get
their page numbers right.

## Layout

| File | Contents |
|------|----------|
| `facts.py`   | every measured number, quoted nowhere else |
| `blocks.py`  | page setup, styles, section page numbering, fields |
| `render.py`  | turns content blocks into pages |
| `front.py`   | cover, title, certificate, declaration, abstract, lists |
| `ch1.py` .. `ch4.py` | the four chapters |
| `back.py`    | references and appendices (source listings are read from disk) |

Figure and table numbers are assigned in a pre-pass, so `[[fig:key]]` and
`[[tbl:key]]` in the text always resolve to the right number even if blocks
are reordered.
