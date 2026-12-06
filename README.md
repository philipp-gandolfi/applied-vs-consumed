# applied-vs-consumed

[![tests](https://github.com/philipp-gandolfi/applied-vs-consumed/actions/workflows/tests.yml/badge.svg)](https://github.com/philipp-gandolfi/applied-vs-consumed/actions/workflows/tests.yml)

**Applied water and consumed water are different quantities, and a sum of the two means nothing. applied-vs-consumed keeps them in separate columns for one almond region: water put on each field, water the crop evapotranspired (OpenET-style), the part of that met by rain, and the applied water the crop did not consume.**

Independent open-source project. Not affiliated with or endorsed by OpenET, any water district or the State of California. The bundled data are synthetic.

Status: `alpha` · Apache 2.0 · Python 3.11–3.13 · standard library at runtime · notebook tested in CI

## Try it in two minutes

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/philipp-gandolfi/applied-vs-consumed?quickstart=1)

**No install:** open a codespace, wait until the terminal is ready (about two minutes), then run `applied-vs-consumed demo`. A codespace runs on the free monthly hours of your own GitHub account.

With pip:

```sh
git clone https://github.com/philipp-gandolfi/applied-vs-consumed
cd applied-vs-consumed
python3 -m venv .venv && . .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -e .
applied-vs-consumed demo
```

## What you will see

```text
SYNTHETIC data: an invented almond region of 12 fields, OpenET-style monthly ET.
Field     Acres  Applied      ET   Rain    ETaw  Not consumed  ETaw/applied
acre-feet                                                                  
F01          80      291     305     43     263            29           90%
F02          80      378     319     44     275           103           73%
F03          40      167     152     21     130            36           78%
F04          60      266     233     32     201            65           76%
F05          60      228     228     32     196            32           86%
F06          40      141     153     21     132            10           93%
F07         160      612     660     89     571            40           93%
F08          60      260     228     32     196            63           76%
F09         120      572     480     65     414           158           72%
F10         120      435     460     64     396            40           91%
F11          80      359     302     43     259           100           72%
F12         120      529     452     64     388           140           73%
region    1,020    4,237   3,971    550   3,421           816           81%
Applied and consumed water stay in separate columns. 'Not consumed' is applied water the crop did not evapotranspire; this table cannot say whether it recharged the aquifer, ran off or was mismeasured.
```

## The problem

Irrigation debates mix up two numbers. Applied water is what a farm puts on a field; consumed water is what the crop evapotranspires. A drip line can cut applied water while consumed water stays the same or rises, and water applied but not consumed may return to the aquifer. Merging the two, or calling every unconsumed acre-foot "saved", leads to wrong conclusions about a basin.

## What it does

- `ledger.py` reads a monthly table per field (acres, applied acre-feet, ET in millimetres, precipitation in millimetres), converts ET to acre-feet (mm / 304.8 × acres), counts rain toward ET up to that month's ET, and reports per field and for the region: applied water, ET, rain used, **ET of applied water (ETaw)**, and applied minus ETaw as **not consumed**.
- The notebook [`notebooks/one_almond_region.ipynb`](notebooks/one_almond_region.ipynb) walks through one synthetic almond region of 12 fields for water year 2025, month by month, with applied water and ETaw side by side. A test executes it on every run.
- `applied-vs-consumed table your.csv` prints the same table for your own data.

## Run the checks

```sh
pip install -e ".[test]" ruff==0.16.9 mypy==2.4.1
ruff check . && ruff format --check .
mypy
pytest -q
```

## Status: alpha

The bundled table is synthetic and describes no real farm, district or basin; its columns are shaped like an OpenET field export, but no OpenET data are included, because the OpenET API needs an account. Rain counts toward ET only up to that month's ET, a simplification rather than a soil water balance. "Not consumed" water is not automatically recharge: the table cannot say whether it percolated, ran off or was mismeasured, and nothing here claims an effect under the Sustainable Groundwater Management Act.

## How this was built

Requirements, decision rules and acceptance criteria by Philipp Gandolfi. Implemented with AI coding assistants (Claude, ChatGPT); the model that builds a change never reviews it. Acceptance is based on the tests in this repository.

The review fields this project reports (problem, change, what to check, cost, comparison, review date) follow [progress-test](https://github.com/philipp-gandolfi/progress-test).

## Releases and security

Every release carries the wheel, the source archive, an SBOM and signed build provenance. Verify a download with `gh attestation verify <file> --repo philipp-gandolfi/applied-vs-consumed`. Report a security problem privately, see [SECURITY.md](SECURITY.md).

## License

Apache 2.0, see [LICENSE](LICENSE).
