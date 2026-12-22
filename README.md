# BiblicalDB 📜

Write DuckDB queries in the English of the King James Bible. In the beginning was the word, and the word was `BEHOLD`.

BiblicalDB is a DuckDB extension, and a sibling of [ToBeDB](https://github.com/geertjanw/ToBeDB), which does it in
Shakespeare's English, and [BattaDB](https://github.com/geertjanw/BattaDB), which does it in Arabic. All of them follow
[EendDB](https://github.com/Dtenwolde/eenddb) by [Dtenwolde](https://github.com/Dtenwolde), which does it in Dutch. It
targets DuckDB **v2.0.1**; an extension only loads in the DuckDB version it was built for.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/examples/biblicaldb-dark.svg">
  <img alt="Example: BiblicalDB" src="docs/examples/biblicaldb-light.svg">
</picture>

<details>
<summary>Copy as text</summary>

```sql
BEHOLD name, years
OUT OF patriarchs
SUCH AS years SURPASSETH NINE HUNDRED AND LO father BE NOT VOID
NUMBERED BY years THE LAST SHALL BE FIRST
AND NO MORE THAN 10 AMEN
```

</details>

## 1. Get it

### Download

Each [release](https://github.com/geertjanw/BiblicalDB/releases) has two downloads per platform (Linux x64 and ARM, Mac with
Apple silicon, Windows x64). You need only one of them:

- `biblicaldb-shell-….zip`: a DuckDB shell with BiblicalDB already built in, the easiest way to try it
- `biblicaldb-extension-….zip`: the extension, to load into another DuckDB 2.0.1

The files are not signed. If macOS refuses to open one, run `xattr -d com.apple.quarantine` on it after unzipping.

### Or build it yourself

You need git, Python 3, CMake and a C++ compiler. The first build compiles all of DuckDB, so it takes a while.

```sh
git clone --recurse-submodules https://github.com/geertjanw/BiblicalDB
cd BiblicalDB
make
```

This produces:

- `build/release/duckdb`: a DuckDB shell with BiblicalDB already built in
- `build/release/extension/biblicaldb/biblicaldb.duckdb_extension`: the extension, to load into another DuckDB 2.0.1

## 2. Switch it on

**In the BiblicalDB shell** (`./duckdb` from the download, or `./build/release/duckdb`):

```sql
SET current_dialect = 'biblical';
```

**In a regular DuckDB 2.0.1 shell**, started with `duckdb -unsigned` because the extension is not signed:

```sql
LOAD '/full/path/to/biblicaldb.duckdb_extension';
SET current_dialect = 'biblical';
```

**In Python** (`pip install duckdb==2.0.1`):

```python
import duckdb

con = duckdb.connect(config={"allow_unsigned_extensions": "true"})
con.execute("LOAD '/full/path/to/biblicaldb.duckdb_extension'")
con.execute("SET current_dialect = 'biblical'")
print(con.sql("BEHOLD 42 SURNAMED answer"))
```

Put the `SET` on a line of its own: a query on the same line is read before the dialect changes.

### What `SET current_dialect` does

`SET current_dialect` tells DuckDB which language rules to use for reading your queries. With `'biblical'`, DuckDB
reads them using the rules BiblicalDB adds: the old words and phrases, next to the modern ones. Everything after that step, such
as your data, the calculations and the results, stays the same.

How it behaves in DuckDB 2.0.1:

- **Off by default:** it starts as `NULL`, meaning normal DuckDB SQL. You have to set it again each time you connect.
- **Only your connection:** other connections aren't affected, and `SET GLOBAL` gives an error.
- **One dialect at a time:** choosing another replaces the current one.
- **The dialect must be loaded first:** otherwise you get `Dialect "biblical" is not installed`.

```sql
FROM duckdb_dialects();                     -- which dialects are available
SET current_dialect = 'biblical';      -- switch on
SELECT current_setting('current_dialect');  -- which one is active
RESET current_dialect;                      -- back to normal
```

Don't confuse it with `dialect_compatibility_mode`, a separate setting for behaving like another engine, such as Spark.

The setting is new in DuckDB 2.0, take a look at the references below for details:

- [Configuration reference](https://duckdb.org/docs/2.0/configuration/overview), under the local options: one table row,
  listing it as a `VARCHAR` that defaults to `NULL`.
- [The pull request that added it](https://github.com/duckdb/duckdb/pull/25508) has the best explanation. For example, a
  dialect can also switch on a matching compatibility mode, which BiblicalDB doesn't use.
- [DuckDB's parser page](https://duckdb.org/docs/2.0/sql/peg_parser) gives background on how extensions can add grammar
  rules, though doesn't cover this setting.
- [The code itself](https://github.com/duckdb/duckdb/blob/v2.0.1/src/include/duckdb/parser/peg/dialect_extension.hpp) is the
  reference for building a dialect, and what BiblicalDB is based on.

## 3. Try it

**The generations of Adam**, with the years that each of them lived (Genesis 5):

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/examples/the-generations-of-adam-dark.svg">
  <img alt="Example: The generations of Adam" src="docs/examples/the-generations-of-adam-light.svg">
</picture>

<details>
<summary>Copy as text</summary>

```sql
LET THERE BE A TABLE CALLED patriarchs (name WORDS FIRSTBORN AND ONLY, father WORDS, years A NUMBER) AMEN
BRING FORTH UNTO patriarchs THESE
  ('Adam', VOID, 930),
  ('Seth', 'Adam', 912),
  ('Enos', 'Seth', 905),
  ('Cainan', 'Enos', 910),
  ('Mahalaleel', 'Cainan', 895),
  ('Jared', 'Mahalaleel', 962),
  ('Enoch', 'Jared', 365),
  ('Methuselah', 'Enoch', 969),
  ('Lamech', 'Methuselah', 777),
  ('Noah', 'Lamech', 950) AMEN
```

</details>

**The sons of Jacob**, in the order of their birth, with their mothers and the men of their tribe that Moses counted
(Numbers 1):

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/examples/the-sons-of-jacob-dark.svg">
  <img alt="Example: The sons of Jacob" src="docs/examples/the-sons-of-jacob-light.svg">
</picture>

<details>
<summary>Copy as text</summary>

```sql
LET THERE BE A TABLE CALLED mothers (id A NUMBER FIRSTBORN AND ONLY, name WORDS) AMEN
BRING FORTH UNTO mothers THESE (1, 'Leah'), (2, 'Rachel'), (3, 'Bilhah'), (4, 'Zilpah') AMEN

LET THERE BE A TABLE CALLED sons (id A NUMBER, name WORDS, mother A NUMBER, men A NUMBER) AMEN
BRING FORTH UNTO sons THESE
  (1, 'Reuben', 1, 46500), (2, 'Simeon', 1, 59300), (3, 'Levi', 1, VOID),
  (4, 'Judah', 1, 74600), (5, 'Dan', 3, 62700), (6, 'Naphtali', 3, 53400),
  (7, 'Gad', 4, 45650), (8, 'Asher', 4, 41500), (9, 'Issachar', 1, 54400),
  (10, 'Zebulun', 1, 57400), (11, 'Joseph', 2, 72700), (12, 'Benjamin', 2, 35400) AMEN
```

</details>

The Levites were not to be numbered, so for Levi it is `VOID`. The men of Joseph are those of Ephraim and Manasseh.

**Everything in a table**

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/examples/everything-in-a-table-dark.svg">
  <img alt="Example: Everything in a table" src="docs/examples/everything-in-a-table-light.svg">
</picture>

<details>
<summary>Copy as text</summary>

```sql
BEHOLD ALL THINGS OUT OF mothers AMEN
```

</details>

| id | name |
|---|---|
| 1 | Leah |
| 2 | Rachel |
| 3 | Bilhah |
| 4 | Zilpah |

**Filter: who did not reach nine hundred years**

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/examples/filter-dark.svg">
  <img alt="Example: Filter: who did not reach nine hundred years" src="docs/examples/filter-light.svg">
</picture>

<details>
<summary>Copy as text</summary>

```sql
BEHOLD name, years OUT OF patriarchs SUCH AS years FALLETH SHORT OF NINE HUNDRED AMEN
```

</details>

| name | years |
|---|---|
| Mahalaleel | 895 |
| Enoch | 365 |
| Lamech | 777 |

**The last shall be first: the oldest man**

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/examples/the-last-shall-be-first-dark.svg">
  <img alt="Example: The last shall be first: the oldest man" src="docs/examples/the-last-shall-be-first-light.svg">
</picture>

<details>
<summary>Copy as text</summary>

```sql
BEHOLD name, years OUT OF patriarchs
NUMBERED BY years THE LAST SHALL BE FIRST
AND NO MORE THAN 1 AMEN
```

</details>

| name | years |
|---|---|
| Methuselah | 969 |

**The census**

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/examples/the-census-dark.svg">
  <img alt="Example: The census" src="docs/examples/the-census-light.svg">
</picture>

<details>
<summary>Copy as text</summary>

```sql
BEHOLD THE SUM OF (men) SURNAMED men OUT OF sons AMEN
```

</details>

| men |
|---|
| 603550 |

Which is what Numbers 1:46 says.

**Join and grouping: the sons and the men of each mother**

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/examples/join-and-grouping-dark.svg">
  <img alt="Example: Join and grouping: the sons and the men of each mother" src="docs/examples/join-and-grouping-light.svg">
</picture>

<details>
<summary>Copy as text</summary>

```sql
BEHOLD m.name, THE NUMBER OF THEM ALL SURNAMED sons, THE SUM OF (s.men) SURNAMED men
OUT OF sons s YOKED WITH mothers m UPON s.mother = m.id
EACH AFTER HER m.name
NUMBERED BY men THE LAST SHALL BE FIRST AMEN
```

</details>

| name | sons | men |
|---|---|---|
| Leah | 6 | 292200 |
| Bilhah | 2 | 116100 |
| Rachel | 2 | 108100 |
| Zilpah | 2 | 87150 |

**Left join: the man without a father**

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/examples/left-join-dark.svg">
  <img alt="Example: Left join: the man without a father" src="docs/examples/left-join-light.svg">
</picture>

<details>
<summary>Copy as text</summary>

```sql
BEHOLD p.name, f.name SURNAMED father
OUT OF patriarchs p ON THE LEFT HAND YOKED WITH patriarchs f UPON p.father = f.name
SUCH AS f.name BE VOID AMEN
```

</details>

| name | father |
|---|---|
| Adam | NULL |

`RIGHT` is `ON THE RIGHT HAND`.

**CASE: judgment**

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/examples/case-dark.svg">
  <img alt="Example: CASE: judgment" src="docs/examples/case-light.svg">
</picture>

<details>
<summary>Copy as text</summary>

```sql
BEHOLD name, JUDGE IF SO BE men SURPASSETH 60000 THEN 'a multitude'
                  IF SO BE men BE VOID THEN 'not numbered'
                  OTHERWISE 'a host' ENDETH SURNAMED judgment
OUT OF sons SUCH AS mother = 1 NUMBERED BY id AMEN
```

</details>

| name | judgment |
|---|---|
| Reuben | a host |
| Simeon | a host |
| Levi | not numbered |
| Judah | a multitude |
| Issachar | a host |
| Zebulun | a host |

**Window function: the order of birth for each mother**

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/examples/window-function-dark.svg">
  <img alt="Example: Window function: the order of birth for each mother" src="docs/examples/window-function-light.svg">
</picture>

<details>
<summary>Copy as text</summary>

```sql
BEHOLD name, mother, place() ACROSS (PARTED BY mother NUMBERED BY id) SURNAMED born
OUT OF sons
NUMBERED BY id AND NO MORE THAN 6 AMEN
```

</details>

| name | mother | born |
|---|---|---|
| Reuben | 1 | 1 |
| Simeon | 1 | 2 |
| Levi | 1 | 3 |
| Judah | 1 | 4 |
| Dan | 3 | 1 |
| Naphtali | 3 | 2 |

**Recursion: the begats**

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/examples/recursion-dark.svg">
  <img alt="Example: Recursion: the begats" src="docs/examples/recursion-light.svg">
</picture>

<details>
<summary>Copy as text</summary>

```sql
THESE ARE THE GENERATIONS OF line BEING (
  BEHOLD name, 1 SURNAMED generation OUT OF patriarchs SUCH AS father BE VOID
  AND UNTO THEM
  BEHOLD p.name, l.generation AND YET 1 OUT OF patriarchs p YOKED WITH line l UPON p.father = l.name
)
BEHOLD ALL THINGS OUT OF line SUCH AS generation IS AT LEAST 7 AMEN
```

</details>

| name | generation |
|---|---|
| Enoch | 7 |
| Methuselah | 8 |
| Lamech | 9 |
| Noah | 10 |

Enoch is indeed called the seventh from Adam.

**Many are called: the greatest tribe of each mother**

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/examples/many-are-called-dark.svg">
  <img alt="Example: Many are called: the greatest tribe of each mother" src="docs/examples/many-are-called-light.svg">
</picture>

<details>
<summary>Copy as text</summary>

```sql
BEHOLD name, mother, men OUT OF sons
MANY ARE CALLED BUT FEW ARE CHOSEN place() ACROSS (PARTED BY mother NUMBERED BY men DOWNWARD NOUGHTS HINDMOST) = 1
NUMBERED BY mother AMEN
```

</details>

| name | mother | men |
|---|---|---|
| Judah | 1 | 74600 |
| Joseph | 2 | 72700 |
| Dan | 3 | 62700 |
| Gad | 4 | 45650 |

**Numbers and spans of time, with some words for the sound of them**

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/examples/numbers-and-spans-of-time-with-some-words-for-the-sound-of-them-dark.svg">
  <img alt="Example: Numbers and spans of time, with some words for the sound of them" src="docs/examples/numbers-and-spans-of-time-with-some-words-for-the-sound-of-them-light.svg">
</picture>

<details>
<summary>Copy as text</summary>

```sql
VERILY BEHOLD THREESCORE AND TEN SURNAMED life, SEVENTY TIMES SEVEN SURNAMED forgiveness,
              A TITHE OF 250 SURNAMED tithe, 30 SEVENFOLD SURNAMED harvest,
              DATE '2026-01-01' AND YET FORTY DAYS AND FORTY NIGHTS SURNAMED dry I SAY UNTO THEE AMEN
```

</details>

| life | forgiveness | tithe | harvest | dry |
|---|---|---|---|---|
| 70 | 490 | 25.0 | 210 | 2026-02-10 00:00:00 |

**Water into wine: a cast**

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/examples/water-into-wine-dark.svg">
  <img alt="Example: Water into wine: a cast" src="docs/examples/water-into-wine-light.svg">
</picture>

<details>
<summary>Copy as text</summary>

```sql
BEHOLD TURN('6' INTO A NUMBER) TIMES 3 SURNAMED firkins, SEEK TO TURN('water' INTO A NUMBER) SURNAMED wine AMEN
```

</details>

| firkins | wine |
|---|---|
| 18 | NULL |

**In lower case**

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/examples/in-lower-case-dark.svg">
  <img alt="Example: In lower case" src="docs/examples/in-lower-case-light.svg">
</picture>

<details>
<summary>Copy as text</summary>

```sql
behold name out of sons such as men betwixt 40000 and 50000 and lo mother amongst (1, 4) numbered by name amen
```

</details>

| name |
|---|
| Asher |
| Gad |
| Reuben |

**Old and modern mixed**

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/examples/old-and-modern-mixed-dark.svg">
  <img alt="Example: Old and modern mixed" src="docs/examples/old-and-modern-mixed-light.svg">
</picture>

<details>
<summary>Copy as text</summary>

```sql
BEHOLD name, count(*) OVER () AS total FROM sons NUMBERED BY id LIMIT 1 AMEN
```

</details>

| name | total |
|---|---|
| Reuben | 12 |

**Conflict: turn the other cheek**

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/examples/conflict-dark.svg">
  <img alt="Example: Conflict: turn the other cheek" src="docs/examples/conflict-light.svg">
</picture>

<details>
<summary>Copy as text</summary>

```sql
BRING FORTH UNTO mothers THESE (1, 'Rebekah') UPON STRIFE TURN THE OTHER CHEEK AMEN
BEHOLD name OUT OF mothers SUCH AS id = 1 AMEN
```

</details>

| name |
|---|
| Leah |

**Update and delete**

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/examples/update-and-delete-dark.svg">
  <img alt="Example: Update and delete" src="docs/examples/update-and-delete-light.svg">
</picture>

<details>
<summary>Copy as text</summary>

```sql
RENEW sons MAKING name = 'Israel' SUCH AS id = 11 AMEN
CAST OUT FROM sons SUCH AS men BE VOID AMEN
BEHOLD name, men OUT OF sons SUCH AS id IS AT LEAST 11 OR PERADVENTURE id = 3 NUMBERED BY id AMEN
```

</details>

| name | men |
|---|---|
| Israel | 72700 |
| Benjamin | 35400 |

**A flood that is undone**

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/examples/a-flood-that-is-undone-dark.svg">
  <img alt="Example: A flood that is undone" src="docs/examples/a-flood-that-is-undone-light.svg">
</picture>

<details>
<summary>Copy as text</summary>

```sql
IN THE BEGINNING AMEN
FLOOD patriarchs AMEN
REPENT AMEN
BEHOLD THE NUMBER OF THEM ALL SURNAMED souls OUT OF patriarchs AMEN
```

</details>

| souls |
|---|
| 10 |

To keep the changes, it is `IT IS WRITTEN`.

**Christmas: no room at the inn**

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/examples/christmas-dark.svg">
  <img alt="Example: Christmas: no room at the inn" src="docs/examples/christmas-light.svg">
</picture>

<details>
<summary>Copy as text</summary>

```sql
AND IT CAME TO PASS
GIVEN inn(room, vacant) BEING (THESE (1, NAY), (2, NAY), (3, NAY))
FEAR NOT BEHOLD JUDGE
    IF SO BE THERE WAS NO (BEHOLD room OUT OF inn SUCH AS vacant)
    THEN 'a manger'
    OTHERWISE 'the inn'
  ENDETH SURNAMED lodging AMEN
```

</details>

| lodging |
|---|
| a manger |

**Mistakes** are reported as usual, here for an unfinished `SUCH AS` and a column that does not exist:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/examples/mistakes-dark.svg">
  <img alt="Example: Mistakes" src="docs/examples/mistakes-light.svg">
</picture>

<details>
<summary>Copy as text</summary>

```
BEHOLD ALL THINGS OUT OF sons SUCH AS AMEN
Parser Error: syntax error at or near ";"

BEHOLD colour OUT OF sons AMEN
Binder Error: Referenced column "colour" not found in FROM clause!
Candidate bindings: "mother"
```

</details>

## Vocabulary

| Modern | Biblical | Modern | Biblical |
|---|---|---|---|
| SELECT … FROM | BEHOLD … OUT OF | INSERT INTO … VALUES | BRING FORTH UNTO … THESE |
| SELECT * | BEHOLD ALL THINGS | UPDATE … SET | RENEW … MAKING |
| WHERE | SUCH AS | DELETE FROM | CAST OUT FROM |
| AND / OR | AND LO, MOREOVER / OR PERADVENTURE | TRUNCATE | FLOOD |
| GROUP BY | EACH AFTER HIS (HER, THEIR) | CREATE TABLE | LET THERE BE A TABLE CALLED |
| HAVING | SPARING ONLY THOSE WHOSE | CREATE VIEW … AS | LET THERE BE A VISION CALLED … BEING |
| QUALIFY | MANY ARE CALLED BUT FEW ARE CHOSEN | ALTER TABLE … RENAME TO | AMEND TABLE … THOU SHALT BE CALLED |
| ORDER BY | NUMBERED BY | DROP TABLE | SMITE THE TABLE |
| ASC / DESC | THE FIRST / THE LAST SHALL BE FIRST | PRIMARY KEY | FIRSTBORN AND ONLY |
| LIMIT / OFFSET | AND NO MORE THAN / PASSING OVER | NOT NULL (of a column) | NEVER VOID |
| AS | SURNAMED, WHICH IS CALLED | NULL / TRUE / FALSE | VOID / YEA / NAY |
| DISTINCT | DIVERS | INTEGER / BIGINT | A NUMBER / A NUMBER AS THE SAND OF THE SEA |
| JOIN … ON | YOKED WITH … UPON | DECIMAL / DOUBLE | A JUST WEIGHT / A FRACTION |
| LEFT / RIGHT JOIN | ON THE LEFT / RIGHT HAND YOKED WITH | VARCHAR / BOOLEAN | WORDS / YEA OR NAY |
| CROSS JOIN | BE FRUITFUL AND MULTIPLY WITH | DATE / TIMESTAMP | A DAY / A MOMENT |
| WITH / WITH RECURSIVE | GIVEN / THESE ARE THE GENERATIONS OF | TINYINT / BLOB | MUSTARD_SEED / MANNA |
| UNION ALL | AND UNTO THEM | count(*) | THE NUMBER OF THEM ALL |
| IS NULL / IS NOT NULL | BE VOID / BE NOT VOID | sum / avg | THE SUM OF / THE MEAN OF |
| IN / LIKE | AMONGST / LIKE UNTO | min / max | THE LEAST OF / THE GREATEST OF |
| BETWEEN … AND | BETWIXT … AND | first / last | alpha / omega |
| EXISTS / NOT EXISTS | THERE IS / THERE IS NONE | unnest | part_the_waters |
| CASE WHEN THEN ELSE END | JUDGE IF SO BE THEN OTHERWISE ENDETH | random / hash | cast_lots / babel |
| CAST(x AS …) | TURN(x INTO …) | ON CONFLICT DO NOTHING | UPON STRIFE TURN THE OTHER CHEEK |
| `>` / `<` | SURPASSETH / FALLETH SHORT OF | BEGIN | IN THE BEGINNING |
| `=` / `<>` | EQUALLETH / DIFFERETH FROM | COMMIT | IT IS WRITTEN, SO BE IT |
| `+` / `-` / `*` / `/` | AND YET, PLUS / LESS / TIMES / DIVIDED BY | ROLLBACK | REPENT |
| `\|\|` | CONJOINED WITH | `;` | AMEN |

The full lists are in [`src/translations`](src/translations): keywords, phrases, functions and types.

## Good to know

- **`AMEN` ends a statement,** like a semicolon does. Both work. The BiblicalDB shell runs a statement when you end the
  line with `AMEN`; a regular DuckDB shell with the extension loaded still waits for a `;`.
- **Upper and lower case are the same,** as for all keywords: `BEHOLD`, `Behold` and `behold`.
- **A keyword can be several words.** `OUT OF` is `FROM` and `THE LAST SHALL BE FIRST` is `DESC`. The words have to follow
  each other, with only spaces or new lines in between. The longest phrase wins: `FALLETH SHORT OF` is `<`, although `OF`
  is a keyword by itself.
- **Words stand for operators and numbers too.** There are `A PAIR` (2), `THE TWELVE` (12), `A SCORE` (20), `FORTY`,
  `THREESCORE AND TEN` (70), the hundreds from `AN HUNDRED` to `NINE HUNDRED`, `SEVENTY TIMES SEVEN` (490), `THE NUMBER OF
  THE BEAST` (666) and `A THOUSAND`. `SEVENFOLD`, `TENFOLD` and `AN HUNDREDFOLD` multiply the number before them, and `A
  TITHE OF` takes a tenth of the one after it.
- **Spans of time** are `A WEEK`, `FORTY DAYS AND FORTY NIGHTS` (40 days), `A SABBATH OF YEARS` (7 years), `A JUBILEE` (50
  years), and `THE SPACE OF 3 DAYS` for any other.
- **Some words are only there for the sound of them:** `VERILY`, `LO`, `SELAH`, `HEARKEN`, `FEAR NOT`, `I PRAY THEE`, `I SAY
  UNTO THEE` and `AND IT CAME TO PASS`. They can stand anywhere and mean nothing, like a comment. For `SELAH` that is a fair
  guess: nobody knows for sure what it means.
- **`CALLED` by itself is not `AS`,** because it already is a modern keyword. It is `SURNAMED`, `WHICH IS CALLED`, `WHOSE NAME
  IS` or `BEING`.
- **An apostrophe starts a string,** so there is no `BROTHER'S`.
- **Modern English still works,** also mixed: `BEHOLD count(*) FROM sons;`. Only about a quarter of DuckDB's keywords have an
  old word; the others keep their modern one.
- **Results are not translated:** they come back with `NULL`, `true` and `false`. BiblicalDB translates what you type, not
  what DuckDB prints.
- **Error messages** point at the right spot, but are in modern English and name the modern keyword (`WHERE` for `SUCH AS`,
  `;` for `AMEN`).
- **Autocomplete** in the DuckDB shell suggests the old words.
- **Colours:** the BiblicalDB shell colours the old words like the modern keywords, also the ones that stand for an operator
  or a number, and gives the words that mean nothing the colour of a comment. A phrase gets its colour when it is complete.
  A regular DuckDB shell with the extension loaded does not colour the old words, because it only knows the modern ones.
- **Many words are reserved,** such as `void`, `behold`, `save`, `turn`, `these` and `amen`, and a name cannot start a phrase:
  a column `a` followed by the alias `day` reads as `A DAY`. To use such a word as a name, put it in double quotes.
- **Functions without an old name** keep their modern one, and so do options and settings (`format`, `threads`). Double
  quotes, as in `"tally"(...)`, call a function by its literal name.

## Changing a word

The vocabulary is biblical in spirit, not a reconstruction: corrections and better words are welcome.

1. Edit the `.tsv` files in `src/translations`. Separate alternative spellings with `|`. A spelling can be several
   words; `phrases.tsv` is for everything that is not a single keyword: operators, numbers, `;` and `(none)` for the words
   that mean nothing.
2. Run `python3 src/generate_words.py`. It reports words used twice, words with an apostrophe, and words that already are
   a modern keyword.
3. Run `make`.
4. Run `python3 scripts/highlight_readme.py`, also after changing an example in this README. It draws the examples in
   colour, because GitHub only colours modern SQL.

## Tests

```sh
make test
```

A larger suite runs biblical statements next to their modern equivalents and compares the results:

```sh
pip install duckdb==2.0.1
python3 test/test_biblicaldb.py build/release/extension/biblicaldb/biblicaldb.duckdb_extension
python3 test/test_shell.py build/release/duckdb  # typing in the shell, not on Windows
```

## How it works

BiblicalDB is a [dialect](https://github.com/duckdb/duckdb/blob/v2.0.1/src/include/duckdb/parser/peg/dialect_extension.hpp) on
top of DuckDB's own parser; there is no copy of the parser in this repository.

- `src/biblical_dialect.cpp` replaces every old word and phrase by what it stands for while the query is split into
  words: keywords, names, operators, numbers, or the end of the statement. DuckDB's grammar does the rest. When a word
  turns out to be a name, such as a column called `kind`, it gets its original spelling back.
- `src/biblical_text.cpp` handles upper and lower case.
- `src/biblical_words.cpp` is generated from the translations.
- `patches/shell.patch` lets DuckDB's shell colour the words of the active dialect, and end a statement on `AMEN`. It is
  applied to the `duckdb` folder automatically when building.

## License

MIT, see [LICENSE](LICENSE).
