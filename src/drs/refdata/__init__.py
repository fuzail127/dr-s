"""Reference data from public sources: RxNorm (drug names), the SFDA registered-drug list (Saudi
trade names) and the official drug labels from openFDA and DailyMed (adverse reactions).

Only `drs refdata ...` touches the network or the SFDA file. It saves a dated snapshot in
sources/, which is committed and reviewed like the rules. The engine reads only that snapshot,
so the demo runs offline and every packet can say exactly which label version it used."""
