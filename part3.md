**EDGE CASES HANDLED** 

|EDGE CASE|HANDLNG|
|-|-|
|product with no supplier|using left join returns null|
|avg\_daily\_sales becomes 0|using NULLIFY|
|company does not exist|explicating 404 before the query|
|user outside our company|403 forbidden check up front|
|DB failure|try/except -> 500 with server side logging|
|inactive products/ warehouses|is\_active = TRUE|
|alters sorted by urgency|using order by |





