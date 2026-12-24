# Saffra authenticity system

Every bottle gets a holographic cap seal with its own QR code. Scanning it opens `/verify/?c=CODE` on the site.

- `codes.py` makes the codes for a batch and writes `out/<batch>.csv` for the seal printer. It also keeps `secret.php` and `batches.json`.
- `verify.php` answers the check and records each scan in `data/` (SQLite). It needs `secret.php` and `batches.json` beside it.
- `track/` is the scan dashboard. Protect that folder with cPanel > Directory Privacy; it stays locked until you do.

`secret.php`, `batches.json`, `voids.json` and the CSV files are **not** kept in this repository. Keep them in a private folder and
point `SAFFRA_AUTH` at it when building the live site (`tools/rebuild.sh https://DOMAIN/ api`). Anyone holding `secret.php` can mint valid codes.

    python3 codes.py new --batch B01 --product her --lot 2701A --best-by 2028-12 --count 2500 --base https://DOMAIN/
    python3 codes.py void --codes B01-XXXXX-XXXXXX      # spoiled or unused seals
