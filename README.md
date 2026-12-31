<div align="center">

<img src="assets/banner.png" alt="Activity Tracker by Cumulo: every action on our infrastructure, open to scrutiny. A timeline with an upgrade, a vote, a deployment and an incident, each linked to its proof" width="100%">

![Format](https://img.shields.io/badge/format-2-FFA500?labelColor=321A0C)
![Records](https://img.shields.io/badge/records%20since-November%202025-606C37?labelColor=321A0C)
![Files](https://img.shields.io/badge/data-one%20file%20per%20year-606C37?labelColor=321A0C)
![Access](https://img.shields.io/badge/access-plain%20JSON%2C%20no%20key-A86A24?labelColor=321A0C)
[![Closed years](https://img.shields.io/badge/closed%20years-signed%20on%20Celestia-FFA500?labelColor=321A0C)](https://cumulo.pro/services/activity/verify)

**[Dashboard](https://cumulo.pro/services/activity/)** &nbsp;·&nbsp; **[Report](https://cumulo.pro/services/activity/report)** &nbsp;·&nbsp; **[Statistics](https://cumulo.pro/services/activity/stats)** &nbsp;·&nbsp; **[Verify](https://cumulo.pro/services/activity/verify)** &nbsp;·&nbsp; **[Telegram](https://t.me/redesCumulo)** &nbsp;·&nbsp; **[Format reference](docs/format.md)** &nbsp;·&nbsp; **[Revision history](#-revision-history)**

</div>

**Every action on our infrastructure, open to scrutiny.** Every upgrade, governance vote, deployment, migration and incident on the networks where Cumulo operates, written down with its date, its outcome and its source.

The data is plain JSON. Anyone can read it, check it against the chain or the official announcement, and see how it changed in the git history. New entries are also announced on Telegram and Discord.

---

## 🕓 Revision history

| Version | Period | In short |
|---|---|---|
| **Format 2** (current) | From 1 January 2027 | Structured data by type of event, fixed lists of values and automatic checks |
| **Format 1** | November 2025 to December 2026 | Flat entries with most of the detail in the text |

<details open>
<summary><b>Format 2 (from 1 January 2027)</b></summary>

**➕ Added**
- Own repository, with one data file per year and an [index](data/index.json) of all of them.
- Entry types `slashing_event`, `security_mitigation`, `validator_change` and `correction`.
- Announced height or time, actual time and whether it was on schedule, for mandatory upgrades.
- Vote option, outcome and reason for governance. Off-chain polls are supported too.
- Origin, severity, time window and impact for incidents.
- `recorded_at`, so the date of the event and the date it was written down are both visible.
- Automatic check of every commit against the [schema](schema/activity.schema.json).

**🔼 Improved**
- One name per chain, network and type of event. The 21 types in use became 13.
- The proposal number is always in `proposal_number`.
- `status` describes what Cumulo did. The result of a proposal is a separate field.

**➖ Removed**
- Types that overlapped, such as `update`, `security_upgrade` and `governance_vote`.

</details>

<details>
<summary><b>Format 1 (November 2025 to December 2026)</b></summary>

First version, published as `incidents.json` in [Cumulo-Front-Chain](https://github.com/Cumulo-pro/Cumulo-Front-Chain). Its entries are kept in [`data/2025.json`](data/2025.json) and [`data/2026.json`](data/2026.json) in their original format.

</details>

---

## 📊 Dashboard

<a href="https://cumulo.pro/services/activity/">
<picture>
<source media="(prefers-color-scheme: dark)" srcset="assets/dashboard-dark.png">
<img src="assets/dashboard-light.png" alt="Activity Tracker dashboard with totals, filters by type, chain, status and network, and the list of events" width="100%">
</picture>
</a>

<sub>Dashboard on 30 December 2026. It can be filtered by type, chain, status and network, and exported to CSV.</sub>

| View | What it shows |
|---|---|
| [Index](https://cumulo.pro/services/activity/) | Every event, with filters and CSV export |
| [Report](https://cumulo.pro/services/activity/report) | Monthly and yearly summary |
| [Statistics](https://cumulo.pro/services/activity/stats) | Charts, weekly report and the whole log |
| [Verify](https://cumulo.pro/services/activity/verify) | Checks the closed years against Celestia, in your browser |

---

## 🧭 Why

Validators usually announce upgrades in chat channels, where they are hard to find a month later. A delegator, a foundation or another operator who wants to know how a validator behaves has little to check.

This record answers simple questions with data:

- Was the last upgrade applied, and was it on time?
- What did Cumulo vote, and where is the transaction?
- What failed, where did it come from and what changed afterwards?

---

## 📥 Use the data

| File | Content |
|---|---|
| [`data/index.json`](data/index.json) | List of data files, with their period, their format and, for closed years, their hash and their record on Celestia |
| [`data/2027.json`](data/2027.json) | 2027, format 2 |
| [`data/2026.json`](data/2026.json) | 2026, format 1. Closed and [published on Celestia](#-on-chain-record) |
| [`data/2025.json`](data/2025.json) | November and December 2025, format 1. Closed and [published on Celestia](#-on-chain-record) |

Upgrades of one chain in 2027:

```bash
curl -s https://raw.githubusercontent.com/Cumulo-pro/cumulo-activity-tracker/main/data/2027.json \
  | jq '.[] | select(.chain == "Celestia" and .incident_type == "upgrade") | {date, client, upgrade}'
```

To read every year, start from the index. See [reading the data](docs/reading-the-data.md).

---

## 🧾 What is recorded

| Type | When |
|---|---|
| `upgrade` | The version of a client changes |
| `governance_proposal` | Cumulo votes, abstains or does not vote |
| `deployment` | A new node or service starts |
| `infrastructure_migration` | A node moves to another server or database |
| `configuration` | A technical change without a new version |
| `maintenance` | Planned work with a time window |
| `decommission` | A node or service is retired |
| `incident` | Something fails, in Cumulo or in the network |
| `slashing_event` | Jailing, slashing, double signing or tombstoning |
| `security_mitigation` | A vulnerability is mitigated without a new version |
| `validator_change` | Commission, keys, signing setup, self stake or active set |
| `audit` | A preventive check or an investigation |
| `correction` | An entry of a closed year needs to be corrected |

Every field is described in the [format reference](docs/format.md), and there are [examples](examples/examples.json) of real events.

---

## 🛡️ How the record is kept

- **While the year is open**, an entry can be updated to close a status, a time window or a vote. It then carries `updated_at`.
- **Once the year is closed**, its file does not change. Errors are fixed with a `correction` entry that points to the original.
- **Every commit is checked**: valid JSON, known values, unique ids, required evidence, no sensitive data, and closed years identical to the ones published on Celestia.
- **Bad news is recorded too**: missed votes, own failures and jailing have their own fields.

To protect the infrastructure, entries never include IP addresses, host names, providers or locations.

---

## 🔗 On-chain record

When a year is closed, its file is published as a blob on Celestia, signed by the account of Cumulo's validator. This fixes its content and its date: a later change in this repository would no longer match the blob.

| Year | Block | Transaction | SHA-256 of the file |
|---|---|---|---|
| 2026 | 17310493 | [`3AE00090…9594C53F`](https://celenium.io/tx/3ae000904e6d884eab5b468ebe6f0a300685297434665c5ca86658fd9594c53f) | `f4364a6cdc024a3df28ba1361f636e1eec1aa80054033c62b91acc55ab37fb6f` |
| 2025 | 17106102 | [`78182F6B…B65A9976`](https://celenium.io/tx/78182f6bf6cc1fe2857a626da955be2be3cb3f6953f35e4ab6cc5aa7b65a9976) | `1b72bc7b5fc343c74a07318d3adba8dff0f9a658b7661884012e6dfe9f5c73c4` |

The namespace is `cumulo.pro` and the signer is `celestia1cs37tvmahavw8xcnzcgyz342sh0al37mc2qetd`. The commitment of each blob is in [`data/index.json`](data/index.json).

### Check it in your browser

The **[Verify page](https://cumulo.pro/services/activity/verify)** downloads the file from GitHub and the blob from three archive nodes run by other operators, and checks the hash, the commitment, the signer and that both files are identical. The checks run in your browser, not on a Cumulo server.

<a href="https://cumulo.pro/services/activity/verify">
<picture>
<source media="(prefers-color-scheme: dark)" srcset="assets/verify-dark.png">
<img src="assets/verify-light.png" alt="Verify page: the 2025 record is authentic, with the same fingerprint for the file on GitHub and the blob on Celestia" width="100%">
</picture>
</a>

### Check it on your own

Open the transaction, download the blob and compare its hash with the file in this repository:

```bash
curl -s https://raw.githubusercontent.com/Cumulo-pro/cumulo-activity-tracker/main/data/2026.json | sha256sum
```

Anyone can publish in a namespace, so check the signer too. The blob proves what Cumulo published and when, not that each entry is true.

---

## ⚠️ Limitations

- Entries are written by Cumulo. The links to transactions, releases and announcements are there so that they can be verified.
- Format 1 entries are less uniform: some have no exact time, no vote option or no source link.
- The automatic check runs after each commit. It reports an error, but does not undo the commit.
- Events before November 2025 are not included.

---

## 📚 Documentation

| Document | Status | Content |
|---|---|---|
| [Format reference](docs/format.md) | Current | Every field, when it is required and its values |
| [Reading the data](docs/reading-the-data.md) | Current | Index, both formats and how to combine them |
| [Schema](schema/activity.schema.json) | Current | JSON Schema of format 2 |

---

## 🗂️ Repository layout

```
data/        one JSON file per year, and the index
schema/      JSON Schema of the current format
examples/    real events written in the current format
scripts/     validator, also run on every commit
docs/        documentation
assets/      images
```

Check the data on your machine:

```bash
pip install jsonschema
python scripts/validate.py
```

---

## 💬 Feedback

If you find an error or something you cannot verify, please open an issue in this repository.

<div align="center">

Built and operated by **[Cumulo](https://cumulo.pro)**

</div>
