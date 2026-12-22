# Relay | Storefront inventory reconciliation

Compare a store stock export with an online catalog before selling more than you have.

## Audit two exports

    python audit.py store.csv online.csv > differences.csv

Use Python 3.12. Run in this directory. Compare one warehouse at the same cutoff time using sellable stock in matching units. Each UTF-8 file needs unique, case-sensitive sku values and nonnegative integer qty values. Aggregate duplicate SKUs before importing. Keep leading zeros intact.

[Store](store.csv) · [Online](online.csv) · [Expected report](report.csv)

For TEA-12 the store has 8 units but the site lists 14. Verify reservations and timing before correcting the six-unit gap. Missing records are separate from zero counts. The audit never writes back. Exit codes are 0 for a match, 1 for differences and 2 for invalid input. Use a separate output file.

## Explore a cause of drift

The independent replication demo shows how to keep late retries from restoring stale quantities. It uses temporary data and does not connect to a store.

What if an inventory update commits but its HTTP response disappears? Run two local HTTP services with independent SQLite files and a worker that deliberately loses the first acknowledgement.

## Run with Python 3.12

    python demo.py
    python -m unittest -v

The demo uses temporary files and a controlled retry clock. Three writes take four delivery attempts. The replica goes from 8 to 11 to 14 units and stays at 14 after the retry.

## Try an outage

Run each command in a separate terminal in this folder.

    python relay.py source
    python relay.py worker
    python relay.py replica

Stop the replica, then submit an absolute inventory snapshot.

    curl -H 'Content-Type: application/json' -d '{"id":"req-1","sku":"tea","qty":18}' http://127.0.0.1:8100/inventory
    curl http://127.0.0.1:8100/state

Restart the replica. If the message reached dead state, run python relay.py replay. Inspect http://127.0.0.1:8101/state and compare inventory. Repeat the request or change the quantity under the same ID to exercise duplicate handling and HTTP 409.

## Consistency contract

1. A single authoritative source serializes writes with BEGIN IMMEDIATE. Inventory and the outbox commit together. The request ID is also the event ID.
2. Workers claim due rows under a ten-second lease. Each claim increments a generation counter so a late response cannot overwrite a newer worker's result. HTTP happens outside the transaction.
3. The replica records the ID and updates its projection in one transaction. A newer per-SKU version wins. This works for complete snapshots. With deltas, skipping an older event would lose inventory changes.
4. Failed deliveries retry after 2, 4, 8 and 16 seconds. A fifth failure puts the event in dead state. An interrupted worker leaves a lease that expires. Replay resets attempts and preserves the event ID.

## Boundaries

At-least-once delivery attempts can produce duplicate requests. Convergence requires eventual successful delivery of the newest version, including manual replay if exhausted. One source, no leader election, no multi-writer conflict resolution. A worker needs access to the source database file. SQLite serializes writes and the demo retains all history for deduplication. For larger deployments, measure queue age, bound retention against the replay horizon and use a shared transactional store with row-level locking. Loopback only, unauthenticated, for local experiments with synthetic data.