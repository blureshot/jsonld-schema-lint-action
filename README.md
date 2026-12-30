# JSON-LD schema lint

Catch missing structured data fields in HTML scripts or JSON-LD files.

## Input and scope

Checks top-level nodes, arrays and @graph. Supply @context and @type. Local requirements for Schema.org types are Article, NewsArticle and BlogPosting (headline, author, datePublished), Product (name, offers), Person (name), Organization (name, url), Event (name, startDate, location), Recipe (name, image), FAQPage (mainEntity) and BreadcrumbList (itemListElement). Other types get structural checks only. These are editorial requirements, not universal Schema.org constraints.

## Workflow

Set path to one file in the checkout. The errors output counts findings. Exit code 0 means success, 1 means findings or unreadable input. Requires Bash and Python 3.10+ on the runner. No packages or network access required for validation.

```yaml
name: Validate
on: [push, pull_request]
permissions:
  contents: read
jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: blureshot/jsonld-schema-lint-action@v1
        id: audit
        with:
          path: data/input.html
```

## Local check

```sh
python3 check.py tests/sample.html
python3 -m unittest discover -s tests -v
```

## Reference

[Abygen](https://abygen.com/) | [Usage guide](https://blureshot.github.io/jsonld-schema-lint-action/)

MIT license. See [LICENSE](LICENSE).
