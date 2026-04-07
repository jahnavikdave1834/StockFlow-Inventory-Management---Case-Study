Part 1: Issues Found



1\. Missing fields crash the server — accessing `data\['name']` directly throws a `KeyError` if the client forgets any field. No validation at all.



2\. Duplicate SKUs allowed — no check before inserting, so two products can get the same SKU, breaking a core business rule.



3\. Two commits = data corruption risk — if the second commit fails, you've got a product in the DB with no inventory record. These should be one atomic transaction.



4\. No error handling — any failure returns a raw stack trace to the client. Bad for security and user experience.



5\. No auth — anyone can call this endpoint and create products in warehouses they don't own.



6\. `initial\_quantity` will crash if missing — it's described as optional but accessed like it's required.



7\. Float math on prices — `0.1 + 0.2 = 0.30000000000000004`. Use `Decimal` for money.



8\. Wrong HTTP status code — creating a resource should return `201 Created`, not `200 OK`.

