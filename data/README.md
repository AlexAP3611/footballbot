# data/

Local data lives here but is **not committed** to Git (see `.gitignore`).

| Folder        | Contents                                              |
|---------------|-------------------------------------------------------|
| `raw/`        | Files exactly as downloaded from the source. Never edited by hand. |
| `interim/`    | Intermediate, partially cleaned data.                 |
| `processed/`  | Final tables the models read.                         |

Why not commit data? Size, and licensing: most sources allow personal use but
not redistribution. Each source is documented in ADR-0004 and the code will
download it reproducibly.
