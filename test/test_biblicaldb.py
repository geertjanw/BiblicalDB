"""Runs every Biblical query next to its modern equivalent and compares column names and rows.

pip install duckdb==2.0.1
python test/test_biblicaldb.py path/to/biblicaldb.duckdb_extension
"""

import os
import sys
import tempfile

import duckdb

PAIRS = [
    (
        'LET THERE BE A TABLE CALLED people (id A NUMBER FIRSTBORN AND ONLY, name WORDS NEVER VOID, flock A FRACTION, born A DAY, tribe A WHOLE NUMBER)',
        'CREATE TABLE people (id INTEGER PRIMARY KEY, name VARCHAR NOT NULL, flock DOUBLE, born DATE, tribe INTEGER)',
    ),
    (
        "BRING FORTH UNTO people THESE (1, 'Reuben', 1.2, '2000-01-05', 1), (2, 'Judah', 1.5, '2000-03-01', 1), (3, 'Dan', VOID, '2001-07-09', 2), (4, 'Asher', 0.9, '2001-08-01', 9)",
        "INSERT INTO people VALUES (1,'Reuben',1.2,'2000-01-05',1),(2,'Judah',1.5,'2000-03-01',1),(3,'Dan',NULL,'2001-07-09',2),(4,'Asher',0.9,'2001-08-01',9)",
    ),
    (
        "LET THERE BE TABLE tribes BEING BEHOLD ALL THINGS OUT OF (EVEN THESE (1, 'Leah'), (2, 'Bilhah'), (3, 'Rachel')) h(id, name)",
        "CREATE TABLE tribes AS SELECT * FROM (VALUES (1,'Leah'),(2,'Bilhah'),(3,'Rachel')) h(id, name)",
    ),
    (
        "SHEW FORTH ALL THINGS FROM AMONG people SUCH AS flock SURPASSETH 1 AND LO name LIKE UNTO '%u%'",
        "SELECT * FROM people WHERE flock > 1 AND name LIKE '%u%'",
    ),
    (
        "SHEW ALL THINGS OUT OF people WHERESOEVER name NOT IN THE LIKENESS OF '%u%'",
        "SELECT * FROM people WHERE name NOT LIKE '%u%'",
    ),
    (
        "BEHOLD EVERYTHING FROM AMONG people SUCH AS name SOMEWHAT LIKE UNTO 'r%'",
        "SELECT * FROM people WHERE name ILIKE 'r%'",
    ),
    (
        'SHEW FORTH name OUT OF people WHERESOEVER flock BE NOUGHT OR PERADVENTURE id AMONG (1, 2) NUMBERED BY id',
        'SELECT name FROM people WHERE flock IS NULL OR id IN (1,2) ORDER BY id',
    ),
    (
        'SHEW name FROM AMONG people SUCH AS flock ART NOT WITHOUT FORM AND VOID RECKONED BY flock THE LAST SHALL BE FIRST VOIDS HINDMOST AND NO MORE THAN 2 PASSING OVER 1',
        'SELECT name FROM people WHERE flock IS NOT NULL ORDER BY flock DESC NULLS LAST LIMIT 2 OFFSET 1',
    ),
    (
        'BEHOLD name OUT OF people WHERESOEVER id NOT BETWIXT 2 AND 3 NUMBERED BY EVERY ONE',
        'SELECT name FROM people WHERE id NOT BETWEEN 2 AND 3 ORDER BY ALL',
    ),
    (
        'SHEW FORTH name FROM AMONG people SUCH AS id NOT AMONGST (1, 2) RECKONED BY id THE FIRST SHALL BE FIRST',
        'SELECT name FROM people WHERE id NOT IN (1,2) ORDER BY id ASC',
    ),
    (
        'SHEW id OUT OF people WHERESOEVER flock EXCEEDETH 1 MOREOVER flock FALLETH SHORT OF 1.4 OR PERADVENTURE id EQUALLETH 4 OR PERADVENTURE id DIFFERETH FROM id NUMBERED BY id',
        'SELECT id FROM people WHERE flock > 1 AND flock < 1.4 OR id = 4 OR id <> id ORDER BY id',
    ),
    (
        'BEHOLD id FROM AMONG people SUCH AS id IS NO LESS THAN 2 AND ALSO id IS NO MORE THAN 3 RECKONED BY id',
        'SELECT id FROM people WHERE id >= 2 AND id <= 3 ORDER BY id',
    ),
    (
        'SHEW FORTH id PLUS 1 WHICH IS CALLED a1, id LESS 1 WHOSE NAME IS b1, id TIMES 2 BEING c1, id DIVIDED BY 2 SURNAMED d1 OUT OF people NUMBERED BY id',
        'SELECT id + 1 AS a1, id - 1 AS b1, id * 2 AS c1, id / 2 AS d1 FROM people ORDER BY id',
    ),
    (
        "SHEW name CONJOINED WITH ' of Canaan' WHICH IS CALLED title FROM AMONG people RECKONED BY id",
        "SELECT name || ' of Canaan' AS title FROM people ORDER BY id",
    ),
    (
        'BEHOLD tribe, THE NUMBER OF THEM ALL WHOSE NAME IS headcount, THE MEAN OF (flock) BEING mean_flock OUT OF people EACH AFTER HIS tribe SPARING ONLY THOSE WHOSE THE NUMBER OF THEM ALL EXCEEDS 1',
        'SELECT tribe, count(*) AS headcount, avg(flock) AS mean_flock FROM people GROUP BY tribe HAVING count(*) > 1',
    ),
    (
        'SHEW FORTH tribe, tally(*) FROM AMONG people GATHERED BY tribe NUMBERED BY tribe',
        'SELECT tribe, count(*) FROM people GROUP BY tribe ORDER BY tribe',
    ),
    ('SHEW DIVERS tribe OUT OF people RECKONED BY tribe', 'SELECT DISTINCT tribe FROM people ORDER BY tribe'),
    ('BEHOLD THE NUMBER OF (EACH BUT ONCE tribe) FROM AMONG people', 'SELECT count(DISTINCT tribe) FROM people'),
    (
        'SHEW FORTH THE SUM OF (id), THE LEAST OF (flock), THE GREATEST OF (flock), mightiest(id), least(id) OUT OF people',
        'SELECT sum(id), min(flock), max(flock), max(id), min(id) FROM people',
    ),
    (
        'SHEW p.name, h.name SURNAMED home FROM AMONG people p YOKED WITH tribes h UPON p.tribe = h.id NUMBERED BY p.id',
        'SELECT p.name, h.name AS home FROM people p JOIN tribes h ON p.tribe = h.id ORDER BY p.id',
    ),
    (
        'BEHOLD p.name, h.name OUT OF people p ON THE LEFT HAND CLEAVETH UNTO tribes h ACCORDING TO p.tribe = h.id RECKONED BY p.id',
        'SELECT p.name, h.name FROM people p LEFT JOIN tribes h ON p.tribe = h.id ORDER BY p.id',
    ),
    (
        'SHEW FORTH p.name, h.name FROM AMONG people p ON THE RIGHT HAND YOKED WITH tribes h UPON p.tribe = h.id NUMBERED BY EVERY ONE',
        'SELECT p.name, h.name FROM people p RIGHT JOIN tribes h ON p.tribe = h.id ORDER BY ALL',
    ),
    (
        'SHEW p.name, h.name OUT OF people p WHOLE OUTWARD CLEAVETH UNTO tribes h ACCORDING TO p.tribe = h.id RECKONED BY EVERY ONE',
        'SELECT p.name, h.name FROM people p FULL OUTER JOIN tribes h ON p.tribe = h.id ORDER BY ALL',
    ),
    (
        'BEHOLD p.name FROM AMONG people p INWARD YOKED WITH tribes h UPON p.tribe = h.id NUMBERED BY p.name',
        'SELECT p.name FROM people p INNER JOIN tribes h ON p.tribe = h.id ORDER BY p.name',
    ),
    (
        'SHEW FORTH THE NUMBER OF THEM ALL OUT OF people ATHWART CLEAVETH UNTO tribes',
        'SELECT count(*) FROM people CROSS JOIN tribes',
    ),
    (
        'SHEW ALL THINGS FROM AMONG people BY NATURE ON THE LEFT HAND YOKED WITH tribes RECKONED BY id',
        'SELECT * FROM people NATURAL LEFT JOIN tribes ORDER BY id',
    ),
    (
        'BEHOLD ALL THINGS OUT OF people CLEAVETH UNTO tribes BY MEANS OF (id) NUMBERED BY id',
        'SELECT * FROM people JOIN tribes USING (id) ORDER BY id',
    ),
    (
        'SHEW FORTH name FROM AMONG people p SEMI YOKED WITH tribes h ACCORDING TO p.tribe = h.id RECKONED BY name',
        'SELECT name FROM people p SEMI JOIN tribes h ON p.tribe = h.id ORDER BY name',
    ),
    (
        "SHEW name, JUDGE IF SO BE flock DOTH EXCEED 1 THEN 'mighty' WHENSOEVER flock BE VOID THEN 'unknown' OTHERWISE 'meek' ENDETH WHICH IS CALLED fate OUT OF people NUMBERED BY id",
        "SELECT name, CASE WHEN flock > 1 THEN 'mighty' WHEN flock IS NULL THEN 'unknown' ELSE 'meek' END AS fate FROM people ORDER BY id",
    ),
    (
        "BEHOLD JUDGE IF SO BE id DO EXCEED 2 THEN 'late' OTHERWISE 'early' ENDETH WHOSE NAME IS entrance FROM AMONG people RECKONED BY id",
        "SELECT CASE WHEN id > 2 THEN 'late' ELSE 'early' END AS entrance FROM people ORDER BY id",
    ),
    (
        'SHEW FORTH id, THE SUM OF (id) THROUGHOUT (NUMBERED BY id ROWS BETWIXT 1 GOING BEFORE AND THIS PRESENT ROW) BEING s1 OUT OF people RECKONED BY id',
        'SELECT id, sum(id) OVER (ORDER BY id ROWS BETWEEN 1 PRECEDING AND CURRENT ROW) AS s1 FROM people ORDER BY id',
    ),
    (
        'SHEW id, THE SUM OF (id) ACROSS (NUMBERED BY id ROWS BETWIXT PRESENT ROW AND EVERLASTING COMING AFTER) SURNAMED s1 FROM AMONG people RECKONED BY id',
        'SELECT id, sum(id) OVER (ORDER BY id ROWS BETWEEN CURRENT ROW AND UNBOUNDED FOLLOWING) AS s1 FROM people ORDER BY id',
    ),
    (
        'BEHOLD name, place() THROUGHOUT (PARTED BY tribe NUMBERED BY flock THE GREATEST FIRST) WHICH IS CALLED r OUT OF people RECKONED BY EVERY ONE',
        'SELECT name, row_number() OVER (PARTITION BY tribe ORDER BY flock DESC) AS r FROM people ORDER BY ALL',
    ),
    (
        'SHEW FORTH name FROM AMONG people CHOOSING ONLY THOSE WHOSE place() ACROSS (PARTED BY tribe NUMBERED BY id) = 1 RECKONED BY id',
        'SELECT name FROM people QUALIFY row_number() OVER (PARTITION BY tribe ORDER BY id) = 1 ORDER BY id',
    ),
    (
        'SHEW station() THROUGHOUT w WHOSE NAME IS r OUT OF people LATTICE w BEING (NUMBERED BY id) RECKONED BY r',
        'SELECT rank() OVER w AS r FROM people WINDOW w AS (ORDER BY id) ORDER BY r',
    ),
    (
        'BEHOLD id, forerunner(id) ACROSS (NUMBERED BY id) SURNAMED p, heir(id) THROUGHOUT (RECKONED BY id) WHICH IS CALLED n FROM AMONG people NUMBERED BY id',
        'SELECT id, lag(id) OVER (ORDER BY id) AS p, lead(id) OVER (ORDER BY id) AS n FROM people ORDER BY id',
    ),
    (
        'GIVEN mighty BEING (SHEW FORTH ALL THINGS OUT OF people WHERESOEVER flock IS GREATER THAN 1) SHEW THE NUMBER OF THEM ALL FROM AMONG mighty',
        'WITH mighty AS (SELECT * FROM people WHERE flock > 1) SELECT count(*) FROM mighty',
    ),
    (
        'GIVEN BEGETTING r(x) BEING (BEHOLD 1 TOGETHER WITH EVERY ONE SHEW FORTH x AND YET 1 OUT OF r SUCH AS x COMETH SHORT OF 5) SHEW THE SUM OF (x) FROM AMONG r',
        'WITH RECURSIVE r(x) AS (SELECT 1 UNION ALL SELECT x + 1 FROM r WHERE x < 5) SELECT sum(x) FROM r',
    ),
    ('BEHOLD 1 SURNAMED x TOGETHER WITH SHEW FORTH 1', 'SELECT 1 AS x UNION SELECT 1'),
    (
        'SHEW id OUT OF people IN COMMON WITH BEHOLD id FROM AMONG tribes RECKONED BY id',
        'SELECT id FROM people INTERSECT SELECT id FROM tribes ORDER BY id',
    ),
    (
        'SHEW FORTH id OUT OF people SAVE SHEW id FROM AMONG tribes',
        'SELECT id FROM people EXCEPT SELECT id FROM tribes',
    ),
    (
        "BEHOLD TURN('12' INTO A NUMBER) ADDED UNTO 1, TURN(4 = 4 SURNAMED SCRIPTURE), '7'::A GREAT NUMBER",
        "SELECT CAST('12' AS INTEGER) + 1, CAST(4 = 4 AS TEXT), '7'::BIGINT",
    ),
    (
        "SHEW FORTH SEEK TO TURN('manna' INTO A WHOLE NUMBER) WHOSE NAME IS n",
        "SELECT TRY_CAST('manna' AS INTEGER) AS n",
    ),
    (
        "SHEW DATE '2002-01-31' PLUS THE SPACE OF 1 MONTH BEING d, FORTY DAYS AND FORTY NIGHTS SURNAMED f, A WEEK WHICH IS CALLED s, A JUBILEE WHOSE NAME IS t",
        "SELECT DATE '2002-01-31' + INTERVAL 1 MONTH AS d, INTERVAL 40 DAYS AS f, INTERVAL 7 DAYS AS s, INTERVAL 50 YEARS AS t",
    ),
    (
        'BEHOLD A PAIR BEING b, A DOZEN SURNAMED d, A SCORE WHICH IS CALLED s, THREESCORE AND YET 10 WHOSE NAME IS span, FOURSCORE BEING f, THREESCORE AND TEN SURNAMED g',
        'SELECT 2 AS b, 12 AS d, 20 AS s, 60 + 10 AS span, 80 AS f, 70 AS g',
    ),
    (
        'SHEW FORTH DRAW FORTH(YEAR OUT OF born) WHICH IS CALLED y, DRAW FORTH(MONTH FROM AMONG born) WHOSE NAME IS m OUT OF people NUMBERED BY id',
        'SELECT EXTRACT(YEAR FROM born) AS y, EXTRACT(MONTH FROM born) AS m FROM people ORDER BY id',
    ),
    (
        'SHEW WHICHEVER BE NOT VOID (flock, 0) BEING w1 FROM AMONG people RECKONED BY id',
        'SELECT COALESCE(flock, 0) AS w1 FROM people ORDER BY id',
    ),
    (
        'BEHOLD EVERYTHING WITHHOLDING (born, flock) OUT OF people NUMBERED BY id',
        'SELECT * EXCLUDE (born, flock) FROM people ORDER BY id',
    ),
    (
        'SHEW FORTH ALL THAT IS SUPPLANT (id TIMES 10 SURNAMED id) FROM AMONG tribes',
        'SELECT * REPLACE (id * 10 AS id) FROM tribes',
    ),
    (
        'SHEW name OUT OF tribes h WHERESOEVER THERE IS (BEHOLD 1 FROM AMONG people SUCH AS people.tribe = h.id) RECKONED BY name',
        'SELECT name FROM tribes h WHERE EXISTS (SELECT 1 FROM people WHERE people.tribe = h.id) ORDER BY name',
    ),
    (
        'SHEW FORTH name OUT OF tribes h WHERESOEVER THERE IS NONE (SHEW 1 FROM AMONG people SUCH AS people.tribe = h.id)',
        'SELECT name FROM tribes h WHERE NOT EXISTS (SELECT 1 FROM people WHERE people.tribe = h.id)',
    ),
    (
        'BEHOLD name OUT OF tribes h WHERESOEVER THERE BE (SHEW FORTH 1 FROM AMONG people SUCH AS people.tribe = h.id) NUMBERED BY name',
        'SELECT name FROM tribes h WHERE EXISTS (SELECT 1 FROM people WHERE people.tribe = h.id) ORDER BY name',
    ),
    (
        'SHEW name OUT OF tribes h WHERESOEVER THERE IS NO (BEHOLD 1 FROM AMONG people SUCH AS people.tribe = h.id)',
        'SELECT name FROM tribes h WHERE NOT EXISTS (SELECT 1 FROM people WHERE people.tribe = h.id)',
    ),
    (
        'SHEW FORTH THERE WAS (SHEW 1) OR THERE BE NO (BEHOLD 1) WHICH IS CALLED the_question',
        'SELECT EXISTS (SELECT 1) OR NOT EXISTS (SELECT 1) AS the_question',
    ),
    (
        'SHEW FORTH proclaim(name), still_small_voice(name), measure(name) OUT OF tribes RECKONED BY id',
        'SELECT upper(name), lower(name), length(name) FROM tribes ORDER BY id',
    ),
    (
        'SHEW YEA WHOSE NAME IS t, NAY BEING f, NOUGHT SURNAMED n, YEA WHICH IS CALLED s',
        'SELECT TRUE AS t, FALSE AS f, NULL AS n, TRUE AS s',
    ),
    ('BEHOLD THE SUM OF (x) FROM AMONG range(10) r(x)', 'SELECT sum(x) FROM range(10) r(x)'),
    (
        'SHEW FORTH number(*) WINNOWED (WHERESOEVER flock SURPASSETH 1) OUT OF people',
        'SELECT count(*) FILTER (WHERE flock > 1) FROM people',
    ),
    ('RENEW people MAKING flock = 2.25 SUCH AS id = 3', 'UPDATE people SET flock = 2.25 WHERE id = 3'),
    (
        "BRING FORTH OR SUPPLANT UNTO people NAMELY (4, 'Levi', 1, '2001-08-01', 2)",
        "INSERT OR REPLACE INTO people VALUES (4,'Levi',1,'2001-08-01',2)",
    ),
    (
        "BRING FORTH OR HEED NOT UNTO people THESE (4, 'x', 1, '2001-08-01', 2)",
        "INSERT OR IGNORE INTO people VALUES (4,'x',1,'2001-08-01',2)",
    ),
    (
        "BRING FORTH UNTO people EVEN THESE (4, 'x', 1, '2001-08-01', 2) UPON STRIFE TURN THE OTHER CHEEK",
        "INSERT INTO people VALUES (4,'x',1,'2001-08-01',2) ON CONFLICT DO NOTHING",
    ),
    ('CAST OUT FROM people WHERESOEVER id = 1 YIELDING name', 'DELETE FROM people WHERE id = 1 RETURNING name'),
    ('SHEW ALL THINGS FROM AMONG people NUMBERED BY id', 'SELECT * FROM people ORDER BY id'),
    (
        "AMEND TABLE people BESTOW COLUMN colour SCRIPTURE FAILING WHICH 'white'",
        "ALTER TABLE people ADD COLUMN colour TEXT DEFAULT 'white'",
    ),
    ('REFASHION TABLE people NAME ANEW COLUMN colour TO hue', 'ALTER TABLE people RENAME COLUMN colour TO hue'),
    ('BEHOLD ALL THINGS OUT OF people RECKONED BY id', 'SELECT * FROM people ORDER BY id'),
    (
        'LET THERE BE A VISION CALLED meek BEING SHEW FORTH name FROM AMONG people SUCH AS flock DO FALL SHORT OF 2',
        'CREATE VIEW meek AS SELECT name FROM people WHERE flock < 2',
    ),
    ('SHEW EVERYTHING OUT OF meek NUMBERED BY name', 'SELECT * FROM meek ORDER BY name'),
    (
        'FASHION OR SUPPLANT VISION meek BEING BEHOLD id FROM AMONG people WHERESOEVER flock IS LESS THAN 2',
        'CREATE OR REPLACE VIEW meek AS SELECT id FROM people WHERE flock < 2',
    ),
    ('SHEW FORTH ALL THAT IS OUT OF meek RECKONED BY id', 'SELECT * FROM meek ORDER BY id'),
    ('LET THERE BE TABLE IF THERE BE NONE people (x SCRIPTURE)', 'CREATE TABLE IF NOT EXISTS people (x TEXT)'),
    ('FASHION TABLE IF THERE BE NONE people (x SCRIPTURE)', 'CREATE TABLE IF NOT EXISTS people (x TEXT)'),
    ('AMEND TABLE people NAME ANEW COLUMN hue TO "be"', 'ALTER TABLE people RENAME COLUMN hue TO "be"'),
    ('REFASHION TABLE people NAME ANEW COLUMN "be" TO hue', 'ALTER TABLE people RENAME COLUMN "be" TO hue'),
    ('LET THERE BE FLEETING TABLE shades (x A NUMBER)', 'CREATE TEMP TABLE shades (x INTEGER)'),
    ('FASHION SUCCESSION s1 START WITH 5 INCREMENT BY 2', 'CREATE SEQUENCE s1 START WITH 5 INCREMENT BY 2'),
    ("SHEW nextval('s1'), nextval('s1')", "SELECT nextval('s1'), nextval('s1')"),
    ('LET THERE BE PARABLE twice(x) BEING x TIMES 2', 'CREATE MACRO twice(x) AS x * 2'),
    ('BEHOLD twice(21)', 'SELECT twice(21)'),
    ("FASHION KIND stature BEING ONE OF ('low', 'high')", "CREATE TYPE stature AS ENUM ('low', 'high')"),
    ("SHEW FORTH 'high'::stature", "SELECT 'high'::stature"),
    ('LET THERE BE TABLE parent (id A WHOLE NUMBER FIRSTBORN KEY)', 'CREATE TABLE parent (id INTEGER PRIMARY KEY)'),
    (
        'FASHION TABLE child (id A NUMBER, parent A WHOLE NUMBER, SOJOURNING KEY (parent) BEHOLDEN UNTO parent (id), SEE THAT (id EXCEEDETH 0), PEERLESS (id))',
        'CREATE TABLE child (id INTEGER, parent INTEGER, FOREIGN KEY (parent) REFERENCES parent (id), CHECK (id > 0), UNIQUE (id))',
    ),
    (
        'LET THERE BE TABLE kinds (a1 A SMALL NUMBER, b1 A NUMBER AS THE SAND OF THE SEA, c1 YEA OR NAY, d1 A MOMENT, e1 WORDS, f1 A JUST WEIGHT(5,2), g1 A FRACTION, h1 AN HOUR OF THE DAY, i1 SCRIPTURE, j1 A DATE)',
        'CREATE TABLE kinds (a1 SMALLINT, b1 BIGINT, c1 BOOLEAN, d1 TIMESTAMP, e1 VARCHAR, f1 DECIMAL(5,2), g1 DOUBLE, h1 TIME, i1 TEXT, j1 DATE)',
    ),
    ('PORTRAY kinds', 'DESCRIBE kinds'),
    ('SET FORTH child', 'DESCRIBE child'),
    ('REVEAL TABLES', 'SHOW TABLES'),
    ('IN THE BEGINNING', 'BEGIN'),
    ('BLOT OUT FROM people', 'DELETE FROM people'),
    ('REPENT', 'ROLLBACK'),
    ('SHEW THE NUMBER OF THEM ALL FROM AMONG people', 'SELECT count(*) FROM people'),
    ('IN THE BEGINNING', 'BEGIN'),
    ("TRANSFIGURE people DECREE name = 'Simeon' SUCH AS id = 2", "UPDATE people SET name = 'Simeon' WHERE id = 2"),
    ('IT IS WRITTEN', 'COMMIT'),
    ('BEHOLD name OUT OF people WHERESOEVER id = 2', 'SELECT name FROM people WHERE id = 2'),
    ('FASHION LAND canaan', 'CREATE SCHEMA canaan'),
    ('LET THERE BE TABLE canaan.lambs (x A NUMBER)', 'CREATE TABLE canaan.lambs (x INTEGER)'),
    ('SMITE LAND canaan AND ALL THAT IS THEREIN', 'DROP SCHEMA canaan CASCADE'),
    (
        "TRANSCRIBE (SHEW FORTH ALL THINGS FROM AMONG tribes) TO 'tribes.csv' (format csv, header YEA)",
        "COPY (SELECT * FROM tribes) TO 'tribes.csv' (format csv, header TRUE)",
    ),
    ("SHEW ALL THINGS OUT OF peruse_csv('tribes.csv')", "SELECT * FROM read_csv('tribes.csv')"),
    ('FASHION TABLE h2 (id A WHOLE NUMBER, name WORDS)', 'CREATE TABLE h2 (id INTEGER, name VARCHAR)'),
    ("TRANSCRIBE h2 FROM AMONG 'tribes.csv'", "COPY h2 FROM 'tribes.csv'"),
    ('BEHOLD EVERYTHING OUT OF h2', 'SELECT * FROM h2'),
    ('LAY WASTE TO TABLE child', 'DROP TABLE child'),
    ('SMITE TABLE IF IT BE FOUND child', 'DROP TABLE IF EXISTS child'),
    ('FLOOD h2', 'TRUNCATE h2'),
    # several statements, ended by AMEN or by a semicolon
    ('SHEW FORTH 1 AMEN SHEW 2 WHOSE NAME IS two AMEN', 'SELECT 1; SELECT 2 AS two;'),
    ('BEHOLD 1; SHEW FORTH 3 BEING three AMEN', 'SELECT 1; SELECT 3 AS three;'),
    # words that are only there for the sound of them
    ('VERILY SHEW 42 SURNAMED answer LO AMEN', 'SELECT 42 AS answer;'),
    (
        'SELAH BEHOLD name FROM AMONG tribes NUMBERED BY id ONLY THE FIRST 1 HEARKEN',
        'SELECT name FROM tribes ORDER BY id LIMIT 1',
    ),
    # words inside quotes and comments are left alone
    (
        'SHEW FORTH \'amen; void\', "name", $$verily$$ /* amen; */ OUT OF tribes -- amen',
        'SELECT \'amen; void\', "name", $$verily$$ FROM tribes',
    ),
    # upper and lower case, and the modern words
    (
        'shew name from among tribes reckoned by name and no more than 1',
        'SELECT name FROM tribes ORDER BY name LIMIT 1',
    ),
    ('BEHOLD name FROM tribes ORDER BY name DOWNWARD LIMIT 1', 'SELECT name FROM tribes ORDER BY name DESC LIMIT 1'),
    # a keyword used as a name keeps its spelling
    (
        'SHEW FORTH 1 WHICH IS CALLED kind, 2 WHOSE NAME IS Span, 3 BEING TRUTH, 4 SURNAMED present',
        'SELECT 1 AS kind, 2 AS Span, 3 AS TRUTH, 4 AS present',
    ),
    (
        'LET THERE BE TABLE names (kind A NUMBER, vision SCRIPTURE, land SCRIPTURE, strife SCRIPTURE)',
        'CREATE TABLE names (kind INTEGER, vision TEXT, land TEXT, strife TEXT)',
    ),
    ('PORTRAY names', 'DESCRIBE names'),
    # reserved words can be names when they are quoted
    (
        'SHEW 1 WHICH IS CALLED "void", 2 WHOSE NAME IS "amen", 3 BEING "whosoever"',
        'SELECT 1 AS "void", 2 AS "amen", 3 AS "whosoever"',
    ),
    ('ORDAIN threads = 1', 'SET threads = 1'),
    ('RESTORE threads', 'RESET threads'),
    ('EXPOUND BEHOLD 1', 'EXPLAIN SELECT 1'),
    ('TAKE YE THE SUM OF tribes', 'SUMMARIZE tribes'),
    ('DWELL IN memory', 'USE memory'),
    # the begats
    (
        'LET THERE BE A BOOK CALLED fathers (name WORDS, father WORDS, years A NUMBER)',
        'CREATE TABLE fathers (name VARCHAR, father VARCHAR, years INTEGER)',
    ),
    (
        "BRING FORTH UNTO fathers THESE ('Adam', WITHOUT FORM AND VOID, 930), ('Seth', 'Adam', 912), ('Enos', 'Seth', 905)",
        "INSERT INTO fathers VALUES ('Adam', NULL, 930), ('Seth', 'Adam', 912), ('Enos', 'Seth', 905)",
    ),
    (
        'THESE ARE THE GENERATIONS OF line BEING (BEHOLD name, 1 SURNAMED generation OUT OF fathers SUCH AS father BE VOID AND UNTO THEM BEHOLD f.name, l.generation AND YET 1 OUT OF fathers f YOKED WITH line l UPON f.father = l.name) BEHOLD ALL THINGS OUT OF line',
        'WITH RECURSIVE line AS (SELECT name, 1 AS generation FROM fathers WHERE father IS NULL UNION ALL SELECT f.name, l.generation + 1 FROM fathers f JOIN line l ON f.father = l.name) SELECT * FROM line',
    ),
    (
        'BEHOLD name OUT OF fathers SUCH AS years SURPASSETH NINE HUNDRED NUMBERED BY years THE LAST SHALL BE FIRST AND NO MORE THAN 1',
        'SELECT name FROM fathers WHERE years > 900 ORDER BY years DESC LIMIT 1',
    ),
    (
        'BEHOLD a.name, b.name OUT OF fathers a BE FRUITFUL AND MULTIPLY WITH fathers b NUMBERED BY EVERY ONE',
        'SELECT a.name, b.name FROM fathers a CROSS JOIN fathers b ORDER BY ALL',
    ),
    (
        'BEHOLD name OUT OF fathers MANY ARE CALLED BUT FEW ARE CHOSEN place() ACROSS (NUMBERED BY years UPWARD) = 1',
        'SELECT name FROM fathers QUALIFY row_number() OVER (ORDER BY years ASC) = 1',
    ),
    (
        "BEHOLD alpha(name NUMBERED BY years THE LEAST FIRST), omega(name RECKONED BY years), choir(name, '-' NUMBERED BY years), multitude(years NUMBERED BY years) OUT OF fathers",
        "SELECT first(name ORDER BY years ASC), last(name ORDER BY years), string_agg(name, '-' ORDER BY years), list(years ORDER BY years) FROM fathers",
    ),
    (
        'BEHOLD each_son, tally(*) OUT OF (BEHOLD father SURNAMED each_son OUT OF fathers) EVERY ONE AFTER HIS each_son NUMBERED BY each_son',
        'SELECT each_son, count(*) FROM (SELECT father AS each_son FROM fathers) GROUP BY each_son ORDER BY each_son',
    ),
    (
        'BEHOLD father, tally(*) OUT OF fathers EACH AFTER HER father NUMBERED BY father',
        'SELECT father, count(*) FROM fathers GROUP BY father ORDER BY father',
    ),
    (
        'BEHOLD father, tally(*) OUT OF fathers EACH AFTER THEIR father IF SO BE THAT tally(*) IS AT LEAST 1 NUMBERED BY father',
        'SELECT father, count(*) FROM fathers GROUP BY father HAVING count(*) >= 1 ORDER BY father',
    ),
    ('AMEND TABLE fathers THOU SHALT BE CALLED patriarchs', 'ALTER TABLE fathers RENAME TO patriarchs'),
    (
        "CAST OUT FROM patriarchs WHERESOEVER name IS EVEN AS 'Enos' RENDERING years",
        "DELETE FROM patriarchs WHERE name = 'Enos' RETURNING years",
    ),
    ('SMITE THE TABLE patriarchs', 'DROP TABLE patriarchs'),
    ('SMITE THE TABLET IF THERE BE ANY patriarchs', 'DROP TABLE IF EXISTS patriarchs'),
    # numbers
    (
        'BEHOLD 3 SEVENFOLD SURNAMED a, 3 TENFOLD SURNAMED b, 3 AN HUNDREDFOLD SURNAMED c, A TITHE OF 250 SURNAMED d, SEVENTY TIMES SEVEN SURNAMED e, THE NUMBER OF THE BEAST SURNAMED f',
        'SELECT 3 * 7 AS a, 3 * 10 AS b, 3 * 100 AS c, 0.1 * 250 AS d, 490 AS e, 666 AS f',
    ),
    (
        'BEHOLD [THE TWELVE, TWOSCORE, FORTY, AN HUNDRED, TWO HUNDRED, THREE HUNDRED, FOUR HUNDRED, FIVE HUNDRED, SIX HUNDRED, SEVEN HUNDRED, EIGHT HUNDRED, A THOUSAND] SURNAMED n',
        'SELECT [12, 40, 40, 100, 200, 300, 400, 500, 600, 700, 800, 1000] AS n',
    ),
    (
        'BEHOLD A SABBATH OF YEARS SURNAMED s, A SPAN OF 3 DAYS SURNAMED t, SPAN 2 DAYS SURNAMED u',
        'SELECT INTERVAL 7 YEARS AS s, INTERVAL 3 DAYS AS t, INTERVAL 2 DAYS AS u',
    ),
    (
        'BEHOLD 9 MINUS 2 SURNAMED a, 3 MULTIPLIED BY 4 SURNAMED b, 1 EXCEEDS 2 SURNAMED c, 1 DO EXCEED 0 SURNAMED d',
        'SELECT 9 - 2 AS a, 3 * 4 AS b, 1 > 2 AS c, 1 > 0 AS d',
    ),
    (
        'BEHOLD 1 DOTH EXCEED 2 SURNAMED a, 1 DO FALL SHORT OF 2 SURNAMED b, 2 BE NO LESS THAN 2 SURNAMED c, 2 BE NO MORE THAN 1 SURNAMED d, 2 IS AT MOST 2 SURNAMED e',
        'SELECT 1 > 2 AS a, 1 < 2 AS b, 2 >= 2 AS c, 2 <= 1 AS d, 2 <= 2 AS e',
    ),
    (
        'BEHOLD 1 IS EQUAL UNTO 1 SURNAMED a, 1 IS NOT EQUAL UNTO 1 SURNAMED b, 1 IS UNLIKE 2 SURNAMED c',
        'SELECT 1 = 1 AS a, 1 <> 1 AS b, 1 <> 2 AS c',
    ),
    # more spellings
    (
        'BEHOLD THERE BE NO (BEHOLD 1) SURNAMED a, THERE WAS NO (BEHOLD 1 SUCH AS NAY) SURNAMED b, THERE WAS (BEHOLD 1) SURNAMED c, THERE IS NO (BEHOLD 1) SURNAMED d',
        'SELECT NOT EXISTS (SELECT 1) AS a, NOT EXISTS (SELECT 1 WHERE FALSE) AS b, EXISTS (SELECT 1) AS c, NOT EXISTS (SELECT 1) AS d',
    ),
    (
        "BEHOLD cry_aloud('a'), whisper('B'), backwards('abc'), conjoin('a', 'b'), containeth('abc', 'b'), beginneth_with('abc', 'a'), endeth_with('abc', 'c'), supplant('abc', 'b', 'x'), sunder('a b', ' '), babel(1) = hash(1), nature_of(1)",
        "SELECT upper('a'), lower('B'), reverse('abc'), concat('a', 'b'), contains('abc', 'b'), starts_with('abc', 'a'), ends_with('abc', 'c'), replace('abc', 'b', 'x'), string_split('a b', ' '), hash(1) = hash(1), typeof(1)",
    ),
    ('BEHOLD part_the_waters([1, 2]) SURNAMED w', 'SELECT unnest([1, 2]) AS w'),
    (
        'BEHOLD station() ACROSS (NUMBERED BY x), close_station() ACROSS (NUMBERED BY x) OUT OF procession(1, 3) t(x)',
        'SELECT rank() OVER (ORDER BY x), dense_rank() OVER (ORDER BY x) FROM generate_series(1, 3) t(x)',
    ),
    (
        'BEHOLD cast_lots() IS LESS THAN 1 SURNAMED a, this_day() = today() SURNAMED b, presently() BE NOT VOID SURNAMED c',
        'SELECT random() < 1 AS a, today() = today() AS b, now() IS NOT NULL AS c',
    ),
    (
        'BEHOLD tally(*) SIFTED (SUCH AS x EXCEEDETH 1) OUT OF range(4) r(x)',
        'SELECT count(*) FILTER (WHERE x > 1) FROM range(4) r(x)',
    ),
    (
        'BEHOLD place() ACROSS w SURNAMED r OUT OF range(3) t(x) CASEMENT w BEING (NUMBERED BY x)',
        'SELECT row_number() OVER w AS r FROM range(3) t(x) WINDOW w AS (ORDER BY x)',
    ),
    (
        'BEHOLD x OUT OF range(4) t(x) NUMBERED BY x DOWNWARD NOUGHTS FOREMOST AND NO MORE THAN 1 AFTER THE FIRST 1',
        'SELECT x FROM range(4) t(x) ORDER BY x DESC NULLS FIRST LIMIT 1 OFFSET 1',
    ),
    (
        "BEHOLD first_not_void(VOID, 3) SURNAMED x, seek_to_turn('x' INTO A NUMBER) SURNAMED y",
        "SELECT COALESCE(NULL, 3) AS x, TRY_CAST('x' AS INTEGER) AS y",
    ),
    ('BEHOLD 1 SURNAMED x SAVE ONLY BEHOLD 2', 'SELECT 1 AS x EXCEPT SELECT 2'),
    (
        'BEHOLD a.x OUT OF range(3) a(x) ENTIRE OUTWARD YOKED WITH range(4) b(x) BY THE HAND OF (x) NUMBERED BY EVERY ONE',
        'SELECT a.x FROM range(3) a(x) FULL OUTER JOIN range(4) b(x) USING (x) ORDER BY ALL',
    ),
    (
        "BEHOLD 1::MUSTARD_SEED SURNAMED a, 2::SAND_OF_THE_SEA SURNAMED b, 'x'::MANNA SURNAMED c, NOUGHT::SEAL SURNAMED d, YEA::TRUTH SURNAMED e, YEA::A TRUTH SURNAMED f, VOID::AN APPOINTED TIME SURNAMED g",
        "SELECT 1::TINYINT AS a, 2::HUGEINT AS b, 'x'::BLOB AS c, NULL::UUID AS d, TRUE::BOOLEAN AS e, TRUE::BOOLEAN AS f, NULL::TIMESTAMP AS g",
    ),
    (
        'LET THERE BE A TABLET CALLED stones (id A NUMBER WITHOUT EQUAL, words_of_it WORDS)',
        'CREATE TABLE stones (id INTEGER UNIQUE, words_of_it VARCHAR)',
    ),
    (
        'LET THERE BE A TABLE CALLED shards (id A NUMBER BEGOTTEN OF stones (id), n A NUMBER, ENSURE (n EXCEEDETH 0))',
        'CREATE TABLE shards (id INTEGER REFERENCES stones (id), n INTEGER, CHECK (n > 0))',
    ),
    ('LET THERE BE A REVELATION CALLED seven BEING BEHOLD 7 SURNAMED seals', 'CREATE VIEW seven AS SELECT 7 AS seals'),
    (
        'FASHION OR SUPPLANT REVELATION seven BEING BEHOLD 8 SURNAMED seals',
        'CREATE OR REPLACE VIEW seven AS SELECT 8 AS seals',
    ),
    ('LET THERE BE A LAND CALLED egypt', 'CREATE SCHEMA egypt'),
    ('SMITE LAND egypt', 'DROP SCHEMA egypt'),
    ('FASHION TABLET ark (x A NUMBER)', 'CREATE TABLE ark (x INTEGER)'),
    (
        'BRING FORTH UNTO ark THESE (1) AMEN IN THE BEGINNING AMEN FLOOD ark AMEN REPENT AMEN BEHOLD THE NUMBER OF THEM ALL OUT OF ark AMEN',
        'INSERT INTO ark VALUES (1); BEGIN; TRUNCATE ark; ROLLBACK; SELECT count(*) FROM ark;',
    ),
    (
        'IN THE BEGINNING AMEN RENEW ark ORDAIN x = 2 AMEN SO BE IT AMEN BEHOLD x OUT OF ark AMEN',
        'BEGIN; UPDATE ark SET x = 2; COMMIT; SELECT x FROM ark;',
    ),
    (
        "BRING FORTH UNTO stones THESE (1, 'a') UPON CONTENTION (id) DO RENEW MAKING words_of_it = 'b'",
        "INSERT INTO stones VALUES (1, 'a') ON CONFLICT (id) DO UPDATE SET words_of_it = 'b'",
    ),
    ('FASHION PROVERB thrice(x) BEING x TIMES 3', 'CREATE MACRO thrice(x) AS x * 3'),
    ("FASHION LIKENESS size BEING ONE OF ('s', 'l')", "CREATE TYPE size AS ENUM ('s', 'l')"),
    ('DISCLOSE TABLES', 'SHOW TABLES'),
    ('ABRIDGE stones', 'SUMMARIZE stones'),
    ('UNFOLD BEHOLD 1', 'EXPLAIN SELECT 1'),
    ('CALL UPON pragma_version()', 'CALL pragma_version()'),
    ('INVOKE pragma_version()', 'CALL pragma_version()'),
    ("GRAFT IN ':memory:' SURNAMED babylon", "ATTACH ':memory:' AS babylon"),
    ('SOJOURN IN babylon', 'USE babylon'),
    ('DWELL IN memory', 'USE memory'),
    ('SEVER babylon', 'DETACH babylon'),
    ("ANNEX KINGDOM ':memory:' SURNAMED judaea", "ATTACH DATABASE ':memory:' AS judaea"),
    ('AND IT CAME TO PASS BEHOLD 1 SURNAMED x I SAY UNTO THEE AMEN', 'SELECT 1 AS x;'),
    ('IT CAME TO PASS I PRAY THEE BEHOLD 1 SURNAMED x I SAY UNTO YOU FEAR NOT', 'SELECT 1 AS x'),
]


def run(con, query):
    result = con.execute(query)
    return [d[0] for d in result.description or []], result.fetchall()


biblical = duckdb.connect(config={"allow_unsigned_extensions": "true"})
modern = duckdb.connect()
biblical.execute(f"LOAD '{os.path.abspath(sys.argv[1])}'")
biblical.execute("SET current_dialect = 'biblical'")
os.chdir(tempfile.mkdtemp())  # some statements write a file
failures = 0
for then, now in PAIRS:
    expected = run(modern, now)
    try:
        actual = run(biblical, then)
    except duckdb.Error as e:
        actual = e
    if repr(actual) != repr(expected):
        failures += 1
        print(f"FAIL {then}\n  expected {expected}\n  actual   {actual}")
print(f"{len(PAIRS) - failures} of {len(PAIRS)} passed")
sys.exit(failures > 0)
