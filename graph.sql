DROP TABLE IF EXISTS nodes;
DROP TABLE IF EXISTS edges;

CREATE TABLE IF NOT EXISTS "nodes" (
-- Each edge is given a numerical id
	"id" INTEGER,
-- Each node is given a label
	"label" TEXT NOT NULL UNIQUE,
-- Count of how many times this node has occurred
  "ct" INTEGER DEFAULT 1,
-- Ensure that each node gets a unique id
	PRIMARY KEY("id" AUTOINCREMENT)
);


CREATE TABLE IF NOT EXISTS "edges" (
-- Each edge is given a numerical id
  "id" INTEGER,
-- source node label of the edge
  "src" INTEGER,
-- destination node label of the edge
  "dst" INTEGER,
-- Each edge can be given a label
  "label" TEXT,
-- Count of how many times this edge has occurred
  "ct" INTEGER DEFAULT 1,
-- Ensure that each edge gets a unique id
  PRIMARY KEY("id" AUTOINCREMENT),
-- Ensure that each ordered pair edge is unqiue
  UNIQUE("src", "dst")
);

-- Declare variables ONCE
CREATE TEMP TABLE rel (
    src_label  TEXT,
    dst_label  TEXT,
    edge_label TEXT
);

INSERT INTO rel VALUES ('fromHere', 'toThere', 'Test');

-- Ensure nodes exist
INSERT OR IGNORE INTO nodes(label)
SELECT src_label FROM rel;

INSERT OR IGNORE INTO nodes(label)
SELECT dst_label FROM rel;

-- Increment node counters
UPDATE nodes
SET ct = ct + 1
WHERE label IN (
    SELECT src_label FROM rel
    UNION ALL
    SELECT dst_label FROM rel
);

-- Ensure edge exists
INSERT OR IGNORE INTO edges (src, dst, label)
SELECT
    (SELECT id FROM nodes WHERE label = rel.src_label),
    (SELECT id FROM nodes WHERE label = rel.dst_label),
    rel.edge_label
FROM rel;

-- Increment edge counter
UPDATE edges
SET ct = ct + 1
WHERE src = (SELECT id FROM nodes WHERE label = (SELECT src_label FROM rel))
  AND dst = (SELECT id FROM nodes WHERE label = (SELECT dst_label FROM rel));

DROP TABLE rel;


