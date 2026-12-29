# Chandan Narayanappa

[Portfolio](https://chandannarayanappa.github.io/) · [Résumé](https://chandannarayanappa.github.io/Chandan-Narayanappa.pdf) · [LinkedIn](https://www.linkedin.com/in/chandannarayanappa/)

I build credit services, event-driven systems and applied AI tools. This repository contains my portfolio and the independent projects behind its interactive examples.

## Engineering decisions

- [How two services reuse a credit report](https://chandannarayanappa.github.io/work/rollback.html) covers ordering, duplicate delivery and reconciliation.
- [When to defer a ticket](https://chandannarayanappa.github.io/work/triage.html#evaluation) lets you change a classifier threshold and inspect every prediction on two synthetic test sets.
- [Which pricing decisions belong in code?](https://chandannarayanappa.github.io/work/pricing.html) includes a fictional rule check that runs in your browser.

The public classifier is an independent experiment. Its results apply to the [synthetic tickets](projects/triage), and the portfolio includes no employer code or customer records.

## Karnataka farmer tools

[Open Raita Mitra](https://chandannarayanappa.github.io/farmers/) in Kannada or English. Compare offers after transport costs and find agricultural resources. The web tools use manual input and local matching. See [Sante](projects/sante) for the Java quote coordinator and [Raita](projects/raita) for the Python LangGraph workflow.

## Tools for operations teams

- [Relay](projects/relay) compares store and online stock exports for overselling risk. Its replication demo tests what happens when acknowledgements disappear. [Sample audit](projects/relay/report.csv)
- [Triage](projects/triage) turns a support export into a local review queue with suggested teams and reasons for uncertainty. [Sample queue](projects/triage/queue.csv)

Both include Python tests and synthetic data. Run the commands in each project directory.

## Portfolio website

A static portfolio with six synthetic example reports. HTML, CSS and local scripts are served
directly from the site directory. The example pages contain outputs generated from
the companion Python project fixtures.

## Preview and test

```sh
python3 -m unittest discover -s tests -v
python3 -m http.server --bind 127.0.0.1 --directory site 8080
```

Visit http://127.0.0.1:8080.

## Deploy

In the Pages settings for this repository, select GitHub Actions as the source.
Push to main or run the Validate and deploy portfolio workflow manually.
The workflow validates internal links before publishing the site directory.
