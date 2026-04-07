**Design decisions:**

1\. NUMERIC(12,4): used for price ; avoids the floating point error

2\. inventory as a live snapshot + inventory\_transactions as an audit log: fast read ; full history ; no need to scan the whole log for every query

3\. low\_stock\_threshold: varies by product 

4\. bundle\_items selfjoin: avoids a separate entity ; clean model building

5\. company\_suppliers join table: supplier can serve many companies and each company have their own unique acc number



&#x20;

**Questions for product team:**

Q1 what does the RECENT word says about the timeline? is it 7 days, 10 days, 1 week etc.

Q2 What is the way to handle bundles for the stock?

Q3 Can multiple companies share products or it is very rigid?

Q4 Can threshold value needs to set per warehouse , not just per prodcut

Q5 What kind of delete you require for products : soft or hard?

Q6 Is currency same in all the transactions?

